# Expanded weekly strategy and validation screen

## Strategy grid
The batch evaluates 13 predeclared rule variants: buy-and-hold; SMA trend (10/20/40 weeks); momentum (13/26/52); mean reversion (2/4/8); breakout (13/26/52). Each is tested at 0.10%, 0.25% and 0.50% illustrative one-way turnover costs. These are sensitivity assumptions, not confirmed account-specific costs.

## Critical return-data limitation
Finam's documented weekly-bars schema provides OHLCV and a snapshot flag, but does not expose a documented total-return/adjusted-price flag. Finam separately documents historical dividend and split endpoints. Until corporate actions are retrieved, reconciled and applied (and fund distributions are verified), raw price CAGR is **not comparable** with a deposit return. The batch therefore marks every deposit comparison `NOT_COMPARABLE` and preserves the raw-price screen only as diagnostic metadata. Do not treat previously observed above-hurdle rows as candidates.

Official API references:
- [Finam REST API: bars, historical dividends and splits](https://api.finam.ru/docs/rest/)
- [Finam protobuf market-data schema](https://github.com/FinamWeb/finam-trade-api/blob/main/proto/grpc/tradeapi/v1/marketdata/marketdata_service.proto)

## Sequential holdout validation
The research batch preserves up to five years of weekly history. For each fixed strategy rule it now evaluates sequential holdout folds after a 104-week warm-up, using up to 52-week test windows (minimum 26 weeks). Signals are calculated from information available up to the prior bar; no parameters are fitted on the test fold. This is a more informative stability check, but not proof of future profitability. The folds remain historical and can overlap neither training nor future information in the signal calculation.

A low-volatility Sharpe ratio is suppressed when annualized volatility is below 5%; it is labelled `LOW_VOLATILITY_UNRELIABLE` rather than presented as a meaningful risk-adjusted score. This specifically prevents smooth money-market NAV series from producing misleadingly impressive Sharpe values.

## Deposit screen
The earlier comparison used a trailing strategy return against a current deposit snapshot; it was not synchronized. It is now explicitly disabled until total-return adjustments are verified. A proper comparison also needs historical term-specific deposit rates, matched rollover assumptions, taxes, and actual fees/spread/slippage.

## Safety and scope
Read-only account permission and market-data endpoints only. No order endpoints, leverage, position sizing, live execution or paid data services. Equities/funds remain a research-only phase; bonds, futures and options require dedicated cash-flow, expiry, margin and payoff models.


## Verified research batch — 2026-11-29 (Actions run 46236184524)

The batch completed successfully on commit `4d6592e99a3e4b5e7c5bc74b63b8105a7de6d5a9`. It qualified 41 equities and 15 funds; 3 equities and 4 funds had fewer than 200 valid weekly bars. Corporate-action retrieval returned 56/56 dividend queries and 41/41 split queries successfully. There were 206 dividend rows (all from 38 equities) and 7 raw split rows; exact deduplication retained 6 split events and removed one TRNFP duplicate. No event was applied to prices.

At 0.25% one-way illustrative cost, equity Breakout 26w median fold CAGR was 0.00%, 0.00%, and -0.63% across the three holdouts. Fund SMA Trend 10w medians were +1.61%, +17.23%, and +4.37%; 8/15, 13/15, and 9/11 funds were positive in the respective folds. These are raw-price diagnostics with uneven fold coverage, not proof of profitability. All 2,184 deposit comparisons remain `NOT_COMPARABLE` until total-return adjustments and synchronized historical deposit rates are verified.
