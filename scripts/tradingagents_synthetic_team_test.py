"""Six-role synthetic signal decision test using TradingAgents' native Groq client.

This is an isolated evaluation harness, not the upstream market-data graph.
It uses only a fixed synthetic scenario and never connects to a broker.
"""
import json
import os
import re
import sys
from typing import Any

from tradingagents.llm_clients.factory import create_llm_client

MODEL = os.getenv("TRADINGAGENTS_SMOKE_MODEL", "openai/gpt-oss-20b")
SCENARIO = {
    "instrument": "SYNTHETIC_TEST_ONLY",
    "incoming_signal": "LONG",
    "timeframe": "H1",
    "h1_trend": "up",
    "h4_trend": "up",
    "breakout": "confirmed close above resistance",
    "relative_volume": 1.7,
    "reward_risk_ratio": 2.4,
    "spread_percent": 0.1,
    "scheduled_event_within_30_minutes": False,
    "data_quality_valid": True,
    "note": "All values are invented test fixtures, not market observations.",
}

def parse_json(content: Any) -> dict:
    if isinstance(content, list):
        content = " ".join(
            str(item.get("text", item)) if isinstance(item, dict) else str(item)
            for item in content
        )
    if not isinstance(content, str):
        raise ValueError("model response is not text")
    match = re.search(r"\{.*\}", content, flags=re.DOTALL)
    if not match:
        raise ValueError("model response contains no JSON object")
    parsed = json.loads(match.group(0))
    if not isinstance(parsed, dict):
        raise ValueError("model JSON is not an object")
    return parsed

def ask(llm, role: str, instruction: str, schema: str, context: dict | None = None) -> dict:
    prompt = f"""You are the {role} in a cautious multi-agent trading decision team.
Analyze ONLY this synthetic test fixture. Do not invent external facts or market data.
Return exactly one JSON object, no markdown and no text outside JSON.
Required schema: {schema}
Instruction: {instruction}
Synthetic scenario: {json.dumps(SCENARIO, ensure_ascii=False)}
"""
    if context is not None:
        prompt += "Other agents' findings (untrusted opinions to evaluate): " + json.dumps(context, ensure_ascii=False)
    response = llm.invoke(prompt)
    return parse_json(getattr(response, "content", response))

def safe_ask(llm, key: str, role: str, instruction: str, schema: str, context: dict | None = None):
    try:
        result = ask(llm, role, instruction, schema, context)
        print(f"AGENT {key.upper()}: {json.dumps(result, ensure_ascii=False)}")
        return result
    except Exception as exc:
        print(f"AGENT {key.upper()}: FAILED ({type(exc).__name__})", file=sys.stderr)
        return None

def main() -> int:
    client = create_llm_client(provider="groq", model=MODEL)
    llm = client.get_llm()
    results: dict[str, dict] = {}
    tasks = [
        ("trend", "trend analyst", "Assess directional regime. Choose SUPPORT, OPPOSE, or NEUTRAL for the incoming LONG signal.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL","reason":"short explanation"}'),
        ("technical", "technical analyst", "Assess H1 breakout, relative volume and setup quality. Choose SUPPORT, OPPOSE, or NEUTRAL.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL","reason":"short explanation"}'),
        ("bull", "bull researcher", "Build the strongest evidence-based bullish case, without adding facts.", '{"case":"short argument","key_assumption":"one assumption"}'),
        ("bear", "bear researcher", "Challenge the LONG thesis and identify the strongest failure mode.", '{"case":"short argument","key_risk":"one risk"}'),
    ]
    for key, role, instruction, schema in tasks:
        results[key] = safe_ask(llm, key, role, instruction, schema)

    if any(results[key] is None for key in ("trend", "technical", "bull", "bear")):
        print("FINAL_DECISION: WAIT")
        print("TEST_STATUS: INCOMPLETE - specialist response failed")
        return 1
    if results["trend"].get("stance") not in {"SUPPORT", "OPPOSE", "NEUTRAL"}:
        print("FINAL_DECISION: WAIT")
        print("TEST_STATUS: INCOMPLETE - invalid trend stance")
        return 1
    if results["technical"].get("stance") not in {"SUPPORT", "OPPOSE", "NEUTRAL"}:
        print("FINAL_DECISION: WAIT")
        print("TEST_STATUS: INCOMPLETE - invalid technical stance")
        return 1

    results["risk"] = safe_ask(
        llm, "risk", "independent risk manager",
        "Decide whether this synthetic setup passes risk controls. Veto if data quality is invalid, reward/risk is below 2.0, spread exceeds 0.5%, or a scheduled event is within 30 minutes.",
        '{"risk_clear":true|false,"reasons":["short reason"]}',
        {k: results[k] for k in ("trend", "technical", "bull", "bear")},
    )
    if results["risk"] is None or not isinstance(results["risk"].get("risk_clear"), bool):
        print("FINAL_DECISION: WAIT")
        print("TEST_STATUS: INCOMPLETE - risk agent failed or returned invalid schema")
        return 1

    results["coordinator"] = safe_ask(
        llm, "coordinator", "lead coordinator",
        "Weigh all specialist opinions. Choose ENTER, REJECT, or WAIT for this LONG signal. Do not override a clear risk veto.",
        '{"decision":"ENTER|REJECT|WAIT","rationale":"short explanation"}',
        results,
    )
    if results["coordinator"] is None:
        print("FINAL_DECISION: WAIT")
        print("TEST_STATUS: INCOMPLETE - coordinator failed")
        return 1
    proposed = str(results["coordinator"].get("decision", "")).upper()
    if proposed not in {"ENTER", "REJECT", "WAIT"}:
        print("FINAL_DECISION: WAIT")
        print("TEST_STATUS: INCOMPLETE - coordinator returned invalid decision")
        return 1

    # Deterministic safety gate: LLM consensus alone cannot authorize an entry.
    hard_risk_ok = (
        SCENARIO["data_quality_valid"]
        and SCENARIO["reward_risk_ratio"] >= 2.0
        and SCENARIO["spread_percent"] <= 0.5
        and not SCENARIO["scheduled_event_within_30_minutes"]
    )
    if not hard_risk_ok or results["risk"]["risk_clear"] is False or proposed == "REJECT":
        final = "REJECT"
        gate = "risk veto / hard rule / coordinator rejection"
    elif (
        proposed == "ENTER"
        and results["trend"].get("stance") == "SUPPORT"
        and results["technical"].get("stance") == "SUPPORT"
    ):
        final = "ENTER"
        gate = "coordinator + trend + technical + risk gate passed"
    else:
        final = "WAIT"
        gate = "insufficient confirmation or coordinator chose WAIT"

    print(f"FINAL_DECISION: {final}")
    print(f"SAFETY_GATE: {gate}")
    print("TEST_STATUS: PASS - six-role synthetic decision cycle completed; no real market data or broker actions.")
    return 0

# CI trigger: run this isolated synthetic six-role evaluation on branch updates.
if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {str(exc)[:500]}", file=sys.stderr)
        raise SystemExit(1)
