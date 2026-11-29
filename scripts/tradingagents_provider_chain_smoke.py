"""Three-provider connectivity smoke test: one synthetic request per provider.

Each provider is tested independently; one failure never prevents later checks.
No market data, signals, portfolios, broker connections or order placement.
"""
import os
import sys
from pathlib import Path

from tradingagents.llm_clients.factory import create_llm_client
from tradingagents_public_signal_review import GigaChatInvoker


def check(name, client, marker):
    try:
        response = client.invoke(f"Reply with exactly this token: {marker}")
        content = getattr(response, "content", response)
        if isinstance(content, list):
            content = " ".join(str(x.get("text", x)) if isinstance(x, dict) else str(x) for x in content)
        if not isinstance(content, str) or marker not in content:
            raise RuntimeError("unexpected response content")
        print(f"PROVIDER_OK: {name}")
        return True
    except Exception as exc:
        # Keep the error useful without exposing request headers or credentials.
        detail = str(exc).replace(os.getenv("GROQ_API_KEY", "__NO_GROQ__"), "[REDACTED]")
        detail = detail.replace(os.getenv("OPENROUTER_API_KEY", "__NO_OPENROUTER__"), "[REDACTED]")
        detail = detail.replace(os.getenv("GIGACHAT_AUTH_KEY", "__NO_GIGACHAT__"), "[REDACTED]")
        print(f"PROVIDER_FAIL: {name}: {type(exc).__name__}: {detail[:500]}")
        return False


def main():
    required = ("GROQ_API_KEY", "OPENROUTER_API_KEY", "GIGACHAT_AUTH_KEY")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise SystemExit("PROVIDER_CHAIN_FAIL: missing required GitHub secrets: " + ", ".join(missing))

    ca_bundle = os.getenv("GIGACHAT_CA_BUNDLE")
    if not ca_bundle or not Path(ca_bundle).is_file():
        raise SystemExit("PROVIDER_CHAIN_FAIL: GigaChat CA bundle unavailable")

    specs = [
        ("Groq", lambda: create_llm_client(provider="groq", model=os.getenv("TRADINGAGENTS_SMOKE_MODEL", "openai/gpt-oss-20b")).get_llm(), "GROQ_PROVIDER_OK"),
        ("OpenRouter Free", lambda: create_llm_client(provider="openrouter", model=os.getenv("OPENROUTER_MODEL", "openrouter/free")).get_llm(), "OPENROUTER_PROVIDER_OK"),
        ("GigaChat", lambda: GigaChatInvoker(os.getenv("GIGACHAT_MODEL", "GigaChat")), "GIGACHAT_PROVIDER_OK"),
    ]
    results = []
    for name, factory, marker in specs:
        try:
            client = factory()
            results.append((name, check(name, client, marker)))
        except Exception as exc:
            print(f"PROVIDER_FAIL: {name}: initialization {type(exc).__name__}: {str(exc)[:400]}")
            results.append((name, False))

    passed = sum(ok for _, ok in results)
    print("PROVIDER_SUMMARY: " + ", ".join(f"{name}={'PASS' if ok else 'FAIL'}" for name, ok in results))
    print(f"SAFETY: {passed}/3 provider checks completed; synthetic prompts only; no market data, signals, portfolio, broker or order actions.")
    if passed != len(results):
        raise SystemExit(1)
    print("PROVIDER_CHAIN_SMOKE_OK: all three providers answered one synthetic request each.")


if __name__ == "__main__":
    main()
