"""Weekly-bar completeness guards for MOEX research.

Finam may return the current in-progress weekly candle. Strategy evaluation must
use completed exchange weeks only. We conservatively close a week on Saturday
(Moscow time), after the Friday session has ended.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Iterable, TypeVar

MOEX_TZ = timezone(timedelta(hours=3))
T = TypeVar("T")


def latest_completed_week_start(now: datetime) -> date:
    """Return Monday of the latest completed MOEX week."""
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be a timezone-aware datetime")
    local_now = now.astimezone(MOEX_TZ)
    week_start = local_now.date() - timedelta(days=local_now.weekday())
    if local_now.weekday() < 5:
        return week_start - timedelta(days=7)
    return week_start


def filter_completed_weekly_bars(bars: Iterable[T], now: datetime) -> tuple[list[T], int, date]:
    """Keep bars timestamped no later than the latest completed MOEX week.

    Each bar must expose a timezone-aware timestamp attribute. The returned
    count is the number of partial/future weekly bars excluded.
    """
    cutoff = latest_completed_week_start(now)
    completed: list[T] = []
    excluded = 0
    for bar in bars:
        timestamp = getattr(bar, "timestamp", None)
        if not isinstance(timestamp, datetime) or timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("weekly bar timestamp must be timezone-aware")
        bar_date = timestamp.astimezone(MOEX_TZ).date()
        if bar_date <= cutoff:
            completed.append(bar)
        else:
            excluded += 1
    return completed, excluded, cutoff
