"""Single-provider GigaChat smoke test. Never falls back to Groq/OpenRouter."""
import json
import os
import ssl
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import httpx


def safe_body(raw):
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            err = data.get("error", data)
            if isinstance(err, dict):
                return json.dumps({k: err.get(k) for k in ("code", "message", "description") if err.get(k) is not None}, ensure_ascii=False)
        return json.dumps(data, ensure_ascii=False)[:700]
    except Exception:
        return raw[:700].replace("\n", " ")


def fetch_available_models(token, context):
    request = urllib.request.Request(
        "https://api.giga.chat/v1/models",
        headers={"Authorization": "Bearer " + token, "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, context=context, timeout=25) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = safe_body(exc.read().decode("utf-8", errors="replace"))
        print(f"GIGACHAT_MODELS_FAIL: HTTP {exc.code}; response={body}")
        raise SystemExit(1)
    except Exception as exc:
        print(f"GIGACHAT_MODELS_FAIL: {type(exc).__name__}: {str(exc)[:500]}")
        raise SystemExit(1)

    entries = payload.get("data", []) if isinstance(payload, dict) else []
    model_ids = [
        item.get("id") for item in entries
        if isinstance(item, dict) and isinstance(item.get("id"), str) and item.get("id")
    ]
    if not model_ids:
        print("GIGACHAT_MODELS_FAIL: API returned no model IDs")
        raise SystemExit(1)
    return model_ids


def choose_model(model_ids, configured_model):
    if configured_model in model_ids:
        return configured_model
    preference = [
        "GigaChat-2", "GigaChat", "GigaChat-2-Pro",
        "GigaChat-Pro", "GigaChat-2-Max", "GigaChat-Max",
        "GigaChat-3-Ultra",
    ]
    for candidate in preference:
        if candidate in model_ids:
            return candidate
    return model_ids[0]


def main():
    auth_key = os.environ.get("GIGACHAT_AUTH_KEY", "")
    if not auth_key:
        raise SystemExit("GIGACHAT_SMOKE_FAIL: GIGACHAT_AUTH_KEY is missing")

    ca_bundle = os.getenv("GIGACHAT_CA_BUNDLE")
    if not ca_bundle or not Path(ca_bundle).is_file():
        raise SystemExit("GIGACHAT_SMOKE_FAIL: GIGACHAT_CA_BUNDLE is missing or not a file")
    model = os.getenv("GIGACHAT_MODEL", "GigaChat")

    payload = urllib.parse.urlencode({"scope": "GIGACHAT_API_PERS"}).encode()
    request = urllib.request.Request(
        "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
        data=payload,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "RqUID": str(uuid.uuid4()),
            "Authorization": "Basic " + auth_key,
        },
        method="POST",
    )
    context = ssl.create_default_context(cafile=ca_bundle)
    try:
        with urllib.request.urlopen(request, context=context, timeout=25) as response:
            token_data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = safe_body(exc.read().decode("utf-8", errors="replace"))
        print(f"GIGACHAT_OAUTH_FAIL: HTTP {exc.code}; response={body}")
        raise SystemExit(1)
    except Exception as exc:
        print(f"GIGACHAT_OAUTH_FAIL: {type(exc).__name__}: {str(exc)[:500]}")
        raise SystemExit(1)

    token = token_data.get("access_token")
    if not token:
        print("GIGACHAT_OAUTH_FAIL: response did not contain access_token")
        raise SystemExit(1)
    print("GIGACHAT_OAUTH_OK: access token received; token value hidden")

    available_models = fetch_available_models(token, context)
    print("GIGACHAT_MODELS_OK: " + ", ".join(available_models[:20]))
    selected_model = choose_model(available_models, model)
    if selected_model != model:
        print(f"GIGACHAT_MODEL_AUTO_SELECTED: configured={model}; selected={selected_model}")
    else:
        print(f"GIGACHAT_MODEL_SELECTED: {selected_model}")

    from langchain_openai import ChatOpenAI
    with httpx.Client(verify=ca_bundle, timeout=30) as http_client:
        client = ChatOpenAI(
            model=selected_model,
            api_key=token,
            base_url="https://api.giga.chat/v1",
            temperature=0,
            timeout=30,
            max_retries=0,
            http_client=http_client,
        )
        try:
            response = client.invoke("Reply with exactly this text: GIGACHAT_OK")
            answer = getattr(response, "content", response)
            print(f"GIGACHAT_CHAT_OK: model={selected_model}; response={str(answer)[:300]}")
        except Exception as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            body = getattr(exc, "body", None)
            detail = safe_body(json.dumps(body, ensure_ascii=False) if isinstance(body, dict) else str(body if body is not None else exc))
            print(f"GIGACHAT_CHAT_FAIL: model={selected_model}; HTTP {status or 'unknown'}; {type(exc).__name__}: {detail}")
            raise SystemExit(1)


if __name__ == "__main__":
    main()
