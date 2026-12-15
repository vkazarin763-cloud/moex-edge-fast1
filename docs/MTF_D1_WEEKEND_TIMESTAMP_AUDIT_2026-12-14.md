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

**Observed:** 3,512 D1 rows have Saturday/Sunday UTC timestamp labels. These rows can carry non-zero volume (for example AFKS on 2025-12-13 and 2025-12-14).

## Official-calendar context

Weekend labels are not, by themselves, evidence of bad data. MOEX's official materials state that weekend trading on the equity market began on 1 March 2025. MOEX also published a 2026 weekend-session schedule: most weekends were scheduled, with explicit exceptions; weekend sessions run 09:50–19:00 Moscow time and form part of the following trading day.

References:
- [MOEX: weekend trading schedule for 2026](https://www.moex.com/n95564?nt=106)
- [MOEX: 2026 trading schedule update](https://www.moex.com/n103931?nt=112)
- [MOEX annual report: weekend trading launched on the Equity Market on 1 March 2025](https://www.moex.com/media/gosa-docx/en/04-mosbirzha-ar2025-eng.pdf#page=15)

Therefore the correct question is not “are weekend bars invalid?” but “does each Finam D1 bar's timestamp identify the calendar date of the trading session, the following exchange trading day, or a provider aggregation boundary?” The examples from December 2025 fall after the launch of weekend equity sessions, so they cannot be rejected merely by weekday.

## Required reconciliation before strategy use

1. Confirm Finam's documented daily-bar timestamp convention and map it to the MOEX trading-day/session date.
2. Compare each weekend-labelled bar with the official MOEX equity-market weekend calendar for the relevant year, including exceptions and changes.
3. Check whether weekend sessions are represented as separate D1 bars or incorporated into the following trading day. Do not infer this from OHLCV alone.
4. Add regression tests for UTC-to-Moscow boundaries, additional weekend sessions, and dates explicitly closed by MOEX.
5. Keep the affected D1 series marked `CALENDAR_UNVERIFIED` until the mapping is demonstrated.

Do not silently drop, relabel, or merge rows. The current structural validation (`PASS`) does not establish calendar correctness.

No strategy performance calculation or deposit comparison is justified by this audit. Raw prices are not total return. Finam dividend date remains a register-closure date, not an ex-date; corporate actions and fund distributions require separate verification. Deposit comparison remains `NOT_COMPARABLE`.

## Safety

Read-only artifact inspection only. No account, order, cancel, SL/TP, or trading endpoints were used. No secrets or paid services were added. The old `moex-edge-fast` repository was not accessed.
