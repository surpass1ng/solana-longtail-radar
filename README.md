# Solana Long-Tail Anomaly Radar 🛰️

**One-liner:** Big caps make the headlines — the long tail moves first. This radar scans the
entire Solana ecosystem on CoinGecko, isolates long-tail tokens (market cap $100K–$150M),
scores each one for price/volume anomalies, and cross-checks the board against on-chain
trending DEX pools — so you see unusual Solana activity *before* it trends.

Built for the **CoinGecko Long Tail Hackathon — Analytics track** (Superteam Earn).

## What it does

1. **Scan** — pulls the full Solana-ecosystem universe from CoinGecko
   (`/coins/markets?category=solana-ecosystem`, 500 coins).
2. **Filter** — drops stablecoins, wrapped/bridged assets and dust, leaving the true
   long tail (421 tokens in the latest snapshot).
3. **Score** — every token gets a 0–100 anomaly score: a percentile composite of
   24h volume/market-cap turnover (35%), |1h| price shock (25%), |24h| move (25%) and
   |7d| move (15%), with a bonus for appearing in CoinGecko's global trending list.
   Signal tags flag `volume_surge` (24h volume ≥ market cap), `fast_pump/dump`,
   `daily_moon/crash` (±30% in 24h) and `trending`.
4. **Cross-check** — the sidebar shows CoinGecko global trending coins and the top
   trending Solana DEX pools from CoinGecko's on-chain (GeckoTerminal) data.
5. **Explore** — click any row on the signal board for a per-token detail panel.

## CoinGecko endpoints used

| Endpoint | Purpose |
|---|---|
| `GET /coins/markets` (`category=solana-ecosystem`, `price_change_percentage=1h,24h,7d`) | Universe scan: price, market cap, volume, multi-window changes |
| `GET /search/trending` | Global trending coins — score bonus + sidebar |
| `GET /onchain/networks/solana/trending_pools` | On-chain trending Solana DEX pools — cross-check sidebar |

A full run uses **4 API calls**. Endpoint availability under the Analyst plan was
verified by probing — see [`docs/api-probe.md`](docs/api-probe.md).

## Architecture

```
CoinGecko Pro API ──► backend/fetch_signals.py ──► frontend/data.js (+ data.json)
 (markets/trending/        (filter · score · tag)          │
  onchain pools)                                            ▼
                                              frontend/index.html  (static, no build step)
```

## Run it

```bash
pip install -r requirements.txt

# Inject the key via environment — never commit it.
export COINGECKO_API_KEY="CG-..."          # or: cp .env.example .env and fill it in
python3 backend/fetch_signals.py           # writes frontend/data.json + data.js

open frontend/index.html                   # or: python3 -m http.server -d frontend
```

The backend also accepts `CG_ENV_FILE=/path/to/.env` pointing at an external env file.
The API key is read at runtime only and is never written into code or output files.

## Sample output (real snapshot, 2026-12-06)

Universe scanned: 500 · long-tail scored: 421 · top signals:

| # | Token | Score | 24h | Vol/MCap |
|---|---|---|---|---|
| 1 | JOB (DogWifJob) | 93.8 | +16.3% | 0.28× |
| 2 | ACT (Act I: The AI Prophecy) | 93.0 | +16.5% | 2.06× 🚀 |
| 3 | MIHAO | 92.6 | +10.6% | 0.28× |
| 4 | QST | 92.4 | +92.2% 🌙 | 0.15× |
| 5 | SI | 90.8 | +15.0% | 0.14× |

## Roadmap

- Snapshot history → rank-change tracking day over day ("entered the board", "3rd day surging")
- Per-token drill-down with OHLC charts (`/coins/{id}/ohlc`) and pool-level liquidity
- Alert export (JSON/CSV) and a scheduled daily run

*Research tool — not financial advice.*
