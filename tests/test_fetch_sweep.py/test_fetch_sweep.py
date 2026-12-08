import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from backtester.data import Candle  # noqa: E402
from backtester.engine import run_ma_crossover  # noqa: E402
from backtester.fetch import build_request, build_url, load_api_key  # noqa: E402
from backtester.sweep import DEFAULT_COMBOS, run_sensitivity  # noqa: E402

DAY = 86_400
T0 = 1_700_000_000
POOL = "Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE"


def candles_from_closes(closes):
    return [
        Candle(T0 + i * DAY, float(closes[i]), float(closes[i]), float(closes[i]),
               float(closes[i]), 1000.0)
        for i in range(len(closes))
    ]


def test_fetch_url_shape_and_no_key_in_url():
    url = build_url(POOL, "day", 1, 180)
    assert f"/onchain/networks/solana/pools/{POOL}/ohlcv/day" in url
    assert "aggregate=1" in url and "limit=180" in url
    assert "before_timestamp" not in url
    url2 = build_url(POOL, "day", 1, 180, before_timestamp=123)
    assert "before_timestamp=123" in url2


def test_fetch_key_travels_in_header_only():
    fake = "dummy-" + "key-for-tests"
    req = build_request(build_url(POOL, "day", 1, 180), fake)
    assert req.headers.get("X-cg-pro-api-key") == fake
    assert fake not in req.full_url


def test_load_api_key_env_wins_and_dotenv_fallback(tmp_path):
    fake = "dummy-" + "env-key"
    assert load_api_key(env={"COINGECKO_API_KEY": fake}, dotenv_path=tmp_path / "none") == fake
    env_file = tmp_path / ".env"
    env_file.write_text("# comment\nCOINGECKO_API_KEY=" + "dummy-" + "file-key\n")
    assert load_api_key(env={}, dotenv_path=env_file) == "dummy-" + "file-key"
    assert load_api_key(env={}, dotenv_path=tmp_path / "missing") is None


def test_sensitivity_shows_every_combo_and_matches_direct_run():
    closes = [100 + (i % 7) - 3 + i * 0.3 for i in range(160)]
    cs = candles_from_closes(closes)
    rows = run_sensitivity(cs, DEFAULT_COMBOS, fee_pct=0.25, slippage_pct=0.10, capital=10_000.0)
    assert [(r["fast"], r["slow"]) for r in rows] == DEFAULT_COMBOS  # nothing hidden
    default_row = next(r for r in rows if (r["fast"], r["slow"]) == (20, 50))
    direct = run_ma_crossover(cs, 20, 50, 0.25, 0.10, 10_000.0)
    assert default_row["total_return_pct"] == round(direct.total_return_pct, 2)
    assert default_row["trades"] == len(direct.trades)
    # benchmark is identical on every row (same candles, same costs)
    assert len({r["benchmark_return_pct"] for r in rows}) == 1
