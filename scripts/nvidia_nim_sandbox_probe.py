"""One-shot, fail-closed NVIDIA NIM hosted sandbox probe.

No prompt/completion is persisted. The script writes metadata-only CER JSON.
Inference is opt-in and requires a positive caller estimate within a per-run cap.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


def required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"BLOCKED: required environment variable missing: {name}")
    return value


def digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def request_json(base_url: str, api_key: str, path: str, payload: dict | None = None) -> dict:
    headers = {"Accept": "application/json", "Authorization": f"Bearer {api_key}"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = Request(base_url + path, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise SystemExit(f"PROVIDER_ERROR: HTTP {exc.code}; response body suppressed") from None
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"PROVIDER_ERROR: {type(exc).__name__}; details suppressed") from None
    if not isinstance(result, dict):
        raise SystemExit("PROVIDER_ERROR: response must be a JSON object")
    return result


def main() -> int:
    operation = required("NIM_OPERATION")
    if operation not in {"models", "inference"}:
        raise SystemExit("BLOCKED: operation must be models or inference")
    base_url = required("NIM_BASE_URL").rstrip("/")
    parsed = urlsplit(base_url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise SystemExit("BLOCKED: NIM_BASE_URL must be a clean HTTPS base URL")
    api_key = required("NVIDIA_API_KEY")

    started = time.monotonic()
    models = request_json(base_url, api_key, "/models")
    model_data = models.get("data")
    if not isinstance(model_data, list):
        raise SystemExit("PROVIDER_ERROR: /models response missing data array")
    model_ids = [item.get("id") for item in model_data if isinstance(item, dict) and isinstance(item.get("id"), str)]
    event = {
        "schema": "ceunia.cer.nvidia_nim.sandbox.v1",
        "provider": "nvidia_nim_hosted",
        "environment": "sandbox",
        "operation": operation,
        "status": "SUCCEEDED",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "endpoint_host": parsed.hostname,
        "models_count": len(model_ids),
        "model_ids": model_ids,
        "models_sha256": digest(model_ids),
        "latency_ms": round((time.monotonic() - started) * 1000),
        "prompt_sha256": None,
        "completion_sha256": None,
        "usage": None,
        "estimated_cost_usd": None,
        "per_run_cap_usd": None,
        "raw_prompt_or_completion_persisted": False,
    }

    if operation == "inference":
        if os.environ.get("ALLOW_INFERENCE", "").lower() != "true":
            raise SystemExit("BLOCKED: ALLOW_INFERENCE must be true after human approval")
        model = required("NIM_MODEL")
        prompt = required("NIM_SYNTHETIC_PROMPT")
        try:
            estimate = Decimal(required("COST_ESTIMATE_USD"))
            cap = Decimal(required("PER_RUN_CAP_USD"))
        except InvalidOperation:
            raise SystemExit("BLOCKED: cost estimate and cap must be decimal values") from None
        if not estimate.is_finite() or not cap.is_finite() or estimate <= 0 or cap <= 0 or estimate > cap:
            raise SystemExit("BLOCKED: positive finite estimate must not exceed positive per-run cap")
        if model not in model_ids:
            raise SystemExit("BLOCKED: requested model was not returned by /models")
        max_tokens = int(os.environ.get("MAX_TOKENS", "64"))
        if not 1 <= max_tokens <= 128:
            raise SystemExit("BLOCKED: MAX_TOKENS must be between 1 and 128")
        prompt_obj = [{"role": "user", "content": prompt}]
        infer_started = time.monotonic()
        response = request_json(base_url, api_key, "/chat/completions", {
            "model": model,
            "messages": prompt_obj,
            "max_tokens": max_tokens,
            "stream": False,
        })
        choices = response.get("choices")
        if not isinstance(choices, list) or not choices:
            raise SystemExit("PROVIDER_ERROR: inference response missing choices")
        completion = choices[0].get("message", {}).get("content", "") if isinstance(choices[0], dict) else ""
        usage = response.get("usage")
        event.update({
            "status": "SUCCEEDED",
            "model_id": model,
            "prompt_sha256": digest(prompt_obj),
            "completion_sha256": digest(completion),
            "usage": usage if isinstance(usage, dict) else None,
            "estimated_cost_usd": str(estimate),
            "per_run_cap_usd": str(cap),
            "inference_latency_ms": round((time.monotonic() - infer_started) * 1000),
            "provider_request_id": response.get("id") if isinstance(response.get("id"), str) else None,
        })

    os.makedirs("artifacts", exist_ok=True)
    output = "artifacts/nvidia-nim-sandbox-cer.json"
    with open(output, "w", encoding="utf-8") as handle:
        json.dump(event, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({k: v for k, v in event.items() if k not in {"prompt_sha256", "completion_sha256"}}, indent=2))
    print(f"CER_ARTIFACT={output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
