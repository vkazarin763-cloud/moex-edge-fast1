## 2026-12-06 — Extend pinned MOEX CA to autonomous research
- The scheduled autonomous research workflow now installs the same fingerprint-pinned Russian Trusted Root CA as the manual historical workflow before calling the MOEX ISS client.
- Both workflows retain certificate verification and pass the CA bundle only to the MOEX ISS client. Await CI and a fresh read-only market-data run; no data-retrieval success is claimed yet.

## 2026-12-05 — MOEX ISS research TLS trust
- Added a research-only CA-bundle hook to `research_agent/moex_iss.py`; TLS verification remains enabled and the bundle is scoped to MOEX ISS.
- Added pinned Russian Trusted Root CA validation to the manual historical research workflow and switched it from a stale experimental checkout to `main`.
- Added a unit test for CA-bundle selection. Multi-year history is not yet validated; wait for PR #274 CI and a manual read-only batch before treating the TLS issue as resolved.

# Changelog MOEX EDGE

## 2026-12-03 — MOEX Agent V1 перевод на ручной запуск
- Удалено почасовое расписание `moex-agent-v1-paper.yml`; оставлен только `workflow_dispatch`.
- Причина: параллельный почасовой эксперимент дублировал нагрузку рядом с AI Virtual Agent и не был необходим для основного Options Scanner.
- В конфигурации эксперимента отключены Qwen и Telegram; указана локальная SQLite-база и публичные данные MOEX ISS. Однако upstream-команда запуска называется `live --once`; до проверки полного исходного кода upstream не запускать workflow даже вручную и не считать доказанным отсутствие брокерских вызовов.
- Другие расписания и торговые настройки не менялись; брокерские заявки не отправлялись.

## 2026-11-16
- **ИСПРАВЛЕН КРИТИЧЕСКИЙ БАГ в `ai_agent.py`:**
  - Устранен баг «путешествия во времени» (стопы проверялись на свечах, которые были ДО времени входа).
  - Устранен баг дублирования позиций (агент открывал по 3-4 сделки на один тикер после срабатывания стопа).
  - Время входа теперь фиксируется по часовой свече, а не по дневной (00:00).
  - Добавлен запрет на повторный вход в тикер в течение одного дня.
- Настроен внешний планировщик `cron-job.org` (HTTP POST, API GitHub, workflow_dispatch).
- Подтверждена работа Telegram-уведомлений (приходят отчеты о закрытии сделок).
- Добавлены файлы памяти проекта.

## 2026-11-15
- Аудит репозитория. Изменений кода нет.

## 2026-11-17 — AI Virtual Agent restored
- Исправлена область видимости `get_kelly_pct` в `ai_agent.py`: функция была недоступна из `main`, что вызывало `NameError` при обработке сигнала.
- Добавлены unit-тесты Kelly и GitHub Actions workflow для компиляции AI Agent/Trainer и тестирования функции.
- Не менялись AI Trainer, портфель, веса, торговые правила и расписание.

## 2026-11-17 — Finam Executor Telegram notifications
- Добавлена передача `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID` в окружение Finam Executor в почасовом и ручном GitHub Actions workflow.
- Режим `FINAM_DRY_RUN`, торговая логика и расписание не изменялись.

## 2026-11-17 — Finam Executor safety hardening (Draft PR)
- Добавлены client_order_id, сверка после неоднозначной отправки, ожидание терминального статуса и проверка фактических сделок.
- Защитные SL/TP рассчитываются по VWAP фактических исполнений и выставляются только на подтверждённое количество.
- Добавлены mock unit-тесты и CI workflow.
- Оба workflow передают `FINAM_DRY_RUN` из Actions Variable с default `true`; некорректное значение блокирует запуск.
- Реальные заявки не отправлялись; main и секреты не менялись.

## 2026-11-17 — AI handoff
- Добавлен `HANDOFF_FOR_NEXT_AI.md` с текущим состоянием MOEX EDGE и инструкциями безопасного продолжения.
- Документированы статусы PR, CI (10/10 mocked tests), ограничения реальной торговли и следующие проверки.

## 2026-11-17 — Finam Executor follow-up audit
- Проверены публичные REST/protobuf контракты Finam для заявок, сделок, параметров инструментов и SL/TP.
- Усилена проверка ответа PlaceSLTPOrder: HTTP 200 без подтверждённого order_id и sltp_order больше не считается успехом.
- Добавлено округление защитных цен по фактическому min_step/decimals или price_step инструмента.
- Добавлены unit-тесты для SL/TP подтверждения и ценовых шагов.
- Последний CI run, подтверждённый как успешный, относится к предыдущему SHA; результат CI для последнего кода пока не подтверждён.
- Реальные заявки не отправлялись; main, секреты и FINAM_DRY_RUN не менялись.

- CI follow-up: run 44141464912 успешно; Python compile и 14/14 unit-тестов прошли. Проверки mock-only, брокерские API-вызовы и реальные сделки не выполнялись.

## 2026-11-17 — Finam configuration and permissions audit
- Safety CI проверяет наличие Finam/Telegram secrets без печати значений; все четыре обязательных секрета обнаружены.
- Эффективный FINAM_DRY_RUN=safe, боевой режим не включён.
- Добавлена проверка account-specific разрешений LONG/SHORT перед отправкой заявки.
- CI run 44141866777: компиляция успешна, 16/16 unit-тестов пройдены. Реальные API-запросы и заявки не выполнялись.

## 2026-11-17 — read-only Finam audit and position limit
- Добавлен read-only аудит Finam: авторизация, GET счёта, торговые параметры и шаг цены для 44 тикеров.
- Последний успешный аудит: 44/44 лот/шаг цены, 44/44 LONG, 44/44 SHORT; 0 ошибок. Предыдущий проход кратковременно показывал 43/44 SHORT; проверка направления выполняется перед каждой заявкой.
- Добавлен жёсткий лимит MAX_OPEN_POSITIONS=10 и unit-тесты.
- Оставлен TEST_MODE_MIN_VOLUME=True (один минимальный лот).
- CI run 44143462329: compile success, 19/19 tests passed. Secrets present, effective FINAM_DRY_RUN=safe.
- Выполнялись только read-only API запросы; order endpoints не вызывались, реальные сделки не совершались.

- После успешного read-only аудита workflow переведён на ручной запуск (workflow_dispatch), чтобы не повторять массовые GET-запросы при каждом обновлении PR и не создавать лишнюю нагрузку на лимиты Finam.

## 2026-11-17 — fill reconciliation and SL/TP read-back
- Добавлен retry/polling истории сделок до точного совпадения с executed_quantity (10 попыток).
- Добавлен GetOrder read-back после SL/TP POST с проверкой активного статуса, отсутствия срабатывания, order_id, symbol, side, quantities и prices.
- Скрыты баланс и список открытых инструментов в workflow logs.
- CI run 44144452367: compile success, 24/24 tests passed; secrets present, FINAM_DRY_RUN=safe.
- Read-only Finam audit 44143080070 успешен; реальные заявки не отправлялись.

## 2026-11-17 — active order position-cap hardening
- Лимит MAX_OPEN_POSITIONS=10 теперь учитывает активные заявки вместе с открытыми позициями.
- Неизвестные статусы активных заявок резервируют слот; ошибка чтения списка заявок блокирует новые заявки.
- Добавлены unit-тесты. CI run 44156645285: compile success, 27/27 tests passed.
- Secrets присутствуют; FINAM_DRY_RUN=safe. Реальные заявки не отправлялись.

 
## 2026-11-17 — SL/TP ambiguity and signal-safety follow-up
- SL/TP заявки теперь получают собственный client_order_id; при timeout/5xx/408 выполняется сверка через GetOrders по client_order_id и GetOrder. Повторный POST не выполняется.
- Для SL/TP явно задаются SLTP_QTY_MEASURE_VALUE (количество в штуках), а не процент от позиции.
- Активная заявка без символа теперь блокирует новые отправки (fail closed).
- Любая непредвиденная ошибка после отправки рыночной заявки вызывает критическое Telegram-уведомление и останавливает обработку следующих сигналов.
- CI run 44157773263: compile success, 30/30 unit tests passed; все обязательные secrets present; FINAM_DRY_RUN=true.
- Отдельный аудит выявил незакрытые production-вопросы: нет подтверждённого демо-интеграционного теста полного цикла; нет автоматического безопасного восстановления/закрытия позиции при неподтверждённой защите; executor не хранит постоянный идентификатор уже обработанного сигнала, поэтому после закрытия позиции повторный вход по всё ещё активному CSV-сигналу не исключён.
- Реальные заявки не отправлялись; main, secrets и FINAM_DRY_RUN не менялись.

## 2026-11-17 — Finam signal idempotency follow-up
- Wired durable signal-state access into the scheduled scanner/executor workflow using the Actions runtime token and least-privilege contents-write permission.
- Serialized scheduled and manual executor workflows under one concurrency group.
- Recorded terminal no-fill order outcomes and reset per-row signal identifiers.
- Pending CI verification on the latest PR #5 head. No live workflow dispatch or broker order was performed.

## 2026-11-17 — CI syntax regression and correction
- CI run `44160110042` exposed a SyntaxError in `tests/test_finam_executor.py`: three line continuations contained two literal backslashes. Python compilation of production modules passed, but test discovery failed while importing the test module.
- Corrected the three continuations and added mocked tests for reading and writing the GitHub Contents API signal journal, including SHA-based updates and branch selection.
- Latest observed safety CI run: `44160419914`; dependency install and configuration-presence check passed, Python compile passed, unit tests were still running at last inspection. Do not report the latest suite as green until the run completes.
- Initialized `finam_signal_state.json` as an empty object on the PR branch.
- No real broker order or executor workflow dispatch was performed. Effective `FINAM_DRY_RUN=true`.

## 2026-11-17 — latest verified safety CI after signal journal fixes
- Safety CI run `44160419914` completed successfully on PR merge commit `78f3a81`, which includes branch commit `682493b470758e26e4eb63355770d7633dfe0be0`.
- Python compilation passed; `37 tests` ran and all passed (`OK`). This includes the mocked GitHub Contents API journal read/write tests.
- Configuration check confirmed `FINAM_API_SECRET`, `FINAM_ACCOUNT_ID`, `TELEGRAM_BOT_TOKEN`, and `TELEGRAM_CHAT_ID` are present (values masked); effective `FINAM_DRY_RUN=true`.
- Later commits after this run only update journals/handoff documentation; the executor code and test file tested by this run are unchanged.
- CI run details: https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/44160419914

## 2026-11-17 — Finam signal journal branch fix
- Fixed GitHub Actions branch selection by introducing `FINAM_STATE_BRANCH` instead of trying to override reserved `GITHUB_REF_NAME`.
- Both executor workflows now pass the explicit state branch. Added a unit test for branch override precedence.
- Isolated real GitHub Contents API read/write integration passed with the Actions token on a test branch; no Finam/broker calls.

## 2026-11-17 — final verified state after PR #8
- PR #5 Finam Executor hardening merged to main (merge commit `2e9379f7658958916c683bb507c9c8fe8ecc06f2`). It includes durable signal deduplication, reservation before order submission, fail-closed journal behavior, terminal zero-fill state recording, active-order position cap 10, fill reconciliation, SL/TP read-back, and shared workflow concurrency. Safety CI on the tested code revision: run `44160419914`, compile passed, 37/37 tests passed.
- PR #8 fixed the reserved Actions environment variable issue by using `FINAM_STATE_BRANCH`; merged to main (merge commit `579306da567aaa2733ffec98a4002306ae66d97b`). Both executor workflows pass the explicit branch. Safety CI run `44163272970`: compile passed, 38/38 tests passed.
- Actual GitHub Contents API integration passed in isolated test branch `test/finam-journal-validation`, run `44162894813`: reserve/read/update/read succeeded using Actions token with Contents:write. No Finam endpoint or broker order was used.
- PR #6 restored the read-only futures scanner workflow and was merged to main (merge commit `2337fda89ec7ab875444feaa240c67b2747121e`); validation run `44161381744` passed YAML structure and scanner compilation.
- PR #1 older executor draft is closed as superseded. PR #7 is validation-only and must not be merged. PR #2 and #3 remain Draft/open; preserve the AI Trainer experiment and avoid enabling a second scheduled Telegram notifier without checking duplication.
- Main workflows keep `FINAM_DRY_RUN` safe by default. Last verified effective value in CI: `true`. No real broker order was sent in this work.
- Live trading remains blocked: no demo-account end-to-end test is available; actual broker partial-fill/cancel/SLTP lifecycle is unverified; safe automatic recovery from unprotected exposure is not implemented. Do not set `FINAM_DRY_RUN=false` or dispatch live execution until these are independently resolved.

## 2026-11-18 — controlled live-test guardrails (PR pending)
- User confirmed no demo account is available and requested validation on the real Finam account. This is implemented as a controlled, manually dispatched mode rather than enabling the hourly schedule.
- Manual executor workflow now offers `DRY_RUN` (default) and `LIVE_ONE_MIN_LOT`. Live mode requires the repository variable `FINAM_DRY_RUN` to be exactly `false`, and first runs the read-only Finam account/instrument audit. Otherwise the job fails before executor start.
- Scheduled scanner+executor workflow is hard-pinned to `FINAM_DRY_RUN=true`, so enabling the manual live-test variable cannot accidentally turn every hourly/weekend schedule into live trading.
- Executor hard limit: at most one new broker-order POST per invocation. Attempt is counted before POST so ambiguous timeout cannot allow a second order in the same run.
- Existing `TEST_MODE_MIN_VOLUME=True` submits exactly one minimum trading lot, not one share. A minimum lot can still have substantial RUB value depending on the instrument; inspect instrument and notional before any live run.
- This is a guardrail, not proof of complete broker lifecycle safety. If SL/TP creation/read-back fails after a fill, current code alerts and halts; it does not automatically close exposure. Owner/operator must be available to inspect the account and intervene. Do not run unattended.
- PR branch `safety/manual-live-one-lot-gate-20261118`; pending CI and review. Until merged and a controlled manual workflow is explicitly selected, no live mode is enabled. Repository variable remains at last verified safe value `true`.

## 2026-11-18 — controlled manual live workflow merged
- PR #9 merged as `83eefa1aa40e340418e7f2672650fce8a2babbca`: explicit manual modes `DRY_RUN` (default) and `LIVE_ONE_MIN_LOT`; read-only Finam audit must pass first; live mode requires repo variable `FINAM_DRY_RUN=false`; scheduled MOEX scanner+executor is hard-pinned to `FINAM_DRY_RUN=true`; executor submits at most one new order POST per invocation. CI run `44225394589`: compile passed, 39/39 tests passed.
- PR #10 merged as `14bb119814e0a53773eb94168c388bec505ab97b`: manual workflow now runs `moex_edge_fast_33.py` to generate a fresh `moex_signals.csv` before calling executor; installs NumPy and uploads scanner output artifact. CI run `44225571966`: compile passed, 39/39 tests passed.
- Existing `TEST_MODE_MIN_VOLUME=True` means one full minimum trading lot (not one share); notional may be material and depends on instrument price and lot size.
- Latest CI confirmed `FINAM_DRY_RUN=safe` (true). No live order has been submitted. The manual live workflow has not been dispatched.
- Remaining live risk: if broker confirms a fill but SL/TP creation/read-back fails, executor alerts and halts; it does not automatically close exposure. Live runs must not be unattended; operator must be able to inspect account and manually intervene. This is not yet a fully self-recovering autonomous live system.
- Before first real run: owner deliberately changes repository variable `FINAM_DRY_RUN` to exact string `false`, then dispatches workflow `Finam Executor — controlled manual run` with mode `LIVE_ONE_MIN_LOT`. Do not change scheduled workflow; it remains pinned to dry-run.


## 2026-11-18 — zero-quantity Finam positions fix and validation
- User checked Finam manually and confirmed there are currently no open positions and no active orders (user-reported UI state; not independently queried from broker API in this session).
- Investigated why executor still logged 1 open instrument in DRY_RUN run `44238708231`. The previous code counted every `account_data["positions"]` record with a symbol, even if Finam's signed `quantity.value` was zero.
- PR #11 merged to main: https://github.com/vkazarin763-cloud/moex-edge-fast1/pull/11 ; squash merge commit `d8d87051d423013b2ca7d1c55cb677334a322760`.
- New helper `get_open_position_symbols(account_data)` counts only non-zero signed quantities. It fails closed on malformed position lists, missing symbols, or missing/invalid quantity. No strategy, signal rules, lot size, live-mode settings, or order submission behavior was changed.
- Added four tests: zero-quantity records ignored; empty positions list; missing quantity rejected; malformed positions response rejected.
- GitHub Actions run `44240882740` completed SUCCESS: Python compilation passed; all 43 unit tests passed. Relevant new tests all passed.
- Main branch file `finam_executor.py` verified to contain the merged helper and use it in `main()`.
- Next mandatory step: manually dispatch `Finam Executor — controlled manual run` in `DRY_RUN` mode only. Check fresh scanner output and confirm executor logs `Открытых позиций: 0/10` (or exact zero count) and no false occupied-symbol skip. Do not dispatch LIVE until this dry-run is reviewed and the actual broker state is independently reconciled.
- Important state distinction: the user previously set repository variable `FINAM_DRY_RUN=false` for a manual live test; one prior run `44234763883` confirmed it was false, but submitted no order because there were no confirmed signals. The scheduled workflow is hard-pinned to dry-run. Do not infer the current repository variable value without a fresh safe check.
- Previous manual run `44238708231` was DRY_RUN, audit succeeded, but executor logged 1 open position; it prepared DOMRF without submitting and skipped T because a position was already counted. That run predates PR #11.
- No new broker order was submitted by PR #11, its CI, or the merge. The next run must remain DRY_RUN.


## 2026-11-18 — controlled live-trial request; latest DRY_RUN checkpoint

- User asked to record the latest result and proceed with a real-mode trial for one day. This is an explicit request for live trading, but it does not mean a live workflow has already been dispatched or that any order has been submitted.
- Latest verified workflow run: `44253089210`, completed SUCCESS on main at commit `60f30705bacfe81fcbc990aa4cc41e8d3027e38a`.
- Read-only Finam preflight passed: authentication/account read OK; valid lot and tick metadata 44/44; LONG/SHORT permissions 44/44; no instrument audit errors; no blocked tickers.
- Fresh scanner signals: DOMRF LONG (Donchian55), H1 confirmed; T LONG (Keltner), H1 confirmed.
- Executor reported 0 open positions out of 10. Environment explicitly had `FINAM_DRY_RUN=true`; both signals were prepared in dry-run only; no broker order endpoint was called and no order was submitted.
- Executor reported `trade_lot_size=1` and prepared quantity 1 share for both DOMRF and T. Scanner printed risk-sized quantities of 1 DOMRF and 11 T. This is a sizing-source mismatch that must remain visible in trial review; do not interpret scanner quantity as the executor's live quantity. Scanner/executor SL/TP for T also differed slightly due to rounding.
- Artifact `manual-moex-signals` uploaded for 7 days: run artifact ID `14404369409`.
- Live-trial guardrails remain: manual workflow choice must be explicitly `LIVE_ONE_MIN_LOT`; read-only audit must pass; at most one new order per workflow run; minimum full exchange lot; maximum 10 open positions; scheduled scanner workflow remains hard-pinned to DRY_RUN. A single manual workflow dispatch is not a continuous all-day service; further executions require separate manual dispatches unless a separately reviewed schedule is configured.
- No live dispatch was performed by the assistant. The current repository variable `FINAM_DRY_RUN` was not re-read in this checkpoint; the successful run above explicitly used true.
- Before each live dispatch, independently verify Finam has no unexpected open positions/orders and confirm the instrument's actual minimum lot and available funds. If any order outcome is ambiguous or protection (SL/TP) is not confirmed, stop further runs and reconcile in Finam manually. Never blindly retry an ambiguous order.


## 2026-11-21 — MTF data artifact and AI handoff
- Verified successful multi-timeframe workflow run 44861047844 (artifact 14690518588) on main commit a65eeaf3800be1b56deaaa36258a5369fce33cf2.
- Artifact contains 787,929 completed bars across 13 frames and 44/44 symbols; validator PASS with zero issues. Independent OHLCV, chronology, duplicate, snapshot and as-of checks also passed.
- Full provenance, frame counts, exclusions, checksum, frozen methodology, safety boundaries and next steps recorded in HANDOFF_FOR_NEXT_AI.md and docs/MULTITIMEFRAME_DATASET_2026-11-21.md.


## 2026-11-21 — D1/H1 scanner prototype (PR #74)
- Added read-only D1/H1 latest-signal scanner, explicit no-lookahead test and artifact-driven Actions workflow. H1 alignment is informational only; await both CI checks on exact PR head.

## 2026-11-21 — scanner merged
- PR #74 merged at d004f0fd7600749dd7613bd549f7d62b97aadb58. Existing data artifact can be scanned via manual workflow dispatch using source_run_id 44861047844; future collection runs auto-trigger scanning.


## 2026-11-21 — Finam mode safety observation
- Safety CI run 44864354084 reported derived `FINAM_DRY_RUN=live`. No order was sent. Scheduled and standard manual executor workflows hardcode DRY_RUN; two separate manual workflows remain live-capable behind explicit confirmations. Recorded in handoff; no configuration was changed.


## 2026-11-30 — подтверждение корпоративных событий и план по классам активов
- Actions run `46236184524` завершился успешно: 56/56 dividend requests и 41/41 split requests OK; 206 дивидендных строк, 7 сырых split rows, 6 уникальных сплитов после удаления одного точного дубля TRNFP; 0 событий без даты.
- Квалифицированы 41 акция и 15 фондов; недостаточная недельная история у 3 акций и 4 фондов. В 15 qualified funds Finam dividend endpoint вернул 0 событий; это не доказывает полную историческую полноту выплат.
- Все 2 184 сравнения с депозитом сохранены как `NOT_COMPARABLE`; ценовая корректировка не выполняется.
- PR #253 оказался не объединяемым без синхронизации с актуальным main (54 commits ahead / 76 behind). Создана чистая ветка от main; в сборщик добавлены проверки дедупликации и безопасной фильтрации событий.
- Добавлена дорожная карта отдельных исследовательских этапов для облигаций, фьючерсов и опционов. Реальная торговля и брокерские заявки запрещены.


## 2026-11-30 — повторный read-only batch и актуализация исследовательского контекста
- PR #255 run `46365860599` завершился успешно: все 6 workflow checks passed; weekly research artifact загружен и проверен.
- Свежий артефакт: 41 акция + 15 фондов квалифицированы; 3 акции + 4 фонда имеют недостаточную историю; исключена 61 неполная недельная свеча.
- Corporate actions: 56/56 dividend requests OK, 41/41 split requests OK; 207 dividend rows, 7 raw split rows, 6 unique splits, 1 exact TRNFP duplicate removed, 0 undated rows. Добавлена одна запись CNRU от 2026-11-30 (RUB 33.00); она не трактуется как ex-date.
- 2,184 deposit comparisons остаются `NOT_COMPARABLE`; ни одна цена не корректировалась. Фондовые SMA Trend 10w fold medians на 0.25% one-way cost: +1.61%, +17.23%, +4.37% (третий fold — 11 фондов); это raw-price diagnostics only.
- Уточнены ограничения исследования и архивные live-инструкции в handoff-документации. Реальная торговля, account/order endpoints и брокерские заявки запрещены.


## 2026-11-30 — проверка свежего корпоративного и стратегического пакета PR #255
- Actions run 46369840487 (run #61) завершился success; все 7 check runs PR #255 завершились success. Артефакт ID 15353224978 проверен локально, SHA-256 `25c23114c1a2080eeaec87d4cb67fe0b7d278ecaa5ab5c00b9e54e86ae27229b`.
- Universe: 41/44 equities и 15/19 funds квалифицированы; 7 инструментов не набрали 200 недельных баров; исключено 63 неполные недельные свечи.
- Corporate actions: 56/56 dividend queries и 41/41 split queries OK; 207 dividend rows, 7 raw splits, 6 unique splits после удаления одного точного дубля TRNFP; все 6 split records имеют CONVTYPE_UNKNOWN.
- 2,184 trailing-metric rows, 6,357 walk-forward rows; все 2,184 deposit comparisons остаются NOT_COMPARABLE. При 0.25% one-way cost SMA Trend 10w по фондам: trailing median CAGR +10.05%; fold medians +1.61%, +17.23%, +4.37% (в третьем fold 11 фондов). Только raw-price diagnostics.
- Подробный разбор, coverage и ограничения: `research_agent/WEEKLY_RESEARCH_2026-11-30.md`. Никакие цены не корректировались, торговые и executor workflow не запускались этим исследованием.

## 2026-12-03 — очистка автоматических Actions и соблюдение research-only режима
- Отключено расписание legacy `MOEX EDGE FAST (Hourly Trading)`; job дополнительно заблокирован условием `if: false`, поскольку workflow вызывает `finam_executor.py` и Finam account/order контур. Live-флаги и секреты не менялись.
- Приостановлены автоматические расписания двух futures-сканеров (`futures-scan.yml` и `moex-futures-simple-signals.yml`): фьючерсы остаются отложенными. Ручной read-only запуск сохранён.
- Отключены автоматические и push-триггеры `moex-fund-weekly-paper.yml`; его job заблокирован, поскольку сценарий запрашивает account-scoped Finam permissions, что не соответствует текущей read-only директиве.
- Удалён push-триггер у экспериментального `moex-agent-v1-paper.yml`, чтобы каждый коммит в main не запускал отдельный paper-cycle; плановый paper-запуск и ручной запуск сохранены.
- Оставлены активными необходимые paper/research-процессы и мониторинг PR. Реальные брокерские заявки не отправлялись. Все изменения — только конфигурация GitHub Actions.


## 2026-12-04 — MOEX ISS quote TLS resilience
- External-signal quote retrieval now uses the current certifi CA bundle explicitly and retries transient SSL handshake failures up to three attempts with short backoff.
- TLS certificate verification remains enabled; no insecure verify=False fallback was added.
- External signal workflow upgrades requests and certifi before running. Added a mocked regression test for retry behavior; no broker/account endpoints or real orders are involved.


## 2026-12-04 — MOEX ISS system CA fallback
- After the observed CERTIFICATE_VERIFY_FAILED response, quote retrieval now tries the OS-provided CA bundle as a second verified trust store after certifi.
- Certificate verification remains enabled for both bundles; persistent TLS errors still fail closed.
- Added a mocked regression test for the system CA fallback.


## 2026-12-04 — Finam read-only quote fallback
- When MOEX ISS fails TLS certificate validation, external-signal verification now falls back to Finam Trade API LastQuote using FINAM_API_SECRET.
- The fallback uses only the session-auth and latest-quote endpoints; no account, order, or execution endpoints are called. Quote provenance is retained in paper-trade records.
- Added a mocked test for the fallback path.


## 2026-12-04 — MOEX ISS official Russian NCA CA bundle
- External-signal workflow now downloads the official Russian Trusted Root CA and issuing CA over normally verified HTTPS, checks their names and validates the issuing certificate chain before use.
- MOEX ISS quote requests prefer the combined official NCA + certifi + system CA bundle, with existing verified fallbacks and read-only Finam quote fallback retained.
- Added a mocked regression test confirming the configured official bundle is preferred. TLS verification is never disabled; no broker account or order endpoints are called.
