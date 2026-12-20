#!/usr/bin/env python3
"""Compile a CEUNIA / ONECLICK intention into a safe, inspectable JSON plan."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import sys

from core.workflow_compiler import compile_workflow


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile an intention into a workflow plan. Does not execute external actions."
    )
    parser.add_argument("intent", help="Natural-language intention to plan")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON")
    args = parser.parse_args()

    try:
        plan = compile_workflow(args.intent)
    except ValueError as exc:
        parser.error(str(exc))

    output = asdict(plan)
    payload = json.dumps(
        output,
        ensure_ascii=False,
        indent=2 if args.pretty else None,
        sort_keys=True,
    )
    print(payload)
    return 0 if plan.status == "PLAN_READY" else 2


if __name__ == "__main__":
    sys.exit(main())
