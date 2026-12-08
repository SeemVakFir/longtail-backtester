# Backtest — SOL / USDC (Solana)

Pool: `Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE`  
Pool state at pull time: liquid — reserve $14,159,640 and 24h volume $90,607,609 at pull time (8 Dec 2026)

## Results

| Metric | MA crossover | Buy & hold |
|---|---|---|
| Final equity (USD) | 10,218.63 | 7,135.74 |
| Total return % | +2.19% | -28.64% |
| Max drawdown % | 16.51% | 53.83% |
| Trades | 4 | 1 |
| Closed round trips | 2 | — |
| Win rate (closed round trips) | 50.0% | — |
| Exposure (% of days in position) | 40.1% | 100.0% |

## Parameter sensitivity — SMA fast/slow sweep

_Every combination tried is shown — no cherry-picking. The default 20/50 is one row among equals._

| Fast | Slow | Strategy return % | Strategy max DD % | Final equity (USD) | Trades | Buy & hold return % |
|---|---|---|---|---|---|---|
| 10 | 30 | +45.06% | 13.91% | 14,506.06 | 4 | -28.64% |
| 10 | 50 | +7.74% | 14.91% | 10,773.87 | 4 | -28.64% |
| 20 | 50 | +2.19% | 16.51% | 10,218.63 | 4 | -28.64% ← default |
| 20 | 100 | -4.34% | 27.27% | 9,566.33 | 2 | -28.64% |
| 30 | 100 | -8.21% | 29.50% | 9,178.98 | 2 | -28.64% |
| 50 | 100 | -14.20% | 42.70% | 8,580.12 | 2 | -28.64% |

## Assumptions (printed with every result)

- Data source: CoinGecko Onchain API (Analyst plan), OHLCV endpoint, Solana network. Data: CoinGecko API.
- Timeframe: day; range (UTC): 2026-05-01 → 2026-12-08
- Candles: 222 of 222 calendar days; missing candles: 0 (gaps are reported, never filled)
- Strategy: SMA crossover 20/50: long while fast SMA > slow SMA on closes, else cash
- Execution: Signal from close of day t executes at open of day t+1 (no look-ahead)
- Fees: 0.25% per trade; slippage: 0.1% per trade (against the trader)
- Starting capital: $10,000
- Open position at end: Valued at last close with no exit cost, for strategy and benchmark alike

> Backtest on historical data. Not a profit promise; past pool behaviour does not predict future returns.
