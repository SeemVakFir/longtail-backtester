import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from backtester.data import Candle, load_ohlcv_files  # noqa: E402
from backtester.engine import max_drawdown_pct, run_buy_and_hold, run_ma_crossover, sma  # noqa: E402

DAY = 86_400
T0 = 1_700_000_000


def candles_from_closes(closes, opens=None):
    opens = opens or closes
    return [
        Candle(T0 + i * DAY, float(opens[i]), float(max(opens[i], closes[i])),
               float(min(opens[i], closes[i])), float(closes[i]), 1000.0)
        for i in range(len(closes))
    ]


def test_sma_basic():
    assert sma([1, 2, 3, 4], 2) == [None, 1.5, 2.5, 3.5]
    assert sma([5, 5, 5], 3) == [None, None, 5.0]


def test_max_drawdown():
    assert max_drawdown_pct([100, 120, 60, 90]) == 50.0
    assert max_drawdown_pct([100, 101, 102]) == 0.0


def test_flat_market_trader_loses_only_costs():
    # Price never moves: buy-and-hold must lose exactly fee + slippage drag.
    cs = candles_from_closes([100.0] * 60)
    bh = run_buy_and_hold(cs, fee_pct=0.25, slippage_pct=0.10, capital=10_000.0)
    assert bh.total_return_pct < 0
    # units = 10000 / (100*1.001*1.0025); final = units*100
    expected = 10_000.0 / (1.001 * 1.0025)
    assert abs(bh.final_equity - expected) < 0.01


def test_fees_and_slippage_reduce_round_trip():
    # Uptrend then downtrend forces at least one round trip; with zero costs the
    # round trip on a price that returns to start is ~flat, with costs it loses.
    closes = [100 + i for i in range(30)] + [129 - i for i in range(30)]
    cs = candles_from_closes(closes)
    free = run_ma_crossover(cs, fast=3, slow=5, fee_pct=0.0, slippage_pct=0.0)
    costly = run_ma_crossover(cs, fast=3, slow=5, fee_pct=0.25, slippage_pct=0.10)
    assert len(free.trades) >= 2
    assert costly.final_equity < free.final_equity


def test_no_lookahead_execution_at_next_open():
    # SMA(2) first exceeds SMA(3) at the CLOSE of index 3 (15 > 13.33; at index 2
    # they are equal, 10 == 10). The buy must therefore execute at the OPEN of
    # index 4 — not at index 3's open (15), which would be look-ahead.
    closes = [10, 10, 10, 20, 20, 20, 20, 20]
    opens = [10, 10, 10, 15, 20, 20, 20, 20]  # open of day 3 is a tempting 15
    cs = candles_from_closes(closes, opens)
    res = run_ma_crossover(cs, fast=2, slow=3, fee_pct=0.0, slippage_pct=0.0)
    buys = [t for t in res.trades if t.side == "buy"]
    assert buys, "expected a buy"
    assert buys[0].ts == T0 + 4 * DAY
    assert buys[0].price == 20.0


def test_gap_detection_never_fills(tmp_path):
    body = {"status": 200, "data": {"data": {"attributes": {"ohlcv_list": [
        [T0 + 2 * DAY, 1, 1, 1, 1, 5],
        [T0, 1, 1, 1, 1, 5],
    ]}}}}
    import json
    f = tmp_path / "x.json"
    f.write_text(json.dumps(body))
    series = load_ohlcv_files([str(f)], DAY)
    assert len(series.candles) == 2  # the missing day is NOT filled
    assert series.gap_count == 1
    assert series.gaps == [T0 + DAY]
