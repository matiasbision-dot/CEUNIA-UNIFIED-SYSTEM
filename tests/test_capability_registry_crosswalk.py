"""Crosswalk tests ensure the catalog reuses existing CEUNIA components."""
import json
import unittest
from pathlib import Path

from ceunia.integration.interia_transport import (
    A2AInMemoryAdapter,
    MCPInMemoryAdapter,
    TransportProtocol,
)
from ceunia.integration.universal_capability_contract import (
    Capability,
    Task,
    recommend_route,
)
from ceunia_mcp.runtime import CEUNIAMCPRuntime

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "catalogs" / "ceunia_capability_registry_v1.json"


class CapabilityRegistryCrosswalkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cls.capabilities = {item["id"]: item for item in cls.catalog["capabilities"]}

    def test_catalog_points_to_existing_local_mcp_and_interia_components(self):
        expected = [
            "ceunia_mcp/server.py",
            "ceunia_mcp/runtime.py",
            "ceunia/integration/interia_protocol.py",
            "ceunia/integration/interia_transport.py",
            "ceunia/integration/universal_capability_contract.py",
            "ceunia/guardian_access.py",
        ]
        for relative in expected:
            with self.subTest(path=relative):
                self.assertTrue((ROOT / relative).is_file(), relative)

    def test_mcp_runtime_remains_fail_closed_by_default(self):
        capabilities = CEUNIAMCPRuntime().capabilities()
        self.assertFalse(capabilities["external_network_enabled"])
        self.assertFalse(capabilities["external_execution_enabled"])
        self.assertEqual(capabilities["providers"], [])

    def test_interia_transport_is_explicitly_in_memory(self):
        self.assertEqual(MCPInMemoryAdapter(
            adapter_id="test-mcp", supported_schema_versions=frozenset({"1"})
        ).protocol, TransportProtocol.MCP)
        self.assertEqual(A2AInMemoryAdapter(
            adapter_id="test-a2a", supported_schema_versions=frozenset({"1"})
        ).protocol, TransportProtocol.A2A)
        self.assertIn("local adapter", MCPInMemoryAdapter.__mro__[1].__doc__.lower())

    def test_existing_capability_router_never_authorizes_execution(self):
        task = Task("crosswalk-1", "research", frozenset({"search"}))
        capability = Capability(
            capability_id="local-research",
            provider_id="ceunia-local",
            domains=frozenset({"research"}),
            skills=frozenset({"search"}),
            quality=0.9,
            reliability=0.9,
            cost_units=0,
            latency_ms=1,
            evidence_count=5,
        )
        recommendation = recommend_route(task, [capability])
        self.assertEqual(recommendation.selected_capability_id, "local-research")
        self.assertFalse(recommendation.execution_authorized)

    def test_catalog_states_do_not_overclaim_external_connectivity(self):
        self.assertEqual(self.capabilities["mcp"]["status_in_ceunia"], "TESTED_LOCAL")
        self.assertIn("external_provider_connection", self.capabilities["mcp"]["missing"])
        self.assertIn("A2A-compliant HTTP task lifecycle", self.capabilities["a2a"]["missing"])
        self.assertEqual(self.catalog["admission_policy"]["discovery_grants_permission"], False)


if __name__ == "__main__":
    unittest.main()
