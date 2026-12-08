"""CLI: run a backtest from saved CoinGecko OHLCV responses.

Example:
  python -m backtester.cli \
    --name "SOL / USDC" --address Czfq...44zE \
    --state "liquid (reserve ~$14.2M, 24h volume ~$90.6M at pull time)" \
    --files data/ohlcv_sol_usdc_day.json data/ohlcv_sol_usdc_day_older.json \
    --out-md examples/backtest_sol_usdc.md --out-json examples/backtest_sol_usdc.json
"""
from __future__ import annotations

import argparse

from .data import load_ohlcv_files
from .engine import run_buy_and_hold, run_ma_crossover
from .report import build_report, write_reports

TIMEFRAME_SECONDS = {"day": 86_400, "hour": 3_600, "minute": 60}


def main() -> int:
    p = argparse.ArgumentParser(prog="backtester")
    p.add_argument("--name", required=True)
    p.add_argument("--address", required=True)
    p.add_argument("--state", default="state not recorded")
    p.add_argument("--files", nargs="+", required=True, help="Saved OHLCV JSON responses (helper envelope)")
    p.add_argument("--timeframe", default="day", choices=list(TIMEFRAME_SECONDS))
    p.add_argument("--fast", type=int, default=20)
    p.add_argument("--slow", type=int, default=50)
    p.add_argument("--fee", type=float, default=0.25, help="fee %% per trade")
    p.add_argument("--slippage", type=float, default=0.10, help="slippage %% per trade")
    p.add_argument("--capital", type=float, default=10_000.0)
    p.add_argument("--out-md", required=True)
    p.add_argument("--out-json", required=True)
    args = p.parse_args()

    series = load_ohlcv_files(args.files, TIMEFRAME_SECONDS[args.timeframe])
    strategy = run_ma_crossover(series.candles, args.fast, args.slow, args.fee, args.slippage, args.capital)
    benchmark = run_buy_and_hold(series.candles, args.fee, args.slippage, args.capital)
    rep = build_report(
        pool_name=args.name,
        pool_address=args.address,
        pool_state=args.state,
        timeframe=args.timeframe,
        series=series,
        strategy=strategy,
        benchmark=benchmark,
        fast=args.fast,
        slow=args.slow,
        fee_pct=args.fee,
        slippage_pct=args.slippage,
        capital=args.capital,
    )
    write_reports(rep, args.out_md, args.out_json)
    print(f"candles={len(series.candles)} gaps={series.gap_count} "
          f"strategy_return={strategy.total_return_pct:+.2f}% benchmark_return={benchmark.total_return_pct:+.2f}% "
          f"-> {args.out_md}, {args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
