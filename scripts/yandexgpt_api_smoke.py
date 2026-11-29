"""One-request YandexGPT API smoke test; no signal or trading workflow is involved."""
import json
import os
import sys
import urllib.error
import urllib.request

API_URL = "https://ai.api.cloud.yandex.net/foundationModels/v1/completion"


def main():
    api_key = os.getenv("YANDEX_API_KEY")
    folder_id = os.getenv("YANDEX_FOLDER_ID")
    if not api_key:
        raise SystemExit("YANDEX_SMOKE_FAIL: YANDEX_API_KEY secret is missing")
    if not folder_id:
        raise SystemExit("YANDEX_SMOKE_FAIL: YANDEX_FOLDER_ID is missing")

    model_uri = f"gpt://{folder_id}/yandexgpt-5-lite/latest"
    payload = {
        "modelUri": model_uri,
        "completionOptions": {
            "stream": False,
            "temperature": 0.1,
            "maxTokens": "80",
        },
        "messages": [
            {
                "role": "system",
                "text": "You are a connectivity test. Do not discuss markets or trading.",
            },
            {
                "role": "user",
                "text": "Ответь ровно одной фразой: «YandexGPT API работает».",
            },
        ],
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": "Api-Key " + api_key,
            "Content-Type": "application/json",
            "x-folder-id": folder_id,
        },
        method="POST",
    )
    print("YANDEX_SMOKE_REQUEST: sending exactly one text-generation request")
    print(f"YANDEX_SMOKE_MODEL: {model_uri}")
    try:
        with urllib.request.urlopen(request, timeout=70) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Never print request headers or credential values.
        body = exc.read().decode("utf-8", errors="replace")
        print(f"YANDEX_SMOKE_HTTP_ERROR: status={exc.code}; body={body[:1200]}", file=sys.stderr)
        raise SystemExit(1)
    except Exception as exc:
        print(f"YANDEX_SMOKE_ERROR: {type(exc).__name__}: {str(exc)[:500]}", file=sys.stderr)
        raise SystemExit(1)

    alternatives = result.get("result", {}).get("alternatives") or result.get("alternatives") or []
    if not alternatives:
        print("YANDEX_SMOKE_FAIL: response contains no alternatives", file=sys.stderr)
        print(json.dumps(result, ensure_ascii=False)[:1500], file=sys.stderr)
        raise SystemExit(1)
    text = alternatives[0].get("message", {}).get("text", "")
    if not isinstance(text, str) or not text.strip():
        raise SystemExit("YANDEX_SMOKE_FAIL: model returned empty text")
    usage = result.get("result", {}).get("usage") or result.get("usage") or {}
    print("YANDEX_SMOKE_OK: API key accepted and model returned text")
    print(f"YANDEX_SMOKE_RESPONSE: {text[:300]}")
    if usage:
        print("YANDEX_SMOKE_USAGE: " + json.dumps(usage, ensure_ascii=False))


if __name__ == "__main__":
    main()
