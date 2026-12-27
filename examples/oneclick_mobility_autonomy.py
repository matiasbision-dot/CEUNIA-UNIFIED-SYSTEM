"""Demonstrate bounded evolutionary autonomy with synthetic mobility evidence."""
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from core.mobility import MobilityAssessment
from core.mobility_autonomy import PAContext, evaluate_punto_albedrio
from core.mobility_memory import MobilityMemory


def main() -> None:
    now = datetime.now(timezone.utc)
    assessment = MobilityAssessment(
        status="READY_FOR_REVIEW",
        reasons=("synthetic_quote_validated",),
        ready_for_review=True,
    )
    context = PAContext(
        assessment=assessment,
        evidence_ids=("synthetic-route-evidence", "synthetic-quote-evidence"),
        user_requested_action="passenger_ride",
        now=now,
    )
    decision = evaluate_punto_albedrio(context)
    with TemporaryDirectory() as directory:
        memory = MobilityMemory(Path(directory) / "mobility.sqlite3")
        memory.create_case("demo-case-001", created_at=now)
        memory.append_event(
            case_id="demo-case-001", event_type="SYNTHETIC_QUOTE_VALIDATED",
            source="local_demo_fixture", observed_at=now,
            idempotency_key="demo-quote-001",
            payload={"simulated": True, "quote_live": False},
        )
        memory.save_pa_decision("demo-case-001", decision)
        history = MobilityMemory(Path(directory) / "mobility.sqlite3").get_history(
            "demo-case-001"
        )
    print("CEUNIA | ONECLICK MOBILITY AUTONOMY")
    print(f"Punto Albedrío: {decision.action.value}")
    print(f"Rationale: {decision.rationale}")
    print(f"Evidence references: {len(decision.evidence_ids)}")
    print(f"Persistent events: {len(history['events'])}")
    print("Human review required: yes")
    print("Booking authorized: no")
    print("Payment authorized: no")
    print("DATA SYNTHETIC: no live provider or ride operation.")


if __name__ == "__main__":
    main()
