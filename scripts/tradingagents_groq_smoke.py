"""Minimal provider smoke test for upstream TradingAgents v0.7.1.

This verifies the pinned framework's native Groq client without loading market
data, producing signals, touching portfolios, or placing orders.
"""
import os
import sys

from tradingagents.llm_clients.factory import create_llm_client


def main() -> int:
    model = os.getenv("TRADINGAGENTS_SMOKE_MODEL", "openai/gpt-oss-20b")
    client = create_llm_client(provider="groq", model=model)
    response = client.invoke("Reply with exactly: TRADINGAGENTS_GROQ_OK")
    content = getattr(response, "content", response)
    if not isinstance(content, str) or "TRADINGAGENTS_GROQ_OK" not in content:
        print("FAIL: Groq returned an unexpected response type or content.")
        return 1
    print(f"PASS: TradingAgents v0.7.1 Groq provider responded using model {model}.")
    print("PASS: no market data, signals, portfolio, or broker actions were used.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        # Do not print request objects, headers, environment values, or secrets.
        print(f"FAIL: {type(exc).__name__}: {str(exc)[:500]}", file=sys.stderr)
        raise SystemExit(1)
