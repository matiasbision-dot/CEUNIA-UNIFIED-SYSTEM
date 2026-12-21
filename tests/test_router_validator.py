import unittest
from core.router import CEUNIARouter, ModelProfile
from core.validator import CEUNIAValidator


class RouterTests(unittest.TestCase):
    def setUp(self):
        self.router = CEUNIARouter({
            "general-model": ModelProfile("general-model", frozenset({"general"}), True, 10),
            "code-model": ModelProfile("code-model", frozenset({"code", "analysis"}), True, 5),
            "disabled-model": ModelProfile("disabled-model", frozenset({"general"}), False, 1),
        })

    def test_routes_by_capability_not_randomness(self):
        result = self.router.route("code", available={"general-model": True, "code-model": True})
        self.assertEqual(result["selected_model"], "code-model")
        self.assertEqual(result["status"], "ROUTED")

    def test_unhealthy_or_unknown_models_are_not_selected(self):
        result = self.router.route("general", available={"general-model": False})
        self.assertIsNone(result["selected_model"])
        self.assertEqual(result["status"], "ABSTAIN")

    def test_preference_breaks_ties_deterministically(self):
        self.router.register_model(ModelProfile("second", frozenset({"general"}), True, 10))
        result = self.router.route("general", available={"general-model": True, "second": True},
                                   preferred=("second",))
        self.assertEqual(result["selected_model"], "second")

    def test_history_is_returned_as_copy(self):
        self.router.route("general", available={"general-model": True})
        history = self.router.get_history()
        history[0]["selected_model"] = "tampered"
        self.assertEqual(self.router.get_history()[0]["selected_model"], "general-model")


class ValidatorTests(unittest.TestCase):
    def test_valid_text_is_accepted_with_scoped_label(self):
        result = CEUNIAValidator().evaluate("CEUNIA test")
        self.assertEqual(result["status"], "accepted_within_declared_checks")
        self.assertTrue(result["valid"])

    def test_empty_input_is_rejected(self):
        result = CEUNIAValidator().evaluate("   ")
        self.assertFalse(result["valid"])
        self.assertIn("empty_text", result["errors"])

    def test_required_fields_are_checked(self):
        result = CEUNIAValidator(required_fields=("intent", "region")).evaluate(
            {"intent": "compare"}
        )
        self.assertFalse(result["valid"])
        self.assertIn("missing_required_field:region", result["errors"])

    def test_non_finite_numbers_are_rejected(self):
        result = CEUNIAValidator().evaluate({"price": float("nan")})
        self.assertFalse(result["valid"])
        self.assertIn("non_finite_numeric_value", result["errors"])

    def test_unsubstantiated_approval_label_requires_review(self):
        result = CEUNIAValidator().evaluate({"status": "approved"})
        self.assertTrue(result["valid"])
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["risk"], "medium")


if __name__ == "__main__":
    unittest.main()
