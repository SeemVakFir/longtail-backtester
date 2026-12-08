# Batch run — all pools (Solana)

Multi-pool batch — defaults SMA 20/50, fee 0.25%, slippage 0.10%, capital $10,000. Data: CoinGecko API.

| Pool | State | Candles | Range (UTC) | Strategy return | Strategy max DD | Buy & hold return | Buy & hold max DD |
|---|---|---|---|---|---|---|---|
| SOL / USDC | liquid — reserve $14,159,640 and 24h volume $90,607,609 at pull time (8 Dec 2026) | 222 | 2026-05-01 → 2026-12-08 | +2.19% | 16.51% | -28.64% | 53.83% |
| PENGU / USDC (dead pool) | dead/zombie — reserve $66 and 24h volume $16 at pull time (8 Dec 2026); median daily volume over the pulled year ≈ $13 | 364 | 2025-12-10 → 2026-12-08 | -37.89% | 43.58% | -73.51% | 74.75% |

Per-pool detail (incl. the full parameter-sensitivity sweep): [`backtest_sol_usdc.md`](backtest_sol_usdc.md), [`backtest_pengu_usdc_dead.md`](backtest_pengu_usdc_dead.md).

> Backtest on historical data. Not a profit promise; past pool behaviour does not predict future returns.
