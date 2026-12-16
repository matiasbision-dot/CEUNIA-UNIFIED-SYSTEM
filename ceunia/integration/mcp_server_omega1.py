"""CEUNIA MCP Ω1: official-SDK stdio server with read-only tools.

The server exposes capability/status inspection, canonical payload hashing, and
INTER-IA request validation. It deliberately does not expose dispatch, provider
mutation, credential handling, or autonomous execution.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from ceunia.integration.interia_transport import TransportRequest, payload_digest

SERVER_NAME = "CEUNIA MCP Ω1"
SCHEMA_VERSION = "1.0"


def _parse_aware_datetime(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}_invalid_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_must_include_timezone")
    return parsed


def capabilities_document() -> dict[str, Any]:
    """Return declared capabilities without probing or connecting to providers."""
    return {
        "server": SERVER_NAME,
        "server_version": "1.0.0",
        "protocol": "MCP",
        "transport": "stdio",
        "capabilities": [
            {
                "name": "ceunia_status",
                "access": "read_only",
                "description": "Inspect local server maturity and integration boundaries.",
            },
            {
                "name": "ceunia_capabilities",
                "access": "read_only",
                "description": "List declared CEUNIA reference capabilities.",
            },
            {
                "name": "ceunia_hash_payload",
                "access": "read_only",
                "description": "Calculate a canonical SHA-256 digest for a JSON object.",
            },
            {
                "name": "ceunia_validate_interia_request",
                "access": "read_only",
                "description": "Validate an INTER-IA request envelope without dispatching it.",
            },
        ],
        "external_provider_connections": False,
        "network_transport": False,
        "write_tools": False,
        "autonomous_execution": False,
        "execution_authorization": "not_exposed",
        "evidence_level": "local_protocol_server_and_contract_validation",
    }


def status_document() -> dict[str, Any]:
    return {
        "status": "ready_for_local_stdio",
        "maturity": "reference_implementation",
        "protocol": "MCP",
        "transport": "stdio",
        "interia_transport": "in_memory_conformance_harness_only",
        "identity_verification": "injected_reference_port_only",
        "durable_audit": False,
        "external_provider_connections": False,
        "external_actions_enabled": False,
        "main_branch_modified": False,
    }


def hash_payload(payload: Mapping[str, Any]) -> dict[str, str]:
    """Hash a JSON object using the same canonicalization as INTER-IA Ω2."""
    return {"sha256": payload_digest(payload), "algorithm": "SHA-256"}


def validate_interia_request(
    *,
    message_id: str,
    trace_id: str,
    correlation_id: str,
    authorized_by: str,
    idempotency_key: str,
    task_type: str,
    resource_id: str,
    schema_version: str,
    payload: Mapping[str, Any],
    created_at: str,
    deadline_at: str,
) -> dict[str, Any]:
    """Validate an envelope only; no handler, provider, or transport is invoked."""
    request = TransportRequest.create(
        message_id=message_id,
        trace_id=trace_id,
        correlation_id=correlation_id,
        authorized_by=authorized_by,
        idempotency_key=idempotency_key,
        task_type=task_type,
        resource_id=resource_id,
        schema_version=schema_version,
        payload=payload,
        created_at=_parse_aware_datetime(created_at, "created_at"),
        deadline_at=_parse_aware_datetime(deadline_at, "deadline_at"),
    )
    return {
        "valid": True,
        "message_id": request.message_id,
        "trace_id": request.trace_id,
        "correlation_id": request.correlation_id,
        "payload_sha256": request.payload_sha256,
        "schema_version": request.schema_version,
        "dispatch_performed": False,
        "execution_authorized": False,
        "evidence_level": "contract_validation_only",
    }


def create_server():
    """Build the official MCP Python SDK server; import SDK only at runtime."""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError(
            "MCP SDK missing. Install optional dependencies with "
            "'python -m pip install -r requirements-mcp.txt'."
        ) from exc

    server = FastMCP(SERVER_NAME)

    @server.tool()
    def ceunia_status() -> dict[str, Any]:
        """Return CEUNIA MCP and INTER-IA maturity boundaries."""
        return status_document()

    @server.tool()
    def ceunia_capabilities() -> dict[str, Any]:
        """List the read-only tools and declared CEUNIA capabilities."""
        return capabilities_document()

    @server.tool()
    def ceunia_hash_payload(payload: dict[str, Any]) -> dict[str, str]:
        """Return a canonical SHA-256 digest for a JSON object."""
        return hash_payload(payload)

    @server.tool()
    def ceunia_validate_interia_request(
        message_id: str,
        trace_id: str,
        correlation_id: str,
        authorized_by: str,
        idempotency_key: str,
        task_type: str,
        resource_id: str,
        schema_version: str,
        payload: dict[str, Any],
        created_at: str,
        deadline_at: str,
    ) -> dict[str, Any]:
        """Validate an INTER-IA Ω2 request envelope; never dispatch it."""
        return validate_interia_request(
            message_id=message_id,
            trace_id=trace_id,
            correlation_id=correlation_id,
            authorized_by=authorized_by,
            idempotency_key=idempotency_key,
            task_type=task_type,
            resource_id=resource_id,
            schema_version=schema_version,
            payload=payload,
            created_at=created_at,
            deadline_at=deadline_at,
        )

    return server


def main() -> None:
    """Run the MCP server over stdio for a local MCP host."""
    create_server().run(transport="stdio")


if __name__ == "__main__":
    main()
