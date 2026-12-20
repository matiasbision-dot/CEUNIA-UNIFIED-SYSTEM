#!/usr/bin/env python3
"""Validate a CEUNIA Evidence Record (CER) event using the v1 contract.

Uses only the Python standard library. This validator checks the normative
minimum envelope; the JSON Schema remains the machine-readable contract.
It does not verify signatures, hash-chain custody, truth, identity or timestamps
from a trusted clock.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "cer-event-v1.schema.json"
PROFILES = {"VES-M", "VES-B", "VES-G", "VES-I", "VES-C"}
STATUSES = {"DECLARED", "OBSERVED", "TESTED", "REPLICATED", "UNKNOWN", "DISPUTED"}
KINDS = {"model", "agent", "multi_agent_system", "human_ai_process", "workflow", "other"}
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")

def validate(event: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(event, dict):
        return ["event must be a JSON object"]
    required = ("event_id", "schema_version", "timestamp", "event_type", "subject", "profile", "status", "evidence")
    for key in required:
        if key not in event:
            errors.append(f"missing required field: {key}")
    if errors:
        return errors
    if not isinstance(event["event_id"], str) or not event["event_id"].strip():
        errors.append("event_id must be a non-empty string")
    if event["schema_version"] != "1.0.0":
        errors.append("schema_version must equal 1.0.0")
    if not isinstance(event["timestamp"], str):
        errors.append("timestamp must be an ISO-8601 string")
    else:
        try:
            parsed_timestamp = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
            if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
                errors.append("timestamp must include an explicit UTC offset")
        except ValueError:
            errors.append("timestamp must be a valid ISO-8601 date-time")
    if not isinstance(event["event_type"], str) or not event["event_type"].strip():
        errors.append("event_type must be a non-empty string")
    if event["profile"] not in PROFILES:
        errors.append(f"profile must be one of {sorted(PROFILES)}")
    if event["status"] not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")
    subject = event["subject"]
    if not isinstance(subject, dict):
        errors.append("subject must be an object")
    else:
        for key in ("subject_id", "kind", "version"):
            if key not in subject:
                errors.append(f"subject missing required field: {key}")
        if not isinstance(subject.get("subject_id"), str) or not subject.get("subject_id", "").strip():
            errors.append("subject.subject_id must be a non-empty string")
        if subject.get("kind") not in KINDS:
            errors.append(f"subject.kind must be one of {sorted(KINDS)}")
        if not isinstance(subject.get("version"), str) or not subject.get("version", "").strip():
            errors.append("subject.version must be a non-empty string")
    evidence = event["evidence"]
    if not isinstance(evidence, dict):
        errors.append("evidence must be an object")
    else:
        for key in ("claim", "method"):
            if not isinstance(evidence.get(key), str) or not evidence.get(key, "").strip():
                errors.append(f"evidence.{key} must be a non-empty string")
        metrics = evidence.get("metrics", [])
        if not isinstance(metrics, list):
            errors.append("evidence.metrics must be an array")
        else:
            for i, metric in enumerate(metrics):
                if not isinstance(metric, dict):
                    errors.append(f"evidence.metrics[{i}] must be an object")
                    continue
                if not isinstance(metric.get("name"), str) or not metric.get("name", "").strip():
                    errors.append(f"evidence.metrics[{i}].name is required")
                value = metric.get("value")
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    errors.append(f"evidence.metrics[{i}].value must be numeric")
                if metric.get("direction") not in {"higher_is_better", "lower_is_better", "target_range", "descriptive"}:
                    errors.append(f"evidence.metrics[{i}].direction is invalid")
    provenance = event.get("provenance")
    if provenance is not None:
        if not isinstance(provenance, dict):
            errors.append("provenance must be an object")
        elif provenance.get("artifact_sha256") is not None and not HEX64.fullmatch(str(provenance["artifact_sha256"])):
            errors.append("provenance.artifact_sha256 must contain 64 hexadecimal characters")
    integrity = event.get("integrity")
    if integrity is not None:
        if not isinstance(integrity, dict):
            errors.append("integrity must be an object")
        else:
            for key in ("payload_sha256", "event_sha256"):
                if key in integrity and not HEX64.fullmatch(str(integrity[key])):
                    errors.append(f"integrity.{key} must contain 64 hexadecimal characters")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", help="Path to a CER JSON event, or - for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.event == "-" else Path(args.event).read_text(encoding="utf-8")
        event = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    errors = validate(event)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"INVALID: {len(errors)} issue(s)")
        return 1
    print("VALID: CER v1 minimum envelope")
    print("NOTE: JSON Schema strict validation, cryptographic verification and independent evidence review are separate checks.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
