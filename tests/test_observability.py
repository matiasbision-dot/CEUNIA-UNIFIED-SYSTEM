import unittest
import uuid
from ceunia_integrations.observability import (
    NoopTelemetrySink, PostHogTelemetrySink, validate_event,
)


class FakeClient:
    def __init__(self):
        self.events = []
        self.flushed = False

    def capture(self, **kwargs):
        self.events.append(kwargs)

    def flush(self):
        self.flushed = True


class ObservabilityTests(unittest.TestCase):
    def test_valid_minimal_event(self):
        cid = str(uuid.uuid4())
        result = validate_event("ceunia_pa_evaluated", {
            "module": "router", "environment": "test",
            "correlation_id": cid, "decision": "wait", "source": "test",
        })
        self.assertEqual(result["schema_version"], "1.0")

    def test_rejects_free_text_and_unknown_properties(self):
        with self.assertRaises(ValueError):
            validate_event("ceunia_pa_evaluated", {"reasoning": "private chain of thought"})
        with self.assertRaises(ValueError):
            validate_event("ceunia_module_invoked", {"module": "router", "user_email": "x@y.com"})

    def test_rejects_free_form_text_and_identifier_like_values(self):
        for unsafe in ("private user name", "person@example.com", "1234567890", "customer/address"):
            with self.subTest(value=unsafe):
                with self.assertRaises(ValueError):
                    validate_event("ceunia_module_invoked", {"module": unsafe})

    def test_rejects_invalid_enum_and_negative_duration(self):
        with self.assertRaises(ValueError):
            validate_event("ceunia_pa_evaluated", {"decision": "maybe"})
        with self.assertRaises(ValueError):
            validate_event("ceunia_operation_completed", {"duration_ms": -1})

    def test_noop_is_default(self):
        sink = PostHogTelemetrySink.from_env(environ={})
        self.assertIsInstance(sink, NoopTelemetrySink)
        self.assertFalse(sink.capture("ceunia_module_invoked", {"module": "router"}))

    def test_missing_config_does_not_break_app(self):
        env = {"CEUNIA_TELEMETRY_ENABLED": "true", "CEUNIA_ENVIRONMENT": "production"}
        sink = PostHogTelemetrySink.from_env(environ=env)
        self.assertIsInstance(sink, NoopTelemetrySink)

    def test_capture_is_allowlisted_and_best_effort(self):
        client = FakeClient()
        sink = PostHogTelemetrySink(client)
        cid = str(uuid.uuid4())
        self.assertTrue(sink.capture("ceunia_module_invoked", {
            "module": "router", "environment": "test",
            "correlation_id": cid, "source": "test",
        }))
        self.assertFalse(sink.capture("ceunia_module_invoked", {"prompt": "secret"}))
        self.assertEqual(len(client.events), 1)
        self.assertNotIn("prompt", client.events[0]["properties"])
        sink.flush()
        self.assertTrue(client.flushed)


if __name__ == "__main__":
    unittest.main()
