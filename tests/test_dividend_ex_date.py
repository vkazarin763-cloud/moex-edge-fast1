"""Tests for candidate-only MOEX dividend ex-date mapping."""
import unittest
from datetime import date

from research_agent.dividend_ex_date import (
    T_PLUS_1_EFFECTIVE_DATE,
    candidate_dividend_dates,
    settlement_lag_for_record_date,
)


class CandidateDividendDateTests(unittest.TestCase):
    def map_dates(self, record_date, sessions, **kwargs):
        return candidate_dividend_dates(
            record_date,
            sessions,
            calendar_source="complete test exchange calendar",
            calendar_verified=True,
            **kwargs,
        )

    def test_sber_2024_t_plus_1_record_date(self):
        result = self.map_dates(
            date(2024, 7, 11),
            [date(2024, 7, 9), date(2024, 7, 10), date(2024, 7, 11), date(2024, 7, 12)],
        )
        self.assertEqual(result.settlement_lag, 1)
        self.assertEqual(result.settlement_session, date(2024, 7, 11))
        self.assertEqual(result.candidate_ex_date, date(2024, 7, 11))
        self.assertEqual(result.candidate_last_buy_date, date(2024, 7, 10))
        self.assertEqual(result.status, "CANDIDATE_ONLY")

    def test_weekend_record_date_under_t_plus_1(self):
        result = self.map_dates(
            date(2023, 12, 17),
            [date(2023, 12, 13), date(2023, 12, 14), date(2023, 12, 15), date(2023, 12, 18)],
        )
        self.assertEqual(result.settlement_session, date(2023, 12, 15))
        self.assertEqual(result.candidate_ex_date, date(2023, 12, 15))
        self.assertEqual(result.candidate_last_buy_date, date(2023, 12, 14))

    def test_pre_transition_record_date_uses_t_plus_2(self):
        result = self.map_dates(
            date(2023, 5, 11),
            [date(2023, 5, 4), date(2023, 5, 5), date(2023, 5, 8), date(2023, 5, 9), date(2023, 5, 10), date(2023, 5, 11), date(2023, 5, 12)],
        )
        self.assertEqual(result.settlement_lag, 2)
        self.assertEqual(result.candidate_ex_date, date(2023, 5, 10))
        self.assertEqual(result.candidate_last_buy_date, date(2023, 5, 9))

    def test_transition_boundary(self):
        self.assertEqual(settlement_lag_for_record_date(date(2023, 7, 28)), 2)
        self.assertEqual(settlement_lag_for_record_date(T_PLUS_1_EFFECTIVE_DATE), 1)
        pre = self.map_dates(
            date(2023, 7, 28),
            [date(2023, 7, 26), date(2023, 7, 27), date(2023, 7, 28), date(2023, 7, 31)],
        )
        post = self.map_dates(
            date(2023, 7, 31),
            [date(2023, 7, 27), date(2023, 7, 28), date(2023, 7, 31), date(2023, 8, 1)],
        )
        self.assertEqual(pre.candidate_ex_date, date(2023, 7, 27))
        self.assertEqual(post.candidate_ex_date, date(2023, 7, 31))

    def test_explicit_lag_override(self):
        result = self.map_dates(
            date(2024, 7, 11),
            [date(2024, 7, 8), date(2024, 7, 9), date(2024, 7, 10), date(2024, 7, 11)],
            settlement_lag=2,
        )
        self.assertEqual(result.settlement_lag, 2)
        self.assertEqual(result.candidate_ex_date, date(2024, 7, 10))
        self.assertEqual(result.candidate_last_buy_date, date(2024, 7, 9))

    def test_requires_verified_calendar(self):
        with self.assertRaises(ValueError):
            candidate_dividend_dates(
                date(2024, 7, 11),
                [date(2024, 7, 10), date(2024, 7, 11)],
                calendar_source="unverified bars",
                calendar_verified=False,
            )

    def test_returns_none_when_calendar_is_too_short(self):
        result = self.map_dates(date(2023, 5, 11), [date(2023, 5, 11)])
        self.assertIsNone(result)

    def test_deduplicates_and_sorts_calendar_sessions(self):
        result = self.map_dates(
            date(2024, 7, 11),
            [date(2024, 7, 11), date(2024, 7, 10), date(2024, 7, 10), date(2024, 7, 9)],
        )
        self.assertEqual(result.candidate_ex_date, date(2024, 7, 11))
        self.assertEqual(result.candidate_last_buy_date, date(2024, 7, 10))


if __name__ == "__main__":
    unittest.main()
