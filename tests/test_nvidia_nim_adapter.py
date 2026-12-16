import json
import unittest
from urllib.parse import urlsplit

from ceunia_integrations.adapters.nvidia_nim import NvidiaNimClient, NvidiaNimError


class FakeResponse:
    def __init__(self, payload, status=200):
        self.status = status
        self._payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self._payload


class FakeOpener:
    def __init__(self, payload=None, status=200):
        self.payload = payload or {"ok": True}
        self.status = status
        self.calls = []

    def __call__(self, request, timeout):
        self.calls.append((request, timeout))
        return FakeResponse(self.payload, self.status)


class NvidiaNimClientTests(unittest.TestCase):
    def test_rejects_remote_plain_http(self):
        with self.assertRaisesRegex(ValueError, "requires_https"):
            NvidiaNimClient(base_url="http://nim.example.com")

    def test_allows_loopback_http_for_local_development(self):
        client = NvidiaNimClient(base_url="http://127.0.0.1:8000", opener=FakeOpener())
        self.assertTrue(client.healthcheck())

    def test_healthcheck_uses_readiness_endpoint(self):
        opener = FakeOpener({"status": "ready"})
        client = NvidiaNimClient(
            base_url="https://nim.example.com",
            api_key="test-secret",
            opener=opener,
        )
        self.assertTrue(client.healthcheck())
        request, timeout = opener.calls[0]
        self.assertEqual(urlsplit(request.full_url).path, "/v1/health/ready")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-secret")
        self.assertEqual(timeout, 15.0)

    def test_list_models_validates_shape(self):
        opener = FakeOpener({"data": [{"id": "model-a"}]})
        client = NvidiaNimClient(base_url="https://nim.example.com", opener=opener)
        self.assertEqual(client.list_models(), ({"id": "model-a"},))

        bad = NvidiaNimClient(
            base_url="https://nim.example.com",
            opener=FakeOpener({"data": "not-a-list"}),
        )
        with self.assertRaisesRegex(NvidiaNimError, "models_response_invalid"):
            bad.list_models()

    def test_chat_completion_is_bounded_and_non_streaming(self):
        opener = FakeOpener({"choices": [{"message": {"content": "ok"}}]})
        client = NvidiaNimClient(base_url="https://nim.example.com", opener=opener)
        result = client.chat_completions(
            model="test-model",
            messages=[{"role": "user", "content": "ping"}],
            max_tokens=32,
        )
        self.assertIn("choices", result)
        request, _ = opener.calls[0]
        body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(body["model"], "test-model")
        self.assertEqual(body["max_tokens"], 32)
        self.assertFalse(body["stream"])

    def test_rejects_invalid_max_tokens_and_empty_messages(self):
        client = NvidiaNimClient(
            base_url="https://nim.example.com",
            opener=FakeOpener(),
        )
        with self.assertRaisesRegex(ValueError, "max_tokens_out_of_range"):
            client.chat_completions(
                model="test-model",
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=100000,
            )
        with self.assertRaisesRegex(ValueError, "messages_required"):
            client.chat_completions(model="test-model", messages=[])

    def test_rejects_non_object_json_response(self):
        class RawResponse(FakeResponse):
            def __init__(self):
                self.status = 200

            def read(self):
                return b"[]"

        class RawOpener:
            def __call__(self, request, timeout):
                return RawResponse()

        client = NvidiaNimClient(base_url="https://nim.example.com", opener=RawOpener())
        with self.assertRaisesRegex(NvidiaNimError, "response_must_be_object"):
            client.healthcheck()


if __name__ == "__main__":
    unittest.main()
