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

**Current evidence:** read-only Actions run [46365860599](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/46365860599) completed successfully on 2026-11-30. The artifact qualified 41 equities and 15 funds; 3 equities and 4 funds had insufficient history. It excluded 61 incomplete weekly bars. Corporate-action retrieval returned 56/56 dividend queries and 41/41 split queries as `OK`; 207 dividend rows, 7 raw split rows, 6 unique split events after removing one exact duplicate, and 0 undated rows. All 2,184 deposit comparisons remain `NOT_COMPARABLE`. At 0.25% one-way illustrative cost, fund SMA Trend 10w fold medians were +1.61%, +17.23%, and +4.37%; the third fold covered only 11 funds. These remain raw-price diagnostics, not total-return evidence or proof of a tradable edge.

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
