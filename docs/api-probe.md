# CoinGecko Pro API — endpoint probe notes

Probed 2026-12-06 against `https://pro-api.coingecko.com/api/v3` with the
hackathon Analyst-plan key (header `x-cg-pro-api-key`). All requests spaced
≥2.5s apart. Key value is never recorded here.

| Endpoint | Status | Notes |
|---|---|---|
| `GET /ping` | ✅ 200 | `{"gecko_says": ...}` — key valid |
| `GET /coins/markets?category=solana-ecosystem&price_change_percentage=1h,24h,7d` | ✅ 200 | 250/page; 2 pages = 500-coin Solana universe. Fields include `market_cap`, `total_volume`, `price_change_percentage_{1h,24h,7d}_in_currency`, `ath_change_percentage` |
| `GET /search/trending` | ✅ 200 | `coins` (with `item.score` = trending rank), plus `nfts`, `categories`, `rwas` |
| `GET /coins/categories/list` | ✅ 200 | 859 categories; `solana-ecosystem` confirmed present |
| `GET /onchain/networks` | ✅ 200 | GeckoTerminal networks list — onchain endpoints are included in the plan |
| `GET /onchain/networks/solana/trending_pools` | ✅ 200 | Trending Solana pools with `volume_usd.h24`, `price_change_percentage.h24`, `reserve_in_usd`, DEX relationship |
| `GET /global` | ✅ 200 | Market-wide stats (not used in v1) |

## Usage discipline

- One full radar run = 4 calls (2× markets, 1× trending, 1× trending pools).
- 2.5s delay between calls in both the probe and the pipeline.
- Key expires 2026-12-31 (hackathon Analyst access).
