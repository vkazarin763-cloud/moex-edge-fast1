# MTF run #48 historical replay audit — 2026-12-16

## Provenance
- Source MTF run: [#48](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/49687887257), main SHA `daed3af1a5671e44cecae6e06fac18a3df244256`.
- Historical replay run: [#40](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/49689221912).
- Latest-signal scan run: [#44](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/49689221858).
- Options read-only scan: [#93](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/49703872843).
- Replay artifact: `moex-edge-historical-simulation-49687887257` (simulation + execution JSON).
- Signal artifact: `moex-edge-mtf-signals-49687887257`.

## Historical development replay
The replay is explicitly labelled `HISTORICAL_DEVELOPMENT_SIMULATION_NOT_PROSPECTIVE_EVIDENCE`; it is not a prospective test.

- 44-symbol source universe; 39 symbols used, 5 skipped due unresolved in-window corporate actions: GMKN, PLZL, T, TRNFP, VTBR.
- Each included symbol used 235 D1 bars from 2025-12-16 through 2026-11-19.
- Frozen cohort: `v1-frozen-2026-11-19`; holdout begins 2026-11-20 and is excluded.
- 2,090 signal observations across five fixed strategies: Donchian20 841, MACD12x26 537, Keltner20x2ATR 325, RSI14Trend50 275, EMA20x50 112.
- Long 828 signals; short 1,262 signals.

## Existing execution replay diagnostics
The execution replay produced 1,476 trade records: 1,447 closed and 29 terminal/open at the end of the development sample.

Configuration: 0.10% fee per side, 0.05% slippage per side, fixed 3% stop, 6% target, maximum 120 bars.

| Metric | All | LONG | SHORT |
|---|---:|---:|---:|
| Trade records | 1,476 | 585 | 891 |
| Closed | 1,447 | 572 | 875 |
| Win rate | 40.50% | 28.50% | 48.34% |
| Mean net return/trade | +0.383% | -0.719% | +1.103% |
| Median net return/trade | -3.245% | -3.245% | -3.255% |
| Profit factor | 1.196 | 0.695 | 1.656 |

By strategy, overall PF / mean net return per trade:
- Donchian20: 1.116 / +0.232% (497 records)
- EMA20x50: 1.289 / +0.545% (110)
- Keltner20x2ATR: 1.440 / +0.795% (260)
- MACD12x26: 1.025 / +0.052% (421)
- RSI14Trend50: 1.488 / +0.870% (188)

Directional split is a diagnostic only: all five LONG variants have negative mean net return and PF below 1 in this sample; all five SHORT variants have positive mean and PF above 1. This is a hypothesis for further testing, not permission to promote short-only trading.

## Critical limitations
- Results cover approximately one development year, not a multi-year regime sample.
- The 1,476 streams are not one portfolio. Different symbols and strategies overlap; `sum_trade_returns_not_portfolio_return` must not be interpreted as account return, CAGR or capital growth.
- No portfolio allocation, exposure cap, margin/collateral, borrow availability/cost, short-sale restrictions, or synchronized portfolio drawdown is modelled.
- Historical H1 confirmation is unavailable; H1 artifact lookback is only 30 days.
- Five split/conversion-affected symbols are excluded; no automatic price adjustment was applied.
- OHLC replay cannot reconstruct intrabar path; stop-first same-bar handling is a deterministic conservative convention.
- Gross historical signal simulation and the fixed-stop/target execution replay are development diagnostics, not prospective evidence. Transaction-cost assumptions are illustrative, not broker-verified for every instrument and period.

## Current signal snapshots
- MTF latest-signal scan: 44/44 symbols had D1/H1 data, but `signals_count=0`. Registry summary remained PASS 0, REJECT 0, INSUFFICIENT_DATA 440; registry is development-only.
- Options scan: one underlying-level MOEX LONG_CALL trigger, but the option chain returned `no_matching_contract_in_chain`; no actionable option contract was identified. The scan has no option spread, quote-age, volatility, open-interest or liquidity filters. Safety fields state read_only=true, orders_placed=false, account_endpoints_called=false.

## Research decision
Do not promote any strategy based on these summaries. Next equity research steps:
1. Extend the same frozen candidate cohort over multiple years using bounded, validated MOEX ISS date windows; preserve the holdout and instrument identity.
2. Resolve corporate actions and construct a validated return basis before interpreting total performance.
3. Re-run walk-forward with synchronized, non-overlapping portfolio accounting, exposure/short constraints and realistic instrument-specific costs.
4. Test the apparent long/short asymmetry across independent time regimes and a genuinely untouched prospective window.
5. Extend the same data-quality discipline to the 19-fund universe, including distribution and reinvestment rules.

Deposit comparison remains `NOT_COMPARABLE`. Finam dividend date is not ex-date. Raw price and trade-level replay returns are not total return.

## Safety
All replay and signal artifacts state read-only research/simulation. No account, order, position, sizing, capital or live-trading access was used; no broker orders were sent.
