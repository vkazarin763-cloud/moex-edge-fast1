# Corporate-action and fund-distribution validation

Status: research-only. No price adjustment or deposit comparison is enabled.

## Equity dividends

Finam `/v1/past-dividends` returns a `date` described as the register closing date. Do not interpret it as the last-buy/ex-date. Preserve the vendor event unchanged and reconcile issuer, amount, currency, record date, ex/last-buy date, and payment date before using it in a total-return series.

MOEX's published rule for its equity total-return indices is to account for dividends on the trading day that is the record date; if the record date is not a trading day, use the preceding trading day. This is a benchmark methodology, not permission to silently transform incomplete vendor events.

Source: https://www.moex.com/n63176

## Fund distributions

Do not use Finam `/v1/past-dividends` as a completeness test for a fund's distributions. The endpoint's successful empty response only means that this endpoint returned no events for that fund instrument; it does not prove that the fund made no distributions. It may also describe dividends paid by securities held inside a fund, which is a different event layer from cash paid by the fund to unitholders.

Use the Bank of Russia mutual-fund data showcase as the primary discovery/coverage source. The regulator states that its monthly workbook is compiled from fund management rules and reporting and includes:
- management company and fund characteristics;
- whether income from trust management is payable to unitholders;
- payment frequency;
- a link to the management company's disclosure site.

The page was updated 2026-11-10. Join fund records by ISIN (not ticker alone), then verify the current management rules and actual payment notices on the manager's official disclosure site. The regulator's workbook is a discovery/coverage source; the management rules and payment notices remain the evidence for an individual event.

Source: https://www.cbr.ru/RSCI/data_showcase/
Workbook: https://www.cbr.ru/Content/Document/File/193443/mutual_fund_data.xlsx

## Required statuses

- `DISTRIBUTION_RIGHT_YES`: regulator workbook says payments are provided; obtain manager's payment history and reconcile actual amount/date.
- `DISTRIBUTION_RIGHT_NO`: regulator workbook says no regular payments; fund income is generally reflected in NAV, subject to the fund rules.
- `DISTRIBUTION_RIGHT_UNKNOWN`: missing, ambiguous, stale, or unmatched record; do not infer no payments.
- `PAYMENT_HISTORY_VERIFIED`: actual manager disclosures reconciled for the requested period.
- `PAYMENT_HISTORY_INCOMPLETE`: only partial or no event history found; total-return comparison remains blocked.

## Safety gate

Until every fund has an ISIN-matched distribution-right status and any required payment history is reconciled, keep fund total-return adjustment and deposit comparison as `NOT_COMPARABLE`. Never treat an empty Finam response as evidence of no distribution. Do not bypass TLS or use guessed dates/amounts.


## Verified Finam batch — 2026-11-29

GitHub Actions run [46236184524](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/46236184524), head `4d6592e99a3e4b5e7c5bc74b63b8105a7de6d5a9`, completed successfully. Its uploaded artifact reports:

- Dividend endpoint: 56/56 qualified-instrument requests returned `OK`; 206 raw and unique records, 0 duplicates, 0 undated records. All 206 records came from 38 equities; 15 qualified funds returned zero rows.
- Split endpoint: 41/41 equity requests returned `OK`; 7 raw records, 6 unique records, 1 exact duplicate removed (TRNFP), 0 undated records.
- Universe: 44 equities + 19 funds; 41 equities + 15 funds qualified for the 200-week-bar threshold; 3 equities + 4 funds had insufficient history.
- All 2,184 deposit comparisons remain `NOT_COMPARABLE`. No event was applied to OHLCV.

The artifact confirms endpoint access and exact duplicate handling, not a complete total-return dataset. The 206 dividend dates remain register dates, not ex-dates. The 6 unique split rows still require review of ratios and event type before any adjustment. Keep price adjustment disabled.


## Updated read-only batch — 2026-11-30

GitHub Actions run [46365860599](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/46365860599), commit `45f1b5734e8e81061a4eb2bf606607d0015a20d8`, completed successfully. The downloaded artifact was inspected directly:

- 56/56 dividend requests and 41/41 equity split requests returned `OK`.
- 207 dividend rows were returned for 41 qualified equities; 0 exact duplicates and 0 undated rows. One additional CNRU record dated 2026-11-30 (RUB 33.00) appeared versus the 2026-11-29 artifact; it remains a register-date record, not an ex-date.
- 7 raw split rows reduced to 6 unique events after removing one exact duplicate TRNFP row; 0 undated rows.
- 15 qualified funds again returned zero Finam dividend rows. The regulator snapshot dated 2026-09-30 shows distribution rights were not provided for the 19 mapped funds at that snapshot date, but this is not a five-year history of rule changes or payments.
- The weekly batch excluded 61 incomplete bars. It produced 2,184 metrics and 6,357 walk-forward rows. All 2,184 deposit comparisons remain `NOT_COMPARABLE`; no event was applied to OHLCV.

This confirms the collector's current read-only behavior and data-quality counters only. It does not resolve equity ex-date reconciliation or historical fund distribution completeness. Price adjustment remains disabled.
