# Backtest — PENGU / USDC (dead pool) (Solana)

Pool: `8fPTq5Qqb2bu6UWvEXEAh4gt8BvmbpR6becn6w8QC6sn`  
Pool state at pull time: dead/zombie — reserve $66 and 24h volume $16 at pull time (8 Dec 2026); median daily volume over the pulled year ≈ $13

## Results

| Metric | MA crossover | Buy & hold |
|---|---|---|
| Final equity (USD) | 6,210.80 | 2,648.63 |
| Total return % | -37.89% | -73.51% |
| Max drawdown % | 43.58% | 74.75% |
| Trades | 8 | 1 |
| Closed round trips | 4 | — |
| Win rate (closed round trips) | 25.0% | — |
| Exposure (% of days in position) | 32.4% | 100.0% |

## Parameter sensitivity — SMA fast/slow sweep

_Every combination tried is shown — no cherry-picking. The default 20/50 is one row among equals._

| Fast | Slow | Strategy return % | Strategy max DD % | Final equity (USD) | Trades | Buy & hold return % |
|---|---|---|---|---|---|---|
| 10 | 30 | -22.97% | 43.74% | 7,702.85 | 10 | -73.51% |
| 10 | 50 | -35.33% | 45.28% | 6,467.48 | 8 | -73.51% |
| 20 | 50 | -37.89% | 43.58% | 6,210.80 | 8 | -73.51% ← default |
| 20 | 100 | -45.65% | 57.51% | 5,435.37 | 4 | -73.51% |
| 30 | 100 | -49.48% | 57.18% | 5,051.89 | 4 | -73.51% |
| 50 | 100 | -65.70% | 69.41% | 3,430.31 | 4 | -73.51% |

## Assumptions (printed with every result)

- Data source: CoinGecko Onchain API (Analyst plan), OHLCV endpoint, Solana network. Data: CoinGecko API.
- Timeframe: day; range (UTC): 2025-12-10 → 2026-12-08
- Candles: 364 of 364 calendar days; missing candles: 0 (gaps are reported, never filled)
- Strategy: SMA crossover 20/50: long while fast SMA > slow SMA on closes, else cash
- Execution: Signal from close of day t executes at open of day t+1 (no look-ahead)
- Fees: 0.25% per trade; slippage: 0.1% per trade (against the trader)
- Starting capital: $10,000
- Open position at end: Valued at last close with no exit cost, for strategy and benchmark alike

> Backtest on historical data. Not a profit promise; past pool behaviour does not predict future returns.
