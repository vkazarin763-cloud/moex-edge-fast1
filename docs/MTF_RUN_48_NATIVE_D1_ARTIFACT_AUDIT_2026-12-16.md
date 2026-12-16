# MTF run #48 artifact audit — 2026-12-16

## Provenance
- Repository: `vkazarin763-cloud/moex-edge-fast1`
- Workflow run: [#48](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/49687887257)
- Main SHA: `daed3af1a5671e44cecae6e06fac18a3df244256`
- Artifact: `moex-edge-multi-timeframe-candles`, ID `16949844603`
- Artifact ZIP SHA-256: `81c865431cb23c5b3fc9d95d444b50118f5797e17eb58de85b5515c125fed9c6`
- Candle JSON SHA-256: `de7834cda9274ffc400bfaa5f4484d89327036799f7dc4474090623b5c93c69b`
- Validation JSON SHA-256: `cfef0a02517c4ee82668b22442943a03c14d139a1ee49bc1bf0b0bd018149b22`
- Generated at: `2026-12-16T00:55:02.540562Z`

## Workflow evidence
The `collect` job completed successfully. The job log confirms:
- pinned Russian root CA downloaded and checked against the configured SHA-256;
- subject, expiry and CA constraint checks passed;
- Finam token presence check passed (the value was not printed);
- collection reported H1 Finam 44/44, 19,087 completed bars, 0 errors;
- collection reported D1 MOEX ISS TQBR history 44/44, 11,128 completed bars, 0 errors;
- `multi_timeframe_validation` reported PASS, 0 issues, 44 symbols;
- artifact upload completed.

## Independent artifact inspection
The ZIP was downloaded and unpacked. Both JSON files were parsed independently.

| Measure | H1 | D1 |
|---|---:|---:|
| Source | Finam | Native MOEX ISS TQBR history |
| Symbols with data | 44/44 | 44/44 |
| Completed bars | 19,087 | 11,128 |
| Bars per symbol | 430–434 | 249–253 |
| Duplicate timestamps | 0 | 0 |
| OHLC consistency violations | 0 | 0 |
| Zero-volume rows | 0 | 0 |
| UTC weekend-dated rows | 2,631 | 0 |
| Earliest timestamp | 2026-11-16 04:00Z | 2025-12-16 00:00Z |
| Latest timestamp | 2026-12-15 20:00Z | 2026-12-15 00:00Z |

Validation artifact: `status=PASS`, `symbol_count=44`, `issue_count=0`. All 44 symbols' latest closed D1 bars end at the 2025-12-15 session date, with the session end represented as 2026-12-15 21:00Z.

## Important interpretation
1. This run's D1 feed is native MOEX ISS TQBR history, not the older Finam D1 fallback. Its timestamps are date-only UTC-midnight labels and it contains no weekend-dated D1 rows.
2. The earlier 3,512 weekend-dated D1 rows came from a different historical artifact/provider path. This new artifact does not retroactively validate or invalidate those older rows; do not merge the two datasets or silently relabel them.
3. H1 contains 2,631 weekend UTC timestamps. These are intraday bars and must be evaluated against the relevant MOEX weekend session calendar in Europe/Moscow, not rejected using UTC weekday alone.
4. D1 coverage is approximately one year (249–253 observations per symbol), not multi-year history. It is suitable as a verified collection milestone, not yet sufficient evidence for long-horizon robustness or strategy profitability.
5. The validator's PASS establishes structural/timeframe checks encoded by the project; it does not establish total-return correctness, survivorship-free universe history, dividend/split adjustment, or strategy profitability.

## Research gates
- Keep the 44-symbol equity universe in data-quality review; do not promote strategy candidates based solely on this artifact.
- Obtain multi-year history using documented, bounded read-only requests and explicit pagination/window limits.
- Audit the H1 weekend bars against the official session calendar and preserve source/session labels.
- Fund research remains a separate next phase: verify the 19-fund universe, distributions, reinvestment rules, and instrument identity.
- Bonds, futures, and options remain separate asset-class research stages with their own data/valuation models.
- Deposit comparison stays `NOT_COMPARABLE`. Raw OHLC is not total return. Finam dividend date is record-date related, not ex-date; independently verify ex-dates, corporate actions, split ratios, fund distributions and reinvestment before any adjusted-return comparison.

## Safety
Read-only market-data research only. No account, order, or SL/TP endpoints were used. No broker orders were sent. No live-trading settings, secrets, or paid services were changed.
