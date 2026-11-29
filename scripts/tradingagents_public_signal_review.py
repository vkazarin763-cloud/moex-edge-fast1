"""Review historical public MOEX signals with a six-role Groq team.

No market-data lookup, broker connection, or order placement. Historical outcomes
are withheld from the agents and printed only after the decision to avoid leakage.
"""
import json
import os
import sys
import time
import ssl
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.parse
import urllib.request
from pathlib import Path
from tradingagents.llm_clients.factory import create_llm_client

MODEL = os.getenv("TRADINGAGENTS_SMOKE_MODEL", "openai/gpt-oss-20b")
PROVIDER_SPECS = [
    ("groq", MODEL, "GROQ_API_KEY"),
    ("openrouter", os.getenv("OPENROUTER_MODEL", "openrouter/free"), "OPENROUTER_API_KEY"),
    ("gigachat", os.getenv("GIGACHAT_MODEL", "GigaChat"), "GIGACHAT_AUTH_KEY"),
]
DATA = Path("data/research/public_moex_signal_samples_2026-11-29.json")
SPECIALIST_TIMEOUT_SECONDS = 210
MAX_PARALLEL_SPECIALISTS = 4
SKILL_PATH = Path("research_agent/skills/MOEX_SESSION_REVIEW.md")


def load_review_skill():
    """Load the versioned, editable research skill; fail closed if absent."""
    if not SKILL_PATH.is_file():
        raise RuntimeError(f"Required research skill is missing: {SKILL_PATH}")
    content = SKILL_PATH.read_text(encoding="utf-8").strip()
    if len(content) < 500:
        raise RuntimeError("Research skill is unexpectedly short; refusing an unconfigured run.")
    return content


def build_review_plan(signal):
    """Create a deterministic, zero-LLM-call plan before specialist work."""
    return {
        "mode": "read_only_historical_signal_review",
        "instrument": signal.get("instrument"),
        "direction": signal.get("direction"),
        "stages": ["validate_source_fields", "parallel_trend_technical_bull_bear", "independent_risk_gate", "coordinator_synthesis", "deterministic_safety_gate"],
        "parallel_specialists": ["trend", "technical", "bull", "bear"],
        "required_evidence": ["source", "entry_price", "target_price", "stop_price", "h1_confirmation", "volume", "spread", "event_risk"],
        "historical_outcome_withheld": True,
        "max_parallel_specialists": MAX_PARALLEL_SPECIALISTS,
        "specialist_timeout_seconds": SPECIALIST_TIMEOUT_SECONDS,
        "broker_access": False,
        "live_orders": False,
    }


def calculate_reward_risk(signal):
    """Calculate R/R only from explicit entry, target, stop and direction."""
    entry, target, stop = (signal.get(k) for k in ("entry_price", "target_price", "stop_price"))
    direction = signal.get("direction")
    if any(v is None for v in (entry, target, stop)) or direction not in ("LONG", "SHORT"):
        return None
    try:
        entry, target, stop = float(entry), float(target), float(stop)
    except (TypeError, ValueError):
        return None
    if direction == "LONG":
        reward, risk = target - entry, entry - stop
    else:
        reward, risk = entry - target, stop - entry
    if reward <= 0 or risk <= 0:
        return None
    return round(reward / risk, 4)


def validate_rr(signal):
    calculated = calculate_reward_risk(signal)
    stated = signal.get("stated_reward_risk_ratio")
    mismatch = None
    if calculated is not None and stated is not None:
        mismatch = abs(calculated - float(stated)) > max(0.05, abs(calculated) * 0.10)
    return calculated, mismatch


class GigaChatInvoker:
    """OpenAI-compatible GigaChat client with automatic 30-minute OAuth refresh."""

    def __init__(self, model):
        self.model = model
        self.auth_key = os.environ["GIGACHAT_AUTH_KEY"]
        self.ca_bundle = os.getenv("GIGACHAT_CA_BUNDLE")
        self._access_token = None
        self._token_expires_at = 0
        self._client = None
        self._http_client = None

    def _get_client(self):
        if self._client is not None and time.time() < self._token_expires_at - 60:
            return self._client

        payload = urllib.parse.urlencode({"scope": "GIGACHAT_API_PERS"}).encode()
        request = urllib.request.Request(
            "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
            data=payload,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
                "RqUID": str(uuid.uuid4()),
                "Authorization": "Basic " + self.auth_key,
            },
            method="POST",
        )
        context = ssl.create_default_context(cafile=self.ca_bundle) if self.ca_bundle else ssl.create_default_context()
        with urllib.request.urlopen(request, context=context, timeout=20) as response:
            token_data = json.loads(response.read().decode("utf-8"))
        self._access_token = token_data["access_token"]

        # Discover account-accessible model IDs; configured aliases may not exist.
        models_request = urllib.request.Request(
            "https://api.giga.chat/v1/models",
            headers={"Authorization": "Bearer " + self._access_token, "Accept": "application/json"},
            method="GET",
        )
        with urllib.request.urlopen(models_request, context=context, timeout=25) as response:
            models_payload = json.loads(response.read().decode("utf-8"))
        model_ids = [
            item.get("id") for item in models_payload.get("data", [])
            if isinstance(item, dict) and isinstance(item.get("id"), str) and item.get("id")
        ]
        if not model_ids:
            raise RuntimeError("GigaChat /v1/models returned no model IDs")
        if self.model not in model_ids:
            preference = ("GigaChat-2", "GigaChat", "GigaChat-2-Pro", "GigaChat-2-Max", "GigaChat-3-Ultra")
            self.model = next((name for name in preference if name in model_ids), model_ids[0])
        print(f"GIGACHAT_FALLBACK_MODEL_SELECTED: {self.model}")

        # GigaChat access tokens live for 30 minutes. Refresh slightly early.
        self._token_expires_at = time.time() + 25 * 60
        from langchain_openai import ChatOpenAI
        import httpx
        self._http_client = httpx.Client(
            verify=self.ca_bundle if self.ca_bundle else True,
            timeout=45,
        )
        self._client = ChatOpenAI(
            model=self.model,
            api_key=self._access_token,
            base_url="https://api.giga.chat/v1",
            temperature=0,
            timeout=60,
            max_retries=0,
            max_tokens=700,
            http_client=self._http_client,
        )
        return self._client

    def invoke(self, prompt):
        return self._get_client().invoke(prompt)


def build_llm_chain():
    """Create only providers whose credentials are present; never print secrets."""
    clients = []
    for provider, model, key_name in PROVIDER_SPECS:
        if not os.getenv(key_name):
            print(f"MODEL_PROVIDER_SKIPPED: {provider} (missing {key_name})")
            continue
        try:
            llm = GigaChatInvoker(model) if provider == "gigachat" else create_llm_client(provider=provider, model=model).get_llm()
            if provider == "gigachat":
                # Initialize OAuth/model discovery once before concurrent specialist calls.
                llm._get_client()
            clients.append((provider, model, llm))
            print(f"MODEL_PROVIDER_READY: {provider} / {model}")
        except Exception as exc:
            print(f"MODEL_PROVIDER_INIT_FAILED: {provider}: {type(exc).__name__}: {str(exc)[:140]}")
    if not clients:
        raise RuntimeError("No model providers configured. Add GROQ_API_KEY, OPENROUTER_API_KEY or GIGACHAT_AUTH_KEY.")
    return clients


def ask(llm_chain, role, signal, instruction, schema, context=None, skill=None):
    prompt = f"""You are {role} in a cautious six-role review team.
Review ONLY this public historical signal. Never fetch or invent prices, indicators,
events, entry prices, or missing values. Follow the versioned MOEX review skill exactly:
{skill or 'No external skill loaded; use conservative evidence-only rules.'} Explicitly treat null/unknown as unknown.
CRITICAL: Do NOT calculate, estimate, or guess reward/risk, percentages, or prices.
If entry_price is null, say reward/risk cannot be calculated. Never assume an entry.
Return exactly one JSON object matching: {schema}
Task: {instruction}
Signal: {json.dumps(signal, ensure_ascii=False)}
Other role findings: {json.dumps(context or {}, ensure_ascii=False)}
"""
    errors = []
    deadline = time.monotonic() + SPECIALIST_TIMEOUT_SECONDS
    for provider, model, llm in llm_chain:
        for attempt in range(3):
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Agent role {role} exceeded its {SPECIALIST_TIMEOUT_SECONDS}s budget.")
            try:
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
                print(f"MODEL_PROVIDER_USED: {provider} / {getattr(llm, 'model', model)}")
                return result
            except Exception as exc:
                message = str(exc).lower()
                is_rate_limit = "429" in message or "rate limit" in message or "ratelimit" in message
                is_daily_limit = is_rate_limit and ("per day" in message or "daily" in message or "tokens per day" in message)
                status = getattr(getattr(exc, "response", None), "status_code", None) or getattr(exc, "code", None)
                body = getattr(exc, "body", None)
                if body is None and hasattr(exc, "read"):
                    try:
                        body = exc.read().decode("utf-8", errors="replace")
                    except Exception:
                        body = None
                detail = str(body if body is not None else exc).replace(os.getenv("GIGACHAT_AUTH_KEY", "__NO_SECRET__"), "[REDACTED]")
                detail = detail.replace("\\n", " ")[:700]
                errors.append(f"{provider}: {type(exc).__name__}: {detail[:240]}")
                print(f"MODEL_PROVIDER_ERROR: provider={provider}; role={role}; attempt={attempt + 1}/3; http_status={status or 'unknown'}; type={type(exc).__name__}; detail={detail}")
                is_auth_error = status in (401, 403) or "unauthorized" in message or "forbidden" in message
                if is_daily_limit:
                    print(f"MODEL_PROVIDER_DAILY_LIMIT: {provider}; switching to next provider")
                    break
                if is_auth_error:
                    print(f"MODEL_PROVIDER_AUTH_ERROR: {provider}; not retrying invalid credentials")
                    break
                if attempt == 2:
                    print(f"MODEL_PROVIDER_FAILED: {provider}; switching to next provider; reason={type(exc).__name__}: {detail[:240]}")
                    break
                delay = (60, 120)[attempt] if is_rate_limit else (2, 5)[attempt]
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                delay = min(delay, remaining)
                print(f"RETRY: provider={provider}; role={role}; attempt={attempt + 2}/3; wait={delay:.1f}s")
                time.sleep(delay)
    raise RuntimeError("All configured model providers failed: " + " | ".join(errors[-12:]))

def self_test():
    cases = [
        ({"direction":"LONG","entry_price":100,"target_price":120,"stop_price":90}, 2.0),
        ({"direction":"SHORT","entry_price":100,"target_price":80,"stop_price":110}, 2.0),
        ({"direction":"LONG","entry_price":None,"target_price":120,"stop_price":90}, None),
        ({"direction":"LONG","entry_price":100,"target_price":90,"stop_price":110}, None),
    ]
    for signal, expected in cases:
        actual = calculate_reward_risk(signal)
        if actual != expected:
            raise AssertionError(f"R/R validator failed: expected {expected}, got {actual}")
    print("DETERMINISTIC_RR_VALIDATOR: PASS (LONG, SHORT, missing entry, invalid geometry)")


def main():
    self_test()
    dataset = json.loads(DATA.read_text(encoding="utf-8"))
    if os.getenv("DIRECT_SIGNAL_REVIEW", "").lower() == "true":
        ticker = os.getenv("MANUAL_SIGNAL_TICKER", "").strip().upper()
        direction = os.getenv("MANUAL_SIGNAL_DIRECTION", "").strip().upper()
        if not ticker or direction not in ("LONG", "SHORT"):
            raise ValueError("Manual signal review requires ticker and LONG/SHORT direction.")
        def optional_price(key):
            value = os.getenv(key, "").strip()
            if not value:
                return None
            try:
                price = float(value.replace(",", "."))
                if price <= 0:
                    raise ValueError("price must be positive")
                return price
            except ValueError as exc:
                raise ValueError(f"Invalid {key}: enter a positive number or leave blank.") from exc
        manual = {
            "id": "MANUAL-" + ticker + "-" + direction + "-" + str(int(time.time())),
            "instrument": ticker,
            "direction": direction,
            "entry_price": optional_price("MANUAL_SIGNAL_ENTRY"),
            "target_price": optional_price("MANUAL_SIGNAL_TARGET"),
            "stop_price": optional_price("MANUAL_SIGNAL_STOP"),
            "source": os.getenv("MANUAL_SIGNAL_SOURCE", "").strip() or "user supplied",
            "missing_fields": [],
            "historical_result": None,
        }
        manual["missing_fields"] = [field for field in ("entry_price", "target_price", "stop_price") if manual[field] is None]
        dataset = {"signals": [manual]}
        print("DIRECT_MANUAL_SIGNAL_MODE: ON; sample queue bypassed; no historical outcome")
    state_dir = Path("data/research/review_state")
    state_dir.mkdir(parents=True, exist_ok=True)
    state_path = state_dir / "completed.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {"completed": {}}
    completed_ids = set(state.get("completed", {}))
    pending = [s for s in dataset["signals"] if s["id"] not in completed_ids]
    batch_size = max(1, int(os.getenv("PUBLIC_REVIEW_BATCH_SIZE", "2")))
    batch = pending[:batch_size]
    if not batch:
        print(f"PUBLIC_SIGNALS_COMPLETED: {len(completed_ids)}/{len(dataset['signals'])}")
        print("PUBLIC_SIGNAL_SUITE_STATUS: PASS - all signal reviews already checkpointed.")
        return 0

    print(f"PUBLIC_REVIEW_BATCH: {len(batch)} signals; pending_before_batch={len(pending)}; batch_size={batch_size}")
    llm_chain = build_llm_chain()
    review_skill = load_review_skill()
    completed_this_run = failed = 0
    for original in batch:
        outcome = original.get("historical_result")
        signal = {k: v for k, v in original.items() if k != "historical_result"}
        print(f"\\n===== PUBLIC SIGNAL: {signal['id']} | {signal['instrument']} {signal['direction']} =====")
        findings = {}
        plan = build_review_plan(signal)
        print("RESEARCH_PLAN: " + json.dumps(plan, ensure_ascii=False))
        roles = [
            ("trend", "trend analyst", "Assess only stated trend evidence. Use SUPPORT/OPPOSE/NEUTRAL/UNKNOWN.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL|UNKNOWN","reason":"..."}'),
            ("technical", "technical analyst", "Assess setup quality using only stated values. Use SUPPORT/OPPOSE/NEUTRAL/UNKNOWN.", '{"stance":"SUPPORT|OPPOSE|NEUTRAL|UNKNOWN","reason":"..."}'),
            ("bull", "bull researcher", "Give the strongest case for the published direction using source facts only; no invented numeric claims.", '{"case":"...","assumptions":["..."],"rr_calculation":null}'),
            ("bear", "bear researcher", "Challenge the idea and identify failure modes and missing evidence; no invented numeric claims.", '{"case":"...","risks":["..."],"rr_calculation":null}'),
        ]
        try:
            # Four independent specialists run concurrently; risk and coordinator remain sequential.
            with ThreadPoolExecutor(max_workers=MAX_PARALLEL_SPECIALISTS) as executor:
                futures = {
                    executor.submit(ask, llm_chain, role, signal, task, schema, None, review_skill): key
                    for key, role, task, schema in roles
                }
                for future in as_completed(futures, timeout=SPECIALIST_TIMEOUT_SECONDS):
                    key = futures[future]
                    findings[key] = future.result(timeout=1)
                    print(f"AGENT_{key.upper()}: {json.dumps(findings[key], ensure_ascii=False)}")
            if len(findings) != len(roles):
                raise RuntimeError("Parallel specialist phase did not return all four findings.")
            findings["risk"] = ask(
                llm_chain, "independent risk manager", signal,
                "Return risk_clear=true only if entry, stop, target, current price, H1/H4 confirmation, spread, volume and event risk are all adequately known. Veto R/R below 2.0 when it is explicitly stated or deterministically calculable. If entry is missing, R/R is unknown.",
                '{"risk_clear":true|false,"reasons":["..."]}', findings)
            print(f"AGENT_RISK: {json.dumps(findings['risk'], ensure_ascii=False)}")
            findings["coordinator"] = ask(
                llm_chain, "lead coordinator", signal,
                "Choose ENTER, REJECT or WAIT based only on evidence and role findings. Missing critical data means WAIT; never invent it.",
                '{"decision":"ENTER|REJECT|WAIT","rationale":"..."}', findings)
            print(f"AGENT_COORDINATOR: {json.dumps(findings['coordinator'], ensure_ascii=False)}")

            rr, mismatch = validate_rr(signal)
            print(f"DETERMINISTIC_RR: {rr if rr is not None else 'UNKNOWN'}")
            if mismatch:
                print(f"RR_SOURCE_MISMATCH: calculated={rr}, stated={signal.get('stated_reward_risk_ratio')}")
            stated = signal.get("stated_reward_risk_ratio")
            missing = any(signal.get(k) is None for k in ("entry_price", "target_price", "stop_price"))
            if (stated is not None and float(stated) < 2.0) or (rr is not None and rr < 2.0):
                final, gate = "REJECT", "stated or calculated reward/risk below 2.0"
            elif mismatch:
                final, gate = "WAIT", "source reward/risk conflicts with deterministic calculation"
            elif missing or signal.get("missing_fields"):
                final, gate = "WAIT", "critical fields missing; no inference allowed"
            elif findings["risk"].get("risk_clear") is not True:
                final, gate = "WAIT", "risk manager did not clear"
            elif (findings["coordinator"].get("decision") == "ENTER"
                  and findings["trend"].get("stance") == "SUPPORT"
                  and findings["technical"].get("stance") == "SUPPORT"):
                final, gate = "ENTER", "all evidence and confirmations passed"
            else:
                final, gate = "WAIT", "insufficient confirmation"
            print(f"FINAL_DECISION: {final}")
            print(f"SAFETY_GATE: {gate}")
            if outcome:
                print(f"HISTORICAL_OUTCOME_NOT_SHOWN_TO_AGENTS: {json.dumps(outcome, ensure_ascii=False)}")
            state["completed"][signal["id"]] = {
                "instrument": signal["instrument"],
                "direction": signal["direction"],
                "decision": final,
                "gate": gate,
                "reviewed_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "research_plan": plan,
                "agent_roles": ["trend", "technical", "bull", "bear", "risk", "coordinator"],
                "specialists_parallel": True,
                "research_skill": str(SKILL_PATH),
            }
            state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            completed_this_run += 1
        except Exception as exc:
            print(f"REVIEW_INCOMPLETE: {signal['id']}: {type(exc).__name__}: {str(exc)[:180]}")
            failed += 1
            if "daily token quota exhausted" in str(exc).lower():
                print("STOPPING_BATCH: daily Groq quota is exhausted; completed reviews are checkpointed.")
                break
    total = len(dataset["signals"])
    total_completed = len(state["completed"])
    remaining = total - total_completed
    print(f"PUBLIC_SIGNALS_COMPLETED: {total_completed}/{total}")
    print(f"PUBLIC_SIGNALS_COMPLETED_THIS_RUN: {completed_this_run}")
    print(f"PUBLIC_SIGNALS_REMAINING: {remaining}")
    print(f"PUBLIC_SIGNALS_INCOMPLETE_THIS_RUN: {failed}")
    if remaining:
        print("PUBLIC_SIGNAL_SUITE_STATUS: PARTIAL - completed results checkpointed; run again to continue.")
        return 0
    print("PUBLIC_SIGNAL_SUITE_STATUS: PASS - all reviews complete; no live data or broker actions.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {str(exc)[:300]}", file=sys.stderr)
        raise SystemExit(1)
