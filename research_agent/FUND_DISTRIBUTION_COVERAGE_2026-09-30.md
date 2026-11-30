# Bank of Russia fund distribution coverage — 2026-09-30

Status: extracted from the user-supplied official Bank of Russia XLSX. Research-only. No price adjustment is enabled.

## Source and matching

- Workbook: `mutual_fund_data.xlsx`, downloaded from the Bank of Russia data showcase.
- Workbook sheet used: `Витрина_ПИФ_30 09 2026`.
- Snapshot date stated in the workbook: 30.09.2026.
- Header row: 4; data begins at row 6.
- Match key: ISIN (ticker-to-ISIN mapping checked against Moscow Exchange instrument records).
- Result: 19/19 requested tickers matched to an ISIN and a row in the latest sheet.
- Fields: column 18 = right of unitholders to receive income; column 19 = payment frequency.

## Results

| Ticker | ISIN | Fund name (as in workbook) | Management company (as in workbook) | Distribution right | Payment frequency | Excel row | Fund rules no. |
|---|---|---|---|---|---|---:|---:|
| AKME | RU000A102E78 | БПИФ рыночных финансовых инструментов «Альфа-Капитал Управляемые акции» | ООО УК "Альфа-Капитал" | не предусмотрено | не предусмотрено | 334 | 4213 |
| AKMM | RU000A104X08 | БПИФ рыночных финансовых инструментов «Альфа-Капитал Денежный рынок» | ООО УК "Альфа-Капитал" | не предусмотрено | не предусмотрено | 426 | 5012 |
| AMNR | RU000A107H96 | БПИФ рыночных финансовых инструментов «АТОН – Накопительный в рублях» | ООО "УК "Атон-менеджмент" | не предусмотрено | не предусмотрено | 499 | 5936 |
| AMNY | RU000A108P04 | БПИФ рыночных финансовых инструментов «АТОН – Накопительный в юанях» | ООО "УК "Атон-менеджмент" | не предусмотрено | не предусмотрено | 527 | 6221 |
| AMRE | RU000A102XX4 | БПИФ рыночных финансовых инструментов «АТОН – Российские акции +» | ООО "УК "Атон-менеджмент" | не предусмотрено | не предусмотрено | 347 | 4330 |
| AMRH | RU000A103FW1 | БПИФ рыночных финансовых инструментов «АТОН – Рублевые облигации» | ООО "УК "Атон-менеджмент" | не предусмотрено | не предусмотрено | 370 | 4506 |
| BCSD | RU000A108ZJ5 | БПИФ рыночных финансовых инструментов «БКС Денежный рынок» | АО УК "БКС" | не предусмотрено | не предусмотрено | 537 | 6330 |
| DIVD | RU000A102N02 | БПИФ рыночных финансовых инструментов "ДОХОДЪ Индекс дивидендных акций" | ООО «УК «ДОХОДЪ» | не предусмотрено | не предусмотрено | 339 | 4242 |
| EQMX | RU000A101EJ5 | БПИФ рыночных финансовых инструментов «ВИМ - Индекс МосБиржи» | АО ВИМ Инвестиции | не предусмотрено | не предусмотрено | 309 | 3965 |
| GOLD | RU000A101NZ2 | БПИФ рыночных финансовых инструментов «ВИМ – Золото» | АО ВИМ Инвестиции | не предусмотрено | не предусмотрено | 316 | 4038 |
| LQDT | RU000A1014L8 | БПИФ рыночных финансовых инструментов «Ликвидность» | АО ВИМ Инвестиции | не предусмотрено | не предусмотрено | 306 | 3915 |
| SBCB | RU000A1000Q6 | БПИФ рыночных финансовых инструментов «Первая – Фонд Валютных Облигаций» | АО УК «Первая» | не предусмотрено | не предусмотрено | 277 | 3636 |
| SBGB | RU000A1000F9 | БПИФ рыночных финансовых инструментов «Первая - Фонд Государственные облигации» | АО УК «Первая» | не предусмотрено | не предусмотрено | 275 | 3629 |
| SBMM | RU000A103RF1 | БПИФ рыночных финансовых инструментов «Первая – Фонд Сберегательный» | АО УК «Первая» | не предусмотрено | не предусмотрено | 380 | 4607 |
| SBMX | RU000A0ZZH92 | БПИФ рыночных финансовых инструментов «Первая – Фонд Топ Российских акций» | АО УК «Первая» | не предусмотрено | не предусмотрено | 272 | 3555 |
| SBRB | RU000A100P44 | БПИФ рыночных финансовых инструментов «Первая - Фонд Корпоративные облигации» | АО УК «Первая» | не предусмотрено | не предусмотрено | 293 | 3785 |
| TBRU | RU000A1039N1 | БПИФ рыночных финансовых инструментов «Т-Капитал Облигации» | ООО «Т-Капитал» | не предусмотрено | не предусмотрено | 361 | 4458 |
| TGLD | RU000A101X50 | БПИФ рыночных финансовых инструментов «Т-Капитал Золото» | ООО «Т-Капитал» | не предусмотрено | не предусмотрено | 321 | 4098 |
| TMOS | RU000A101X76 | БПИФ рыночных финансовых инструментов «Т-Капитал Индекс МосБиржи» | ООО «Т-Капитал» | не предусмотрено | не предусмотрено | 323 | 4100 |

## Cross-check with Finam weekly batch — 2026-11-28

- The research universe contains these 19 funds. The read-only weekly batch qualified 15/19 with at least 200 validated weekly bars; 4/19 (AMNR, AMNY, BCSD, SBCB) remain below the history threshold.
- Finam's historical dividend endpoint returned `OK` for all 15 qualified funds and returned zero event rows for them.
- Combined with the 2026-09-30 Bank of Russia snapshot, this is consistent with no cash distributions to unitholders for the qualified sample at the snapshot date. It does **not** prove that fund rules were unchanged throughout the full five-year price-history window.
- No fund price/NAV adjustment is enabled. Deposit comparisons remain `NOT_COMPARABLE` until the complete return basis is independently established.

## Interpretation and limitations

- The regulator workbook reports that the right of unitholders to receive trust-management income is not provided for these 19 funds, and therefore no payment frequency is specified.
- This is about cash distributions from the fund to its unitholders. It does not mean portfolio companies/bonds held by a fund do not pay dividends/coupons into the fund.
- This workbook is a snapshot of management-rule characteristics as of 30.09.2026. It is not a complete historical record of actual cash flows or proof that fund rules never changed.
- Preserve the status as `DISTRIBUTION_RIGHT_NO` for this snapshot, not as proof of a complete historical payment audit.
- Do not use Finam's empty fund dividend endpoint response as evidence of no fund distributions.
- Actual distribution history, where applicable, still requires reconciliation to current management rules and manager disclosure notices.
- No NAV/price adjustment is performed by this report. Deposit comparisons remain `NOT_COMPARABLE` until the overall total-return methodology and all other corporate-action sources are verified.

## Official sources

- Bank of Russia mutual fund data showcase: https://www.cbr.ru/RSCI/data_showcase/
- Bank of Russia workbook: https://www.cbr.ru/Content/Document/File/193443/mutual_fund_data.xlsx
- Moscow Exchange instrument records were used to validate ticker/ISIN joins (for example AMRE, AMRH, TBRU, BCSD and other fund instrument pages).


## Updated batch cross-check — 2026-11-29

Actions run [46236184524](https://github.com/vkazarin763-cloud/moex-edge-fast1/actions/runs/46236184524) completed successfully. Finam `/v1/past-dividends` returned `OK` for all 15 funds that passed the weekly-history threshold and returned 0 event rows for those funds. The other 4 funds did not qualify for the 200-bar strategy screen.

This supports the endpoint-level observation that no fund events were returned for the qualified sample. It does **not** establish complete historical distribution coverage. The 2026-09-30 regulator workbook is a snapshot of distribution rights, not a five-year cash-flow history. Keep fund total-return adjustment and deposit comparison `NOT_COMPARABLE` until rules and manager disclosures are reconciled over the full period.
