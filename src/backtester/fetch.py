"""Fetch fresh OHLCV from the CoinGecko Onchain API with your own key.

This is the project's own data path — no development connector involved.
The key is read from the COINGECKO_API_KEY environment variable (a local
.env file in the working directory is also honoured). It is sent only as
the `x-cg-pro-api-key` header to the Pro host and is NEVER printed, logged,
or written to disk.

Usage:
  python -m backtester.fetch \
    --pool Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE \
    --timeframe day --pages 2 \
    --out data/ohlcv_sol_usdc_day.json

Page 1 is written to --out; further pages (older history, fetched with
before_timestamp paging) go to <stem>_page2.json, _page3.json, ... in the
same {"status": ..., "data": <api body>} envelope the loader in data.py
already understands, so the files can be passed straight to the CLI.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

PRO_HOST = "https://pro-api.coingecko.com/api/v3"
TIMEFRAME_SECONDS = {"day": 86_400, "hour": 3_600, "minute": 60}


def load_api_key(env: dict | None = None, dotenv_path: str | Path = ".env") -> str | None:
    """Return COINGECKO_API_KEY from the environment or a local .env file.

    The value is returned to the caller only — never printed anywhere.
    """
    env = os.environ if env is None else env
    key = env.get("COINGECKO_API_KEY")
    if key:
        return key.strip()
    p = Path(dotenv_path)
    if p.exists():
        for line in p.read_text().splitlines():
            line = line.strip()
            if line.startswith("COINGECKO_API_KEY="):
                value = line.split("=", 1)[1].strip().strip('"').strip("'")
                if value:
                    return value
    return None


def build_url(pool: str, timeframe: str, aggregate: int, limit: int,
              before_timestamp: int | None = None) -> str:
    url = (f"{PRO_HOST}/onchain/networks/solana/pools/{pool}"
           f"/ohlcv/{timeframe}?aggregate={aggregate}&limit={limit}")
    if before_timestamp is not None:
        url += f"&before_timestamp={before_timestamp}"
    return url


def build_request(url: str, api_key: str) -> urllib.request.Request:
    req = urllib.request.Request(url)
    req.add_header("x-cg-pro-api-key", api_key)
    req.add_header("accept", "application/json")
    return req


def _ohlcv_rows(body: dict) -> list:
    return body["data"]["attributes"]["ohlcv_list"]


def fetch_pages(pool: str, timeframe: str, aggregate: int, limit: int,
                pages: int, api_key: str) -> list[tuple[int, dict]]:
    """Fetch up to `pages` OHLCV pages, newest first. Returns (status, body)."""
    out: list[tuple[int, dict]] = []
    before: int | None = None
    for _ in range(pages):
        url = build_url(pool, timeframe, aggregate, limit, before)
        req = build_request(url, api_key)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read())
                status = resp.status
        except urllib.error.HTTPError as e:
            # Never include headers (the key) in any error output.
            raise SystemExit(f"CoinGecko API error: HTTP {e.code} for OHLCV request") from None
        rows = _ohlcv_rows(body)
        out.append((status, body))
        if len(rows) < limit:
            break
        oldest = min(int(r[0]) for r in rows)
        before = oldest  # boundary candle may repeat; the loader de-duplicates
    return out


def main() -> int:
    p = argparse.ArgumentParser(prog="backtester-fetch")
    p.add_argument("--pool", required=True, help="Solana pool address")
    p.add_argument("--timeframe", default="day", choices=list(TIMEFRAME_SECONDS))
    p.add_argument("--aggregate", type=int, default=1)
    p.add_argument("--limit", type=int, default=180, help="candles per page (API max 180)")
    p.add_argument("--pages", type=int, default=1, help="pages of older history to page through")
    p.add_argument("--out", required=True, help="output JSON file for page 1")
    args = p.parse_args()

    api_key = load_api_key()
    if not api_key:
        print("COINGECKO_API_KEY is not set. Copy .env.example to .env and add your own key.",
              file=sys.stderr)
        return 2

    results = fetch_pages(args.pool, args.timeframe, args.aggregate,
                          args.limit, args.pages, api_key)
    out_path = Path(args.out)
    for i, (status, body) in enumerate(results):
        if i == 0:
            dest = out_path
        else:
            dest = out_path.with_name(f"{out_path.stem}_page{i + 1}{out_path.suffix}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps({"status": status, "data": body}, indent=2))
        print(f"GET /onchain/networks/solana/pools/{args.pool}/ohlcv/{args.timeframe} "
              f"-> {status}, {len(_ohlcv_rows(body))} candles -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
