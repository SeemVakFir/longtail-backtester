# LongTail Backtester

**A Solana DEX strategy backtester without survivorship bias.**

Backtest simple, fully explicit trading rules on real CoinGecko Onchain OHLCV history for
Solana pools — **including pools that have since died**. Every result prints its assumptions
next to it: timeframe, fee %, slippage %, data range, candle count, and gaps. No profit
promises: drawdown, trade count and exposure are reported alongside any return.

Built for the CoinGecko **Long Tail** hackathon (Superteam Earn), **Trading & Financial
Markets** track. Data: CoinGecko API.

## Why this exists

Casual backtests usually only test tokens that are still popular today, which inflates
results (survivorship bias). CoinGecko keeps OHLCV history for dead pools too. This tool
deliberately includes them — e.g. a PENGU/USDC pool with ≈ $66 of reserve left and ≈ $13 of
median daily volume is in the sample set, labelled as dead, not hidden.

## Demo

- 🎥 Demo video (2:04, ≤ 3 min limit): https://youtu.be/EYFcrAxMdwU
- 📄 Sample reports from real pulled data (8 Dec 2026):
  - [`examples/backtest_sol_usdc.md`](examples/backtest_sol_usdc.md) — liquid SOL/USDC pool, 222 daily candles, incl. the full parameter-sensitivity sweep
  - [`examples/backtest_pengu_usdc_dead.md`](examples/backtest_pengu_usdc_dead.md) — dead PENGU/USDC pool, 364 daily candles, incl. the sweep
  - [`examples/batch_summary.md`](examples/batch_summary.md) — one batch run over every pool in `data/`

### Screenshots (rendered from the real reports above — Data: CoinGecko API)

**SOL / USDC — the liquid pool: strategy +2.19% vs buy-and-hold −28.64%**

![SOL/USDC backtest report](assets/backtest-sol-usdc.png)

**PENGU / USDC — the dead pool (reserve $66), reported honestly: both lose, strategy loses less**

![PENGU/USDC dead-pool backtest report](assets/backtest-pengu-dead.png)

**Parameter sensitivity — every SMA combination shown, default 20/50 is not the best row**

![Parameter sensitivity table for SOL/USDC](assets/sensitivity-sol-usdc.png)

**Batch run — one command produces every pool's report + sweep**

![Batch run output](assets/batch-run.png)

## What it does

1. Pulls pool OHLCV history from the CoinGecko Onchain API (with `before_timestamp` paging
   for deeper windows).
2. Runs an SMA-crossover strategy (long while fast SMA > slow SMA on closes, else cash)
   against a buy-and-hold benchmark on the same candles.
3. Charges a configurable fee % and slippage % on every trade; signals from the close of
   day *t* execute at the open of day *t+1* (no look-ahead).
4. Detects missing candles and reports them — gaps are never filled or interpolated.
5. Writes a Markdown + JSON report: return, max drawdown, trades, round trips, win rate,
   exposure, a per-trade log, and the full assumptions block.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pytest          # only needed to run the tests
cp .env.example .env        # then put your own CoinGecko API key in .env
```

## Usage

```bash
# run the unit tests
python -m pytest tests/ -q

# pull FRESH OHLCV with your own key (read from COINGECKO_API_KEY in the
# environment or from .env; sent only as the x-cg-pro-api-key header to the
# Pro host, never printed or written to disk)
PYTHONPATH=src python -m backtester.fetch \
  --pool Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE \
  --timeframe day --pages 2 --out data/ohlcv_sol_usdc_day.json

# run a backtest from saved OHLCV responses (see data/)
PYTHONPATH=src python -m backtester.cli \
  --name "SOL / USDC" --address <pool_address> --state "<pool state note>" \
  --files data/ohlcv_sol_usdc_day.json data/ohlcv_sol_usdc_day_older.json \
  --fast 20 --slow 50 --fee 0.25 --slippage 0.10 --capital 10000 \
  --out-md examples/backtest_sol_usdc.md --out-json examples/backtest_sol_usdc.json

# batch: re-run every pool in data/ (default backtest + full sensitivity
# sweep per pool) and rewrite the example reports + batch summary
PYTHONPATH=src python -m backtester.batch
```

## How CoinGecko API is used

CoinGecko Onchain API (Analyst plan) is the only market-data source — the product does not
work without it:

| Endpoint | What it drives |
|---|---|
| `GET /onchain/networks/solana/tokens/{mint}/pools` | Finding a token's pools (used to locate the main SOL/USDC pool) |
| `GET /onchain/pools/megafilter` | Finding old, thin pools (high `pool_created_hour_min`, low `reserve_in_usd_max`) — this is how the dead PENGU/USDC pool was found |
| `GET /onchain/networks/solana/pools/{pool}/ohlcv/{timeframe}` | The price history that is backtested, with `before_timestamp` paging for deeper windows |

CoinGecko keeps OHLCV history for pools that have since died — that data retention is
exactly what makes a survivorship-bias-free backtest possible. The project's own fetch
command (`backtester.fetch`) calls the OHLCV endpoint directly with the caller's key.
Every figure in every report is traceable to one of these responses; the raw responses
behind the sample reports are committed under `data/`, and each pool's live state
(reserve, 24h volume) is printed in its report so a dead pool is labelled dead.

## How Solana is used

Every market backtested is a **Solana DEX pool**. Pool addresses, token mints, DEX
identity, reserves and volumes all come from CoinGecko's Solana onchain data
(`networks/solana/...`), and the strategies trade Solana pool prices: the sample set is
an Orca SOL/USDC pool (the chain's benchmark pair) plus a dead Orca PENGU/USDC pool found
through the same Solana data. Pool state notes in each report (e.g. "reserve $66, 24h volume $16")
are Solana pool figures at pull time, printed so the reader can judge whether a backtest
ran on a live market or a zombie.

## Team

- Project: LongTail Backtester
- Team member: Sem
- Superteam: SemVakfir
- GitHub: SeemVakFir
- X: @tiwtod

## Attribution

Market and onchain data by **CoinGecko API** (https://www.coingecko.com/en/api).
This project is a historical backtesting tool; nothing here is financial advice or a
promise of returns.
