import unittest

from research_agent.external_signal_pipeline import parse_signal, parse_signal_details


class ExternalSignalParserTests(unittest.TestCase):
    def test_explicit_single_ticker_direction_is_accepted(self):
        self.assertEqual(parse_signal_details("Trading idea: LONG SBER"), ("SBER", "LONG", "accepted"))

    def test_retrospective_trade_report_is_rejected(self):
        self.assertEqual(parse_signal_details("Why the SHORT ALRS trade closed at a loss"), (None, None, "retrospective"))

    def test_multiple_tickers_are_rejected(self):
        self.assertEqual(parse_signal_details("SBER LONG versus GAZP"), (None, None, "multiple_tickers"))

    def test_missing_direction_is_rejected(self):
        self.assertEqual(parse_signal_details("SBER shares outlook"), (None, None, "no_direction"))

    def test_conflicting_directions_are_rejected(self):
        self.assertEqual(parse_signal_details("SBER LONG and SHORT"), (None, None, "multiple_directions"))

    def test_legacy_parser_interface_is_preserved(self):
        self.assertEqual(parse_signal("LONG SBER"), ("SBER", "LONG"))


if __name__ == "__main__":
    unittest.main()
