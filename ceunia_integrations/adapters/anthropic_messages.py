"""Opt-in Anthropic Messages API client for CEUNIA experiments."""
from __future__ import annotations

from typing import Any, Callable, Mapping

from ._http import JsonHttpTransport, ProviderTransportError


class AnthropicMessagesError(RuntimeError):
    """Sanitized Anthropic adapter error."""


class AnthropicMessagesClient:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str = "https://api.anthropic.com",
        api_version: str = "2023-06-01",
        timeout_seconds: float = 20.0,
        opener: Callable[..., Any] | None = None,
    ) -> None:
        if not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("api_key_required")
        if not isinstance(api_version, str) or not api_version.strip():
            raise ValueError("api_version_required")
        self._transport = JsonHttpTransport(
            base_url=base_url,
            headers={
                "x-api-key": api_key.strip(),
                "anthropic-version": api_version.strip(),
            },
            timeout_seconds=timeout_seconds,
            opener=opener,
            error_prefix="anthropic",
        )

    def create_message(
        self,
        *,
        model: str,
        messages: list[Mapping[str, Any]],
        max_tokens: int = 512,
        system: str | None = None,
    ) -> dict[str, Any]:
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model_required")
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages_required")
        for message in messages:
            if not isinstance(message, Mapping) or message.get("role") not in {"user", "assistant"}:
                raise ValueError("messages_must_use_user_or_assistant_roles")
            if "content" not in message:
                raise ValueError("message_content_required")
        if not isinstance(max_tokens, int) or isinstance(max_tokens, bool):
            raise ValueError("max_tokens_must_be_integer")
        if not 1 <= max_tokens <= 4096:
            raise ValueError("max_tokens_out_of_range")
        payload: dict[str, Any] = {
            "model": model.strip(),
            "messages": [dict(item) for item in messages],
            "max_tokens": max_tokens,
        }
        if system is not None:
            if not isinstance(system, str):
                raise ValueError("system_must_be_string")
            payload["system"] = system
        try:
            return self._transport.request("POST", "/v1/messages", payload)
        except ProviderTransportError as exc:
            raise AnthropicMessagesError(str(exc)) from None
