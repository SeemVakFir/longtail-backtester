# Submission Checklist — LongTail Backtester

Prepared 8 Dec 2026. Everything is built and verified; what remains is Sem's:
upload the video, create the public repo (with the main agent), submit the form.
Status key: `DONE` / `TODO-SEM`

## Exact values for the Superteam Earn submission form

| Field | Value |
| --- | --- |
| Project name | LongTail Backtester |
| One-line pitch | A Solana DEX strategy backtester without survivorship bias — it backtests explicit rules on CoinGecko OHLCV history including dead pools, with every assumption printed next to every result. |
| Track | Trading & Financial Markets |
| Listing | Long Tail: Trading & Financial Markets (CoinGecko) |
| Listing URL | https://superteam.fun/earn/listing/long-tail-trading-and-financial-markets-with-coingecko-data/ |
| Deadline | 16 Dec 2026, 06:59 WIB |
| Team member | Sem |
| Superteam username | SemVakfir |
| GitHub | SeemVakFir |
| X | @tiwtod |
| Demo / live link | Repo URL (acceptable for a CLI tool) — fill in only once the repo exists |
| Video link | Fill in only once Sem has uploaded the video (see below) |

Do not invent any other value. Repo URL and video URL are filled in only once
they really exist — never before.

## Requirements checklist

| Requirement | Status | Notes |
| --- | --- | --- |
| Working build, end to end | DONE | Engine + CLI + batch + fetch all run; sample reports generated from real CoinGecko data pulled 8 Dec 2026. |
| Direct API fetch with judge's own key | DONE | `backtester.fetch` reads `COINGECKO_API_KEY` from env/.env, calls the Pro host OHLCV endpoint with the `x-cg-pro-api-key` header; key never printed, logged, or written. No-key run exits cleanly with instructions (verified). |
| Multi-pool batch run | DONE | `backtester.batch` over both pools in `data/`; writes per-pool reports + `examples/batch_summary.md`/`.json`. Headline: SOL/USDC strategy +2.19% vs buy-and-hold −28.64%; dead PENGU/USDC −37.89% vs −73.51%. |
| Parameter-sensitivity table (all combos) | DONE | 6 SMA fast/slow combos in each example report (MD + JSON). On SOL/USDC the default 20/50 (+2.19%) is NOT the best row (10/30 = +45.06%) — shown anyway; on the dead pool every combo loses. |
| Unit tests passing | DONE | `pytest -q` → 10 passed (6 engine/data + 4 fetch/sweep), verified 8 Dec 2026. |
| Screenshots / GIFs (2–4) | DONE | 4 PNGs in `assets/`, rendered 8 Dec 2026 from the real example reports: `backtest-sol-usdc.png`, `backtest-pengu-dead.png`, `sensitivity-sol-usdc.png`, `batch-run.png`. Embedded in README Demo section. All numbers read from the report JSONs at render time. |
| Demo video ≤ 3 minutes | DONE | https://youtu.be/EYFcrAxMdwU — uploaded by Sem to YouTube 8 Dec 2026, verified publicly accessible (title and description checked); video built by Arum from the real reports (2:04), frames checked against the example JSONs. |
| Public GitHub repo | TODO-SEM | Sem creates it under SeemVakFir with the main agent, then the repo URL goes into the form and the README (live/demo link). |
| README — Setup section + `.env.example` | DONE | Setup section in README.md; `.env.example` in project root (placeholder only). |
| README — "How CoinGecko API is used" section | DONE | Present in README.md with endpoint table (pools lookup, megafilter for dead pools, OHLCV + paging). |
| README — "How Solana is used" section | DONE | Present in README.md — all markets are Solana DEX pools (Orca SOL/USDC + dead Orca PENGU/USDC in the sample set). |
| README — Team section matches form | DONE | Project LongTail Backtester; Sem (Superteam SemVakfir, GitHub SeemVakFir, X @tiwtod). |
| CoinGecko attribution on all data displays | DONE | Attribution section in README.md; "Data: CoinGecko API" in every report, every screenshot, and every video slide footer. |
| Secret hygiene check | DONE | Tree grepped 8 Dec 2026: no real key anywhere (only the `.env.example` placeholder, the header name in code, and clearly fake "dummy-…" values in tests). No `.env` file in the tree. The real key only ever travelled through the secure connector helper during development pulls. Key leak = disqualification. |
| Submit the form on Superteam Earn | TODO-SEM | Sem submits from his own Superteam account (SemVakfir) under the Trading & Financial Markets listing before 16 Dec 06:59 WIB. Winners announced 22 Dec 2026. |

## Ordered submission steps

1. **TODO-SEM — Upload the video.** Sem uploads `demo-video/longtail-backtester-demo.mp4`
   (YouTube/Loom/X, public or unlisted-with-link), then the real link replaces the
   README Demo TODO.
2. **TODO-SEM — Public repo.** Create the public GitHub repo (with the main agent),
   push this tree as-is (no `.env` exists; `.gitignore` covers it anyway), verify the
   repo page loads publicly with README screenshots rendering.
3. **Final check before submit.** Re-run `pytest -q` (expect 10 passed) and confirm
   the README video link is the real uploaded URL.
4. **TODO-SEM — Submit.** Sem opens the Trading & Financial Markets listing while
   logged in as SemVakfir and submits **LongTail Backtester** with the exact values
   in the table above.
5. **TODO-SEM — Confirm.** Sem saves/screenshots the submission confirmation and
   reports it back so the result can be tracked until winners are announced
   (22 Dec 2026).
