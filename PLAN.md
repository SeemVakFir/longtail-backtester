# PLAN — LongTail Backtester (working title)

CoinGecko **Long Tail** hackathon, Superteam Earn — **Trading & Financial Markets** track.
A genuinely separate project from LongTail Scout (AI Agents track): Scout is an agent that
screens new pools; this is a **tool for traders** that backtests explicit rules on pool history.
One project in several tracks is disqualifying — no Scout code, screening, or scoring is reused.

- **Deadline:** 16 Dec 2026, 06:59 WIB (15 Dec 23:59 UTC)
- **Winners announced:** 22 Dec 2026
- **Prizes (this track):** 1st $3,000 USDC, 2nd $2,000 USDC, 3rd $1,250 USDC (plus CoinGecko API plans)
- **Track judging lens:** *Are the numbers right, and is the risk handled?* — usefulness,
  CoinGecko data at work, execution (judge can run it from the README), Solana integration,
  design/demo.

## Concept

**A Solana DEX strategy backtester without survivorship bias.**

Most casual backtests only test tokens that are still popular today, which inflates results.
CoinGecko's Onchain API keeps OHLCV history for pools that have since died or gone dormant.
This tool backtests simple, fully explicit rules on that history — **including dead pools** —
and prints every assumption next to every result. It makes no profit promises: drawdown,
trade count, exposure and data gaps are reported alongside any return figure.

Feasibility verified with real data on 8 Dec 2026 (see `data/`):

| Pool | Address | Candles pulled | Range |
|---|---|---|---|
| SOL / USDC (liquid) | `Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE` | 223 daily (183 + 40 via `before_timestamp` paging) | 2026-05-01 → 2026-12-08 (the pool's full life; created 2026-05-01) |
| PENGU / USDC (dead/zombie) | `8fPTq5Qqb2bu6UWvEXEAh4gt8BvmbpR6becn6w8QC6sn` | 365 daily (183 + 182 paged) | 2025-12-10 → 2026-12-08; reserve ≈ $66, median daily volume ≈ $13 — a pool that still exists in the data but is economically dead |

## Strategies (v1)

1. **Moving-average crossover** — long the base token while SMA(fast) > SMA(slow) on daily
   closes, otherwise hold the quote asset (cash). Defaults: fast 20, slow 50.
2. **Buy-and-hold benchmark** — buy at the first open, hold to the last close. Every strategy
   result is shown next to this benchmark so a "good" strategy must beat doing nothing.

Execution rule (no look-ahead): a signal computed from the close of day *t* is executed at the
**open of day *t+1***.

## Bias & assumption handling (the core of the product)

- **Survivorship bias:** the pool set deliberately includes dead/dormant pools (found via
  megafilter with old `pool_created_hour_min` + low `reserve_in_usd_max`), not just today's
  liquid winners. Reports state each pool's current reserve and 24h volume so a dead pool is
  labelled dead, not hidden.
- **Fees:** a configurable fee % (default 0.25%, a common Solana DEX pool fee) is charged on
  every trade, both directions.
- **Slippage:** a configurable slippage % (default 0.10%) worsens every execution price
  (buys pay more, sells receive less). Thin pools can be re-run with higher slippage to show
  how fast an apparent edge dies — that sensitivity is a feature, not a footnote.
- **Data gaps:** missing candles are **detected and listed, never filled or interpolated**.
  Zero-activity days are reported as returned by the API. The report prints candle count vs
  calendar days in range.
- **Assumptions printed on every report:** pool name + address, timeframe/aggregation,
  data range, candle count, gap count, fee %, slippage %, MA windows, starting capital,
  execution rule, data source. If a number is on the page, its assumptions are next to it.
- **No cherry-picking:** default parameters are fixed in the README; parameter sweeps, if
  added, must show all combinations tried, not just the best.

## Outputs

- CLI: `backtest --pool <address> --timeframe day --fast 20 --slow 50 --fee 0.25 --slippage 0.10`
- Per-run report in **Markdown + JSON**: strategy vs benchmark — total return %, max
  drawdown %, number of trades, round trips, win rate of closed trades, % of days exposed,
  final equity — plus the full assumptions block and a per-trade log (JSON).
- Sample reports committed under `examples/` from real pulled data.

## Data access

- CoinGecko Analyst key via the project's own environment (`COINGECKO_API_KEY`, see
  `.env.example`); never committed. During development, data is pulled through the registered
  `custom.coingecko` connector helper (`cg.py get <path> --param k=v --out <file>`), which
  attaches the credential without it ever entering a file or log.
- Endpoints used: `GET /onchain/networks/solana/tokens/{mint}/pools` (find pools),
  `GET /onchain/pools/megafilter` (find old/thin pools),
  `GET /onchain/networks/solana/pools/{pool}/ohlcv/{timeframe}` (history, with
  `before_timestamp` paging for deeper windows).

## How Solana is used

All markets are Solana DEX pools; pool addresses, token mints and DEX identity come from
CoinGecko's Solana onchain data. (v2 option: cross-check pool existence/state via Solana
JSON-RPC `getAccountInfo` on the pool account.)

## Build steps

1. ✅ Feasibility: real OHLCV pulled for one liquid + one dead pool (8 Dec 2026, `data/`).
2. ✅ Scaffold: README skeleton, `.env.example`, `.gitignore`, `src/backtester/`, tests.
3. ✅ v0 engine: MA-crossover vs buy-and-hold, fees/slippage, drawdown, gap detection,
   unit tests, sample reports from real data.
4. ✅ Multi-pool batch run (`backtester.batch`) + parameter-sensitivity table in every
   report (6 SMA combos, all shown — on SOL/USDC the default 20/50 is NOT the best row).
   Also done: `backtester.fetch`, the project's own OHLCV fetch command using the
   caller's `COINGECKO_API_KEY` (Pro host, header auth, key never printed/logged).
5. ✅ Screenshots: 4 PNGs in `assets/` rendered from the real reports; README final pass
   done — only the demo-video link remains TODO.
6. ✅ Demo video built: `demo-video/longtail-backtester-demo.mp4`, 124 s (2:04),
   1280×720, slide-based from the real reports, numbers frame-checked against the
   example JSONs. Upload by Sem (YouTube/Loom/X), then the link replaces the README TODO.
7. Public GitHub repo (Sem's account, `SeemVakFir`), then Sem submits on Superteam Earn
   under the **Trading & Financial Markets** listing before 16 Dec 06:59 WIB.

## Submission requirements (Trading track, per the listing)

- Public GitHub repo; live/demo link = repo link is acceptable for a CLI tool.
- Demo video ≤ 3 minutes (YouTube/Loom/X), publicly viewable.
- README with: setup steps, `.env.example` (no real keys), **"How CoinGecko API is used"**,
  **"How Solana is used"**, 2–4 screenshots/GIFs.
- CoinGecko attribution wherever data is shown.
- Form fields: project name + one-line pitch, link to submission, GitHub repo, video link,
  role of CoinGecko API, how the project uses Solana, team X handles.
- Hard rules: no leaked API keys, no fabricated results — either means disqualification.
