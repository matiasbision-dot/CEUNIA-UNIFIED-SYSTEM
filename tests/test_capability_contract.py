import copy
import json
import unittest
from pathlib import Path

from ceunia.capability_contract import CapabilityRegistryError, validate_registry

REGISTRY_PATH = Path(__file__).resolve().parents[1] / "catalogs" / "ceunia_capability_registry_v1.json"


class CapabilityContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))

    def test_committed_registry_is_valid(self):
        result = validate_registry(self.registry)
        self.assertTrue(result["valid"])
        self.assertEqual(result["capability_count"], 7)

    def test_discovery_never_grants_permission(self):
        bad = copy.deepcopy(self.registry)
        bad["admission_policy"]["discovery_grants_permission"] = True
        with self.assertRaisesRegex(CapabilityRegistryError, "unsafe_admission_policy"):
            validate_registry(bad)

    def test_planning_never_executes(self):
        bad = copy.deepcopy(self.registry)
        bad["admission_policy"]["planning_executes"] = True
        with self.assertRaisesRegex(CapabilityRegistryError, "unsafe_admission_policy"):
            validate_registry(bad)

    def test_external_side_effects_require_approval(self):
        bad = copy.deepcopy(self.registry)
        bad["admission_policy"]["human_approval_for_external_side_effects"] = False
        with self.assertRaisesRegex(CapabilityRegistryError, "unsafe_admission_policy"):
            validate_registry(bad)

    def test_duplicate_capability_ids_rejected(self):
        bad = copy.deepcopy(self.registry)
        bad["capabilities"].append(copy.deepcopy(bad["capabilities"][0]))
        with self.assertRaisesRegex(CapabilityRegistryError, "invalid_or_duplicate_capability_id"):
            validate_registry(bad)

    def test_unknown_states_rejected(self):
        bad = copy.deepcopy(self.registry)
        bad["capabilities"][0]["status_in_ceunia"] = "MAGICALLY_OPERATIONAL"
        with self.assertRaisesRegex(CapabilityRegistryError, "invalid_capability_state"):
            validate_registry(bad)

    def test_unknown_fields_rejected(self):
        bad = copy.deepcopy(self.registry)
        bad["capabilities"][0]["secret_token"] = "never"
        with self.assertRaisesRegex(CapabilityRegistryError, "capability_fields_mismatch"):
            validate_registry(bad)


if __name__ == "__main__":
    unittest.main()
