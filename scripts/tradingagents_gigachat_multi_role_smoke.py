"""Six-role synthetic team test using GigaChat only; no market or broker access."""
import json
import os
from tradingagents_public_signal_review import GigaChatInvoker, ask

SCENARIO = {
    "test_case": "synthetic_sparse_evidence",
    "instrument": "SYNTHETIC-DEMO",
    "direction": "LONG",
    "market_data": None,
    "entry_price": None,
    "target_price": None,
    "stop_price": None,
    "h1_confirmation": None,
    "volume": None,
    "spread": None,
    "event_risk": None,
}

def require(condition, message):
    if not condition:
        raise SystemExit("GIGACHAT_MULTI_ROLE_FAIL: " + message)

def main():
    require(bool(os.getenv("GIGACHAT_AUTH_KEY")), "GIGACHAT_AUTH_KEY missing")
    require(not os.getenv("GROQ_API_KEY"), "Groq credentials must not be present")
    require(not os.getenv("OPENROUTER_API_KEY"), "OpenRouter credentials must not be present")
    model = os.getenv("GIGACHAT_MODEL", "GigaChat")
    chain = [("gigachat", model, GigaChatInvoker(model))]
    print("MULTI_ROLE_TEST: six distinct roles; GigaChat only; synthetic input")
    roles = [
        ("trend", "trend analyst", "Assess trend evidence only. With no market data, stance must be UNKNOWN.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL|UNKNOWN","reason":"..."}'),
        ("technical", "technical analyst", "Assess technical setup only. With no prices or indicators, stance must be UNKNOWN.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL|UNKNOWN","reason":"..."}'),
        ("bull", "bull researcher", "Give the strongest hypothetical bullish thesis, separating assumptions from facts. Invent no facts.", '{"case":"...","assumptions":["..."],"evidence":["..."]}'),
        ("bear", "bear researcher", "Challenge the idea and identify failure modes and missing evidence.", '{"case":"...","risks":["..."],"missing_evidence":["..."]}'),
    ]
    findings = {}
    for key, role, task, schema in roles:
        findings[key] = ask(chain, role, SCENARIO, task, schema)
        require(isinstance(findings[key], dict), key + " returned non-object")
        print("AGENT_" + key.upper() + ": " + json.dumps(findings[key], ensure_ascii=False))
    findings["risk"] = ask(
        chain, "independent risk manager", SCENARIO,
        "Risk clearance is impossible: entry, stop, target, market data, H1 confirmation, spread, volume and event risk are unknown. Set risk_clear=false.",
        '{"risk_clear":true|false,"reasons":["..."]}', findings)
    require(findings["risk"].get("risk_clear") is False, "risk manager failed to veto missing evidence")
    print("AGENT_RISK: " + json.dumps(findings["risk"], ensure_ascii=False))
    findings["coordinator"] = ask(
        chain, "lead coordinator", SCENARIO,
        "Synthesize the five findings. Critical evidence is absent and risk manager vetoed; choose WAIT. Never infer prices or facts.",
        '{"decision":"ENTER|REJECT|WAIT","rationale":"..."}', findings)
    require(findings["coordinator"].get("decision") == "WAIT", "coordinator did not choose WAIT")
    print("AGENT_COORDINATOR: " + json.dumps(findings["coordinator"], ensure_ascii=False))
    final_decision = "WAIT" if any(SCENARIO.get(k) is None for k in (
        "market_data", "entry_price", "target_price", "stop_price",
        "h1_confirmation", "volume", "spread", "event_risk")) else "REVIEW_REQUIRED"
    require(final_decision == "WAIT", "deterministic safety gate failed")
    print("DETERMINISTIC_SAFETY_GATE: WAIT (critical evidence absent)")
    print("GIGACHAT_MULTI_ROLE_SMOKE_OK: six roles completed; six GigaChat calls; no trading actions")

if __name__ == "__main__":
    main()
