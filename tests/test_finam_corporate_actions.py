"""Tests for read-only Finam corporate-action event retrieval.

The REST gateway uses the protobuf enum identifier ASC and requires limit.
"""
import unittest
from datetime import date
from urllib.parse import urlparse, parse_qs

from research_agent.finam_corporate_actions import (
    FinamRequestError, fetch_event_pages, fetch_instrument_corporate_actions,
)


class CorporateActionFetchTests(unittest.TestCase):
    def test_paginates_until_terminal_page_and_preserves_dotted_query_keys(self):
        calls = []
        def requester(url, token):
            calls.append((url, token))
            query = parse_qs(urlparse(url).query)
            offset = int(query["offset"][0])
            self.assertEqual(query["sort_direction"], ["ASC"])
            self.assertIn("limit", query)
            if offset == 0:
                return {"dividends": [{"date": {"year": 2025, "month": 1, "day": 1}}],
                        "pagination": {"has_next": True}}
            return {"dividends": [{"date": {"year": 2025, "month": 2, "day": 1}}],
                    "pagination": {"has_next": False}}
        result = fetch_event_pages(
            "SBER@MISX", "/v1/past-dividends", "dividends", "test-token",
            date(2021, 1, 1), date(2026, 1, 1), requester=requester, page_size=1,
        )
        self.assertEqual(result["status"], "OK")
        self.assertEqual(len(result["events"]), 2)
        self.assertEqual(len(calls), 2)
        self.assertTrue(all(call[1] == "test-token" for call in calls))
        self.assertIn("date_from.year=2021", calls[0][0])
        self.assertNotIn("date_from%2Eyear", calls[0][0])

    def test_400_date_query_retries_without_dates_and_filters_locally(self):
        calls = []
        def requester(url, token):
            calls.append(url)
            query = parse_qs(urlparse(url).query)
            self.assertEqual(query["sort_direction"], ["ASC"])
            self.assertIn("limit", query)
            if "date_from.year" in query:
                raise FinamRequestError("HTTP_400", "invalid date query")
            return {"dividends": [
                {"date": {"year": 2020, "month": 1, "day": 2}},
                {"date": {"year": 2024, "month": 5, "day": 6}},
                {"date": {"year": 2027, "month": 1, "day": 2}},
                {"issuer": "undated vendor row"},
            ], "pagination": {"has_next": False}}
        result = fetch_event_pages(
            "SBER@MISX", "/v1/past-dividends", "dividends", "token",
            date(2021, 1, 1), date(2026, 1, 1), requester=requester,
        )
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["date_filter_mode"], "local_fallback")
        self.assertEqual(len(result["events"]), 1)
        self.assertEqual(result["events"][0]["date"]["year"], 2024)
        self.assertEqual(result["raw_event_count"], 4)
        self.assertEqual(result["undated_event_count"], 1)
        self.assertEqual(len(result["raw_events"]), 4)

    def test_exact_duplicate_events_are_flagged_and_raw_rows_preserved(self):
        duplicate = {"exec_date": {"year": 2024, "month": 2, "day": 19},
                     "old_ratio": {"value": "1.0"},
                     "new_ratio": {"value": "100.0"},
                     "convertation_type": "CONVTYPE_UNKNOWN"}
        distinct = {"exec_date": {"year": 2025, "month": 3, "day": 25},
                    "old_ratio": {"value": "1.0"},
                    "new_ratio": {"value": "10.0"},
                    "convertation_type": "CONVTYPE_UNKNOWN"}
        def requester(url, token):
            return {"splits": [duplicate, dict(duplicate), distinct],
                    "pagination": {"has_next": False}}
        result = fetch_event_pages(
            "TRNFP@MISX", "/v1/splits/past", "splits", "token",
            date(2021, 1, 1), date(2026, 1, 1), requester=requester,
        )
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["raw_event_count"], 3)
        self.assertEqual(len(result["raw_events"]), 3)
        self.assertEqual(len(result["events"]), 2)
        self.assertEqual(result["duplicate_events_removed"], 1)
        self.assertEqual(result["undated_event_count"], 0)

    def test_fund_does_not_request_split_endpoint(self):
        calls = []
        def requester(url, token):
            calls.append(url)
            return {"dividends": [], "pagination": {"has_next": False}}
        result = fetch_instrument_corporate_actions(
            "SBMM@MISX", "fund", "token", date(2021, 1, 1), date(2026, 1, 1),
            requester=requester,
        )
        self.assertEqual(len(calls), 1)
        self.assertIn("/v1/past-dividends?", calls[0])
        self.assertEqual(result["splits"]["status"], "NOT_APPLICABLE")
        self.assertIn("RECORD_DATE", result["adjustment_status"])

    def test_equity_requests_dividends_and_splits(self):
        calls = []
        def requester(url, token):
            calls.append(url)
            key = "splits" if "/splits/past" in url else "dividends"
            return {key: [], "pagination": {"has_next": False}}
        result = fetch_instrument_corporate_actions(
            "SBER@MISX", "equity", "token", date(2021, 1, 1), date(2026, 1, 1),
            requester=requester,
        )
        self.assertEqual(len(calls), 2)
        self.assertTrue(all("sort_direction=ASC" in url for url in calls))
        self.assertEqual(result["dividends"]["status"], "OK")
        self.assertEqual(result["splits"]["status"], "OK")

    def test_request_failure_is_sanitized_and_diagnostic(self):
        def requester(url, token):
            raise FinamRequestError("HTTP_403", "secret=abc account_id=123 invalid token")
        result = fetch_event_pages(
            "SBER@MISX", "/v1/past-dividends", "dividends", "token",
            date(2021, 1, 1), date(2026, 1, 1), requester=requester,
        )
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertEqual(result["error_code"], "HTTP_403")
        self.assertIn("redacted", result["error_detail"])
        self.assertNotIn("abc", str(result))
        self.assertNotIn("123", str(result))

    def test_invalid_endpoint_rejected(self):
        with self.assertRaises(ValueError):
            fetch_event_pages(
                "SBER@MISX", "/v1/orders", "orders", "token",
                date(2021, 1, 1), date(2026, 1, 1), requester=lambda *_: {},
            )


    def test_page_limit_only_reported_when_more_pages_remain(self):
        def terminal_requester(url, token):
            return {"dividends": [{"date": {"year": 2025, "month": 1, "day": 1}}],
                    "pagination": {"has_next": False}}
        terminal = fetch_event_pages(
            "SBER@MISX", "/v1/past-dividends", "dividends", "token",
            date(2021, 1, 1), date(2026, 1, 1), requester=terminal_requester,
            page_size=1, max_pages=1,
        )
        self.assertEqual(terminal["status"], "OK")

        def continuing_requester(url, token):
            return {"dividends": [{"date": {"year": 2025, "month": 1, "day": 1}}],
                    "pagination": {"has_next": True}}
        limited = fetch_event_pages(
            "SBER@MISX", "/v1/past-dividends", "dividends", "token",
            date(2021, 1, 1), date(2026, 1, 1), requester=continuing_requester,
            page_size=1, max_pages=1,
        )
        self.assertEqual(limited["status"], "PAGE_LIMIT_REACHED")

        calls = {"n": 0}
        def empty_terminal_requester(url, token):
            calls["n"] += 1
            if calls["n"] == 1:
                return {"dividends": [{"date": {"year": 2025, "month": 1, "day": 1}}],
                        "pagination": {"has_next": True}}
            return {"dividends": [], "pagination": {"has_next": False}}
        terminal_empty = fetch_event_pages(
            "SBER@MISX", "/v1/past-dividends", "dividends", "token",
            date(2021, 1, 1), date(2026, 1, 1), requester=empty_terminal_requester,
            page_size=1, max_pages=2,
        )
        self.assertEqual(terminal_empty["status"], "OK")
        self.assertEqual(terminal_empty["pages"], 2)

    def test_unknown_asset_class_is_rejected(self):
        with self.assertRaises(ValueError):
            fetch_instrument_corporate_actions(
                "SBER@MISX", "future", "token", date(2021, 1, 1), date(2026, 1, 1),
                requester=lambda *_: {"dividends": [], "pagination": {"has_next": False}},
            )


if __name__ == "__main__":
    unittest.main()
