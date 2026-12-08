"""Multi-pool batch run over the pools saved under data/.

Runs the default backtest (SMA 20/50 vs buy-and-hold) plus the full
parameter-sensitivity sweep for every pool in POOLS, rewrites each pool's
example report (Markdown + JSON, now including the sensitivity table),
and writes a combined examples/batch_summary.md / .json.

Usage:
  PYTHONPATH=src python -m backtester.batch
"""
from __future__ import annotations

import json
from pathlib import Path

from .data import load_ohlcv_files
from .engine import run_buy_and_hold, run_ma_crossover
from .report import build_report, write_reports
from .sweep import DEFAULT_COMBOS, run_sensitivity

ROOT = Path(__file__).resolve().parent.parent.parent

POOLS = [
    {
        "name": "SOL / USDC",
        "address": "Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE",
        "state": "liquid — reserve $14,159,640 and 24h volume $90,607,609 at pull time (8 Dec 2026)",
        "files": ["data/ohlcv_sol_usdc_day.json", "data/ohlcv_sol_usdc_day_older.json"],
        "out_md": "examples/backtest_sol_usdc.md",
        "out_json": "examples/backtest_sol_usdc.json",
    },
    {
        "name": "PENGU / USDC (dead pool)",
        "address": "8fPTq5Qqb2bu6UWvEXEAh4gt8BvmbpR6becn6w8QC6sn",
        "state": "dead/zombie — reserve $66 and 24h volume $16 at pull time (8 Dec 2026); "
                 "median daily volume over the pulled year ≈ $13",
        "files": ["data/ohlcv_pengu_usdc_day_deadpool.json", "data/ohlcv_pengu_usdc_day_older.json"],
        "out_md": "examples/backtest_pengu_usdc_dead.md",
        "out_json": "examples/backtest_pengu_usdc_dead.json",
    },
]

FAST, SLOW, FEE, SLIPPAGE, CAPITAL = 20, 50, 0.25, 0.10, 10_000.0


def run_pool(cfg: dict) -> dict:
    series = load_ohlcv_files([ROOT / f for f in cfg["files"]], 86_400)
    strategy = run_ma_crossover(series.candles, FAST, SLOW, FEE, SLIPPAGE, CAPITAL)
    benchmark = run_buy_and_hold(series.candles, FEE, SLIPPAGE, CAPITAL)
    sensitivity = run_sensitivity(series.candles, DEFAULT_COMBOS, FEE, SLIPPAGE, CAPITAL)
    rep = build_report(
        pool_name=cfg["name"],
        pool_address=cfg["address"],
        pool_state=cfg["state"],
        timeframe="day",
        series=series,
        strategy=strategy,
        benchmark=benchmark,
        fast=FAST,
        slow=SLOW,
        fee_pct=FEE,
        slippage_pct=SLIPPAGE,
        capital=CAPITAL,
        sensitivity=sensitivity,
    )
    write_reports(rep, str(ROOT / cfg["out_md"]), str(ROOT / cfg["out_json"]))
    print(f"{cfg['name']}: candles={len(series.candles)} gaps={series.gap_count} "
          f"strategy_return={strategy.total_return_pct:+.2f}% "
          f"benchmark_return={benchmark.total_return_pct:+.2f}% "
          f"-> {cfg['out_md']}, {cfg['out_json']}")
    return rep


def main() -> int:
    reports = [run_pool(cfg) for cfg in POOLS]

    summary = {
        "run": "Multi-pool batch — defaults SMA 20/50, fee 0.25%, slippage 0.10%, capital $10,000",
        "data_source": "CoinGecko Onchain API (Analyst plan), OHLCV endpoint, Solana network",
        "attribution": "Data: CoinGecko API",
        "pools": [
            {
                "name": r["pool"]["name"],
                "address": r["pool"]["address"],
                "state": r["pool"]["state"],
                "candles": r["assumptions"]["candles"],
                "data_range_utc": r["assumptions"]["data_range_utc"],
                "strategy_return_pct": r["strategy_ma_crossover"]["total_return_pct"],
                "strategy_max_drawdown_pct": r["strategy_ma_crossover"]["max_drawdown_pct"],
                "benchmark_return_pct": r["benchmark_buy_and_hold"]["total_return_pct"],
                "benchmark_max_drawdown_pct": r["benchmark_buy_and_hold"]["max_drawdown_pct"],
            }
            for r in reports
        ],
    }
    lines = [
        "# Batch run — all pools (Solana)",
        "",
        summary["run"] + ". Data: CoinGecko API.",
        "",
        "| Pool | State | Candles | Range (UTC) | Strategy return | Strategy max DD | Buy & hold return | Buy & hold max DD |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for p in summary["pools"]:
        lines.append(
            f"| {p['name']} | {p['state']} | {p['candles']} | "
            f"{p['data_range_utc'][0]} → {p['data_range_utc'][1]} | "
            f"{p['strategy_return_pct']:+.2f}% | {p['strategy_max_drawdown_pct']:.2f}% | "
            f"{p['benchmark_return_pct']:+.2f}% | {p['benchmark_max_drawdown_pct']:.2f}% |"
        )
    lines += [
        "",
        "Per-pool detail (incl. the full parameter-sensitivity sweep): "
        "[`backtest_sol_usdc.md`](backtest_sol_usdc.md), "
        "[`backtest_pengu_usdc_dead.md`](backtest_pengu_usdc_dead.md).",
        "",
        "> Backtest on historical data. Not a profit promise; past pool behaviour does not predict future returns.",
        "",
    ]
    (ROOT / "examples" / "batch_summary.md").write_text("\n".join(lines))
    (ROOT / "examples" / "batch_summary.json").write_text(json.dumps(summary, indent=2))
    print("batch summary -> examples/batch_summary.md, examples/batch_summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
