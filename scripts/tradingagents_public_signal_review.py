"""Evaluate public MOEX signal candidates with the six-role Groq team.

Historical public posts only. Unknown fields stay unknown; no market-data lookup,
no broker connection, no order placement. This is a shadow triage, not a backtest.
"""
import json
import os
import sys
from pathlib import Path

from tradingagents.llm_clients.factory import create_llm_client

MODEL = os.getenv("TRADINGAGENTS_SMOKE_MODEL", "openai/gpt-oss-20b")
DATA = Path("data/research/public_moex_signal_samples_2026-11-29.json")


def ask(llm, role, signal, instruction, schema, context=None):
    prompt = f"""You are {role} in a cautious six-role review team.
Review ONLY this public signal record. Do not fetch or invent current prices,
technical indicators, events, or missing values. Explicitly treat null/unknown as unknown.
This is a historical public idea, not a live instruction.
Return exactly one JSON object matching: {schema}
Task: {instruction}
Signal record: {json.dumps(signal, ensure_ascii=False)}
Other role findings: {json.dumps(context or {}, ensure_ascii=False)}
"""
    response = llm.invoke(prompt)
    content = getattr(response, "content", response)
    if isinstance(content, list):
        content = " ".join(str(x.get("text", x)) if isinstance(x, dict) else str(x) for x in content)
    if not isinstance(content, str):
        raise ValueError("non-text model response")
    start, end = content.find("{"), content.rfind("}")
    if start < 0 or end < start:
        raise ValueError("missing JSON object")
    result = json.loads(content[start:end + 1])
    if not isinstance(result, dict):
        raise ValueError("JSON response is not an object")
    return result


def main():
    dataset = json.loads(DATA.read_text(encoding="utf-8"))
    llm = create_llm_client(provider="groq", model=MODEL).get_llm()
    completed = 0
    failed = 0
    for signal in dataset["signals"]:
        print(f"\\n===== PUBLIC SIGNAL: {signal['id']} | {signal['instrument']} {signal['direction']} =====")
        findings = {}
        roles = [
            ("trend", "trend analyst", "Assess what trend evidence is actually present. Return stance SUPPORT/OPPOSE/NEUTRAL/UNKNOWN.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL|UNKNOWN","reason":"..."}'),
            ("technical", "technical analyst", "Assess setup quality using only stated values. Return stance SUPPORT/OPPOSE/NEUTRAL/UNKNOWN.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL|UNKNOWN","reason":"..."}'),
            ("bull", "bull researcher", "Give the strongest case for the published direction, using only source facts.", '{"case":"...","assumptions":["..."]}'),
            ("bear", "bear researcher", "Challenge the published idea and identify failure modes and missing evidence.", '{"case":"...","risks":["..."]}'),
        ]
        try:
            for key, role, task, schema in roles:
                findings[key] = ask(llm, role, signal, task, schema)
                print(f"AGENT_{key.upper()}: {json.dumps(findings[key], ensure_ascii=False)}")
            findings["risk"] = ask(
                llm, "independent risk manager", signal,
                "Return risk_clear=true only if entry, stop, target, current price, H1/H4 confirmation, spread, volume and event risk are all adequately known; veto stated R/R below 2.0. Otherwise false.",
                '{"risk_clear":true|false,"reasons":["..."]}', findings)
            print(f"AGENT_RISK: {json.dumps(findings['risk'], ensure_ascii=False)}")
            findings["coordinator"] = ask(
                llm, "lead coordinator", signal,
                "Choose ENTER, REJECT or WAIT based only on the evidence and role findings. Missing critical data means WAIT; never invent it.",
                '{"decision":"ENTER|REJECT|WAIT","rationale":"..."}', findings)
            print(f"AGENT_COORDINATOR: {json.dumps(findings['coordinator'], ensure_ascii=False)}")
            rr = signal.get("stated_reward_risk_ratio")
            required_missing = any(signal.get(k) is None for k in ("entry_price", "target_price", "stop_price"))
            if rr is not None and rr < 2.0:
                final = "REJECT"
                gate = "stated reward/risk below 2.0"
            elif required_missing or signal.get("missing_fields"):
                final = "WAIT"
                gate = "critical fields missing; no inference allowed"
            elif findings["risk"].get("risk_clear") is not True:
                final = "WAIT"
                gate = "risk manager did not clear"
            elif (findings["coordinator"].get("decision") == "ENTER"
                  and findings["trend"].get("stance") == "SUPPORT"
                  and findings["technical"].get("stance") == "SUPPORT"):
                final = "ENTER"
                gate = "all evidence and confirmations passed"
            else:
                final = "WAIT"
                gate = "insufficient confirmation"
            print(f"FINAL_DECISION: {final}")
            print(f"SAFETY_GATE: {gate}")
            completed += 1
        except Exception as exc:
            print(f"FINAL_DECISION: WAIT (incomplete review: {type(exc).__name__}: {str(exc)[:160]})")
            failed += 1
    print(f"\\nPUBLIC_SIGNALS_COMPLETED: {completed}/{len(dataset['signals'])}")
    print(f"PUBLIC_SIGNALS_INCOMPLETE: {failed}")
    if failed or completed != len(dataset["signals"]):
        return 1
    print("PUBLIC_SIGNAL_SUITE_STATUS: PASS - reviews complete; no live data or broker actions.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {str(exc)[:300]}", file=sys.stderr)
        raise SystemExit(1)
