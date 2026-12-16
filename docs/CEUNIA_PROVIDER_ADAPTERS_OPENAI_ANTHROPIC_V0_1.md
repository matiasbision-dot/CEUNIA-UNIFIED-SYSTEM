# CEUNIA Ω | OpenAI and Anthropic provider clients v0.1

**Status:** local code and mocked tests; no live API calls.

## Components

- `ceunia_integrations/adapters/_http.py`: shared JSON transport, HTTPS enforcement for remote hosts, bounded timeouts and sanitized errors.
- `openai_responses.py`: explicit client for OpenAI `POST /v1/responses`, with `store: false` default and bounded output tokens.
- `anthropic_messages.py`: explicit client for Anthropic `POST /v1/messages`, with explicit API version and bounded output tokens.
- `tests/test_openai_anthropic_adapters.py`: mocked tests for request paths, auth headers, payloads, input validation and sanitized errors.

## Official references

- OpenAI quickstart: https://developers.openai.com/api/docs/quickstart
- OpenAI Responses API: https://developers.openai.com/api/docs/guides/text
- Anthropic API overview: https://platform.claude.com/docs/en/api/overview
- Anthropic Messages API: https://platform.claude.com/docs/en/api/messages

## Security properties

- No automatic key lookup from environment.
- No network request during import.
- HTTPS mandatory for remote endpoints; HTTP only for loopback development.
- No request/response body or secret included in adapter exceptions.
- No automatic retries or tool execution.
- OpenAI response storage disabled by default.
- Token output bounds validated before request.

## Limitations

These are API clients, not full implementations of the CEUNIA `ProviderAdapter` protocol. They do not implement OAuth, cost reconciliation, streaming, tool execution, persistent telemetry, or live provider health checks. The common execution gateway and AuthorizationGrant validation must be added before production use.

No API key, paid credits, account, provider permission or service has been created or used.
