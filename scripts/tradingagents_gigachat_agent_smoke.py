"""One-request fallback integration test: simulated primary failure -> real GigaChat.

No market data, trading signals, broker APIs, or order placement are used.
The primary-provider failure is simulated locally; only GigaChat makes a network call.
"""
import os

from tradingagents_public_signal_review import GigaChatInvoker, ask


class SimulatedPrimaryAuthError(Exception):
    """Deterministic local failure that makes ask() move to the next provider."""
    response = type("Response", (), {"status_code": 401})()


class SimulatedUnavailablePrimary:
    def invoke(self, _prompt):
        raise SimulatedPrimaryAuthError("simulated primary provider unavailable")


def main():
    if not os.getenv("GIGACHAT_AUTH_KEY"):
        raise SystemExit("GIGACHAT_AGENT_SMOKE_FAIL: GIGACHAT_AUTH_KEY missing")
    if os.getenv("GROQ_API_KEY") or os.getenv("OPENROUTER_API_KEY"):
        raise SystemExit("GIGACHAT_AGENT_SMOKE_FAIL: test must not receive Groq/OpenRouter credentials")

    configured_model = os.getenv("GIGACHAT_MODEL", "GigaChat")
    chain = [
        ("groq", "simulated-primary", SimulatedUnavailablePrimary()),
        ("gigachat", configured_model, GigaChatInvoker(configured_model)),
    ]
    print("FALLBACK_TEST: primary failure is simulated locally; no Groq/OpenRouter API call")
    result = ask(
        chain,
        "integration test agent",
        {"test_case": "synthetic provider fallback", "market_data": None, "trading_signal": None},
        "This is a provider integration test, not a market or trading task. "
        "Return status PASS and agent fallback_agent. Do not invent market facts.",
        '{"status":"PASS","agent":"fallback_agent","reason":"..."}',
    )
    if result.get("status") != "PASS" or result.get("agent") != "fallback_agent":
        raise SystemExit("GIGACHAT_AGENT_SMOKE_FAIL: model response did not satisfy the test schema")
    print(f"GIGACHAT_AGENT_SMOKE_OK: model={chain[1][2].model}; fallback agent returned PASS")


if __name__ == "__main__":
    main()
