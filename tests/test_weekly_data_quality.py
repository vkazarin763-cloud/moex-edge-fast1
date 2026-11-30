"""Tests for excluding incomplete Finam weekly candles."""
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from research_agent.weekly_data_quality import (
    filter_completed_weekly_bars,
    latest_completed_week_start,
)


class WeeklyBarCompletenessTests(unittest.TestCase):
    def bar(self, day):
        return SimpleNamespace(timestamp=datetime.fromisoformat(day).replace(tzinfo=timezone.utc))

    def test_monday_run_excludes_current_partial_week(self):
        bars = [self.bar("2026-11-23T00:00:00"), self.bar("2026-11-30T00:00:00")]
        kept, excluded, cutoff = filter_completed_weekly_bars(
            bars, datetime(2026, 11, 30, 6, 0, tzinfo=timezone.utc)
        )
        self.assertEqual(cutoff.isoformat(), "2026-11-23")
        self.assertEqual([x.timestamp.date().isoformat() for x in kept], ["2026-11-23"])
        self.assertEqual(excluded, 1)

    def test_saturday_run_accepts_week_that_ended_on_friday(self):
        bars = [self.bar("2026-11-23T00:00:00"), self.bar("2026-11-30T00:00:00")]
        kept, excluded, cutoff = filter_completed_weekly_bars(
            bars, datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc)
        )
        self.assertEqual(cutoff.isoformat(), "2026-11-23")
        self.assertEqual(len(kept), 1)
        self.assertEqual(excluded, 1)

    def test_sunday_utc_after_moscow_midnight_is_next_week(self):
        now = datetime(2026, 11, 29, 22, 30, tzinfo=timezone.utc)
        self.assertEqual(latest_completed_week_start(now).isoformat(), "2026-11-23")

    def test_naive_now_or_bar_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            latest_completed_week_start(datetime(2026, 11, 30, 9, 0))
        with self.assertRaises(ValueError):
            filter_completed_weekly_bars(
                [SimpleNamespace(timestamp=datetime(2026, 11, 23))],
                datetime(2026, 11, 30, 6, 0, tzinfo=timezone.utc),
            )


if __name__ == "__main__":
    unittest.main()
