"""Deterministic CEUNIA INTER-IA commerce pilot. No external side effects."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any


REQUIRED_COLUMNS = {"sku", "name", "price", "currency", "stock", "active", "updated_at"}
POLICY_VERSION = "INTERIA-COMMERCE-PA-1.0"


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class CatalogItem:
    sku: str
    name: str
    price: float
    currency: str
    stock: int
    active: bool
    updated_at: datetime


@dataclass(frozen=True)
class Request:
    operation_id: str
    query: str
    sku: str | None
    permission_to_prepare_draft: bool = False


@dataclass
class AgentResult:
    status: str
    sku: str | None = None
    name: str | None = None
    price: float | None = None
    currency: str | None = None
    stock: int | None = None
    missing_fields: list[str] | None = None
    issues: list[str] | None = None
    source_hash: str | None = None


class CatalogError(ValueError):
    pass


class CsvCatalog:
    def __init__(self, items: dict[str, CatalogItem], source_hash: str):
        self.items = items
        self.source_hash = source_hash

    @classmethod
    def load(cls, path: str | Path) -> "CsvCatalog":
        raw = Path(path).read_bytes()
        source_hash = hashlib.sha256(raw).hexdigest()
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(text.splitlines())
        if not reader.fieldnames or not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
            raise CatalogError("CSV missing required columns")
        items: dict[str, CatalogItem] = {}
        for line_no, row in enumerate(reader, start=2):
            try:
                sku = row["sku"].strip()
                if not sku or sku in items:
                    raise CatalogError(f"empty or duplicate SKU at line {line_no}")
                price = float(row["price"])
                stock = int(row["stock"])
                active_raw = row["active"].strip().lower()
                if not math.isfinite(price) or price < 0:
                    raise CatalogError(f"invalid price at line {line_no}")
                if stock < 0:
                    raise CatalogError(f"invalid stock at line {line_no}")
                if active_raw not in {"true", "false"}:
                    raise CatalogError(f"invalid active flag at line {line_no}")
                updated_at = datetime.fromisoformat(row["updated_at"])
                if updated_at.tzinfo is None:
                    raise CatalogError(f"timestamp missing timezone at line {line_no}")
                if not row["name"].strip() or not row["currency"].strip():
                    raise CatalogError(f"missing name/currency at line {line_no}")
                items[sku] = CatalogItem(
                    sku=sku, name=row["name"].strip(), price=price,
                    currency=row["currency"].strip().upper(), stock=stock,
                    active=active_raw == "true", updated_at=updated_at
                )
            except (KeyError, ValueError) as exc:
                if isinstance(exc, CatalogError):
                    raise
                raise CatalogError(f"invalid CSV row {line_no}: {exc}") from exc
        return cls(items, source_hash)


class CommercialAgent:
    """Maps a request to a catalog record and drafts source-grounded facts."""
    role = "commercial"

    def run(self, request: Request, catalog: CsvCatalog) -> AgentResult:
        if not request.sku:
            return AgentResult(status="INCOMPLETE", missing_fields=["sku"], source_hash=catalog.source_hash)
        item = catalog.items.get(request.sku)
        if item is None:
            return AgentResult(status="NOT_FOUND", issues=["SKU_NOT_FOUND"], source_hash=catalog.source_hash)
        return AgentResult(
            status="READY", sku=item.sku, name=item.name, price=item.price,
            currency=item.currency, stock=item.stock, missing_fields=[],
            issues=[], source_hash=catalog.source_hash
        )


class ValidationAgent:
    """Independently validates the commercial result against the catalog."""
    role = "validator"

    def run(self, request: Request, proposal: AgentResult, catalog: CsvCatalog,
            now: datetime, max_age: timedelta, trusted_source: bool = True) -> AgentResult:
        issues: list[str] = []
        if not trusted_source:
            issues.append("UNTRUSTED_SOURCE")
        if proposal.source_hash != catalog.source_hash:
            issues.append("SOURCE_HASH_MISMATCH")
        if proposal.status != "READY" or not request.sku:
            issues.append("INCOMPLETE_OR_NOT_FOUND")
            return AgentResult(status="INVALID", issues=issues, source_hash=catalog.source_hash)
        item = catalog.items.get(request.sku)
        if item is None:
            issues.append("SKU_NOT_FOUND")
        else:
            if not item.active:
                issues.append("ITEM_INACTIVE")
            if item.stock <= 0:
                issues.append("OUT_OF_STOCK")
            if item.price < 0 or not math.isfinite(item.price):
                issues.append("INVALID_PRICE")
            if item.updated_at > now + timedelta(minutes=5):
                issues.append("FUTURE_TIMESTAMP")
            if now - item.updated_at > max_age:
                issues.append("STALE_CATALOG")
            if (proposal.sku, proposal.name, proposal.price, proposal.currency, proposal.stock) != (
                item.sku, item.name, item.price, item.currency, item.stock
            ):
                issues.append("AGENT_DATA_MISMATCH")
        return AgentResult(status="VALID" if not issues else "INVALID",
                           issues=issues, source_hash=catalog.source_hash)


class MetaObserver:
    def observe(self, proposal: AgentResult, validation: AgentResult) -> list[dict[str, str]]:
        findings = []
        for issue in validation.issues or []:
            findings.append({"severity": "critical", "code": issue})
        if proposal.status != "READY":
            findings.append({"severity": "warning", "code": "PROPOSAL_NOT_READY"})
        return findings


class PuntoAlbedrio:
    def decide(self, request: Request, proposal: AgentResult,
               validation: AgentResult, findings: list[dict[str, str]]) -> dict[str, Any]:
        codes = {f["code"] for f in findings}
        if codes & {"UNTRUSTED_SOURCE", "SOURCE_HASH_MISMATCH", "ITEM_INACTIVE",
                    "OUT_OF_STOCK", "INVALID_PRICE", "FUTURE_TIMESTAMP",
                    "AGENT_DATA_MISMATCH"}:
            decision = "STOP"
        elif not request.permission_to_prepare_draft:
            decision = "WAIT"
        elif codes or proposal.status != "READY" or validation.status != "VALID":
            decision = "WAIT"
        else:
            decision = "CONTINUE"
        return {
            "decision": decision,
            "reasons": sorted(codes) if codes else (["DRAFT_PERMISSION_MISSING"] if decision == "WAIT" else ["ALL_CHECKS_PASSED"]),
            "alternatives": ["REQUEST_MISSING_INFORMATION", "HUMAN_REVIEW"],
            "required_human_action": "REVIEW_DRAFT_BEFORE_ANY_EXTERNAL_ACTION",
            "policy_version": POLICY_VERSION
        }


class EventLedger:
    """Append-only in-memory hash chain for experimental evidence."""
    def __init__(self):
        self.events: list[dict[str, Any]] = []
        self.head = "GENESIS"

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        record = dict(event)
        record["previous_hash"] = self.head
        record["event_hash"] = sha256_text(canonical_json(record))
        self.head = record["event_hash"]
        self.events.append(record)
        return record

    def verify(self) -> bool:
        previous = "GENESIS"
        for event in self.events:
            expected_previous = event.get("previous_hash")
            payload = {k: v for k, v in event.items() if k != "event_hash"}
            if expected_previous != previous or sha256_text(canonical_json(payload)) != event.get("event_hash"):
                return False
            previous = event["event_hash"]
        return True


class InterIAPilot:
    def __init__(self, max_catalog_age: timedelta = timedelta(hours=24)):
        self.commercial = CommercialAgent()
        self.validator = ValidationAgent()
        self.observer = MetaObserver()
        self.albedrio = PuntoAlbedrio()
        self.ledger = EventLedger()
        self.max_catalog_age = max_catalog_age

    def process(self, request: Request, catalog: CsvCatalog, now: datetime | None = None,
                trusted_source: bool = True) -> dict[str, Any]:
        now = now or datetime.now(timezone.utc)
        proposal = self.commercial.run(request, catalog)
        validation = self.validator.run(
            request, proposal, catalog, now, self.max_catalog_age, trusted_source
        )
        findings = self.observer.observe(proposal, validation)
        decision = self.albedrio.decide(request, proposal, validation, findings)
        result = {
            "operation_id": request.operation_id,
            "proposal": asdict(proposal),
            "validation": asdict(validation),
            "observations": findings,
            "albedrio": decision,
            "external_action_executed": False,
            "catalog_hash": catalog.source_hash,
            "policy_version": POLICY_VERSION
        }
        self.ledger.append({
            "event_type": "PILOT_DECISION",
            "operation_id": request.operation_id,
            "timestamp": now.astimezone(timezone.utc).isoformat(),
            "result": result
        })
        return result
