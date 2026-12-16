"""Minimal, opt-in NVIDIA NIM client for CEUNIA sandbox experiments.

This client implements only explicit health, model-list and chat-completion calls.
It does not create credentials, discover endpoints, deploy NIM, or run at import.
Official API reference: https://docs.nvidia.com/nim/large-language-models/reference/api-reference
"""
from __future__ import annotations

import json
import ipaddress
from typing import Any, Callable, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class NvidiaNimError(RuntimeError):
    """Sanitized provider error; response bodies and credentials are not exposed."""


class NvidiaNimClient:
    """Explicit-call NIM client using the documented OpenAI-compatible API.

    HTTP is permitted only for loopback development endpoints. Remote endpoints
    must use HTTPS. A call is made only when a method is invoked by its caller.
    """

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str | None = None,
        timeout_seconds: float = 15.0,
        opener: Callable[..., Any] | None = None,
    ) -> None:
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url_required")
        parsed = urlsplit(base_url.strip().rstrip("/"))
        if parsed.scheme not in {"https", "http"} or not parsed.hostname:
            raise ValueError("base_url_must_be_http_or_https")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("base_url_must_not_contain_credentials_query_or_fragment")
        if parsed.scheme == "http":
            host = parsed.hostname.lower()
            is_loopback = host == "localhost"
            try:
                is_loopback = is_loopback or ipaddress.ip_address(host).is_loopback
            except ValueError:
                pass
            if not is_loopback:
                raise ValueError("remote_base_url_requires_https")
        if not isinstance(timeout_seconds, (int, float)) or isinstance(timeout_seconds, bool):
            raise ValueError("timeout_must_be_numeric")
        if not 0.1 <= float(timeout_seconds) <= 120:
            raise ValueError("timeout_out_of_range")
        if api_key is not None and (not isinstance(api_key, str) or not api_key.strip()):
            raise ValueError("api_key_must_be_nonempty_when_provided")

        self.base_url = base_url.strip().rstrip("/")
        self._api_key = api_key.strip() if api_key else None
        self.timeout_seconds = float(timeout_seconds)
        self._opener = opener or urlopen

    def _request(
        self,
        method: str,
        path: str,
        payload: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        headers = {"Accept": "application/json"}
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(dict(payload), ensure_ascii=False).encode("utf-8")
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        request = Request(
            f"{self.base_url}{path}",
            data=data,
            headers=headers,
            method=method,
        )
        try:
            with self._opener(request, timeout=self.timeout_seconds) as response:
                status = getattr(response, "status", None)
                if status is None:
                    status = response.getcode()
                raw = response.read()
        except HTTPError as exc:
            raise NvidiaNimError(f"nvidia_nim_http_error:{exc.code}") from None
        except (URLError, TimeoutError, OSError) as exc:
            # Do not include exception strings, which may contain endpoint details.
            raise NvidiaNimError(f"nvidia_nim_transport_error:{type(exc).__name__}") from None

        if status < 200 or status >= 300:
            raise NvidiaNimError(f"nvidia_nim_http_error:{status}")
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise NvidiaNimError("nvidia_nim_invalid_json_response") from None
        if not isinstance(parsed, dict):
            raise NvidiaNimError("nvidia_nim_response_must_be_object")
        return parsed

    def healthcheck(self) -> bool:
        """Check model readiness via GET /v1/health/ready."""
        self._request("GET", "/v1/health/ready")
        return True

    def list_models(self) -> tuple[dict[str, Any], ...]:
        """List models exposed by this NIM deployment."""
        response = self._request("GET", "/v1/models")
        data = response.get("data")
        if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
            raise NvidiaNimError("nvidia_nim_models_response_invalid")
        return tuple(data)

    def chat_completions(
        self,
        *,
        model: str,
        messages: list[Mapping[str, Any]],
        max_tokens: int = 512,
    ) -> dict[str, Any]:
        """Invoke one bounded, non-streaming chat completion.

        The caller is responsible for explicit user authorization, budget policy,
        data minimization and recording the returned usage/cost where available.
        """
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model_required")
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages_required")
        for message in messages:
            if not isinstance(message, Mapping):
                raise ValueError("each_message_must_be_an_object")
            if message.get("role") not in {"system", "user", "assistant", "tool"}:
                raise ValueError("unsupported_message_role")
            if "content" not in message:
                raise ValueError("message_content_required")
        if not isinstance(max_tokens, int) or isinstance(max_tokens, bool):
            raise ValueError("max_tokens_must_be_integer")
        if not 1 <= max_tokens <= 4096:
            raise ValueError("max_tokens_out_of_range")

        return self._request(
            "POST",
            "/v1/chat/completions",
            {
                "model": model.strip(),
                "messages": [dict(message) for message in messages],
                "max_tokens": max_tokens,
                "stream": False,
            },
        )
