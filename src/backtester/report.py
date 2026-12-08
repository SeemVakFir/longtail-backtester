"""Render a backtest run as Markdown + JSON with the full assumptions block.

If a number is on the page, its assumptions are next to it.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone

from .data import PoolSeries
from .engine import BacktestResult


def _date(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def build_report(
    *,
    pool_name: str,
    pool_address: str,
    pool_state: str,
    timeframe: str,
    series: PoolSeries,
    strategy: BacktestResult,
    benchmark: BacktestResult,
    fast: int,
    slow: int,
    fee_pct: float,
    slippage_pct: float,
    capital: float,
    sensitivity: list[dict] | None = None,
) -> dict:
    candles = series.candles
    span_days = (candles[-1].ts - candles[0].ts) // series.timeframe_seconds + 1 if candles else 0

    def block(r: BacktestResult) -> dict:
        return {
            "final_equity_usd": round(r.final_equity, 2),
            "total_return_pct": round(r.total_return_pct, 2),
            "max_drawdown_pct": round(r.max_drawdown_pct, 2),
            "trades": len(r.trades),
            "round_trips_closed": r.round_trips,
            "win_rate_pct": (round(r.win_rate_pct, 1) if r.win_rate_pct is not None else None),
            "exposure_pct_of_days": round(r.exposure_pct, 1),
        }

    rep = {
        "pool": {"name": pool_name, "address": pool_address, "state": pool_state},
        "assumptions": {
            "data_source": "CoinGecko Onchain API (Analyst plan), OHLCV endpoint, Solana network",
            "attribution": "Data: CoinGecko API",
            "timeframe": timeframe,
            "data_range_utc": [_date(candles[0].ts), _date(candles[-1].ts)] if candles else [],
            "candles": len(candles),
            "calendar_days_in_range": span_days,
            "gap_candles_missing": series.gap_count,
            "gaps_filled": False,
            "strategy": f"SMA crossover {fast}/{slow}: long while fast SMA > slow SMA on closes, else cash",
            "execution": "Signal from close of day t executes at open of day t+1 (no look-ahead)",
            "fee_pct_per_trade": fee_pct,
            "slippage_pct_per_trade": slippage_pct,
            "starting_capital_usd": capital,
            "open_position_at_end": "Valued at last close with no exit cost, for strategy and benchmark alike",
            "disclaimer": "Backtest on historical data. Not a profit promise; past pool behaviour does not predict future returns.",
        },
        "strategy_ma_crossover": block(strategy),
        "benchmark_buy_and_hold": block(benchmark),
        "strategy_trades": [
            {**asdict(t), "date_utc": _date(t.ts), "price": round(t.price, 8), "fee_paid": round(t.fee_paid, 4)}
            for t in strategy.trades
        ],
    }
    if sensitivity is not None:
        rep["parameter_sensitivity"] = {
            "note": "All SMA fast/slow combinations tried, same fees/slippage/capital as the main run. "
                    "No combination is hidden; the default 20/50 is one row among equals.",
            "combinations": sensitivity,
        }
    return rep


def to_markdown(rep: dict) -> str:
    a = rep["assumptions"]
    s = rep["strategy_ma_crossover"]
    b = rep["benchmark_buy_and_hold"]
    wr = f"{s['win_rate_pct']}%" if s["win_rate_pct"] is not None else "n/a (no closed round trip)"
    lines = [
        f"# Backtest — {rep['pool']['name']} (Solana)",
        "",
        f"Pool: `{rep['pool']['address']}`  ",
        f"Pool state at pull time: {rep['pool']['state']}",
        "",
        "## Results",
        "",
        "| Metric | MA crossover | Buy & hold |",
        "|---|---|---|",
        f"| Final equity (USD) | {s['final_equity_usd']:,.2f} | {b['final_equity_usd']:,.2f} |",
        f"| Total return % | {s['total_return_pct']:+.2f}% | {b['total_return_pct']:+.2f}% |",
        f"| Max drawdown % | {s['max_drawdown_pct']:.2f}% | {b['max_drawdown_pct']:.2f}% |",
        f"| Trades | {s['trades']} | {b['trades']} |",
        f"| Closed round trips | {s['round_trips_closed']} | — |",
        f"| Win rate (closed round trips) | {wr} | — |",
        f"| Exposure (% of days in position) | {s['exposure_pct_of_days']}% | {b['exposure_pct_of_days']}% |",
        "",
    ]
    sens = rep.get("parameter_sensitivity")
    if sens:
        lines += [
            "## Parameter sensitivity — SMA fast/slow sweep",
            "",
            "_Every combination tried is shown — no cherry-picking. The default 20/50 is one row among equals._",
            "",
            "| Fast | Slow | Strategy return % | Strategy max DD % | Final equity (USD) | Trades | Buy & hold return % |",
            "|---|---|---|---|---|---|---|",
        ]
        for row in sens["combinations"]:
            marker = " ← default" if (row["fast"], row["slow"]) == (20, 50) else ""
            lines.append(
                f"| {row['fast']} | {row['slow']} | {row['total_return_pct']:+.2f}% | "
                f"{row['max_drawdown_pct']:.2f}% | {row['final_equity_usd']:,.2f} | "
                f"{row['trades']} | {row['benchmark_return_pct']:+.2f}%{marker} |"
            )
        lines.append("")
    lines += [
        "## Assumptions (printed with every result)",
        "",
        f"- Data source: {a['data_source']}. {a['attribution']}.",
        f"- Timeframe: {a['timeframe']}; range (UTC): {a['data_range_utc'][0]} → {a['data_range_utc'][1]}",
        f"- Candles: {a['candles']} of {a['calendar_days_in_range']} calendar days; "
        f"missing candles: {a['gap_candles_missing']} (gaps are reported, never filled)",
        f"- Strategy: {a['strategy']}",
        f"- Execution: {a['execution']}",
        f"- Fees: {a['fee_pct_per_trade']}% per trade; slippage: {a['slippage_pct_per_trade']}% per trade (against the trader)",
        f"- Starting capital: ${a['starting_capital_usd']:,.0f}",
        f"- Open position at end: {a['open_position_at_end']}",
        "",
        f"> {a['disclaimer']}",
        "",
    ]
    return "\n".join(lines)


def write_reports(rep: dict, md_path: str, json_path: str) -> None:
    with open(md_path, "w") as f:
        f.write(to_markdown(rep))
    with open(json_path, "w") as f:
        json.dump(rep, f, indent=2)
