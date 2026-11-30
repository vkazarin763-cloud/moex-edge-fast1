"""Safety guard: weekly research uses only market-data and corporate-action endpoints."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_finam_weekly_strategy_batch.py"
WORKFLOW = ROOT / ".github" / "workflows" / "finam-weekly-strategy-batch.yml"


class WeeklyBatchEndpointScopeTests(unittest.TestCase):
    def test_batch_has_no_account_or_order_endpoint_dependency(self):
        source = SCRIPT.read_text(encoding="utf-8")
        for forbidden in ("FINAM_ACCOUNT_ID", "account_id", "/v1/assets/", "/v1/accounts/", "/v1/orders", "/sltp-orders"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)

    def test_batch_uses_only_market_data_and_corporate_action_collectors(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("client.fetch_bars(", source)
        self.assertIn("fetch_instrument_corporate_actions(", source)
        self.assertIn("endpoint_scope", source)

    def test_workflow_does_not_pass_account_secret_to_research_batch(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("FINAM_API_SECRET", workflow)
        self.assertNotIn("FINAM_ACCOUNT_ID", workflow)


if __name__ == "__main__":
    unittest.main()
