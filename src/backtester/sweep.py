"""Parameter-sensitivity sweep for the MA-crossover strategy.

Every combination tried is reported — no cherry-picking. The point of the
table is to show whether the default parameters (20/50) sit in a stable
neighbourhood or on a lucky spike; both answers are printed as-is.
"""
from __future__ import annotations

from .data import Candle
from .engine import run_buy_and_hold, run_ma_crossover

# (fast, slow) SMA pairs, all shown in every report that runs the sweep.
DEFAULT_COMBOS: list[tuple[int, int]] = [
    (10, 30),
    (10, 50),
    (20, 50),   # the project default
    (20, 100),
    (30, 100),
    (50, 100),
]


def run_sensitivity(
    candles: list[Candle],
    combos: list[tuple[int, int]] = DEFAULT_COMBOS,
    fee_pct: float = 0.25,
    slippage_pct: float = 0.10,
    capital: float = 10_000.0,
) -> list[dict]:
    """Run the crossover for every combo; benchmark computed once, shown per row."""
    benchmark = run_buy_and_hold(candles, fee_pct, slippage_pct, capital)
    rows: list[dict] = []
    for fast, slow in combos:
        r = run_ma_crossover(candles, fast, slow, fee_pct, slippage_pct, capital)
        rows.append({
            "fast": fast,
            "slow": slow,
            "final_equity_usd": round(r.final_equity, 2),
            "total_return_pct": round(r.total_return_pct, 2),
            "max_drawdown_pct": round(r.max_drawdown_pct, 2),
            "trades": len(r.trades),
            "round_trips_closed": r.round_trips,
            "benchmark_return_pct": round(benchmark.total_return_pct, 2),
        })
    return rows
