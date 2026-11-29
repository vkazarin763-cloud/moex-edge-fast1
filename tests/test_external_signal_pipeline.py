import unittest
from unittest.mock import patch

from research_agent.external_signal_pipeline import ai_classify, configured_groq_model, parse_signal, parse_signal_details


class ExternalSignalParserTests(unittest.TestCase):
    @patch.dict("os.environ", {"GROQ_MODEL": ""})
    def test_empty_groq_model_uses_safe_default(self):
        self.assertEqual(configured_groq_model(), "openai/gpt-oss-20b")

    @patch.dict("os.environ", {"GROQ_MODEL": "custom/model"})
    def test_configured_groq_model_is_preserved(self):
        self.assertEqual(configured_groq_model(), "custom/model")

    def test_explicit_single_ticker_direction_is_accepted(self):
        self.assertEqual(parse_signal_details("Trading idea: LONG SBER"), ("SBER", "LONG", "accepted"))

    def test_retrospective_trade_report_is_rejected(self):
        self.assertEqual(parse_signal_details("Почему SHORT ALRS закрылся с убытком"), (None, None, "retrospective"))

    def test_multiple_tickers_are_rejected(self):
        self.assertEqual(parse_signal_details("SBER LONG versus GAZP"), (None, None, "multiple_tickers"))

    def test_missing_direction_is_rejected(self):
        self.assertEqual(parse_signal_details("SBER shares outlook"), (None, None, "no_direction"))

    def test_conflicting_directions_are_rejected(self):
        self.assertEqual(parse_signal_details("SBER LONG and SHORT"), (None, None, "multiple_directions"))

    def test_legacy_parser_interface_is_preserved(self):
        self.assertEqual(parse_signal("LONG SBER"), ("SBER", "LONG"))

    @patch("research_agent.external_signal_pipeline.call_ai")
    def test_ai_can_infer_direction_without_explicit_long_short(self, mocked):
        mocked.return_value = {"symbol": "SBER", "direction": "LONG", "confidence": 0.82,
                               "rationale": "Positive current earnings outlook"}
        result = ai_classify("Сбербанк показал рост прибыли и повысил прогноз")
        self.assertEqual(result["symbol"], "SBER")
        self.assertEqual(result["direction"], "LONG")
        self.assertEqual(result["direction_source"], "AI")

    @patch("research_agent.external_signal_pipeline.call_ai")
    def test_ai_neutral_or_low_confidence_is_not_a_signal(self, mocked):
        mocked.return_value = {"symbol": "SBER", "direction": "NEUTRAL", "confidence": 0.99}
        self.assertIsNone(ai_classify("Обзор рынка без торговой идеи"))
        mocked.return_value = {"symbol": "SBER", "direction": "SHORT", "confidence": 0.51}
        self.assertIsNone(ai_classify("Слабый неподтверждённый тезис"))


if __name__ == "__main__":
    unittest.main()
