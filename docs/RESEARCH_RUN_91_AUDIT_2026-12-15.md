# Autonomous research run #91 audit — 2026-12-15

## Provenance

- Workflow: [MOEX EDGE Autonomous Research (Read Only), run #91](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/49128054334)
- Main commit: `453dd5356619f2b052f8cd09639bb4a9cf7459af`
- Artifact: `moex-edge-research-report`, ID `16683908663`
- Artifact ZIP SHA-256: `f21a34b0ca9493c6cc4cdecbf3349afee786e14e54a4573bf437e2e04bad23e7`
- Report JSON SHA-256: `fae9432d7ff9104af763c8840cb4d0d3dc8f28ad68b8985ceedfad66c95e6c7b`
- Registry JSON SHA-256: `f92d672557ddc4eeb1eed5fa2b3974570e9ef3ccf7011f76804b62c6b178ca5d`
- Requested development history: 2023-11-20 through 2026-12-11; prospective holdout begins 2026-11-20 and was not used for selection.

## Workflow status versus research completeness

GitHub Actions job `research` completed with conclusion `success`. The job log explicitly says:

```text
Research complete: 2 analyzed, 42 errors
Research audit is INCOMPLETE with warnings
```

The workflow deliberately preserves report and registry artifacts and accepts exit code 3 when the independent audit has warning-only `INDEPENDENT_VALIDATION_INCOMPLETE`. Therefore the green workflow status means the diagnostic/reporting path completed, **not** that the 44-symbol research dataset or strategy tests completed successfully.

## Actual data coverage

- Universe requested: 44 symbols.
- TQBR history retrieved and analyzed: AFKS and CHMF only (2/44).
- History fetch errors: 42/44, all with the same error after three attempts: `<urlopen error timed out>`.
- AFKS: 780 daily history rows from 2023-11-20 to 2026-12-11.
- CHMF: one of the two analyzed tickers; its raw-session reconciliation reports one mismatched day.
- Independent validation: `INDEPENDENT_VALIDATION_INCOMPLETE`, 22 checks, 2 tickers analyzed, 8 walk-forward folds checked, 10 cost candidates checked, no validator errors, but warnings for the other 42 tickers and raw-session reconciliation.
- Strategy registry: 440 ticker/direction/strategy entries; PASS=0, REJECT=0, INSUFFICIENT_DATA=440; zero candidates eligible for the shadow scanner.
- Optional exit-policy experiment lab: `SKIPPED_NOT_REQUESTED`.

The report's source remains per-security MOEX ISS TQBR history. Do not substitute the separate Finam MTF fallback bars into this frozen research dataset.

## Interpretation and next safe action

The pinned CA bootstrap step succeeded in this run. The remaining 42 failures are request timeouts, not certificate-verification errors and not evidence that the instruments have no history. The available log confirms the final 2/44 result and the artifact confirms the same per-ticker timeout string. It does not identify a proven code defect or establish whether the timeouts were transient service/network behavior.

Next:
1. Preserve the 42 per-ticker failures and retry evidence; do not silently drop them or call the run a full-universe backtest.
2. Run a small read-only MOEX ISS history probe for a few previously failing symbols with bounded concurrency and conservative pacing, if the existing workflow supports it. Compare response time and page completeness.
3. Only if the timeout is reproducible under that controlled probe, implement a separately tested retry/timeout or request-pacing change. Do not weaken TLS, switch to HTTP, or silently replace TQBR history with another source.
4. Require the complete 44-symbol coverage gate and independent validation before interpreting strategy rankings. The current 440 registry rows are all insufficient data and none are scanner-eligible.

## Return-basis and safety gates

- No strategy is approved by this run.
- Raw prices are not total return.
- Finam dividend date is record-date information, not ex-date.
- Dividend ex-dates, splits, fund distributions and their historical coverage remain independently unverified.
- Deposit comparison remains `NOT_COMPARABLE`.
- Read-only public market-data endpoints only. No account, order, cancel, position, SL/TP or execution endpoints were used. No new secrets or paid services were added. The old `moex-edge-fast` repository was not accessed.
