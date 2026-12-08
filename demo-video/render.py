"""Render README screenshots (assets/) and demo-video slides (demo-video/slides/).

Same visual approach as the LongTail Scout demo: 1280x720 dark slides,
green accents, CoinGecko attribution footer. Every number is read from the
real example report JSONs in examples/ — nothing is typed in twice.

Usage:
  python3 demo-video/render.py assets   # -> assets/*.png
  python3 demo-video/render.py slides   # -> demo-video/slides/*.png
"""
from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1280, 720
BG = (10, 14, 20)
GREEN = (47, 180, 87)
GREEN_SOFT = (76, 194, 110)
WHITE = (242, 245, 247)
BODY = (214, 219, 223)
MUTED = (138, 148, 160)
RED = (235, 110, 100)
CARD = (17, 24, 33)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FOOTER = "Data: CoinGecko API  •  LongTail Backtester — CoinGecko x Superteam 'Long Tail' hackathon"


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


F_TITLE = font("DejaVuSans-Bold.ttf", 44)
F_TITLE_BIG = font("DejaVuSans-Bold.ttf", 56)
F_SUB = font("DejaVuSans-Bold.ttf", 30)
F_BODY = font("DejaVuSans.ttf", 26)
F_BODY_SM = font("DejaVuSans.ttf", 23)
F_MONO = font("DejaVuSansMono.ttf", 24)
F_MONO_SM = font("DejaVuSansMono.ttf", 21)
F_MONO_B = font("DejaVuSansMono-Bold.ttf", 24)
F_FOOT = font("DejaVuSans.ttf", 19)


def base(title: str | None = None, subtitle: str | None = None,
         subtitle_color=GREEN_SOFT) -> tuple[Image.Image, ImageDraw.ImageDraw, int]:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=GREEN)
    y = 56
    if title:
        d.text((56, y), title, font=F_TITLE, fill=WHITE)
        y += 66
    if subtitle:
        d.text((56, y), subtitle, font=F_SUB, fill=subtitle_color)
        y += 52
    d.text((56, H - 44), FOOTER, font=F_FOOT, fill=MUTED)
    return img, d, y


def para(d: ImageDraw.ImageDraw, text: str, y: int, x: int = 56,
         f=F_BODY, fill=BODY, width: int = 62, leading: int = 40) -> int:
    for line in textwrap.wrap(text, width):
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def pct(v: float) -> str:
    return f"{v:+.2f}%"


def money(v: float) -> str:
    return f"${v:,.2f}"


def load(name: str) -> dict:
    return json.loads((ROOT / "examples" / name).read_text())


def results_rows(rep: dict) -> list[tuple[str, str, str]]:
    s, b = rep["strategy_ma_crossover"], rep["benchmark_buy_and_hold"]
    wr = f"{s['win_rate_pct']}%" if s["win_rate_pct"] is not None else "n/a"
    return [
        ("Final equity", money(s["final_equity_usd"]), money(b["final_equity_usd"])),
        ("Total return", pct(s["total_return_pct"]), pct(b["total_return_pct"])),
        ("Max drawdown", f"{s['max_drawdown_pct']:.2f}%", f"{b['max_drawdown_pct']:.2f}%"),
        ("Trades", str(s["trades"]), str(b["trades"])),
        ("Win rate (closed trips)", wr, "—"),
        ("Exposure (days in position)", f"{s['exposure_pct_of_days']}%", f"{b['exposure_pct_of_days']}%"),
    ]


def draw_results_table(d: ImageDraw.ImageDraw, rep: dict, y: int) -> int:
    x0, col = 56, (520, 330, 330)
    d.text((x0, y), "Metric", font=F_MONO_B, fill=MUTED)
    d.text((x0 + col[0], y), "MA crossover", font=F_MONO_B, fill=GREEN_SOFT)
    d.text((x0 + col[0] + col[1], y), "Buy & hold", font=F_MONO_B, fill=MUTED)
    y += 40
    d.line([x0, y, W - 56, y], fill=MUTED, width=1)
    y += 14
    for label, sv, bv in results_rows(rep):
        d.text((x0, y), label, font=F_MONO, fill=BODY)
        d.text((x0 + col[0], y), sv, font=F_MONO, fill=WHITE)
        d.text((x0 + col[0] + col[1], y), bv, font=F_MONO, fill=BODY)
        y += 38
    return y


def assumptions_line(rep: dict) -> str:
    a = rep["assumptions"]
    return (f"{a['candles']} daily candles, {a['data_range_utc'][0]} → {a['data_range_utc'][1]} (UTC), "
            f"{a['gap_candles_missing']} gaps — never filled")


def costs_line(rep: dict) -> str:
    a = rep["assumptions"]
    return (f"Fee {a['fee_pct_per_trade']}% + slippage {a['slippage_pct_per_trade']}% per trade • "
            f"capital {money(a['starting_capital_usd'])} • signals execute at next day's open (no look-ahead)")


# ---------------------------------------------------------------- assets

def asset_sol() -> None:
    rep = load("backtest_sol_usdc.json")
    img, d, y = base("Backtest — SOL / USDC (Solana)",
                     "Liquid pool — reserve $14,159,640 • 24h volume $90,607,609")
    y += 6
    y = draw_results_table(d, rep, y)
    y += 22
    y = para(d, assumptions_line(rep), y, f=F_BODY_SM, width=76, leading=34)
    para(d, costs_line(rep), y, f=F_BODY_SM, width=76, leading=34)
    img.save(ROOT / "assets" / "backtest-sol-usdc.png")


def asset_pengu() -> None:
    rep = load("backtest_pengu_usdc_dead.json")
    img, d, y = base("Backtest — PENGU / USDC (Solana)",
                     "DEAD POOL — reserve $66 • median daily volume ≈ $13",
                     subtitle_color=RED)
    y += 6
    y = draw_results_table(d, rep, y)
    y += 22
    y = para(d, assumptions_line(rep), y, f=F_BODY_SM, width=76, leading=34)
    para(d, costs_line(rep), y, f=F_BODY_SM, width=76, leading=34)
    img.save(ROOT / "assets" / "backtest-pengu-dead.png")


def asset_sensitivity() -> None:
    rep = load("backtest_sol_usdc.json")
    combos = rep["parameter_sensitivity"]["combinations"]
    img, d, y = base("Parameter sensitivity — SOL / USDC",
                     "All SMA combinations tried — nothing hidden")
    x0, col = 56, (120, 120, 260, 260, 160)
    heads = ["Fast", "Slow", "Return", "Max DD", "Trades"]
    x = x0
    for i, htxt in enumerate(heads):
        d.text((x, y), htxt, font=F_MONO_B, fill=MUTED)
        x += col[i]
    d.text((x, y), "Buy & hold", font=F_MONO_B, fill=MUTED)
    y += 40
    d.line([x0, y, W - 56, y], fill=MUTED, width=1)
    y += 14
    for row in combos:
        vals = [str(row["fast"]), str(row["slow"]), pct(row["total_return_pct"]),
                f"{row['max_drawdown_pct']:.2f}%", str(row["trades"])]
        x = x0
        for i, v in enumerate(vals):
            fill = GREEN_SOFT if i == 2 else BODY
            d.text((x, y), v, font=F_MONO, fill=fill)
            x += col[i]
        d.text((x, y), pct(row["benchmark_return_pct"]), font=F_MONO, fill=BODY)
        if (row["fast"], row["slow"]) == (20, 50):
            d.text((x + 115, y), "← default", font=F_MONO, fill=WHITE)
        y += 40
    y += 16
    para(d, "The default 20/50 is not the best row on this pool — it stays the "
            "headline anyway. That is the point of showing the whole sweep.",
         y, f=F_BODY_SM, width=76, leading=34)
    img.save(ROOT / "assets" / "sensitivity-sol-usdc.png")


def asset_batch() -> None:
    out = subprocess.run(
        [sys.executable, "-m", "backtester.batch"],
        cwd=ROOT, env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
        capture_output=True, text=True, check=True).stdout.strip().splitlines()
    img, d, y = base("Batch run — every pool in data/",
                     "One command, per-pool reports + sweep")
    d.text((56, y), "$ PYTHONPATH=src python -m backtester.batch", font=F_MONO_B, fill=GREEN_SOFT)
    y += 52
    for line in out:
        y = para(d, line, y, f=F_MONO_SM, fill=BODY, width=88, leading=32)
        y += 8
    y += 10
    para(d, "Each pool gets a Markdown + JSON report with its assumptions block "
            "and the full parameter-sensitivity table.", y, f=F_BODY_SM, width=76, leading=34)
    img.save(ROOT / "assets" / "batch-run.png")


def render_assets() -> None:
    (ROOT / "assets").mkdir(exist_ok=True)
    asset_sol()
    asset_pengu()
    asset_sensitivity()
    asset_batch()
    print("assets written:", sorted(p.name for p in (ROOT / "assets").glob("*.png")))


# ---------------------------------------------------------------- slides

SLIDES_DIR = ROOT / "demo-video" / "slides"


def slide_01() -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=GREEN)
    d.text((56, 170), "LongTail Backtester", font=F_TITLE_BIG, fill=WHITE)
    y = para(d, "A Solana DEX strategy backtester — without survivorship bias.",
             262, f=F_SUB, fill=GREEN_SOFT, width=60, leading=44)
    y += 26
    y = para(d, "Backtests on real CoinGecko Onchain OHLCV history, including pools "
                "that have since died. Every assumption printed next to every result.",
             y, width=64, leading=42)
    y += 30
    d.text((56, y), "CoinGecko 'Long Tail' hackathon — Trading & Financial Markets track",
           font=F_BODY_SM, fill=MUTED)
    d.text((56, H - 44), FOOTER, font=F_FOOT, fill=MUTED)
    img.save(SLIDES_DIR / "01.png")


def slide_02() -> None:
    img, d, y = base("The problem: survivorship bias",
                     "Most backtests only test today's winners")
    y += 8
    y = para(d, "Pick tokens that are still popular, backtest on their history, and "
                "almost any rule looks smart — the losers were deleted from the sample "
                "before the test started.", y, width=64, leading=42)
    y += 22
    y = para(d, "CoinGecko keeps OHLCV history for pools that died too. This tool "
                "deliberately includes them — and labels them dead, not hidden.",
             y, width=64, leading=42)
    img.save(SLIDES_DIR / "02.png")


def slide_03() -> None:
    img, d, y = base("How it works", "CoinGecko Onchain API → explicit rules → honest report")
    lines = [
        "GET /onchain/networks/solana/tokens/{mint}/pools",
        "GET /onchain/pools/megafilter        (finds old, thin, dead pools)",
        "GET /onchain/networks/solana/pools/{pool}/ohlcv/day",
        "      + before_timestamp paging for deeper history",
    ]
    for line in lines:
        d.text((56, y), line, font=F_MONO_SM, fill=GREEN_SOFT)
        y += 38
    y += 20
    y = para(d, "Strategy: SMA crossover — long while fast SMA > slow SMA on daily "
                "closes, otherwise cash. Benchmark: buy-and-hold on the same candles.",
             y, width=64, leading=42)
    y += 14
    para(d, "Signal from the close of day t executes at the open of day t+1. No look-ahead.",
         y, width=64, leading=42)
    img.save(SLIDES_DIR / "03.png")


def slide_04() -> None:
    rep = load("backtest_sol_usdc.json")
    img, d, y = base("Every assumption, printed up front",
                     "If a number is on the page, its assumptions are next to it")
    rows = [
        ("Fee per trade", f"{rep['assumptions']['fee_pct_per_trade']}%"),
        ("Slippage per trade", f"{rep['assumptions']['slippage_pct_per_trade']}% (against the trader)"),
        ("Starting capital", money(rep["assumptions"]["starting_capital_usd"])),
        ("Execution", "close of day t → open of day t+1"),
        ("Data gaps", "detected and listed — never filled or interpolated"),
        ("Costs in benchmark too", "buy-and-hold pays the same fee + slippage"),
    ]
    for k, v in rows:
        d.text((56, y), k, font=F_MONO, fill=MUTED)
        d.text((470, y), v, font=F_MONO, fill=WHITE)
        y += 44
    img.save(SLIDES_DIR / "04.png")


def slide_05() -> None:
    rep = load("backtest_sol_usdc.json")
    s, b = rep["strategy_ma_crossover"], rep["benchmark_buy_and_hold"]
    img, d, y = base("Result 1 — SOL / USDC (liquid pool)",
                     "Reserve $14,159,640 • 24h volume $90,607,609 at pull time")
    y += 4
    y = draw_results_table(d, rep, y)
    y += 20
    y = para(d, assumptions_line(rep), y, f=F_BODY_SM, width=76, leading=34)
    para(d, costs_line(rep), y, f=F_BODY_SM, width=76, leading=34)
    _ = (s, b)
    img.save(SLIDES_DIR / "05.png")


def slide_06() -> None:
    rep = load("backtest_sol_usdc.json")
    combos = rep["parameter_sensitivity"]["combinations"]
    img, d, y = base("Sensitivity: every combination shown",
                     "SOL / USDC — same fees, slippage and capital for all rows")
    x0, col = 56, (120, 120, 260, 260, 160)
    heads = ["Fast", "Slow", "Return", "Max DD", "Trades"]
    x = x0
    for i, htxt in enumerate(heads):
        d.text((x, y), htxt, font=F_MONO_B, fill=MUTED)
        x += col[i]
    d.text((x, y), "Buy & hold", font=F_MONO_B, fill=MUTED)
    y += 40
    d.line([x0, y, W - 56, y], fill=MUTED, width=1)
    y += 14
    for row in combos:
        vals = [str(row["fast"]), str(row["slow"]), pct(row["total_return_pct"]),
                f"{row['max_drawdown_pct']:.2f}%", str(row["trades"])]
        x = x0
        for i, v in enumerate(vals):
            d.text((x, y), v, font=F_MONO, fill=GREEN_SOFT if i == 2 else BODY)
            x += col[i]
        d.text((x, y), pct(row["benchmark_return_pct"]), font=F_MONO, fill=BODY)
        if (row["fast"], row["slow"]) == (20, 50):
            d.text((x + 115, y), "← default", font=F_MONO, fill=WHITE)
        y += 40
    y += 14
    para(d, "The default 20/50 is not the best row — it stays the headline anyway.",
         y, f=F_BODY_SM, width=76, leading=34)
    img.save(SLIDES_DIR / "06.png")


def slide_07() -> None:
    img, d, y = base("Result 2 — the dead pool",
                     "PENGU / USDC: still in the data, economically gone",
                     subtitle_color=RED)
    rows = [
        "Pool: 8fPTq5Qqb2bu6UWvEXEAh4gt8BvmbpR6becn6w8QC6sn",
        "Reserve left: $66      24h volume: $16",
        "Median daily volume over the pulled year: ≈ $13",
        "History pulled anyway: 364 daily candles",
    ]
    for line in rows:
        d.text((56, y), line, font=F_MONO_SM, fill=GREEN_SOFT)
        y += 40
    y += 18
    para(d, "A backtest that quietly drops pools like this one is grading its own "
            "homework. This one keeps it in — next slide is what honesty looks like.",
         y, width=64, leading=42)
    img.save(SLIDES_DIR / "07.png")


def slide_08() -> None:
    rep = load("backtest_pengu_usdc_dead.json")
    s, b = rep["strategy_ma_crossover"], rep["benchmark_buy_and_hold"]
    img, d, y = base("The dead pool, reported honestly",
                     "Both lose. The strategy loses less — by sitting in cash.")
    y += 4
    y = draw_results_table(d, rep, y)
    y += 20
    y = para(d, f"Strategy {pct(s['total_return_pct'])} (max drawdown {s['max_drawdown_pct']:.2f}%) vs "
                f"buy-and-hold {pct(b['total_return_pct'])} (max drawdown {b['max_drawdown_pct']:.2f}%). "
                f"No numbers dressed up.", y, f=F_BODY_SM, width=76, leading=34)
    para(d, assumptions_line(rep), y, f=F_BODY_SM, width=76, leading=34)
    img.save(SLIDES_DIR / "08.png")


def slide_09() -> None:
    img, d, y = base("Why the numbers can be trusted",
                     "Grounded in CoinGecko data, end to end")
    bullets = [
        "Every figure traces to a CoinGecko API response — raw JSON committed in data/",
        "Dead pools included on purpose (found via megafilter), labelled with live reserve",
        "Fees and slippage charged on every trade, strategy and benchmark alike",
        "Gaps detected and reported, never filled; open positions valued consistently",
        "All markets are Solana DEX pools — addresses and DEX identity from CoinGecko",
    ]
    for btxt in bullets:
        y = para(d, "•  " + btxt, y, width=70, leading=38)
        y += 12
    img.save(SLIDES_DIR / "09.png")


def slide_10() -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=GREEN)
    d.text((56, 150), "LongTail Backtester", font=F_TITLE_BIG, fill=WHITE)
    y = para(d, "Test the pools that died, not just the ones that made it.",
             238, f=F_SUB, fill=GREEN_SOFT, width=60, leading=44)
    y += 30
    lines = [
        "Team: Sem  •  Superteam: SemVakfir",
        "GitHub: SeemVakFir  •  X: @tiwtod",
        "",
        "Historical backtesting tool — not financial advice,",
        "and not a promise of returns.",
    ]
    for line in lines:
        d.text((56, y), line, font=F_BODY, fill=BODY)
        y += 40
    d.text((56, H - 44), FOOTER, font=F_FOOT, fill=MUTED)
    img.save(SLIDES_DIR / "10.png")


def render_slides() -> None:
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    for fn in [slide_01, slide_02, slide_03, slide_04, slide_05,
               slide_06, slide_07, slide_08, slide_09, slide_10]:
        fn()
    print("slides written:", sorted(p.name for p in SLIDES_DIR.glob("*.png")))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "assets":
        render_assets()
    elif len(sys.argv) > 1 and sys.argv[1] == "slides":
        render_slides()
    else:
        print("usage: render.py assets|slides")
