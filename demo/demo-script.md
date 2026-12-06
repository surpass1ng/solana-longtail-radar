# Demo Script — Solana Long-Tail Anomaly Radar (≤ 3 minutes)

**Format:** screen recording, English voiceover, target length **2:30–2:50**.
**Setup before recording:** terminal in the project root with `COINGECKO_API_KEY`
exported (never show the key or the `.env` file on screen), browser ready with
`frontend/index.html`. Use a fresh terminal tab so no secrets are visible in
scrollback.

| # | Time | Shot | Voiceover (English) |
|---|------|------|---------------------|
| 1 | 0:00–0:20 | Title card / README top on GitHub repo page | "Big caps make the headlines — but on Solana, the long tail moves first. The problem? There are hundreds of long-tail tokens, and nobody can watch them all. So I built a radar that does." |
| 2 | 0:20–0:50 | Terminal: run `python3 backend/fetch_signals.py`, show the log lines (scan → filter → score) | "One command scans the entire Solana ecosystem on CoinGecko — five hundred tokens. It filters out stablecoins, wrapped assets and dust, leaving about four hundred and twenty true long-tail tokens, and scores every one of them for price and volume anomalies. A full run takes just four API calls." |
| 3 | 0:50–1:25 | Browser: open `frontend/index.html`, slow scroll down the signal board, hover the score column | "Here's today's board. Each token gets a zero-to-one-hundred anomaly score — a percentile blend of volume-to-market-cap turnover, and one-hour, twenty-four-hour and seven-day price shocks. The higher the score, the more unusual the activity." |
| 4 | 1:25–1:55 | Click the ACT row (the volume-surge token, Vol/MCap ≈ 2×), show the detail panel and the `volume_surge` tag | "This one stands out: its twenty-four-hour volume is twice its entire market cap — that's the volume-surge tag. Moves like this are exactly what the radar is built to catch before they trend." |
| 5 | 1:55–2:25 | Pan to the sidebar: CoinGecko global trending + Solana on-chain trending pools | "And it doesn't stop at market data. The sidebar cross-checks the board against CoinGecko's global trending list and live on-chain trending Solana DEX pools — so a signal has to show up in both market data and on-chain activity." |
| 6 | 2:25–2:50 | Back to the board's top rows, then end card with repo URL | "Solana Long-Tail Anomaly Radar: five hundred tokens in, one ranked board of what's moving — before it trends. The code is open source; the link is on screen. Thanks for watching." |

## Recording notes

- Keep each shot tight; if a segment runs long, trim segment 3 first.
- Do **not** show: the `.env` file, the terminal history, or any API key.
  The board and JSON output contain no secrets by design.
- Data shown is a real snapshot from the latest backend run
  (top signals at recording time may differ from the README sample — that's
  expected, it's live data).
- End card: repo URL + "CoinGecko Long Tail Hackathon · Analytics track".
