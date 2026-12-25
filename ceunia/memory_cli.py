"""Command-line interface for a local CEUNIA Living Memory database."""
from __future__ import annotations
import argparse
import json
import os

from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.living_memory_engine import LivingMemoryEngine

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="CEUNIA Living Memory Ω1")
    parser.add_argument("--db", default="data/ceunia_memory.sqlite3",
                        help="Persistent SQLite path (default: data/ceunia_memory.sqlite3)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Initialize or verify the database")

    store = sub.add_parser("store", help="Store an observed memory or learning candidate")
    store.add_argument("--content", required=True)
    store.add_argument("--source", required=True)
    store.add_argument("--type", dest="memory_type", default="episode",
                       choices=["episode", "fact", "procedure", "learning_candidate", "relation"])
    store.add_argument("--tag", action="append", default=[])
    store.add_argument("--evidence", action="append", default=[])
    store.add_argument("--confidence", type=float, default=0.5)
    store.add_argument("--context", default="")
    store.add_argument("--quarantine", action="store_true")

    search = sub.add_parser("search", help="Retrieve approved and observed memories")
    search.add_argument("query")
    search.add_argument("--tag", action="append", default=[])
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--include-candidates", action="store_true")

    review = sub.add_parser("review", help="Approve, quarantine, or deprecate a memory")
    review.add_argument("memory_id")
    review.add_argument("--decision", required=True, choices=["approve", "quarantine", "deprecate"])
    review.add_argument("--reviewer", required=True)
    review.add_argument("--rationale", required=True)
    review.add_argument("--evidence", action="append", default=[])

    forget = sub.add_parser("forget", help="Redact memory content while retaining hash metadata")
    forget.add_argument("memory_id")
    forget.add_argument("--reason", required=True)

    args = parser.parse_args(argv)
    parent = os.path.dirname(os.path.abspath(args.db))
    os.makedirs(parent, exist_ok=True)
    ledger = VerifiableMemory(args.db)
    try:
        engine = LivingMemoryEngine(ledger)
        if args.command == "init":
            result = {"database": args.db, "verification": engine.verify()}
        elif args.command == "store":
            result = engine.store(content=args.content, source=args.source,
                memory_type=args.memory_type, tags=args.tag, evidence_refs=args.evidence,
                confidence=args.confidence, context=args.context,
                status="quarantined" if args.quarantine else None)
        elif args.command == "search":
            statuses = ["approved", "observed", "candidate"] if args.include_candidates else ["approved", "observed"]
            result = engine.retrieve(args.query, tags=args.tag, statuses=statuses, limit=args.limit)
        elif args.command == "review":
            result = engine.evaluate(args.memory_id, reviewer=args.reviewer,
                decision=args.decision, rationale=args.rationale, evidence_refs=args.evidence)
        elif args.command == "forget":
            result = engine.forget(args.memory_id, reason=args.reason)
        else:
            parser.error("unsupported_command")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    finally:
        ledger.close()

if __name__ == "__main__":
    raise SystemExit(main())
