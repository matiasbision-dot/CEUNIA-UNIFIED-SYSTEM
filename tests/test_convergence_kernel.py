import unittest
from datetime import datetime, timedelta, timezone

from ceunia.integration.convergence_kernel import (
    AdmissionDecision, Effect, EvidenceRef, EvidenceStatus, ExecutionGrant,
    Maturity, ModuleManifest, Recommendation, WorkRequest, evaluate_admission,
    evidence_summary,
)

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
COMMIT = "a" * 40
PAYLOAD = "b" * 64


def manifest(*, effect=Effect.PURE, enabled=True, maturity=Maturity.TESTED):
    return ModuleManifest(
        module_id="ceunia.metaobserver",
        version="1.0.0",
        maturity=maturity,
        effect=effect,
        domains=frozenset({"observation"}),
        declared_scopes=frozenset({"observe:local"}),
        source_commit=COMMIT,
        input_schema="ceunia.observation.v1",
        output_schema="ceunia.assessment.v1",
        enabled=enabled,
    )


def request(**changes):
    values = dict(
        request_id="req-001",
        module_id="ceunia.metaobserver",
        domain="observation",
        required_scope="observe:local",
        requested_by="human-operator",
        payload_sha256=PAYLOAD,
        created_at=NOW,
        correlation_id="corr-001",
    )
    values.update(changes)
    return WorkRequest(**values)


def grant(**changes):
    values = dict(
        grant_id="grant-001",
        principal="human-operator",
        module_id="ceunia.metaobserver",
        scopes=frozenset({"observe:local"}),
        issued_at=NOW - timedelta(minutes=1),
        expires_at=NOW + timedelta(minutes=5),
        nonce="nonce-001",
    )
    values.update(changes)
    return ExecutionGrant(**values)


class ConvergenceKernelTests(unittest.TestCase):
    def test_pure_module_is_eligible_without_execution_authority(self):
        result = evaluate_admission(manifest(), request(), now=NOW)
        self.assertEqual(result.recommendation, Recommendation.CONTINUE)
        self.assertTrue(result.dispatch_eligible)
        self.assertFalse(result.execution_authorized)

    def test_disabled_module_is_rejected(self):
        result = evaluate_admission(manifest(enabled=False), request(), now=NOW)
        self.assertEqual(result.recommendation, Recommendation.REJECT)
        self.assertIn("module_disabled", result.reasons)

    def test_proposed_module_does_not_pass_tested_gate(self):
        result = evaluate_admission(
            manifest(maturity=Maturity.PROPOSED), request(), now=NOW
        )
        self.assertIn("module_below_minimum_maturity", result.reasons)

    def test_domain_mismatch_is_rejected(self):
        result = evaluate_admission(
            manifest(), request(domain="finance"), now=NOW
        )
        self.assertIn("domain_not_supported", result.reasons)

    def test_undeclared_scope_is_rejected(self):
        result = evaluate_admission(
            manifest(), request(required_scope="write:external"), now=NOW
        )
        self.assertIn("scope_not_declared", result.reasons)

    def test_module_identity_mismatch_is_rejected(self):
        result = evaluate_admission(
            manifest(), request(module_id="other.module"), now=NOW
        )
        self.assertIn("module_id_mismatch", result.reasons)

    def test_side_effect_waits_for_explicit_grant(self):
        result = evaluate_admission(
            manifest(effect=Effect.EXTERNAL_READ), request(), now=NOW
        )
        self.assertEqual(result.recommendation, Recommendation.WAIT)
        self.assertFalse(result.dispatch_eligible)
        self.assertFalse(result.execution_authorized)

    def test_valid_scoped_grant_only_makes_request_eligible(self):
        result = evaluate_admission(
            manifest(effect=Effect.LOCAL_WRITE), request(),
            grant=grant(), now=NOW,
        )
        self.assertEqual(result.recommendation, Recommendation.CONTINUE)
        self.assertTrue(result.dispatch_eligible)
        self.assertTrue(result.execution_authorized)

    def test_wrong_principal_is_rejected(self):
        result = evaluate_admission(
            manifest(effect=Effect.EXTERNAL_WRITE), request(),
            grant=grant(principal="other"), now=NOW,
        )
        self.assertIn("grant_principal_mismatch", result.reasons)

    def test_wrong_module_grant_is_rejected(self):
        result = evaluate_admission(
            manifest(effect=Effect.EXTERNAL_READ), request(),
            grant=grant(module_id="other.module"), now=NOW,
        )
        self.assertIn("grant_module_mismatch", result.reasons)

    def test_missing_grant_scope_is_rejected(self):
        result = evaluate_admission(
            manifest(effect=Effect.LOCAL_WRITE), request(),
            grant=grant(scopes=frozenset({"read:other"})), now=NOW,
        )
        self.assertIn("grant_scope_missing", result.reasons)

    def test_expired_grant_is_rejected(self):
        result = evaluate_admission(
            manifest(effect=Effect.EXTERNAL_READ), request(),
            grant=grant(expires_at=NOW), now=NOW,
        )
        self.assertIn("grant_expired", result.reasons)

    def test_naive_clock_is_rejected(self):
        result = evaluate_admission(
            manifest(), request(), now=datetime(2026, 12, 14, 12, 0)
        )
        self.assertEqual(result.recommendation, Recommendation.REJECT)
        self.assertIn("now_must_be_timezone_aware", result.reasons)

    def test_malformed_source_commit_is_rejected(self):
        bad = ModuleManifest(
            module_id="x", version="1", maturity=Maturity.TESTED,
            effect=Effect.PURE, domains=frozenset({"d"}),
            declared_scopes=frozenset({"s"}), source_commit="not-a-sha",
            input_schema="in.v1", output_schema="out.v1", enabled=True,
        )
        result = evaluate_admission(bad, request(module_id="x"), now=NOW)
        self.assertIn("source_commit_must_be_git_sha", result.reasons)

    def test_evidence_states_are_not_collapsed(self):
        refs = tuple(
            EvidenceRef(f"e-{status.value}", status)
            for status in EvidenceStatus
        )
        counts = evidence_summary(refs)
        self.assertEqual(len(counts), len(EvidenceStatus))
        self.assertTrue(all(value == 1 for value in counts.values()))

    def test_module_enabled_must_be_a_real_boolean(self):
        bad = manifest()
        bad = ModuleManifest(**{**bad.__dict__, "enabled": 1})
        result = evaluate_admission(bad, request(), now=NOW)
        self.assertEqual(result.recommendation, Recommendation.REJECT)
        self.assertIn("module_enabled_must_be_boolean", result.reasons)

    def test_invalid_minimum_maturity_is_rejected(self):
        result = evaluate_admission(manifest(), request(), now=NOW, minimum_maturity="TESTED")
        self.assertEqual(result.recommendation, Recommendation.REJECT)
        self.assertIn("invalid_minimum_maturity", result.reasons)

    def test_evidence_identifiers_must_be_strings(self):
        with self.assertRaisesRegex(ValueError, "evidence_id_and_scope_required"):
            EvidenceRef(7, EvidenceStatus.VERIFIED).validate()

    def test_invalid_artifact_digest_is_rejected(self):
        ref = EvidenceRef("e-1", EvidenceStatus.VERIFIED, artifact_digest="abc")
        with self.assertRaisesRegex(ValueError, "invalid_evidence_artifact_digest"):
            ref.validate()


if __name__ == "__main__":
    unittest.main()
