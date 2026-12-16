import json
import unittest
from urllib.parse import urlsplit

from ceunia_integrations.adapters.anthropic_messages import (
    AnthropicMessagesClient, AnthropicMessagesError,
)
from ceunia_integrations.adapters.openai_responses import (
    OpenAIResponsesClient, OpenAIResponsesError,
)


class FakeResponse:
    def __init__(self, payload, status=200):
        self.status = status
        self.raw = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self.raw


class FakeOpener:
    def __init__(self, payload=None, status=200):
        self.payload = {"id": "mock-response"} if payload is None else payload
        self.status = status
        self.calls = []

    def __call__(self, request, timeout):
        self.calls.append((request, timeout))
        return FakeResponse(self.payload, self.status)


class ProviderAdapterTests(unittest.TestCase):
    def test_openai_uses_responses_api_and_does_not_store(self):
        opener = FakeOpener({"id": "resp_123", "output": []})
        client = OpenAIResponsesClient(api_key="test-key", opener=opener)
        result = client.create_response(
            model="mock-model", input="hello", max_output_tokens=64
        )
        self.assertEqual(result["id"], "resp_123")
        request, _ = opener.calls[0]
        self.assertEqual(urlsplit(request.full_url).path, "/v1/responses")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        body = json.loads(request.data.decode())
        self.assertFalse(body["store"])
        self.assertEqual(body["max_output_tokens"], 64)

    def test_openai_rejects_empty_key_and_invalid_budget(self):
        with self.assertRaisesRegex(ValueError, "api_key_required"):
            OpenAIResponsesClient(api_key=" ")
        client = OpenAIResponsesClient(api_key="test", opener=FakeOpener())
        with self.assertRaisesRegex(ValueError, "max_output_tokens_out_of_range"):
            client.create_response(model="m", input="x", max_output_tokens=10000)

    def test_anthropic_uses_messages_api_headers_and_payload(self):
        opener = FakeOpener({"id": "msg_123", "content": []})
        client = AnthropicMessagesClient(api_key="test-key", opener=opener)
        result = client.create_message(
            model="mock-model",
            messages=[{"role": "user", "content": "hello"}],
            max_tokens=80,
            system="Be concise",
        )
        self.assertEqual(result["id"], "msg_123")
        request, _ = opener.calls[0]
        self.assertEqual(urlsplit(request.full_url).path, "/v1/messages")
        self.assertEqual(request.get_header("X-api-key"), "test-key")
        self.assertEqual(request.get_header("Anthropic-version"), "2023-06-01")
        body = json.loads(request.data.decode())
        self.assertEqual(body["system"], "Be concise")
        self.assertEqual(body["max_tokens"], 80)

    def test_anthropic_rejects_invalid_roles_and_token_limit(self):
        client = AnthropicMessagesClient(api_key="test", opener=FakeOpener())
        with self.assertRaisesRegex(ValueError, "messages_must_use"):
            client.create_message(
                model="m", messages=[{"role": "system", "content": "x"}]
            )
        with self.assertRaisesRegex(ValueError, "max_tokens_out_of_range"):
            client.create_message(
                model="m", messages=[{"role": "user", "content": "x"}],
                max_tokens=99999,
            )

    def test_remote_http_is_rejected_for_both_clients(self):
        with self.assertRaisesRegex(ValueError, "requires_https"):
            OpenAIResponsesClient(
                api_key="test", base_url="http://api.openai.com/v1"
            )
        with self.assertRaisesRegex(ValueError, "requires_https"):
            AnthropicMessagesClient(
                api_key="test", base_url="http://api.anthropic.com"
            )

    def test_transport_errors_are_sanitized(self):
        class BrokenOpener:
            def __call__(self, request, timeout):
                raise OSError("secret-bearing endpoint details")

        client = OpenAIResponsesClient(api_key="test", opener=BrokenOpener())
        with self.assertRaises(OpenAIResponsesError) as caught:
            client.create_response(model="m", input="x")
        self.assertNotIn("secret-bearing", str(caught.exception))

        client2 = AnthropicMessagesClient(api_key="test", opener=BrokenOpener())
        with self.assertRaises(AnthropicMessagesError) as caught2:
            client2.create_message(
                model="m", messages=[{"role": "user", "content": "x"}]
            )
        self.assertNotIn("secret-bearing", str(caught2.exception))


if __name__ == "__main__":
    unittest.main()
