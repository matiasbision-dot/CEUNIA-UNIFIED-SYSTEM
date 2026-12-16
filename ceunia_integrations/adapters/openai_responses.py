"""Opt-in OpenAI Responses API client for CEUNIA experiments."""
from __future__ import annotations

from typing import Any, Callable, Mapping

from ._http import JsonHttpTransport, ProviderTransportError


class OpenAIResponsesError(RuntimeError):
    """Sanitized OpenAI adapter error."""


class OpenAIResponsesClient:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        timeout_seconds: float = 20.0,
        opener: Callable[..., Any] | None = None,
    ) -> None:
        if not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("api_key_required")
        self._transport = JsonHttpTransport(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key.strip()}"},
            timeout_seconds=timeout_seconds,
            opener=opener,
            error_prefix="openai",
        )

    def create_response(
        self,
        *,
        model: str,
        input: str | list[Mapping[str, Any]],
        max_output_tokens: int = 512,
    ) -> dict[str, Any]:
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model_required")
        if not isinstance(input, (str, list)) or (isinstance(input, list) and not input):
            raise ValueError("input_required")
        if not isinstance(max_output_tokens, int) or isinstance(max_output_tokens, bool):
            raise ValueError("max_output_tokens_must_be_integer")
        if not 1 <= max_output_tokens <= 4096:
            raise ValueError("max_output_tokens_out_of_range")
        try:
            return self._transport.request(
                "POST",
                "/responses",
                {
                    "model": model.strip(),
                    "input": input,
                    "max_output_tokens": max_output_tokens,
                    "store": False,
                },
            )
        except ProviderTransportError as exc:
            raise OpenAIResponsesError(str(exc)) from None
