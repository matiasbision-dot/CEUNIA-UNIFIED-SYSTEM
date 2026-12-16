"""Small opt-in HTTPS JSON transport shared by CEUNIA provider adapters."""
from __future__ import annotations

import ipaddress
import json
from typing import Any, Callable, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class ProviderTransportError(RuntimeError):
    """Sanitized transport failure; never contains response bodies or secrets."""


def validate_base_url(base_url: str) -> str:
    if not isinstance(base_url, str) or not base_url.strip():
        raise ValueError("base_url_required")
    value = base_url.strip().rstrip("/")
    parsed = urlsplit(value)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise ValueError("base_url_must_be_http_or_https")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("base_url_must_not_contain_credentials_query_or_fragment")
    if parsed.scheme == "http":
        host = parsed.hostname.lower()
        loopback = host == "localhost"
        try:
            loopback = loopback or ipaddress.ip_address(host).is_loopback
        except ValueError:
            pass
        if not loopback:
            raise ValueError("remote_base_url_requires_https")
    return value


def validate_timeout(timeout_seconds: float) -> float:
    if not isinstance(timeout_seconds, (int, float)) or isinstance(timeout_seconds, bool):
        raise ValueError("timeout_must_be_numeric")
    value = float(timeout_seconds)
    if not 0.1 <= value <= 120:
        raise ValueError("timeout_out_of_range")
    return value


class JsonHttpTransport:
    def __init__(
        self,
        *,
        base_url: str,
        headers: Mapping[str, str],
        timeout_seconds: float = 20.0,
        opener: Callable[..., Any] | None = None,
        error_prefix: str = "provider",
    ) -> None:
        self.base_url = validate_base_url(base_url)
        self.headers = dict(headers)
        self.timeout_seconds = validate_timeout(timeout_seconds)
        self._opener = opener or urlopen
        self.error_prefix = error_prefix

    def request(self, method: str, path: str, payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
        headers = {"Accept": "application/json", **self.headers}
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(dict(payload), ensure_ascii=False).encode("utf-8")
        request = Request(f"{self.base_url}{path}", data=data, headers=headers, method=method)
        try:
            with self._opener(request, timeout=self.timeout_seconds) as response:
                status = getattr(response, "status", None)
                if status is None:
                    status = response.getcode()
                raw = response.read()
        except HTTPError as exc:
            raise ProviderTransportError(f"{self.error_prefix}_http_error:{exc.code}") from None
        except (URLError, TimeoutError, OSError) as exc:
            raise ProviderTransportError(
                f"{self.error_prefix}_transport_error:{type(exc).__name__}"
            ) from None
        if status < 200 or status >= 300:
            raise ProviderTransportError(f"{self.error_prefix}_http_error:{status}")
        try:
            result = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ProviderTransportError(f"{self.error_prefix}_invalid_json_response") from None
        if not isinstance(result, dict):
            raise ProviderTransportError(f"{self.error_prefix}_response_must_be_object")
        return result
