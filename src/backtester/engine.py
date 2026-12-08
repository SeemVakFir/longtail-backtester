"""Backtest engine: MA-crossover vs buy-and-hold, with explicit costs.

Rules (no look-ahead):
- Signal from the close of day t (SMA fast > SMA slow -> be long).
- Trades execute at the OPEN of day t+1.
- Every trade pays `fee_pct` of trade value and suffers `slippage_pct`
  against the trader (buys pay more, sells receive less).
- Equity is marked to market at each close. An open position at the end is
  valued at the last close with NO exit cost, for both the strategy and the
  benchmark, so the comparison is consistent.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .data import Candle


def sma(values: list[float], window: int) -> list[float | None]:
    """Simple moving average; None until `window` values exist."""
    out: list[float | None] = []
    running = 0.0
    for i, v in enumerate(values):
        running += v
        if i >= window:
            running -= values[i - window]
        out.append(running / window if i >= window - 1 else None)
    return out


def max_drawdown_pct(equity: list[float]) -> float:
    """Largest peak-to-trough decline of an equity curve, in percent (>= 0)."""
    peak = float("-inf")
    worst = 0.0
    for v in equity:
        peak = max(peak, v)
        if peak > 0:
            worst = max(worst, (peak - v) / peak * 100.0)
    return worst


@dataclass
class Trade:
    ts: int
    side: str  # "buy" | "sell"
    price: float  # effective execution price after slippage
    units: float
    fee_paid: float


@dataclass
class BacktestResult:
    final_equity: float
    total_return_pct: float
    max_drawdown_pct: float
    trades: list[Trade]
    round_trips: int
    winning_round_trips: int
    days_exposed: int
    total_days: int
    equity_curve: list[float] = field(default_factory=list)

    @property
    def win_rate_pct(self) -> float | None:
        if self.round_trips == 0:
            return None
        return self.winning_round_trips / self.round_trips * 100.0

    @property
    def exposure_pct(self) -> float:
        return self.days_exposed / self.total_days * 100.0 if self.total_days else 0.0


def _buy(cash: float, price: float, fee_pct: float, slippage_pct: float):
    """Spend all cash buying at `price` worsened by slippage; fee on top of value."""
    eff = price * (1 + slippage_pct / 100.0)
    units = cash / (eff * (1 + fee_pct / 100.0))
    fee_paid = units * eff * fee_pct / 100.0
    return units, fee_paid, eff


def _sell(units: float, price: float, fee_pct: float, slippage_pct: float):
    """Sell all units at `price` worsened by slippage; fee deducted from proceeds."""
    eff = price * (1 - slippage_pct / 100.0)
    gross = units * eff
    fee_paid = gross * fee_pct / 100.0
    return gross - fee_paid, fee_paid, eff


def run_ma_crossover(
    candles: list[Candle],
    fast: int = 20,
    slow: int = 50,
    fee_pct: float = 0.25,
    slippage_pct: float = 0.10,
    capital: float = 10_000.0,
) -> BacktestResult:
    closes = [c.close for c in candles]
    sma_fast = sma(closes, fast)
    sma_slow = sma(closes, slow)

    cash = capital
    units = 0.0
    position = 0  # 0 = cash, 1 = long
    entry_cost = 0.0  # cash spent on the current open position
    trades: list[Trade] = []
    round_trips = 0
    winning = 0
    days_exposed = 0
    equity_curve: list[float] = []

    for i, candle in enumerate(candles):
        # Execute yesterday's signal at today's open.
        if i > 0:
            f_prev, s_prev = sma_fast[i - 1], sma_slow[i - 1]
            if f_prev is not None and s_prev is not None:
                desired = 1 if f_prev > s_prev else 0
                if desired == 1 and position == 0:
                    entry_cost = cash
                    units, fee_paid, eff = _buy(cash, candle.open, fee_pct, slippage_pct)
                    trades.append(Trade(candle.ts, "buy", eff, units, fee_paid))
                    cash = 0.0
                    position = 1
                elif desired == 0 and position == 1:
                    proceeds, fee_paid, eff = _sell(units, candle.open, fee_pct, slippage_pct)
                    trades.append(Trade(candle.ts, "sell", eff, units, fee_paid))
                    cash = proceeds
                    units = 0.0
                    position = 0
                    round_trips += 1
                    if proceeds > entry_cost:
                        winning += 1
        if position == 1:
            days_exposed += 1
        equity_curve.append(cash + units * candle.close)

    final = equity_curve[-1] if equity_curve else capital
    return BacktestResult(
        final_equity=final,
        total_return_pct=(final / capital - 1) * 100.0,
        max_drawdown_pct=max_drawdown_pct(equity_curve),
        trades=trades,
        round_trips=round_trips,
        winning_round_trips=winning,
        days_exposed=days_exposed,
        total_days=len(candles),
        equity_curve=equity_curve,
    )


def run_buy_and_hold(
    candles: list[Candle],
    fee_pct: float = 0.25,
    slippage_pct: float = 0.10,
    capital: float = 10_000.0,
) -> BacktestResult:
    if not candles:
        return BacktestResult(capital, 0.0, 0.0, [], 0, 0, 0, 0, [])
    units, fee_paid, eff = _buy(capital, candles[0].open, fee_pct, slippage_pct)
    trades = [Trade(candles[0].ts, "buy", eff, units, fee_paid)]
    equity_curve = [units * c.close for c in candles]
    final = equity_curve[-1]
    return BacktestResult(
        final_equity=final,
        total_return_pct=(final / capital - 1) * 100.0,
        max_drawdown_pct=max_drawdown_pct(equity_curve),
        trades=trades,
        round_trips=0,
        winning_round_trips=0,
        days_exposed=len(candles),
        total_days=len(candles),
        equity_curve=equity_curve,
    )
