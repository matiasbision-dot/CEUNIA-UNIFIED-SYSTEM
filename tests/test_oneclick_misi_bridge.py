import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from ceunia.intent_semantics import build_intent_contract
from ceunia.oneclick_gateway import prepare_from_intent
from core.catalog import CatalogItem, CatalogSnapshot


class OneClickMisiBridgeTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 30, 12, tzinfo=timezone.utc)
        self.catalog = CatalogSnapshot(
            "Pizzeria Demo",
            "Mar del Plata",
            "ARS",
            "verified_test_fixture",
            self.now - timedelta(seconds=10),
            (CatalogItem("pizza-mozz", "Pizza mozzarella", Decimal("12000"), True),),
        )

    def contract(self, *, permissions=(
        "read_catalog_snapshot", "prepare_local_quote"
    )):
        return build_intent_contract(
            intent_id="intent-001",
            original_expression="Quiero una pizza",
            objective="Preparar una propuesta de pedido",
            expected_result="Una cotización local revisable",
            constraints=("No enviar el pedido", "No realizar pagos"),
            minimal_context=("Categoría: comida",),
            uncertainties=(),
            permissions=permissions,
            success_criteria=("Producto y precio proceden de un catálogo vigente",),
        )

    def prepare(self, contract=None, **overrides):
        args = dict(
            contract=contract or self.contract(),
            catalog=self.catalog,
            product_id="pizza-mozz",
            fulfillment="delivery",
            destination_id="address-confirmed",
            now=self.now,
            max_catalog_age_seconds=60,
            merchant_available=True,
            budget_limit=Decimal("15000"),
        )
        args.update(overrides)
        return prepare_from_intent(**args)

    def test_misi_contract_reaches_existing_quote_flow(self):
        result = self.prepare()
        self.assertEqual(result.intake.status, "READY_FOR_REVIEW")
        self.assertEqual(result.intake.prepared_order.total, Decimal("12000"))
        self.assertIsNotNone(result.intake.proposal)
        self.assertEqual(result.original_expression, "Quiero una pizza")

    def test_missing_local_permissions_fail_closed(self):
        result = self.prepare(contract=self.contract(permissions=("read_catalog_snapshot",)))
        self.assertEqual(result.intake.status, "NOT_AUTHORIZED")
        self.assertIn("prepare_local_quote", result.intake.reason)
        self.assertIsNone(result.intake.proposal)

    def test_incomplete_contract_does_not_prepare_quote(self):
        from ceunia.intent_semantics import IntentContract
        incomplete = IntentContract(
            intent_id="intent-002",
            original_expression="Quiero una pizza",
            objective="Preparar una propuesta",
            expected_result="Cotización",
            permissions=("read_catalog_snapshot", "prepare_local_quote"),
        )
        result = self.prepare(contract=incomplete)
        self.assertEqual(result.intake.status, "NOT_READY")
        self.assertIn("success_criteria_required", result.intake.reason)
        self.assertIsNone(result.intake.proposal)

    def test_user_modality_conflict_is_preserved(self):
        contract = build_intent_contract(
            intent_id="intent-003",
            original_expression="Quiero una pizza para retirar",
            objective="Preparar una propuesta",
            expected_result="Cotización revisable",
            permissions=("read_catalog_snapshot", "prepare_local_quote"),
            success_criteria=("No enviar el pedido",),
        )
        result = self.prepare(contract=contract)
        self.assertEqual(result.intake.status, "NEEDS_CLARIFICATION")
        self.assertEqual(result.intake.reason, "fulfillment_conflicts_with_user_intent")

    def test_external_permissions_do_not_activate_external_execution(self):
        contract = self.contract(permissions=(
            "read_catalog_snapshot",
            "prepare_local_quote",
            "submit_order",
            "charge_payment",
        ))
        result = self.prepare(contract=contract)
        self.assertEqual(result.intake.status, "READY_FOR_REVIEW")
        self.assertFalse(result.external_execution_authorized)
        self.assertEqual(result.execution_status, "NOT_EXECUTED")
        self.assertFalse(result.intake.prepared_order.draft.confirmed)
        self.assertFalse(result.intake.proposal.submitted)
        self.assertFalse(result.intake.proposal.paid)

    def test_bridge_never_authorizes_external_execution(self):
        result = self.prepare()
        self.assertFalse(result.external_execution_authorized)
        self.assertEqual(result.execution_status, "NOT_EXECUTED")
        self.assertFalse(result.intake.prepared_order.draft.confirmed)
        self.assertFalse(result.intake.proposal.submitted)
        self.assertFalse(result.intake.proposal.paid)


if __name__ == "__main__":
    unittest.main()
