# MOEX EDGE research roadmap by asset class

Status: research-only planning document, updated 2026-11-30. Every stage uses read-only market-data and permitted research endpoints. No broker order, account mutation, live execution, paid data service, or new secret is allowed.

## Stage 1 — equities and funds (current)

**Goal:** establish a defensible total-return basis before ranking strategies.

- Keep the 44-equity and 19-fund universe, but report qualification and missing history separately.
- Validate bars, timestamps, duplicates, OHLC integrity, stale data and instrument status.
- For equities, reconcile issuer events, split ratios, record date, ex/last-buy date, payment date, amount and currency. Finam dividend `date` is a register-closing date and must not be used as ex-date.
- For funds, join by ISIN to regulator snapshots, inspect management rules and actual manager payment notices; an empty Finam dividend response is not proof of no fund distributions.
- Only after a complete return series is built, compare against synchronized historical RUB deposit rates, matched rollover, tax, fee, spread and slippage assumptions.
- Keep sequential walk-forward folds, predeclared strategies and multiple cost scenarios. Report per-instrument results, fold consistency, drawdown and sample size; medians alone are not proof of an edge.

**Current evidence (Actions run 46369840487, 2026-11-30):** the 44-equity / 19-fund universe produced 41 qualified equities and 15 qualified funds; DOMRF, SVCB, UGLD, AMNR, AMNY, BCSD and SBCB did not reach 200 validated weekly bars. The last completed week is 2026-11-23. The batch excluded 63 incomplete weekly bars. Corporate-action retrieval returned 56/56 dividend queries and 41/41 equity split queries as `OK`: 207 dividend rows (0 exact duplicates, 0 undated), 7 raw split rows, 6 unique split events after removing one exact TRNFP duplicate, and 0 undated. All six unique split records have `convertation_type=CONVTYPE_UNKNOWN`, so their ratios still require independent confirmation before any price adjustment.

The artifact contains 2,184 trailing-metric rows and 6,357 walk-forward rows for 13 fixed strategies at 0.10%, 0.25% and 0.50% illustrative one-way costs. At 0.25% cost, fund trailing raw-price median CAGR was +10.05% for SMA Trend 10w, +6.93% for SMA Trend, +6.02% for Momentum 13w, and -1.94% for Buy & Hold. SMA Trend 10w walk-forward fold medians were +1.61% (15 funds), +17.23% (15) and +4.37% (11). Equity medians did not show a stable positive rule; flat breakout medians often reflect low or zero exposure, not a demonstrated edge. Fold coverage was equities 41/41/40 and funds 15/15/11. AKMM, EQMX, GOLD and LQDT plus equity X5 had only two folds. Folds are sequential within each instrument, but their calendar windows differ by instrument; cross-sectional fold medians are descriptive, not a synchronized portfolio test.

All 2,184 deposit comparisons remain `NOT_COMPARABLE`. Finam dividend `date` is the register-closing date, not ex-date. Fifteen qualified funds returned no Finam dividend events; the 2026-09-30 Bank of Russia rule snapshot says 19/19 mapped funds lacked unit-holder cash-distribution rights on that date, but historical rule changes are not yet fully verified. No corporate actions were applied to prices. These results are raw-price diagnostics only, not total-return evidence or proof of a tradable edge. See [the full run report](WEEKLY_RESEARCH_2026-11-30.md) and [Actions run 46369840487](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/46369840487).

## Stage 2 — bonds (separate dataset and accounting)

Before strategy testing, model each bond's cash flows explicitly:

- coupon schedule, coupon amount, accrued coupon income and payment dates;
- amortization, offer dates, maturity and redemption cash flow;
- clean versus dirty price, currency, nominal value and lot size;
- credit events, missed/changed coupons, rating changes where available;
- taxes, broker fees, spread and reinvestment assumptions.

Use a cash-flow total-return calculation with reinvestment assumptions stated. Compare against deposits only on matched dates, currency, duration/term and tax basis. Do not mix bond yields-to-maturity with equity CAGR.

## Stage 3 — futures (contract-aware research)

- Use individual dated contracts as the source of truth; retain expiry, first/last trading day, multiplier, tick size, settlement and session calendar.
- Build continuous series only with a documented roll rule and separately report roll yield/gap effects.
- Include contract-specific fees, spread, slippage and limit/settlement rules.
- Keep margin and leverage out of strategy ranking until the contract model and risk methodology are independently validated.
- Test long and short rules symmetrically on out-of-sample folds; no executor or order endpoint.

## Stage 4 — options (quotes and payoff engine first)

- Archive timestamped option-chain snapshots and order-book bid/ask data before attempting historical strategy backtests.
- Normalize underlying, expiry, strike, call/put, contract multiplier, exercise/settlement style, trading status and lot size.
- Validate bid/ask freshness, spread, volume/open interest and implied-volatility/Greeks consistency.
- Start with bounded long-premium structures only. Model premium paid, expiry payoff, early exercise/assignment where applicable, fees and liquidity; never infer returns from theoretical mid-prices alone.
- Treat missing historical quotes as unavailable, not as synthetic tradable prices. No naked short strategies or broker orders.

## Cross-stage promotion gate

A strategy may move from exploration to a candidate report only when its data lineage, cash-flow treatment, costs, no-lookahead tests, out-of-sample folds and reproducibility are documented. Passing research gates does not authorize live trading.


## Control update — 2026-12-03

PR #257 adds a candidate-only settlement-calendar mapper and remains open. Its head SHA `3e102b05bb257ee2ac48d7d7d33f5a472efc83f3` has four successful workflow runs, including the isolated research compile/unit-test job. Current GitHub PR metadata reports `mergeable=false`; do not merge until the base/merge conflict is reconciled. This validates the helper's tested examples only; it does not validate a complete historical exchange calendar or all 207 issuer events.

**Stage 1 remains blocked from total-return promotion.** The repository does not yet contain a complete verified MOEX session calendar covering the event history, issuer-level ex/last-buy-date evidence for all dividend rows, independently verified split ratios, or full-period fund rule/distribution evidence. Do not apply corporate actions to OHLCV. Keep every deposit comparison `NOT_COMPARABLE`.

MOEX publishes an official trading-calendar web page with year navigation and an archive: https://www.moex.com/en/tradingcalendar/ and https://www.moex.com/s3346. MOEX's separate machine-readable calendar documentation describes ISS calendar tables, while the 2024 service-testing notice says access was provided after registration/login; public full-history machine-readable access has not been verified. See https://www.moex.com/n68609. The next permitted task is to verify an authorized export/API path and version the exact calendar data with retrieval date, then reconcile each issuer event with source URL/document, publication date, record date, candidate date, verified date, amount, currency, and review status. Do not treat a candidate calendar calculation as issuer confirmation.
