# MTF D1 weekend timestamp audit — 2026-12-14

## Scope and provenance

- Repository: `vkazarin763-cloud/moex-edge-fast1`
- Workflow run: [#48944183506](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/48944183506)
- Artifact: `moex-edge-multi-timeframe-candles`
- Artifact ID: `16606100364`
- Artifact SHA-256: `ecfa53d8dd0d419141fd1ab84a11e99e2b96a484b69e20aad0923f868fbc9f9b`
- Generated at: `2026-12-12T06:56:13Z`
- Validation report: `PASS`, 44 symbols, no structural issues.

## Independent re-check

The downloaded ZIP contained the candle JSON and validation JSON. Recounting the candle arrays independently produced:

| Frame | Symbols | Bars | Duplicate timestamps | OHLC violations |
|---|---:|---:|---:|---:|
| H1 | 44 | 18,957 | 0 | 0 |
| D1 | 44 | 14,772 | 0 | 0 |

H1 coverage is 427–431 bars per symbol; D1 coverage is 330–336 bars per symbol.

**New finding:** 3,512 D1 rows have UTC timestamps falling on Saturday or Sunday. These rows have non-zero reported volume in the inspected sample (for example AFKS on 2025-12-13 and 2025-12-14). Therefore the earlier assumption that weekend rows might simply be harmless zero-volume placeholders is not supported by this artifact.

## Interpretation and guardrail

This finding is not yet proof that the bars are invalid. A UTC date label is not necessarily the exchange trading-session date, and special weekend sessions may exist. Do not silently drop, relabel, or merge these rows.

Before using D1 for strategy research:

1. Map each daily bar to the exchange-local session date using the provider's documented timestamp semantics.
2. Compare those dates against an authoritative MOEX trading calendar, including exceptional weekend sessions.
3. Investigate why weekend-labelled rows carry volume and whether the daily candle endpoint is returning a non-standard calendar aggregation.
4. Add regression tests for UTC-to-Moscow date boundaries and known official weekend sessions.
5. Keep the affected D1 series marked `CALENDAR_UNVERIFIED` until reconciled.

No strategy performance calculation or deposit comparison is justified by this audit. Raw prices are not total return. Finam dividend date remains a register-closure date, not an ex-date; corporate actions and fund distributions require separate verification. Deposit comparison remains `NOT_COMPARABLE`.

## Safety

Read-only artifact inspection only. No account, order, cancel, SL/TP, or trading endpoints were used. No secrets or paid services were added. The old `moex-edge-fast` repository was not accessed.
