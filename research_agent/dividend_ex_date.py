"""Candidate-only dividend ex-date mapping from a verified MOEX session calendar.

This helper does not fetch calendars, rewrite vendor events, or adjust prices.
The caller must explicitly assert that the supplied trading-session calendar is
complete and verified for the relevant instrument and historical period.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Iterable

T_PLUS_1_EFFECTIVE_DATE = date(2023, 7, 31)


@dataclass(frozen=True)
class CandidateDividendDates:
    record_date: date
    settlement_lag: int
    settlement_session: date
    candidate_ex_date: date
    candidate_last_buy_date: date
    calendar_source: str
    status: str = "CANDIDATE_ONLY"


def settlement_lag_for_record_date(record_date: date) -> int:
    """Return the broad MOEX equity settlement regime for a record date."""
    if not isinstance(record_date, date) or isinstance(record_date, datetime):
        raise ValueError("record_date must be a date")
    return 1 if record_date >= T_PLUS_1_EFFECTIVE_DATE else 2


def candidate_dividend_dates(
    record_date: date,
    trading_days: Iterable[date],
    *,
    calendar_source: str,
    calendar_verified: bool,
    settlement_lag: int | None = None,
) -> CandidateDividendDates | None:
    """Map a register date to candidate ex/last-buy dates.

    The latest trading session on or before the register date is treated as
    the settlement session. Under T+1, the candidate ex-date is that session;
    under T+2, it is the immediately preceding trading session. The last-buy
    date is the trading session immediately before the candidate ex-date.

    Returns None if the supplied calendar does not contain enough prior
    sessions. A verified, complete calendar is mandatory; partial bar history
    must never be passed as a substitute.
    """
    if not isinstance(record_date, date) or isinstance(record_date, datetime):
        raise ValueError("record_date must be a date")
    if not calendar_verified:
        raise ValueError("a complete verified trading calendar is required")
    if not isinstance(calendar_source, str) or not calendar_source.strip():
        raise ValueError("calendar_source must be a non-empty label")

    try:
        raw_days = list(trading_days)
    except TypeError:
        raise ValueError("trading_days must be an iterable of dates") from None
    if any(not isinstance(day, date) or isinstance(day, datetime) for day in raw_days):
        raise ValueError("trading_days must contain date values only")
    days = sorted(set(raw_days))
    if not days:
        return None

    lag = settlement_lag_for_record_date(record_date) if settlement_lag is None else settlement_lag
    if lag not in (1, 2):
        raise ValueError("settlement_lag must be 1 or 2")

    eligible_sessions = [day for day in days if day <= record_date]
    if not eligible_sessions:
        return None
    settlement_session = eligible_sessions[-1]
    settlement_index = days.index(settlement_session)
    ex_index = settlement_index - (lag - 1)
    last_buy_index = ex_index - 1
    if ex_index < 0 or last_buy_index < 0:
        return None

    return CandidateDividendDates(
        record_date=record_date,
        settlement_lag=lag,
        settlement_session=settlement_session,
        candidate_ex_date=days[ex_index],
        candidate_last_buy_date=days[last_buy_index],
        calendar_source=calendar_source.strip(),
    )
