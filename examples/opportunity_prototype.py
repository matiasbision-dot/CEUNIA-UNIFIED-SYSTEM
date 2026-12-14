"""Run a deterministic synthetic INTER-IA opportunity assessment."""
from ceunia.opportunity import OpportunityCandidate, assess_opportunity


CASES = (
    OpportunityCandidate("SYN-01", "Reduce stockout friction", 4, 0.91, 4.5, 2.0, 1.0, True),
    OpportunityCandidate("SYN-02", "Improve product descriptions", 1, 0.61, 3.0, 1.5, 1.5, True),
    OpportunityCandidate("SYN-03", "Automate customer price changes", 3, 0.88, 4.8, 2.0, 4.8, False),
    OpportunityCandidate("SYN-04", "Investigate abandoned inquiries", 0, 0.35, 3.5, 1.0, 1.0, True),
)


def main() -> None:
    print("CEUNIA INTER-IA OPPORTUNITY PROTOTYPE | SYNTHETIC DATA ONLY")
    for candidate in CASES:
        result = assess_opportunity(candidate)
        print(
            f"{result.opportunity_id}: {result.action.upper()} | "
            f"reasons={','.join(result.reasons)} | "
            f"execution_authorized={result.execution_authorized}"
        )


if __name__ == "__main__":
    main()
