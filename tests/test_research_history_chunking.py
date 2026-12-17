import unittest
from datetime import date

from unittest.mock import patch

from research_agent.cli import fetch_history_records_in_chunks
from research_agent.moex_iss import HistoryRecord


def record(day):
    return HistoryRecord(
        trade_date=date.fromisoformat(day),
        num_trades=10,
        open=100.0,
        high=102.0,
        low=99.0,
        close=101.0,
        volume=1000.0,
    )


class ChunkedMOEXHistoryTests(unittest.TestCase):
    def test_long_range_uses_contiguous_non_overlapping_annual_windows(self):
        calls = []

        def fake_fetch(ticker, date_from, date_till, *, board, trading_session):
            calls.append((ticker, date_from, date_till, board, trading_session))
            return [record(date_from), record(date_till)] if date_from != date_till else [record(date_from)]

        with patch("research_agent.cli.fetch_history_records", side_effect=fake_fetch):
            rows = fetch_history_records_in_chunks(
                "SBER", "2023-12-01", "2026-12-15"
            )

        self.assertEqual(
            [(x[1], x[2]) for x in calls],
            [
                ("2023-12-01", "2024-11-29"),
                ("2024-11-30", "2025-11-29"),
                ("2025-11-30", "2026-11-29"),
                ("2026-11-30", "2026-12-15"),
            ],
        )
        self.assertTrue(all(x[3:] == ("TQBR", 3) for x in calls))
        self.assertEqual([x.trade_date.isoformat() for x in rows], sorted({
            "2023-12-01", "2024-11-29", "2024-11-30",
            "2025-11-29", "2025-11-30", "2026-11-29",
            "2026-11-30", "2026-12-15",
        }))

    def test_rejects_rows_outside_requested_chunk(self):
        with patch(
            "research_agent.cli.fetch_history_records",
            return_value=[record("2024-01-03")],
        ):
            with self.assertRaisesRegex(ValueError, "outside requested chunk"):
                fetch_history_records_in_chunks(
                    "SBER", "2024-01-01", "2024-01-02", chunk_days=2
                )

    def test_rejects_invalid_range_and_chunk_size_before_network(self):
        with patch("research_agent.cli.fetch_history_records") as fetch:
            with self.assertRaises(ValueError):
                fetch_history_records_in_chunks(
                    "SBER", "2024-01-02", "2024-01-01"
                )
            with self.assertRaises(ValueError):
                fetch_history_records_in_chunks(
                    "SBER", "2024-01-01", "2024-01-02", chunk_days=0
                )
        fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
