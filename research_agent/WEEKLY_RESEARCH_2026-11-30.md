# Weekly equity and fund research — 2026-11-30

## Reproducibility

- Repository: `vkazarin763-cloud/moex-edge-fast1`
- Branch / PR: `research/corporate-actions-clean-main-20261130`, [PR #255](https://github.com/vkazarin763-cloud/moex-edge-fast1/pull/255), squash-merged to main as `9f95474abd117efdecd1bf9866c338c380e062d1`
- Actions: [run 46371744518, run #61](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/46371744518), completed `success` on 2026-11-30.
- Head SHA: `6e3871948d13019b0272f0860640a360f90a3708`
- Artifact: `weekly-strategy-research`, ID `15355510037`; ZIP SHA-256 `8828d15257c9e08f2551d33bb8afc5f97dd0bf236f25abba298b92618044d954`.
- All seven check runs on the PR head completed successfully: research batch, experimental portfolio tests, Finam executor safety tests, research-agent tests, Finam AI Screener probe, Groq fallback routing, and PR watch.
- Scope of this batch: read-only market-data and corporate-action GET endpoints. No account/order/SLTP endpoint, broker order, price adjustment or live workflow was part of this batch.

## Data coverage

| Item | Result |
|---|---:|
| Equity universe | 44 |
| Fund universe | 19 |
| Qualified equities (>=200 weekly bars) | 41 |
| Qualified funds (>=200 weekly bars) | 15 |
| Insufficient-history instruments | 7 |
| Incomplete weekly bars excluded | 63 |
| Latest completed week | 2026-11-23 |
| Trailing metric rows | 2,184 |
| Walk-forward rows across three costs | 6,357 |

Insufficient-history instruments: DOMRF (54 bars), SVCB (155), UGLD (157), AMNR (150), AMNY (127), BCSD (123), SBCB (167). One incomplete weekly bar was excluded for each of the 63 instruments. Qualified instruments retain at least 200 validated weekly bars.

Walk-forward coverage by fold:
- Equities: 41, 41, 40 instruments.
- Funds: 15, 15, 11 instruments.
- AKMM, EQMX, GOLD and LQDT have only two folds; equity X5 also has two.
- Folds are sequential within each instrument, but calendar windows differ by instrument because history lengths differ. Cross-sectional fold medians are descriptive and are not a synchronized portfolio backtest.

## Corporate-action retrieval

- Dividends: 56/56 queries returned `OK`; 207 event rows, no exact duplicates and no undated rows.
- Equity splits: 41/41 queries returned `OK`; 7 raw rows, 6 unique events after removing one exact duplicate for TRNFP, no undated rows.
- All six unique split records currently report `convertation_type=CONVTYPE_UNKNOWN`. Their reported ratios are not approved for price adjustment until independently reconciled:
  - GMKN — 2024-04-04, 1 to 100
  - PLZL — 2025-03-25, 1 to 10
  - RAGR — 2025-02-17, 1 to 7.0135
  - T — 2026-04-15, 1 to 10
  - TRNFP — 2024-02-19, 1 to 100
  - VTBR — 2024-07-11, 5000 to 1
- The 15 qualified funds returned zero Finam dividend events. A Bank of Russia rule snapshot dated 2026-09-30 indicates no right to cash distributions to unit holders for 19/19 mapped funds on that date. This is a point-in-time rule snapshot, not proof that rules were unchanged across the full historical period.
- Finam's dividend `date` is the register-closing date, not the ex-dividend/last-buy date. It must not be used as the price-adjustment date.
- No corporate-action event was applied to OHLCV.

## Strategy screen

The batch evaluated 13 predeclared strategies at illustrative one-way turnover costs of 0.10%, 0.25% and 0.50%. These are sensitivity assumptions, not verified account-specific costs.

At 0.25% one-way cost, trailing approximately 52-week median raw-price CAGR:

| Class | Strategy | Median CAGR | Interpretation |
|---|---|---:|---|
| Funds | SMA Trend 10w | +10.05% | Leading raw-price candidate |
| Funds | SMA Trend | +6.93% | Secondary candidate |
| Funds | Momentum 13w | +6.02% | Secondary candidate |
| Funds | Buy & Hold | -1.94% | Diagnostic baseline |
| Equities | Breakout 26w | 0.00% | Flat median; not a positive result |
| Equities | Breakout 52w | 0.00% | Often zero exposure; not a positive result |
| Equities | Breakout 13w | -2.28% | Negative median |

Fund SMA Trend 10w median CAGR remained positive across the three sequential folds: +1.61% (15 funds), +17.23% (15 funds), and +4.37% (11 funds). At 0.50% cost its trailing median fell to +8.66%; at 0.10% it was +10.87%. These repeated instrument-fold observations are not independent samples. Fold dates are not aligned across all instruments.

No stable positive median rule was established for equities. The apparent flat breakout medians should not be read as profits: some long-window breakout variants have little or zero exposure.

## Deposit comparison and decision

All 2,184 deposit comparisons are `NOT_COMPARABLE`. The current 12.85% Bank of Russia snapshot (2026-11-27) is not a synchronized historical deposit-rate series and cannot be used as a retrospective hurdle. Raw-price CAGR is not total return.

**Decision:** retain fund SMA Trend 10w, SMA Trend and Momentum 13w as research candidates only. Do not promote them to production or compare them with deposits until:
1. issuer ex/last-buy dates are independently mapped to Finam register dates;
2. all split ratios and effective dates are reconciled;
3. fund rules and historical distribution treatment are verified;
4. matched historical deposit rates, taxes, fees, spreads and slippage are included;
5. calendar-aligned out-of-sample validation is added where cross-sectional conclusions are required.

Bonds, futures and options remain separate stages in [ASSET_CLASS_ROADMAP.md](ASSET_CLASS_ROADMAP.md): bonds need explicit cash-flow accounting; futures need dated contracts and roll rules; options need timestamped quotes/order books and a validated payoff engine. No executor or order endpoint is permitted in those stages.


## Ex-date methodology discovered after the batch

MOEX moved the equity and bond markets to T+1 on 2023-07-31; before that, the main share-trading mode was T+2. The exchange's total-return-index methodology from 2023-08-16 accounts for dividends on the record date or the preceding trading day if the record date is not a trading day. Sberbank's official 2024 example confirms record date 2024-07-11 and last-buy date 2024-07-10; Finam's LUKOIL example confirms a Sunday 2023-12-17 record date and 2023-12-14 last-buy date.

A candidate-only resolver was added in the follow-up PR #256. It requires an explicitly verified complete trading-session calendar, returns candidate ex-date and last-buy date from the settlement regime, and does not change vendor events or prices. It has not been run against the 207-event dataset; all deposit comparisons remain `NOT_COMPARABLE`.
