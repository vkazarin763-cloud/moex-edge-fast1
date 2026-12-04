import unittest
from datetime import datetime, timezone
from unittest.mock import Mock, patch

from research_agent.external_signal_pipeline import (ai_classify, configured_groq_model, parse_signal, quote,
                                                       parse_signal_details, run_agent_smoke_test, ai_signal_is_valid, rss_query_url)


class ExternalSignalParserTests(unittest.TestCase):
    @patch.dict("os.environ", {"GROQ_MODEL": ""})
    def test_empty_groq_model_uses_safe_default(self):
        self.assertEqual(configured_groq_model(), "openai/gpt-oss-20b")

    @patch.dict("os.environ", {"GROQ_MODEL": "custom/model"})
    def test_configured_groq_model_is_preserved(self):
        self.assertEqual(configured_groq_model(), "custom/model")

    def test_rss_query_uses_a_rolling_after_date_filter(self):
        url = "https://news.google.com/rss/search?q=SBER%20when%3A1d&hl=ru"
        ref = datetime(2026, 11, 29, 17, 0, tzinfo=timezone.utc)
        self.assertIn("after%3A2026-11-28", rss_query_url(url, ref))
        self.assertNotIn("when%3A1d", rss_query_url(url, ref))

    def test_explicit_single_ticker_direction_is_accepted(self):
        self.assertEqual(parse_signal_details("Trading idea: LONG SBER"), ("SBER", "LONG", "accepted"))

    def test_russian_issuer_alias_is_mapped_to_moex_ticker(self):
        self.assertEqual(parse_signal_details("Сбербанк показал рост прибыли"), (None, None, "no_direction"))
        self.assertEqual(parse_signal_details("Газпром и Сбербанк объявили результаты"), (None, None, "multiple_tickers"))

    @patch("research_agent.external_signal_pipeline.call_ai")
    def test_ai_can_classify_company_name_without_ticker_symbol(self, mocked):
        mocked.return_value = {"symbol": "SBER", "direction": "LONG", "confidence": 0.82,
                               "rationale": "Positive current earnings outlook"}
        result = ai_classify("Сбербанк показал рост прибыли и повысил прогноз")
        self.assertEqual(result["symbol"], "SBER")
        self.assertEqual(result["direction"], "LONG")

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
    def test_smoke_test_runs_five_specialists_and_coordinator_without_trade(self, mocked):
        def response(system, user, purpose="unspecified"):
            if purpose == "coordinator":
                return {"decision": "CONFIRM", "confidence": 0.9, "rationale": "Test fixture"}
            if purpose == "specialist_risk":
                return {"stance": "NEUTRAL", "confidence": 0.9, "risk_block": False, "rationale": "Test"}
            return {"stance": "LONG", "confidence": 0.9, "risk_block": False, "rationale": "Test"}
        mocked.side_effect = response
        result = run_agent_smoke_test()
        self.assertEqual(result["mode"], "TEST_ONLY")
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["specialists_completed"], 5)
        self.assertTrue(result["coordinator_completed"])
        self.assertFalse(result["paper_trade_created"])
        self.assertFalse(result["live_orders_enabled"])
        self.assertEqual(mocked.call_count, 6)

    @patch("research_agent.external_signal_pipeline.call_ai")
    def test_ai_can_infer_direction_without_explicit_long_short(self, mocked):
        mocked.return_value = {"symbol": "SBER", "direction": "LONG", "confidence": 0.82,
                               "rationale": "Positive current earnings outlook"}
        result = ai_classify("Сбербанк показал рост прибыли и повысил прогноз")
        self.assertEqual(result["symbol"], "SBER")
        self.assertEqual(result["direction"], "LONG")
        self.assertEqual(result["direction_source"], "AI")

    @patch("research_agent.external_signal_pipeline.call_ai")
    def test_ai_does_not_choose_one_ticker_from_multi_ticker_article(self, mocked):
        mocked.return_value = {"symbol": "GAZP", "direction": "LONG", "confidence": 0.9,
                               "rationale": "Test"}
        self.assertIsNone(ai_classify("GAZP and VTBR are both discussed in this publication"))

    @patch("research_agent.external_signal_pipeline.call_ai")
    def test_ai_does_not_infer_short_from_temporary_service_outage(self, mocked):
        mocked.return_value = {"symbol": "OZON", "direction": "SHORT", "confidence": 0.95,
                               "rationale": "Temporary outage"}
        self.assertIsNone(ai_classify("Что происходит с Ozon: почему не работает, причины сбоев"))

    def test_pending_ai_signal_must_meet_quality_checks(self):
        self.assertFalse(ai_signal_is_valid({
            "symbol": "GAZP", "direction": "LONG", "classification_confidence": 0.7,
            "text": "GAZP market outlook"
        }))
        self.assertFalse(ai_signal_is_valid({
            "symbol": "OZON", "direction": "SHORT", "classification_confidence": 0.95,
            "text": "Что происходит с Ozon: почему не работает, причины сбоев"
        }))

    @patch("research_agent.external_signal_pipeline.call_ai")
    def test_ai_neutral_or_low_confidence_is_not_a_signal(self, mocked):
        mocked.return_value = {"symbol": "SBER", "direction": "NEUTRAL", "confidence": 0.99}
        self.assertIsNone(ai_classify("Обзор рынка без торговой идеи"))
        mocked.return_value = {"symbol": "SBER", "direction": "SHORT", "confidence": 0.51}
        self.assertIsNone(ai_classify("Слабый неподтверждённый тезис"))


    @patch.dict("os.environ", {"MOEX_CA_BUNDLE": ""})
    @patch("research_agent.external_signal_pipeline.time.sleep")
    @patch("research_agent.external_signal_pipeline.certifi.where", return_value="/test/ca-bundle.pem")
    @patch("research_agent.external_signal_pipeline.requests.get")
    def test_quote_retries_transient_ssl_errors_with_verified_ca_bundle(self, mocked_get, mocked_ca, mocked_sleep):
        response = Mock()
        response.json.return_value = {
            "marketdata": {
                "columns": ["SECID", "LAST", "UPDATETIME", "BOARDID"],
                "data": [["SBER", 250.5, "2026-12-04 10:00:00", "TQBR"]],
            }
        }
        response.raise_for_status.return_value = None
        mocked_get.side_effect = [
            __import__("requests").exceptions.SSLError("temporary TLS handshake failure"),
            __import__("requests").exceptions.SSLError("temporary TLS handshake failure"),
            response,
        ]
        result = quote("SBER")
        self.assertEqual(result["price"], 250.5)
        self.assertEqual(mocked_get.call_count, 3)
        self.assertEqual(mocked_get.call_args.kwargs["verify"], "/test/ca-bundle.pem")
        self.assertEqual([call.args[0] for call in mocked_sleep.call_args_list], [1, 2])


    @patch.dict("os.environ", {"MOEX_CA_BUNDLE": "/test/moex-ca-bundle.pem"})
    @patch("research_agent.external_signal_pipeline.os.path.isfile", return_value=True)
    @patch("research_agent.external_signal_pipeline.requests.get")
    @patch("research_agent.external_signal_pipeline.ssl.get_default_verify_paths")
    @patch("research_agent.external_signal_pipeline.certifi.where", return_value="/test/certifi.pem")
    def test_quote_prefers_pinned_moex_ca_bundle(self, mocked_ca, mocked_paths, mocked_get, mocked_isfile):
        mocked_paths.return_value = __import__("ssl").DefaultVerifyPaths(
            cafile="/etc/ssl/certs/ca-certificates.crt", capath=None,
            openssl_cafile_env="SSL_CERT_FILE", openssl_cafile="/etc/ssl/cert.pem",
            openssl_capath_env="SSL_CERT_DIR", openssl_capath="/etc/ssl/certs",
        )
        response = Mock()
        response.json.return_value = {
            "marketdata": {
                "columns": ["SECID", "LAST", "UPDATETIME", "BOARDID"],
                "data": [["ALRS", 45.25, "2026-12-04 10:00:00", "TQBR"]],
            }
        }
        response.raise_for_status.return_value = None
        mocked_get.return_value = response
        result = quote("ALRS")
        self.assertEqual(result["price"], 45.25)
        self.assertEqual(mocked_get.call_args.kwargs["verify"], "/test/moex-ca-bundle.pem")


    @patch.dict("os.environ", {"MOEX_CA_BUNDLE": ""})
    @patch("research_agent.external_signal_pipeline.ssl.get_default_verify_paths")
    @patch("research_agent.external_signal_pipeline.certifi.where", return_value="/test/certifi.pem")
    @patch("research_agent.external_signal_pipeline.requests.get")
    def test_quote_falls_back_to_system_ca_after_certificate_verify_failure(self, mocked_get, mocked_ca, mocked_paths):
        mocked_paths.return_value = __import__("ssl").DefaultVerifyPaths(
            cafile="/etc/ssl/certs/ca-certificates.crt",
            capath=None, openssl_cafile_env="SSL_CERT_FILE",
            openssl_cafile="/etc/ssl/cert.pem",
            openssl_capath_env="SSL_CERT_DIR", openssl_capath="/etc/ssl/certs",
        )
        response = Mock()
        response.json.return_value = {
            "marketdata": {
                "columns": ["SECID", "LAST", "UPDATETIME", "BOARDID"],
                "data": [["ALRS", 45.25, "2026-12-04 10:00:00", "TQBR"]],
            }
        }
        response.raise_for_status.return_value = None
        mocked_get.side_effect = [
            __import__("requests").exceptions.SSLError("CERTIFICATE_VERIFY_FAILED: self-signed certificate in certificate chain"),
            response,
        ]
        result = quote("ALRS")
        self.assertEqual(result["price"], 45.25)
        self.assertEqual(mocked_get.call_count, 2)
        self.assertEqual(mocked_get.call_args.kwargs["verify"], "/etc/ssl/certs/ca-certificates.crt")


    @patch.dict("os.environ", {"FINAM_API_SECRET": "test-secret", "MOEX_CA_BUNDLE": ""})
    @patch("research_agent.external_signal_pipeline.requests.post")
    @patch("research_agent.external_signal_pipeline.requests.get")
    @patch("research_agent.external_signal_pipeline.ssl.get_default_verify_paths")
    @patch("research_agent.external_signal_pipeline.certifi.where", return_value="/test/certifi.pem")
    def test_quote_falls_back_to_finam_after_moex_certificate_failure(self, mocked_ca, mocked_paths, mocked_get, mocked_post):
        mocked_paths.return_value = __import__("ssl").DefaultVerifyPaths(
            cafile="/etc/ssl/certs/ca-certificates.crt", capath=None,
            openssl_cafile_env="SSL_CERT_FILE", openssl_cafile="/etc/ssl/cert.pem",
            openssl_capath_env="SSL_CERT_DIR", openssl_capath="/etc/ssl/certs",
        )
        auth_response = Mock()
        auth_response.json.return_value = {"token": "test-jwt"}
        auth_response.raise_for_status.return_value = None
        mocked_post.return_value = auth_response
        quote_response = Mock()
        quote_response.json.return_value = {"quote": {
            "last": {"value": "45.25"}, "timestamp": "2026-12-04T10:30:00Z"
        }}
        quote_response.raise_for_status.return_value = None
        mocked_get.side_effect = [
            __import__("requests").exceptions.SSLError("CERTIFICATE_VERIFY_FAILED: self-signed certificate"),
            __import__("requests").exceptions.SSLError("CERTIFICATE_VERIFY_FAILED: self-signed certificate"),
            quote_response,
        ]
        import research_agent.external_signal_pipeline as pipeline
        pipeline._FINAM_QUOTE_TOKEN = None
        result = quote("ALRS")
        self.assertEqual(result["price"], 45.25)
        self.assertEqual(result["data_origin"], "FINAM Trade API LastQuote")
        self.assertIn("/v1/instruments/ALRS@MISX/quotes/latest", mocked_get.call_args.args[0])
        self.assertEqual(mocked_get.call_args.kwargs["headers"]["Authorization"], "Bearer test-jwt")


if __name__ == "__main__":
    unittest.main()
