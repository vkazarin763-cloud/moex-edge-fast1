"""Three-provider connectivity smoke test: one synthetic request per provider.

Checks Groq, OpenRouter Free and GigaChat independently. No market data,
signals, portfolios, broker connections or order placement are used.
"""
import os
import ssl
import sys
from pathlib import Path

from tradingagents.llm_clients.factory import create_llm_client
from tradingagents_public_signal_review import GigaChatInvoker


def check(name, client, marker):
    response = client.invoke(f"Reply with exactly this token: {marker}")
    content = getattr(response, "content", response)
    if isinstance(content, list):
        content = " ".join(str(x.get("text", x)) if isinstance(x, dict) else str(x) for x in content)
    if not isinstance(content, str) or marker not in content:
        raise RuntimeError(f"{name} returned an unexpected response")
    print(f"PROVIDER_OK: {name}")


def main():
    required = ("GROQ_API_KEY", "OPENROUTER_API_KEY", "GIGACHAT_AUTH_KEY")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise SystemExit("PROVIDER_CHAIN_FAIL: missing required GitHub secrets: " + ", ".join(missing))

    ca_bundle = os.getenv("GIGACHAT_CA_BUNDLE")
    if not ca_bundle or not Path(ca_bundle).is_file():
        raise SystemExit("PROVIDER_CHAIN_FAIL: GigaChat CA bundle unavailable")

    specs = [
        ("Groq", create_llm_client(provider="groq", model=os.getenv("TRADINGAGENTS_SMOKE_MODEL", "openai/gpt-oss-20b")).get_llm(), "GROQ_PROVIDER_OK"),
        ("OpenRouter Free", create_llm_client(provider="openrouter", model=os.getenv("OPENROUTER_MODEL", "openrouter/free")).get_llm(), "OPENROUTER_PROVIDER_OK"),
        ("GigaChat", GigaChatInvoker(os.getenv("GIGACHAT_MODEL", "GigaChat")), "GIGACHAT_PROVIDER_OK"),
    ]
    for name, client, marker in specs:
        check(name, client, marker)

    print("PROVIDER_CHAIN_SMOKE_OK: all three free-tier providers answered one synthetic request each.")
    print("SAFETY: no market data, signals, portfolio, broker or order actions.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # Never print environment values or request headers.
        print(f"PROVIDER_CHAIN_FAIL: {type(exc).__name__}: {str(exc)[:400]}", file=sys.stderr)
        raise SystemExit(1)
