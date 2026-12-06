#!/usr/bin/env python3
"""
Solana Long-Tail Anomaly Radar — data pipeline.

Scans the Solana ecosystem on CoinGecko, isolates long-tail tokens
(small/mid market cap), scores them for price/volume anomalies and
writes a JSON snapshot the static frontend renders.

API key handling:
  - Read from the COINGECKO_API_KEY environment variable, or
  - from a .env file (project-local ./.env, or the path in CG_ENV_FILE).
  The key is NEVER written into any output file.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://pro-api.coingecko.com/api/v3"
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "frontend"
CALL_DELAY = 2.5  # seconds between calls — be gentle with the Analyst plan

# Long-tail definition: real but small projects.
MCAP_MIN = 100_000          # below this: mostly dead / dust
MCAP_MAX = 150_000_000      # above this: no longer "long tail"
EXCLUDE_SYMBOLS = {
    "usdc", "usdt", "dai", "usds", "pyusd", "usde", "weth", "wbtc",
    "steth", "wsteth", "cbeth", "msol", "jitosol", "bsol", "wsol",
}
EXCLUDE_NAME_PARTS = ("wrapped", "bridged", "wormhole")


def load_api_key() -> str:
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if key:
        return key
    candidates = [Path(os.environ.get("CG_ENV_FILE", "")), ROOT / ".env"]
    for path in candidates:
        if path and path.is_file():
            for line in path.read_text().splitlines():
                if line.startswith("COINGECKO_API_KEY="):
                    return line.split("=", 1)[1].strip()
    sys.exit("COINGECKO_API_KEY not found (env var, CG_ENV_FILE, or ./.env)")


class CG:
    def __init__(self, key: str):
        self.session = requests.Session()
        self.session.headers.update(
            {"x-cg-pro-api-key": key, "accept": "application/json"}
        )
        self.calls = 0

    def get(self, path, params=None):
        if self.calls:
            time.sleep(CALL_DELAY)
        r = self.session.get(BASE + path, params=params, timeout=45)
        self.calls += 1
        r.raise_for_status()
        return r.json()


def percentile_ranks(values):
    """Map each value to its percentile rank in [0, 1] within the list."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    for pos, idx in enumerate(order):
        ranks[idx] = pos / max(len(values) - 1, 1)
    return ranks


def is_excluded(coin) -> bool:
    sym = (coin.get("symbol") or "").lower()
    name = (coin.get("name") or "").lower()
    return sym in EXCLUDE_SYMBOLS or any(p in name for p in EXCLUDE_NAME_PARTS)


def build_signals(coins, trending_ids):
    """Score long-tail coins for anomalies. Returns sorted signal list."""
    pool = []
    for c in coins:
        mcap = c.get("market_cap") or 0
        vol = c.get("total_volume") or 0
        if not (MCAP_MIN <= mcap <= MCAP_MAX) or is_excluded(c):
            continue
        if not c.get("current_price"):
            continue
        pool.append(
            {
                "id": c["id"],
                "symbol": (c.get("symbol") or "").upper(),
                "name": c.get("name"),
                "image": c.get("image"),
                "price": c.get("current_price"),
                "market_cap": mcap,
                "market_cap_rank": c.get("market_cap_rank"),
                "volume_24h": vol,
                "turnover": vol / mcap if mcap else 0.0,
                "pct_1h": c.get("price_change_percentage_1h_in_currency") or 0.0,
                "pct_24h": c.get("price_change_percentage_24h_in_currency")
                if c.get("price_change_percentage_24h_in_currency") is not None
                else (c.get("price_change_percentage_24h") or 0.0),
                "pct_7d": c.get("price_change_percentage_7d_in_currency") or 0.0,
                "ath_change_pct": c.get("ath_change_percentage"),
                "in_trending": c["id"] in trending_ids,
            }
        )
    if not pool:
        return pool

    r_turn = percentile_ranks([p["turnover"] for p in pool])
    r_1h = percentile_ranks([abs(p["pct_1h"]) for p in pool])
    r_24h = percentile_ranks([abs(p["pct_24h"]) for p in pool])
    r_7d = percentile_ranks([abs(p["pct_7d"]) for p in pool])
    for i, p in enumerate(pool):
        score = 100 * (
            0.35 * r_turn[i] + 0.25 * r_1h[i] + 0.25 * r_24h[i] + 0.15 * r_7d[i]
        )
        if p["in_trending"]:
            score = min(100.0, score + 5)
        p["score"] = round(score, 1)
        tags = []
        if p["turnover"] >= 1.0:
            tags.append("volume_surge")       # 24h volume >= market cap
        if p["pct_1h"] >= 5:
            tags.append("fast_pump")
        if p["pct_1h"] <= -5:
            tags.append("fast_dump")
        if p["pct_24h"] >= 30:
            tags.append("daily_moon")
        if p["pct_24h"] <= -30:
            tags.append("daily_crash")
        if p["in_trending"]:
            tags.append("trending")
        p["tags"] = tags
    pool.sort(key=lambda p: p["score"], reverse=True)
    return pool


def main():
    cg = CG(load_api_key())
    now = datetime.now(timezone.utc)

    markets = []
    for page in (1, 2):
        batch = cg.get(
            "/coins/markets",
            {
                "vs_currency": "usd",
                "category": "solana-ecosystem",
                "order": "market_cap_desc",
                "per_page": 250,
                "page": page,
                "price_change_percentage": "1h,24h,7d",
                "sparkline": "false",
            },
        )
        markets.extend(batch)
        if len(batch) < 250:
            break

    trending = cg.get("/search/trending")
    trending_coins = [
        {
            "id": item["item"]["id"],
            "symbol": (item["item"].get("symbol") or "").upper(),
            "name": item["item"].get("name"),
            "market_cap_rank": item["item"].get("market_cap_rank"),
            "score": item["item"].get("score"),
        }
        for item in trending.get("coins", [])
    ]
    trending_ids = {t["id"] for t in trending_coins}

    pools_raw = cg.get("/onchain/networks/solana/trending_pools", {"page": 1})
    pools = []
    for p in pools_raw.get("data", [])[:10]:
        a = p.get("attributes", {})
        pools.append(
            {
                "name": a.get("name"),
                "address": a.get("address"),
                "price_usd": a.get("base_token_price_usd"),
                "volume_24h": (a.get("volume_usd") or {}).get("h24"),
                "pct_24h": (a.get("price_change_percentage") or {}).get("h24"),
                "reserve_usd": a.get("reserve_in_usd"),
                "dex": (p.get("relationships", {}).get("dex", {}).get("data") or {}).get("id"),
            }
        )

    signals = build_signals(markets, trending_ids)
    payload = {
        "generated_at": now.isoformat(timespec="seconds"),
        "universe_size": len(markets),
        "longtail_size": len(signals),
        "signals": signals[:50],
        "trending": trending_coins,
        "solana_trending_pools": pools,
        "api_calls_used": cg.calls,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "data.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=1)
    )
    # data.js lets the page work from file:// (fetch() is blocked there).
    (OUT_DIR / "data.js").write_text(
        "window.RADAR_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n"
    )
    print(
        f"scanned={len(markets)} longtail={len(signals)} calls={cg.calls} "
        f"-> {OUT_DIR / 'data.json'}"
    )
    for s in signals[:5]:
        print(
            f"  #{s['score']:>5} {s['symbol']:<10} 24h={s['pct_24h']:+.1f}% "
            f"turnover={s['turnover']:.2f} tags={','.join(s['tags'])}"
        )


if __name__ == "__main__":
    main()
