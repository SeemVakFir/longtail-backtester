"""Load CoinGecko Onchain OHLCV responses saved by the connector helper.

The saved files have the helper's envelope: {"status": 200, "data": <api body>},
where the API body holds data.attributes.ohlcv_list as rows of
[timestamp_seconds, open, high, low, close, volume_usd], newest first.

Gaps are detected and reported, never filled.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Candle:
    ts: int  # unix seconds, start of the candle period (UTC)
    open: float
    high: float
    low: float
    close: float
    volume: float  # USD volume as returned by the API


@dataclass
class PoolSeries:
    candles: list[Candle]  # ascending by ts, de-duplicated
    timeframe_seconds: int
    gaps: list[int] = field(default_factory=list)  # missing period start timestamps

    @property
    def gap_count(self) -> int:
        return len(self.gaps)


def load_ohlcv_files(paths: list[str | Path], timeframe_seconds: int = 86_400) -> PoolSeries:
    """Merge one or more saved OHLCV responses into one ascending series."""
    by_ts: dict[int, Candle] = {}
    for path in paths:
        raw = json.loads(Path(path).read_text())
        body = raw.get("data", raw)
        rows = body["data"]["attributes"]["ohlcv_list"]
        for ts, o, h, l, c, v in rows:
            by_ts[int(ts)] = Candle(int(ts), float(o), float(h), float(l), float(c), float(v))
    candles = [by_ts[ts] for ts in sorted(by_ts)]
    gaps: list[int] = []
    for prev, cur in zip(candles, candles[1:]):
        missing = (cur.ts - prev.ts) // timeframe_seconds - 1
        for k in range(1, missing + 1):
            gaps.append(prev.ts + k * timeframe_seconds)
    return PoolSeries(candles=candles, timeframe_seconds=timeframe_seconds, gaps=gaps)
