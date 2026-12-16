# MOEX EDGE — контекст проекта

## Актуальное состояние Actions — 2026-12-03
- Репозиторий работает в режиме research-only; автоматический legacy workflow `moex-edge-fast.yml` отключён: расписание удалено, job заблокирован `if: false`. Не запускать его и не снимать блокировку.
- Автоматические futures workflows `futures-scan.yml` и `moex-futures-simple-signals.yml` приостановлены, поскольку фьючерсы отложены; ручной запуск read-only сканеров сохранён.
- `moex-fund-weekly-paper.yml` заблокирован: он обращается к account-scoped Finam permissions. Не снимать блокировку без изменения read-only политики.
- `moex-agent-v1-paper.yml` переведён на ручной запуск: расписание удалено, push-триггера нет. Workflow не запускать даже вручную до проверки полного исходного кода upstream: команда `live --once` требует отдельной проверки на отсутствие брокерских вызовов.
- Сохранены: AI Virtual Agent (виртуальный режим), External Signals AI Review and Paper Trader (paper-only), Simple MOEX Options Signals (read-only), Research PR Watch, Price Forecast collector, Multi-Timeframe candles, Autonomous Research, Corporate Action Audit и weekly paper research, если они не используют брокерские account/order endpoints.
- Последние изменения workflow проверены повторным чтением файлов из main. Эти изменения не являются доказательством прибыльности стратегий и не затрагивают Finam live-флаги или секреты.


## Актуальные ограничения и состояние исследования — 2026-11-30 (после Actions run 46369840487)

- **Только read-only research.** Не запускать live-workflow или executor, не менять DRY_RUN/LIVE, не отправлять брокерские заявки и не вызывать account/order/SLTP endpoints. Допустимы только разрешённые read-only market-data и research endpoints. Этот запрет имеет приоритет над всеми историческими разделами ниже.
- Работать только в `vkazarin763-cloud/moex-edge-fast1`; старый `moex-edge-fast` не изменять. Не создавать новые секреты и не подключать платные сервисы.
- Последний проверенный пакет: [Actions run 46369840487](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/46369840487), run #61, завершился `success` 2026-11-30. Head SHA: `cf6202aa476c21817a22f5cddc8de514d86b4437`. Артефакт `weekly-strategy-research`, ID `15353224978`; SHA-256 ZIP: `25c23114c1a2080eeaec87d4cb67fe0b7d278ecaa5ab5c00b9e54e86ae27229b`. Все 7 check runs PR #255 завершились `success`.
- Universe: 44 акции и 19 фондов. Квалифицированы 41 акция и 15 фондов (не менее 200 проверенных недельных баров); недостаточная история: DOMRF (54), SVCB (155), UGLD (157), AMNR (150), AMNY (127), BCSD (123), SBCB (167). Последняя завершённая неделя — 2026-11-23. Исключено 63 неполные недельные свечи — по одной для каждого из 63 инструментов.
- Корпоративные действия: 56/56 dividend queries и 41/41 equity split queries вернули `OK`; 207 dividend rows, 0 дублей и 0 недатированных; 7 raw split rows, 6 уникальных событий, 1 точный дубль TRNFP удалён, 0 недатированных. У всех 6 уникальных split events поле `convertation_type=CONVTYPE_UNKNOWN`; коэффициенты требуют независимой сверки, ценовая корректировка запрещена.
- Finam dividend `date` — дата закрытия реестра, а не ex-date/последний день покупки. Не использовать её напрямую для корректировки цен. У 15 квалифицированных фондов Finam feed вернул 0 dividend events; снимок Банка России на 2026-09-30 указывает отсутствие права на денежные выплаты пайщикам у 19/19 сопоставленных фондов, но это не доказывает неизменность правил на всём историческом периоде.
- Исследовательский артефакт содержит 2 184 trailing-metric rows и 6 357 walk-forward rows. Проверены 13 фиксированных стратегий при условных one-way costs 0.10%, 0.25%, 0.50%. При 0.25% cost медианный trailing raw-price CAGR фондов: SMA Trend 10w +10.05%, SMA Trend +6.93%, Momentum 13w +6.02%, Buy & Hold -1.94%. Для SMA Trend 10w медианы по трём walk-forward folds: +1.61% (15 фондов), +17.23% (15), +4.37% (11). Это только сырой ценовой screen, не total return и не доказательство торгового преимущества.
- Walk-forward coverage: акции 41/41/40 по folds, фонды 15/15/11. Четыре фонда (AKMM, EQMX, GOLD, LQDT) и X5 имеют только два folds. Окна последовательны внутри каждого инструмента, но календарные даты отличаются между инструментами; агрегированные fold medians не являются синхронизированным портфельным тестом.
- Все 2 184 сравнения с депозитом имеют статус `NOT_COMPARABLE`. Ставка 12.85% из снимка Банка России 2026-11-27 — только текущий ориентир, не историческая matched-rate series. Не сравнивать её напрямую с пятилетними/годовыми raw-price CAGR.
- PR #255 [переносит проверенный audit на актуальную основу](https://github.com/vkazarin763-cloud/moex-edge-fast1/pull/255). Все 7 check runs и batch artifact проверены. Сравнение ветки с main: 29 commits ahead, 1 behind; GitHub сообщает mergeable=true. PR #253 остаётся устаревшим и mergeable=false; не использовать его как основу.
- Отдельный workflow `MOEX EDGE FAST (Hourly Trading)` не является частью research batch. При проверке 2026-11-30 run `46370565663` уже выполнялся по `workflow_dispatch`; YAML жёстко задаёт `FINAM_DRY_RUN=true` и `FINAM_LIVE_TRADING_ENABLED=false`, поэтому рыночная заявка не отправляется. Однако workflow вызывает `finam_executor.py`, который читает account и active-orders endpoints; не запускать этот workflow в исследовательской работе и не считать его результат исследовательскими данными.
- Очередность: завершить корректный return basis акций/фондов; затем отдельные этапы облигаций, фьючерсов и опционов по `research_agent/ASSET_CLASS_ROADMAP.md`. До независимой сверки ex-date, split ratios, fund rules и исторических ставок не корректировать OHLCV и не менять `NOT_COMPARABLE`.

Исторический снимок: 2026-11-16. Все записи ниже о live-исполнении, настройке реальных заявок и запуске executor являются архивом и не действуют при текущей research-only директиве.

## 1. Что это
- **Исторический контур акций (не запускать в рамках исследования):** `moex_edge_fast_33.py` → `finam_executor.py` ранее поддерживал отправку реальных заявок через Finam. Текущая директива запрещает запуск этого контура и любые брокерские заявки.
- **Виртуальный контур:** `ai_agent.py` (виртуальные сделки) + `ai_trainer.py` (веса стратегий). 
  Состояние: `ai_portfolio.json`, `ai_weights.json`. Реальных заявок не шлют.
- **Исторический контур фьючерсов (не запускать):** `futures_scanner.py` → `futures_executor.py` ранее мог отправлять BUY. В текущем проекте разрешено только отдельное read-only исследование контрактов.
- **Бэктесты:** ручные workflow (`backtest-*.yml`).

## 2. Текущее состояние (на 2026-11-16)
- **Планировщик:** Работает через внешний сервис `cron-job.org` (каждый час). Родной `schedule` в GitHub оставлен как резервный.
- **AI Agent:** Бот исправлен (защита от дублей + корректное время входа). Кэш: ~133 220 ₽. 6 открытых позиций. 
  Статистика: 6 закрытых сделок (0% Win Rate, -2205 ₽ — это хвост старого бага с ALRS, когда стопы срабатывали мгновенно). Новые сделки будут чистыми.
- **AI Trainer:** Прогон 16.11 показал топ-веса у Donchian20, ATR, Donchian55. 
- **Сканер акций:** Работает. Telegram-уведомления подтверждены.

## 3. Что сделано (последние решения)
- 2026-11-15: Аудит репозитория без изменений кода.
- 2026-11-16: Прогон ai_trainer, веса обновлены.
- 2026-11-16: Подключен внешний планировщик `cron-job.org` через API. Решена проблема пропусков запусков.
- 2026-11-16: Заведена внешняя память проекта (эти файлы).

## 4. Что в работе / следующие шаги
- Собираем статистику. Правила виртуального трейдера не менять до конца месячного окна.
- Наблюдать стабильность весов EMA20/50 и Morning_Star от прогона к прогону (риск шума на малых выборках).
- Сравнить фактические результаты реальных сделок с методикой trainer.
- Проверить завтра стабильность почасовых запусков от cron-job.org.
- **Архитектурное обновление (запланировано):** Переход с фиксированного TP 5% на `PARTIAL` (50% на +3%, остаток по ATR-трейлингу). Внедрение трейлинг-стопа на базе ATR (2.0). Отказ от фильтра Multi-входа.
- **Архитектурное обновление (ЗАПЛАНИРОВАНО, доказано бэктестом):**
  - Внедрить фильтр EMA200 для входа (запрет лонгов ниже EMA200, шортов выше).
  - Изменить логику выхода на `Partial_5.0`: 50% фиксируем при достижении +5%, переводим стоп в БУ, а остаток ведем по трейлинг-стопу 2.0 ATR.

## 5. Известные проблемы (не менять без ## 5. Известные проблемы (не менять без согласования)
- **Порог приоритета 7** в сканере: реально стреляют только Keltner, ATR, Donchian55, Donchian20.
- **Расхождение методик выхода:** trainer показывает PF 20 у ATR, что несовместимо с TP 5% / SL 3% в `finam_executor.py`.
- **Нет проверки закрытости D1/H1** в боевом сканере (требует аудита кода).
- **`futures-scan.yml` сломан** (Python-код вместо YAML). На боевой контур не влияет.
- ~~**AI Agent: баг с дублями**~~ (ИСПРАВЛЕНО 16.11.2026).

## 6. Правила безопасности
- **Устаревшее решение от 2026-11-16, отменённое текущей директивой:** прежний план реального исполнения в `moex-edge-fast.yml` и `futures-trade.yml` больше не действует. Не запускать эти workflow и не отправлять заявки.
- Секреты (`FINAM_API_SECRET`, `FINAM_ACCOUNT_ID`, `TELEGRAM_*`) не присылать в чат и не коммитить.
- Репозиторий публичный — проверять, что секреты не попали в код/логи.
- **GitHub Personal Access Token (PAT) для cron-job.org истекает в феврале 2027.** 
  За 2 недели до этого создать новый и обновить в cron-job.org, иначе запуски прекратятся.

## 7. AI Virtual Agent — исправление 2026-11-17
- Исправлено непосредственно в `main`: `get_kelly_pct()` находилась внутри `sigs()` после `return out`, поэтому глобального имени функции не существовало. При появлении подходящего сигнала `main()` доходил до вызова и завершался `NameError: name 'get_kelly_pct' is not defined`.
- Функция вынесена на уровень модуля; формула, пороги и размер доли не менялись.
- Добавлены `tests/test_ai_agent.py` и workflow `.github/workflows/ai-virtual-agent-tests.yml`: компиляция `ai_agent.py`/`ai_trainer.py` и три unit-теста Kelly.
- Состояние `ai_portfolio.json`, `ai_weights.json`, алгоритм `ai_trainer.py`, расписание AI Agent и торговые правила не менялись.
- Исправление опубликовано в `main`. Проверка CI ожидается; реальный ручной запуск агента не выполнялся в рамках исправления.

## 8. Finam Executor Telegram notifications — 2026-11-17
- В отдельной feature-ветке подготовлено подключение `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID` к шагу Finam Executor в обоих workflow: почасовом `moex-edge-fast.yml` и ручном `finam-executor.yml`.
- Изменение ограничено передачей GitHub Actions secrets в окружение executor; торговая логика, `FINAM_DRY_RUN`, сканер, расписание и параметры ордеров не менялись.
- Перед включением требуется проверить, что GitHub Actions secrets заведены под точными именами `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID`. Значения секретов не читаются и не выводятся.
- Подключение в `main` активируется только после проверки PR. При `FINAM_DRY_RUN=true` уведомления о фактическом исполнении не появятся, поскольку реальные заявки не отправляются.

## 9. Finam Executor hardening — PR in progress (2026-11-17)
- В отдельной ветке `fix/finam-executor-hardening-20261117` подготовлена защита отправки и сверки исполнения: `client_order_id`, запрет слепого повтора после неоднозначного POST, ожидание конечного статуса, отмена/сверка остатка, расчёт фактического VWAP по сделкам и SL/TP только на подтверждённое исполненное количество.
- В оба workflow добавлена передача `FINAM_DRY_RUN` из Actions Variable `vars.FINAM_DRY_RUN` с безопасным значением по умолчанию `true`. Некорректное значение теперь останавливает программу, а не включает реальную торговлю.
- Добавлены изолированные mock unit-тесты и workflow проверки. Проверки не используют Finam API и не отправляют брокерские заявки.
- **Архивная инструкция, отменена:** не устанавливать `FINAM_DRY_RUN=false`, не менять `FINAM_LIVE_TRADING_ENABLED` и не выбирать режим `LIVE_ONE_MIN_LOT`. Текущая research-only директива запрещает live независимо от прежних gate-проверок.
- PR Draft; main не изменён. Не запускать реальные заявки до проверки CI, ручной сверки Finam API схем и проверки наличия/корректности секретов.

## 10. Передача проекта другой ИИ (2026-11-17)
- Создан `HANDOFF_FOR_NEXT_AI.md` в ветке `fix/finam-executor-hardening-20261117`; документ содержит карту репозитория, состояние PR, проверенные CI, границы безопасности и следующие шаги.
- В документе зафиксировано: PR #5 Draft/open, не объединён; последний CI успешен, 10/10 mock unit-тестов; реальные заявки не отправлялись; `FINAM_DRY_RUN` не переключался в false.
- Зафиксировано требование не запускать реальную торговлю до аудита Finam API, настроек Actions и защитных сценариев.

## 11. Повторный аудит Finam Executor (2026-11-17)
- В официальных контрактах Finam подтверждены поля `client_order_id` (до 20 символов), `AccountTrade.order_id/price/size`, а также методы GetOrders/GetOrder/CancelOrder/Trades/PlaceSLTPOrder.
- Найдено и исправлено: HTTP 200 от PlaceSLTPOrder ранее считался доказательством защиты без разбора ответа. Теперь проверяются order_id, объект sltp_order, отсутствие статуса отказа и совпадение подтверждённых количеств/цен SL и TP.
- Найдено и исправлено: цены SL/TP округлялись фиксированно до 2 знаков. Теперь используется GetAsset (decimals/min_step/price_step) с округлением в безопасную сторону для LONG/SHORT; отсутствие шага цены блокирует заявку.
- Добавлены тесты на ответы SL/TP и фиксированный/ценозависимый шаг цены.
- Последний коммит кода/тестов: c30cdd9ae5c1b99f6a0bd5130c1cd7d9f9aa9555. CI для этого коммита ещё не подтверждён; предыдущий run 44140543355 успешен на более раннем SHA 6e30a80733f8bfa463aac62974946ab1ed4a3cda.
- PR #5 остаётся Draft/open; main не изменён. FINAM_DRY_RUN не переключался, секреты не читались/не менялись, брокерские запросы и реальные заявки не отправлялись.

- Повторный CI для изменений в executor, тестах и журналах завершился успешно: run 44141464912, компиляция прошла, 14/14 тестов — OK (commit a19e63308cef5dec7345abcc87abd73e87380663). Последующее обновление handoff фиксирует этот результат; CI должен быть повторно проверен на новом HEAD после финальной записи.

- В safety CI добавлена проверка только наличия runtime secrets (значения не печатаются). Run 44141866777 подтвердил наличие FINAM_API_SECRET, FINAM_ACCOUNT_ID, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID; эффективный FINAM_DRY_RUN=safe.
- Перед заявкой добавлена проверка разрешения направления по Finam GetAssetParams: LONG требует AVAILABLE; SHORT — AVAILABLE или AVAILABLE_STRATEGY. HTB/запрещённые статусы блокируются.
- Актуальный CI run 44141866777: compile success, 16/16 unit tests OK. Проверка конфигурации не обращалась к брокеру и не читала счёт.

## 12. Read-only Finam integration and position cap (2026-11-17)
- Выполнен read-only аудит через реальные Finam API credentials: авторизация и GET счёта успешны; 44/44 инструментов имеют корректные параметры лота и шага цены; последняя проверка подтвердила LONG 44/44 и SHORT 44/44, 0 неторгуемых инструментов, 0 ошибок (run 44143080070). Ранее один проход показал SHORT 43/44; разрешения проверяются непосредственно перед каждой заявкой.
- Аудит использовал только POST /v1/sessions и GET endpoints аккаунта/инструментов; order endpoints не вызывались, реальные заявки не отправлялись.
- В executor добавлен жёсткий MAX_OPEN_POSITIONS=10, учитывающий symbols из позиций Finam, включая теоретическую экспозицию активных заявок. При 10 позициях новые инструменты пропускаются.
- TEST_MODE_MIN_VOLUME=True сохранён: eventual live заявки ограничены одним минимальным лотом инструмента.
- CI run 44143462329: compile success, 19/19 unit tests OK. Четыре secrets присутствуют; FINAM_DRY_RUN=safe.
- PR #5 остаётся Draft/open, main не изменён, боевой режим не включён.

## 13. Финальная проверка исполнения/защиты (2026-11-17)
- Trade history после terminal order state теперь сверяется повторно до 10 раз, пока количество сделок не совпадёт с executed_quantity; несовпадение или превышение блокирует SL/TP и вызывает critical alert.
- После POST SL/TP executor выполняет GET GetOrder read-back: проверяет активный статус, отсутствие triggered_order_id, совпадение order_id, symbol, exit side, SL/TP quantity и prices. Отказ/неизвестный статус/несовпадение останавливает следующие сигналы.
- Баланс, список открытых инструментов и сектора больше не выводятся в workflow logs; логируются только количества.
- Latest CI run 44144452367: compile success, 24/24 unit tests OK; secrets present; FINAM_DRY_RUN=safe.
- Read-only audit 44143080070: 44/44 лот/шаг цены, 44/44 LONG и 44/44 SHORT; order endpoints не вызывались.
- Реальные заявки и SL/TP не отправлялись. Фактический жизненный цикл SL/TP на реальном/демо ордере остаётся не проверен; PR #5 Draft/open, main не изменён.

- Дополнительно исправлен лимит позиций: теперь перед запуском объединяются символы реальных позиций и активных заявок из GET /orders; активные и неизвестные статусы резервируют слот; при ошибке чтения списка заявок новые сделки не отправляются. MAX_OPEN_POSITIONS=10.
- CI для commit 011d9a98a4f25b12bef5e179ac88d01471d4f2e8: run 44156645285, compile + 27/27 unit tests passed. Секреты присутствуют, FINAM_DRY_RUN=safe.
- Finam docs подтвердили GetOrders/GetOrder и длину client_order_id до 20 символов; не документируют idempotency guarantee, поэтому код только ищет заявку по id и не повторяет POST.
- Live всё ещё не включён; нужны sandbox integration tests по partial fills, cancel race, SL/TP lifecycle и orphan exposure.

 
## Finam Executor — follow-up audit (2026-11-17)
- PR #5 branch head: `bf7ed4f110f1a25551cef1d471ef5ade08d8ee0a`; latest safety CI run `44157773263` completed successfully.
- Latest CI: Python compile passed; 30/30 unit tests passed; required Finam/Telegram secrets present (values masked); effective `FINAM_DRY_RUN=true`.
- Added SL/TP client_order_id and read-only reconciliation on timeout/5xx/408; no blind retry. SL/TP volume units explicitly set to `SLTP_QTY_MEASURE_VALUE`.
- Active order without a resolvable symbol now fails closed. Unexpected exceptions after market-order submission are escalated through the critical alert path.
- Official Finam docs confirm `SLTP_QTY_MEASURE_VALUE` means shares, `SLTP_QTY_MEASURE_PERCENT` means a percentage of position; GetAsset price-dependent tick selection uses `step` below threshold and `step_from_threshold` at/above threshold.
- Remaining blockers: full demo-account order lifecycle test (market order, partial/late fill, cancel race, trades reconciliation, SL/TP create/read-back); reliable handling of unprotected/orphan exposure if SL/TP cannot be confirmed; durable signal deduplication (current executor can re-enter after a position closes if the same signal remains in `moex_signals.csv`); final live workflow review.
- No live orders were sent; PR #5 is Draft/open/unmerged; main unchanged; `FINAM_DRY_RUN` remains true.

 
## PR head after journal update
- Journal-only follow-up commits advanced PR #5 to `531c9fe0e151be95e40a464a780f8653d04f421c`.
- The executor code and tests validated by run `44157773263` are unchanged from code commit `bf7ed4f110f1a25551cef1d471ef5ade08d8ee0a`; the later commits only update project journals and PR documentation.

## 2026-11-17 — persistent signal deduplication and workflow wiring
- Reviewed the current Finam Executor branch. Durable signal fingerprint/state functions were present in the executor, but the scheduled scanner+executor workflow did not pass the GitHub token/repository/ref and did not serialize against manual executor runs. Without those settings, live-mode signal-state persistence would fail closed before order submission.
- Updated `.github/workflows/moex-edge-fast.yml`: grant only `contents: write`, serialize the full scan+execute workflow with concurrency group `finam-executor-account`, and pass `github.token`, repository and ref to the executor.
- Updated `.github/workflows/finam-executor.yml` to use the Actions runtime token (`github.token`) for the durable journal; it already had the same concurrency group and contents-write permission.
- Executor now records terminal zero-fill outcomes as `NO_FILL_TERMINAL` with order id/status/zero filled quantity. The signal remains consumed to prevent a stale active CSV row from triggering a duplicate order.
- Reset `signal_id` for each CSV row so an earlier iteration's identifier cannot leak into a later exception path.
- Changes are on Draft PR #5 branch only. CI for the newest commits has not yet been observed. No executor workflow was dispatched and no broker order was sent. Keep `FINAM_DRY_RUN=true`.

## 2026-11-17 — verified signal-journal CI
- Run `44160419914` succeeded on PR merge commit `78f3a81` (branch code/test commit `682493b470758e26e4eb63355770d7633dfe0be0`): compile passed, 37/37 unit tests passed, including mocked GitHub Contents API journal read/write tests.
- All four required Actions secrets were reported present without exposing values; effective `FINAM_DRY_RUN=true`.
- Subsequent branch commits only changed project journals/handoff/PR description; tested executor code and test file were unchanged.
- PR #5 remains Draft/open/unmerged. No executor workflow was dispatched and no real broker order was sent.
- Live blockers remain: no demo account/full order lifecycle integration test, no safe automatic recovery from unprotected exposure, and actual Actions-token journal write still needs a non-trading workflow verification.

## 2026-11-17 — explicit branch variable for GitHub signal journal
- Real GitHub Actions integration test exposed that `GITHUB_REF_NAME` is a reserved runner variable and cannot be overridden from workflow `env`. On pull_request runs it resolves to `<number>/merge`, which caused GitHub Contents API 404 when saving the durable journal.
- Executor now prefers `FINAM_STATE_BRANCH` and falls back to the built-in `GITHUB_REF_NAME` only when the explicit variable is absent.
- Both executor workflows pass `FINAM_STATE_BRANCH: ${{ github.ref_name }}` for their schedule/manual execution context.
- A real, isolated integration run `44162894813` passed using the Actions token with Contents:write. It read and wrote a test-only signal state on branch `test/finam-journal-validation`; no Finam endpoint or broker order was used.
- The production code/workflow fix is in a separate PR branch pending its own safety CI. Keep `FINAM_DRY_RUN=true`.

## 2026-11-17 — final verified state after PR #8
- PR #5 Finam Executor hardening merged to main (merge commit `2e9379f7658958916c683bb507c9c8fe8ecc06f2`). It includes durable signal deduplication, reservation before order submission, fail-closed journal behavior, terminal zero-fill state recording, active-order position cap 10, fill reconciliation, SL/TP read-back, and shared workflow concurrency. Safety CI on the tested code revision: run `44160419914`, compile passed, 37/37 tests passed.
- PR #8 fixed the reserved Actions environment variable issue by using `FINAM_STATE_BRANCH`; merged to main (merge commit `579306da567aaa2733ffec98a4002306ae66d97b`). Both executor workflows pass the explicit branch. Safety CI run `44163272970`: compile passed, 38/38 tests passed.
- Actual GitHub Contents API integration passed in isolated test branch `test/finam-journal-validation`, run `44162894813`: reserve/read/update/read succeeded using Actions token with Contents:write. No Finam endpoint or broker order was used.
- PR #6 restored the read-only futures scanner workflow and was merged to main (merge commit `2337fda89ec7ab875444feaa240c67b2747121e`); validation run `44161381744` passed YAML structure and scanner compilation.
- PR #1 older executor draft is closed as superseded. PR #7 is validation-only and must not be merged. PR #2 and #3 remain Draft/open; preserve the AI Trainer experiment and avoid enabling a second scheduled Telegram notifier without checking duplication.
- Main workflows keep `FINAM_DRY_RUN` safe by default. Last verified effective value in CI: `true`. No real broker order was sent in this work.
- Historical note: live trading was previously blocked by missing demo-account lifecycle evidence. This blocker list is superseded by the stricter 2026-11-30 owner directive: do not set `FINAM_DRY_RUN=false` and do not dispatch any execution workflow, even if technical blockers are later resolved.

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
- **Историческая инструкция, полностью отменена:** не менять `FINAM_DRY_RUN` на `false` и не запускать `Finam Executor — controlled manual run` в режиме `LIVE_ONE_MIN_LOT`. Текущий режим — только read-only research.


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
- Исторические указания по подготовке live dispatch не применяются: в рамках текущего исследования не проверять счёт и заявки через account endpoints, не dispatch-ить executor и не отправлять брокерские заявки.


## 2026-11-21 — актуальный handoff и MTF data validation
- Актуальное состояние для другой ИИ: `HANDOFF_FOR_NEXT_AI.md`, раздел CURRENT AUTHORITATIVE HANDOFF — 2026-11-21. Старые заметки выше сохранены как история и могут быть устаревшими.
- Исследовательский репозиторий: `vkazarin763-cloud/moex-edge-fast1`; production-репозиторий не менять. Live trading в рамках исследования остановлен; никаких broker order endpoints.
- PR #71 merged в main, SHA `a65eeaf3800be1b56deaaa36258a5369fce33cf2`: нативный D1 через официальный per-security MOEX ISS TQBR history.
- MTF workflow run `44861047844` SUCCESS; artifact `14690518588`; snapshot 2026-11-21 03:25:33 UTC. Validator PASS, 44 symbols, 13 timeframes, 0 issues.
- 787,929 свечей; все 44 тикера покрыты каждым таймфреймом. Независимая повторная проверка: дубликаты/нарушения хронологии/OHLCV errors/negative volume/future or incomplete bars = 0.
- Подробный отчёт: `docs/MULTITIMEFRAME_DATASET_2026-11-21.md`; ZIP SHA-256 `6a9ee767f37bec1f9fa9d40d0868ccc8f36b2271dd5ef4a1715f83e4a51af137`.
- Следующий этап: отдельный read-only MTF scanner (D1 context + H1 confirmation; lower-TF trigger отдельно обосновать). Frozen cohort и holdout с 2026-11-20 не перенастраивать. Сигналы показывать только после фактического расчёта на проверенных данных; без капитал/позиционного sizing.


## 2026-11-21 — D1/H1 scanner prototype (PR #74)
- Added isolated `research_agent/mtf_scanner.py`: latest closed native TQBR D1 signals from the five frozen strategies, with informational H1 EMA20/EMA50 alignment. H1 confirmation does not filter signals.
- H1 as-of join is bounded by D1 bar end; dedicated test excludes H1 bars after D1 close.
- Workflow `research-agent-mtf-signals.yml` can manually process artifact run 44861047844 or automatically follow future successful MTF collection.
- PR #74 merged as `d004f0fd7600749dd7613bd549f7d62b97aadb58`; both Research Agent Safety Tests and Finam Executor Safety Tests passed on exact PR head. Scanner is on main but has not yet been run against the real artifact. Do not use holdout to tune.

## 2026-11-21 — scanner merged
- PR #74 merged; both required CI checks passed. To produce first real signal artifact, manually dispatch `MOEX EDGE MTF Signals (Read Only)` with source_run_id 44861047844. Future successful candle-collection runs trigger scanner automatically.
- No actual signal list has been generated yet; do not report signals until scanner workflow succeeds and artifact is inspected.


## 2026-11-21 — Finam mode observation
- Finam Executor Safety Tests run 44864354084 reported derived `FINAM_DRY_RUN=live` (repository variable resolves to false at that time). No order was sent by this check or by the research session.
- Scheduled `moex-edge-fast.yml` and `finam-executor.yml` currently hardcode DRY_RUN=true and live flag=false. Manual workflows `finam-one-shot-test.yml` and `finam-direct-t-sltp-test.yml` can submit a live order only with explicit confirmation inputs. Do not dispatch them during research; do not change variables/secrets.


## External signal intake and paper-trading extension (2026-11-29)
- Added `research_agent/external_signal_pipeline.py`, isolated from Finam executor and the original `ai_agent.py` virtual scanner.
- Added `.github/workflows/external-signal-paper-trader.yml`, scheduled hourly on weekdays during the MOEX daytime window (UTC 07:00–16:00), plus manual dispatch.
- Initial public RSS input is a Google News RSS query for MOEX/Mosbirzha LONG/SHORT wording. Telegram input uses the existing bot's getUpdates for direct forwards and channel_post updates where the bot is a channel member/admin. Existing webhook is detected and left untouched; polling is skipped if configured.
- Explicit LONG/SHORT and exactly one MOEX share ticker are required; signals older than 8 hours are rejected; duplicate source/message identities are suppressed.
- Five Groq specialist roles (trend, technical, bull, bear, risk) plus a coordinator review each candidate. Deterministic gate requires trend and technical agreement, no risk block, and confidence >= 0.65. If quote/AI service is unavailable, the signal stays queued for retry.
- Confirmed virtual entries use MOEX ISS LAST. Virtual exits use completed H1 candles, 3% stop / 5% target, stop-first on intrabar ambiguity, 0.26 percentage-point round-trip cost. At most one open virtual position per ticker.
- Persistent data: `data/external_signals/{sources.json,state.json,inbox.jsonl,reviews.jsonl,paper_trades.json}`. Workflow requires `GROQ_API_KEY` and reuses `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID`.
- No Finam account, order endpoint or real execution is called. The new workflow has not been manually dispatched; no runtime result is claimed.


## Исследовательский контроль — 2026-12-03

- Основной PR по Stage 1: [#257 — candidate-only dividend ex-date mapping](https://github.com/vkazarin763-cloud/moex-edge-fast1/pull/257), head `3e102b05bb257ee2ac48d7d7d33f5a472efc83f3`. PR открыт, но GitHub сейчас сообщает `mergeable=false`; не объединять до выяснения актуальной базы/конфликта. [PR #258](https://github.com/vkazarin763-cloud/moex-edge-fast1/pull/258) содержит документационные уточнения. В репозитории есть и старые открытые PR по прежним экспериментам; их наличие не означает, что они входят в текущий план.
- Для этого SHA проверены 4 workflow runs: Research Agent Safety Tests, Finam AI Screener MCP Probe (read-only), Manual Groq Fallback Routing Check (offline), Finam Executor Safety Tests — все завершились success. В unit-tests job проверены compile и research unit tests.
- Helper `research_agent/dividend_ex_date.py` остаётся candidate-only и не подключён к OHLCV. Он требует явно заявленный полный проверенный календарь; тесты не подтверждают полноту календаря для всех 207 эмитентских событий.
- Блокер Stage 1: отсутствует в репозитории импортированный и проверенный полный календарь торговых сессий на весь период событий, а также эмитентская сверка дат и шести коэффициентов сплитов. Для фондов нулевой Finam feed и снимок правил ЦБ на 2026-09-30 не доказывают историческую неизменность условий. Поэтому ценовые ряды не корректировать, сравнение с депозитом оставить `NOT_COMPARABLE`.
- Последние Actions на main включают AI Virtual Agent и торговые workflow; это не исследовательские batch. В рамках research не запускать их, не использовать их результат и не обращаться к account/order/SLTP endpoints.
- Официальная веб-страница MOEX публикует календарь торгов по годам и архив: https://www.moex.com/en/tradingcalendar/ и https://www.moex.com/s3346. Отдельная machine-readable calendar документация описывает ISS-таблицы, но публикация MOEX о тестировании сервиса указывает на регистрацию/вход; доступность публичного полного исторического выгружаемого календаря не подтверждена. Не объявлять веб-календарь полным машиночитаемым источником без фактического извлечения и сверки: https://www.moex.com/n68609. Следующее безопасное действие — проверить разрешённый способ экспорта календаря из официальной страницы/ISS и версионировать исходные данные с датой получения; до этого не продвигать raw-price лидеров к total-return ranking.

## Исследовательский контроль — 2026-12-04 (TQBR diagnostics)

- Main research run #80 (47049957535, commit 097a5879) завершился failure: `latest_completed_session_date` не нашёл positive-trade TQBR history до 2026-12-02. Логи подтвердили отсутствие report/registry и отсутствие артефакта.
- PR #261 объединён в main (630393a8). Добавляет `research_diagnostic.json` с per-ticker fetch status, количеством строк, последней датой, positive-trade rows и ограниченной диагностикой ошибки. 19 session mapping tests и 190 общих research tests прошли; offline fallback и Finam MCP probe также success.
- PR #262 объединён в main (93fff326). Corporate-action audit теперь публикует per-ticker diagnostic summary и включает `research_diagnostic.json` в артефакт, если полный отчёт не создан. Его CI probe завершился success.
- После merge #261 запущены read-only research run 47282715953, corporate-action audit run 47282717034 и multi-timeframe candles run 47282716040. На момент этой записи первые и последний ещё выполняются; результаты не подтверждены.
- После merge #262 повторный corporate-action audit run 47283029921 ещё выполняется. Дождаться артефакта и разобрать per-ticker diagnostics.
- Старый PR #260 оставлен открытым и не объединён: его ветка устарела и конфликтует с main; функциональность перенесена в чистый PR #261.
- Пока не доказано, что MOEX ISS полностью недоступен: текущая ошибка может быть пустым ответом, ошибкой fetch для каждого инструмента или наличием только нулевых сделок. Не ослаблять positive-trade gate и не подменять данные другим источником без диагностики.
- Никаких корректировок total return не включать. Finam dividend date — record closing date, а не ex-date; split ratios и fund distributions требуют независимой проверки. Deposit comparison остаётся `NOT_COMPARABLE`.
- Исследовательские workflow только read-only. Не запускать торговые workflow, не обращаться к account/order/SLTP endpoints, не трогать старый `moex-edge-fast`, не создавать секреты и не подключать платные сервисы.
### Diagnostic results confirmed later on 2026-12-04

- Research run 47282715953 completed failure but uploaded artifact 15815609032. Its `research_diagnostic.json` confirms **44/44 ticker history fetches failed**, 0 tickers returned rows, 0 were empty responses, and 0 positive-trade rows were found. Every error is TLS certificate verification failure: `CERTIFICATE_VERIFY_FAILED: self-signed certificate in certificate chain`.
- Corporate-action audit run 47283029921 completed success only because its audit step had `continue-on-error`; its artifact 15816028157 confirms the same TLS verification failure for all 5 sampled tickers (GMKN, PLZL, T, TRNFP, VTBR). The new summary explicitly marks the audit BLOCKED and includes all five per-ticker failures.
- This establishes an environment trust-chain problem in the GitHub runner's Python HTTPS path, not missing market history and not 44 independent ticker failures. Do not disable certificate verification or fall back to plain HTTP. Next investigate a trusted CA bundle/runner trust configuration; if no trusted CA can be obtained, use an already-authorized alternative data provider and keep MOEX ISS data unavailable.
- PR #264 adds a final workflow gate so the corporate-action audit is marked failed after diagnostics are preserved, instead of appearing green when the research command failed.
- Multi-timeframe Finam collection run 47282716040 was still in progress at the time of this update; no result is claimed.
## Исследовательский контроль — 2026-12-04 (Finam MTF fallback)

- MTF run 47282716040 завершился failure в validation, но сохранил артефакт 15815734174. Finam H1: 44/44 инструментов, 18 825 завершённых баров, 0 ошибок; latest closed H1 timestamp в проверке — 2026-12-04 05:00 UTC. Это 30-дневная техническая история Finam, включая технические выходные свечи; не выдавать её за MOEX session D1 и не использовать как пятилетний бэктест.
- D1: MOEX ISS запросы для всех 44 инструментов не прошли TLS verification из-за self-signed certificate in certificate chain. Finam daily fallback тоже упал для всех 44 из-за границы запроса: начало было 2025-12-04 06:37 UTC, а дневная свеча имела timestamp 2025-12-04 00:00 UTC, то есть попадала до переданного datetime.
- PR #265 объединён в main (72c10912). Исправляет Finam D1 fallback: начало окна округляется до 00:00 UTC первого календарного дня. Добавлен регрессионный тест; четыре CI workflow для PR завершились success (Research Agent Safety Tests, Finam MCP probe, offline fallback-routing, Finam Executor Safety Tests).
- Новый MTF run 47283808783 и основной research run 47283808741 запущены после merge #265 и на момент записи ещё выполняются. Не объявлять исправление подтверждённым реальными D1 данными до проверки их артефактов и validation.
- MOEX ISS TLS certificate verification не обходить: не отключать проверку сертификатов, не использовать HTTP. Требуется доверенная CA цепочка в runner либо разрешённый независимый источник данных.
- Корпоративный аудит run 47283427347 теперь честно завершился failure после сохранения diagnostic artifact 15817250582: это ожидаемо, поскольку все 5 выборочных запросов MOEX ISS были заблокированы TLS. PR #264 исправил misleading green job.
- Сравнение с депозитом остаётся `NOT_COMPARABLE`; ни дивиденды, ни сплиты, ни выплаты фондов не применяются к ценам до проверки дат отсечки, коэффициентов и исторического покрытия.

## 2026-12-05 — MOEX ISS research TLS follow-up
A separate research-only change is proposed in PR #274 (`fix/moex-iss-research-ca-bundle-20261205`). The MOEX ISS client can use `MOEX_CA_BUNDLE` via a verified SSL context; no TLS verification is disabled. The manual historical research workflow now targets `main` and validates the Russian Trusted Root CA fingerprint before use. Unit tests and workflow checks are pending. The separate PR #271 TLS probe successfully completed a verified read-only ALRS quote, but it is divergent from current `main` and is not merged. This does not yet prove that multi-year TQBR history retrieval works. Keep all strategy and deposit comparisons on their existing evidence gates; raw price series are not total return.


## 2026-12-06 — MOEX ISS CA bundle rollout scope
- Autonomous research run #87 (2026-12-06, main SHA a32b4bd) failed before producing market data: 44/44 TQBR history requests failed TLS certificate verification; the uploaded diagnostic artifact contains no price rows. This is a transport trust failure, not evidence that the securities have no history.
- PR #274 now installs and fingerprint-validates the pinned Russian Trusted Root CA in both the manual historical workflow and the scheduled autonomous research workflow, then passes the bundle through MOEX_CA_BUNDLE to the MOEX-only SSL context. TLS verification remains enabled; no HTTP fallback or unverified market data is permitted.
- PR #274 CI checks passed on its prior head, but the latest workflow extension must complete CI and a fresh read-only run before claiming historical retrieval is restored. Keep price adjustment and deposit comparison disabled until the separate corporate-action/ex-date and fund-distribution gates are satisfied.


## 2026-12-07 — MTF historical D1 fallback diagnosis

The scheduled MTF run 47760443150 produced 18,515 completed Finam H1 bars across 44/44 symbols, but D1 failed for 44/44. Artifact inspection confirmed two independent defects: (1) the MTF workflow did not install/export the pinned MOEX CA bundle, so MOEX ISS still failed TLS; (2) Finam D1 fallback rounded a rolling 365-day start down to UTC midnight, making the exact interval exceed Finam's 365-day duration limit. A dedicated fix branch installs the already fingerprint-pinned root CA with TLS verification retained and starts the daily fallback at UTC-date minus 364 days, preserving the inclusive calendar-date coverage within the strict duration limit. This change does not resample H1, alter frozen research data, or convert raw prices to total return. Validation and real D1 retrieval remain pending CI and a new read-only run. Deposit comparison remains NOT_COMPARABLE.


## 2026-12-12 — current-main MTF bootstrap audit and H1 artifact verification

- Re-inspected the current main workflow `.github/workflows/research-agent-multi-timeframe.yml` at main SHA `557c96a4c566c01f1731b7b970174123a77d6f75`. The two curl command continuations still contain doubled backslashes. This is the exact defect documented by MTF run #42 and proposed in PR #276. PR #276 is based on old base `401148e790e32d935c0384d8623a11735c686cc7`; its fix should be re-applied on current main, not merged from its stale base.
- The all-44 incremental H1 collector is independent of the MTF workflow. Its successful run 48841910012 uploaded artifact 16553972673. Latest snapshot contains 44/44 symbols, 17 completed bars each (748 total), with no duplicate timestamps and no OHLC consistency violations. This proves the short H1 collection path works for that snapshot only; it does not prove the MTF D1 path works.
- The successful read-only options scan run 48866677753 produced five underlying evaluations and no signals. Its rules have no trend, spread, quote-age, volatility, open-interest or liquidity filters; it is a simple H1 breakout probe, not a validated option strategy.
- Current comparison with deposits remains `NOT_COMPARABLE`; no dividend/ex-date or corporate-action adjustments are applied.


## 2026-12-16 — MTF run #48 native MOEX D1 verified
- Run [49687887257](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/49687887257), main SHA `daed3af1a5671e44cecae6e06fac18a3df244256`, completed successfully. The collect job log confirms pinned root-CA fingerprint/subject/expiry/CA checks, Finam token presence (value masked), and successful collection/validation/upload.
- Downloaded artifact ID `16949844603`; ZIP SHA-256 `81c865431cb23c5b3fc9d95d444b50118f5797e17eb58de85b5515c125fed9c6`. Independently parsed both JSON files: H1 Finam 44/44, 19,087 bars; D1 native MOEX ISS TQBR history 44/44, 11,128 bars; validator PASS, 0 issues.
- Independent structural checks: H1 430–434 bars/symbol, D1 249–253 bars/symbol; zero duplicate timestamps, OHLC violations and zero-volume rows in both frames. D1 spans 2025-12-16 through 2026-12-15. H1 UTC span 2026-11-16 through 2026-12-15.
- D1 in this artifact is native MOEX ISS TQBR history, not the earlier Finam D1 fallback. It has zero weekend-dated D1 rows. The prior 3,512 weekend-dated D1 rows belonged to a different provider/artifact path and must not be merged or silently relabelled. H1 has 2,631 weekend UTC timestamps; assess these using Europe/Moscow session calendar, not UTC weekday alone.
- This confirms one-year D1 collection for the 44-symbol universe, not multi-year robustness or strategy profitability. Keep multi-year history, survivorship, corporate-action and total-return gates open. Deposit comparison remains `NOT_COMPARABLE`; Finam dividend date is not ex-date.
- Full provenance and checksums: `docs/MTF_RUN_48_NATIVE_D1_ARTIFACT_AUDIT_2026-12-16.md`. Research-only: no account/order/SLTP endpoints, broker orders, live settings, secrets, or paid services used.

- MTF run #48 follow-up replay audit: historical development replay used 39/44 symbols (five unresolved split/conversion cases excluded), 235 D1 bars/symbol through 2026-11-19, 2,090 signals and 1,476 trade records. Fixed illustrative costs were 0.10% fee + 0.05% slippage per side, stop 3%, target 6%. Overall trade-level mean +0.383%, median -3.245%, PF 1.196; LONG PF 0.695/mean -0.719%, SHORT PF 1.656/mean +1.103%. These are not portfolio returns: streams overlap, short borrow/margin/availability are not modelled, and sample is only one year. Do not promote strategies. Latest MTF signal scan had 0 signals and registry 440/440 INSUFFICIENT_DATA; options scan had one MOEX underlying trigger but no matching option contract. Full audit: `docs/MTF_RUN_48_REPLAY_DIAGNOSTICS_2026-12-16.md`.


## 2026-12-16 — three-year autonomous TQBR timeout and bounded-window fix
- Re-downloaded autonomous research run #91 artifact (run 49128054334, 2023-11-20..2026-12-11). Exact report shows 42/44 symbols failed before analysis with `MOEX ISS request failed after 3 attempts: <urlopen error timed out>`; only AFKS and CHMF analyzed. Independent validation was `INDEPENDENT_VALIDATION_INCOMPLETE`, 2 tickers, 0 validation errors, 42 coverage warnings. Registry: 440/440 `INSUFFICIENT_DATA`. This is a data-acquisition failure, not evidence that the securities lack history.
- Contrasting evidence: MTF run #48 successfully fetched native MOEX ISS TQBR D1 for 44/44 in a one-year window (11,128 bars, 249–253 per symbol). This supports reducing request-window size as a targeted mitigation for the three-year timeout; it does not prove a three-year retrieval until a new full research run completes.
- New isolated branch `fix/autonomous-moex-history-window-chunking-20261216` adds sequential, non-overlapping 365-calendar-day chunks for the full-range TQBR history and legacy TCSG reconciliation fetches. It preserves the same read-only endpoint, session selector, date coverage, row validation and fail-closed behavior; it does not parallelize requests or alter strategy logic/holdout. Added offline tests for contiguous chunk boundaries, invalid ranges and out-of-window rows. Await PR CI and a new 3-year run before claiming recovery.
- Do not use MTF run #48's one-year history as a substitute for the three-year research sample. No new strategy candidate is promoted. Deposit comparison remains `NOT_COMPARABLE`.
