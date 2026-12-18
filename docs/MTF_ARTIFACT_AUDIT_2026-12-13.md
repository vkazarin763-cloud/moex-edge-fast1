# MTF artifact audit — 2026-12-13

## Evidence inspected

- Workflow run: [#48944183506](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/48944183506)
- Source branch: `main`
- Source commit: `10f8a402c95d70aa7a357dd957bf5f3246eb0f1b`
- Artifact: `moex-edge-multi-timeframe-candles`, artifact ID `16606100364`
- Artifact ZIP SHA-256: `ecfa53d8dd0d419141fd1ab84a11e99e2b96a484b69e20aad0923f868fbc9f9b`
- Artifact generated: `2026-12-12T06:56:13Z`
- Job `collect`: completed / success. CA installation, Finam credential-presence check, candle collection, timestamp/no-lookahead validation and artifact upload all completed successfully.

## Independent artifact inspection

The ZIP was downloaded and both JSON files were parsed independently.

| Frame | Source reported by artifact | Symbols | Completed bars | Bars per symbol |
|---|---|---:|---:|---:|
| H1 | Finam | 44/44 | 18,957 | 427–431 |
| D1 | Finam daily fallback (MOEX ISS unavailable) | 44/44 | 14,772 | 330–336 |

- Validation JSON reports `status=PASS`, `issue_count=0`, and no empty symbols.
- H1 timestamps span 2026-11-12 through 2026-12-11.
- D1 timestamps span 2025-12-13 through 2026-12-11.
- Independent checks across all 44 symbols and both frames found zero duplicate timestamps and zero OHLC/negative-volume violations.
- D1 reports a MOEX ISS timeout after three attempts for every instrument; D1 data in this artifact therefore came from the Finam daily fallback, not MOEX ISS.
- The artifact's safety declaration says public read-only market-data requests only; no account, order, position, or execution endpoints.

## Important data-quality boundary

A separate count found 3,512 D1 bars with Saturday/Sunday UTC dates across the 44 symbols. This is **not automatically classified as an error**: exchange session calendars and special weekend sessions must be checked before excluding or retaining such bars in strategy research. The current validator's PASS does not establish that every timestamp corresponds to a valid MOEX trading session.

The artifact is a roughly one-year D1 fallback window plus a 30-day H1 window. It is not the multi-year historical dataset required for robust strategy research. Do not use it as a substitute for the frozen research dataset, do not resample or merge sources, and do not infer strategy profitability from this collection.

## Next safe steps

1. Verify Saturday/Sunday timestamps against an authoritative MOEX session calendar for the relevant dates and market board. Preserve special weekend sessions if officially valid; otherwise exclude them only in a separately tested calendar-aware transformation.
2. Investigate the MOEX ISS timeout independently; keep TLS verification enabled. Do not treat Finam fallback data as MOEX ISS data.
3. Obtain and validate a genuinely multi-year D1 history for the frozen equity/fund cohorts before extending walk-forward research.
4. Keep corporate-action and total-return gates unchanged. Finam dividend date is record-date information, not ex-date; unverified dividends, split ratios and fund distributions must not be applied to prices.
5. Keep deposit comparisons `NOT_COMPARABLE` until the complete return basis and matched historical deposit-rate series are independently established.

No strategy was approved, no broker endpoints were called, no orders were placed, and no production/live-trading configuration was changed.
