import unittest
from decimal import Decimal

from ceunia_integrations.cost_controls import (
    BudgetPolicy, CostDecision, evaluate_cost,
)


class BudgetControlTests(unittest.TestCase):
    def test_default_policy_blocks_paid_usage(self):
        result = evaluate_cost(BudgetPolicy(), "0.01", user_confirmed=True)
        self.assertEqual(result.decision, CostDecision.BLOCK_PAID_DISABLED)

    def test_zero_cost_operation_is_allowed_without_paid_flag(self):
        result = evaluate_cost(BudgetPolicy(), "0")
        self.assertEqual(result.decision, CostDecision.ALLOW_FREE)

    def test_paid_usage_requires_explicit_confirmation(self):
        policy = BudgetPolicy(
            monthly_limit_usd=Decimal("10"),
            paid_operations_enabled=True,
        )
        result = evaluate_cost(policy, "1.25")
        self.assertEqual(result.decision, CostDecision.BLOCK_CONFIRMATION_REQUIRED)

    def test_paid_usage_within_limit_and_confirmation_is_allowed(self):
        policy = BudgetPolicy(
            monthly_limit_usd=Decimal("10"),
            spent_this_month_usd=Decimal("2"),
            paid_operations_enabled=True,
        )
        result = evaluate_cost(policy, "3", user_confirmed=True)
        self.assertEqual(result.decision, CostDecision.ALLOW_PAID)
        self.assertEqual(result.remaining_budget_usd, Decimal("8"))

    def test_operation_cannot_exceed_monthly_limit(self):
        policy = BudgetPolicy(
            monthly_limit_usd=Decimal("10"),
            spent_this_month_usd=Decimal("9.50"),
            paid_operations_enabled=True,
        )
        result = evaluate_cost(policy, "0.51", user_confirmed=True)
        self.assertEqual(result.decision, CostDecision.BLOCK_BUDGET_EXCEEDED)

    def test_negative_or_nonfinite_estimate_fails_closed(self):
        for estimate in ("-1", "NaN", "Infinity"):
            result = evaluate_cost(BudgetPolicy(), estimate)
            self.assertEqual(result.decision, CostDecision.BLOCK_INVALID_ESTIMATE)

    def test_negative_budget_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "nonnegative_finite"):
            BudgetPolicy(monthly_limit_usd=Decimal("-1"))


if __name__ == "__main__":
    unittest.main()
