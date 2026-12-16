"""Official MCP Python SDK entry point for CEUNIA MCP Ω1.

Run with: python -m ceunia_mcp.server
Transport is stdio only in this release. No remote HTTP listener is opened.
"""
from __future__ import annotations

from typing import Any

from .runtime import CEUNIAMCPRuntime


def create_server(runtime: CEUNIAMCPRuntime | None = None):
    """Create a FastMCP server; importing this module does not start it."""
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError(
            "MCP SDK missing. Install the optional requirements-mcp.txt dependencies."
        ) from exc

    service = runtime or CEUNIAMCPRuntime()
    server = FastMCP("CEUNIA MCP Ω1")

    @server.tool()
    def ceunia_capabilities() -> dict[str, Any]:
        """List CEUNIA MCP capabilities and current execution boundaries."""
        return service.capabilities()

    @server.tool()
    def ceunia_observe(payload: dict[str, Any]) -> dict[str, Any]:
        """Observe a structured JSON object; only its hash and field names are retained."""
        return service.observe(payload)

    @server.tool()
    def ceunia_meta_observe(payload: dict[str, Any]) -> dict[str, Any]:
        """Return a metadata-only second-order observation of a structured JSON object."""
        return service.meta_observe(payload)

    @server.tool()
    def ceunia_evaluate_opportunity(
        opportunity_id: str,
        title: str,
        evidence_count: int,
        confidence: float,
        value: float,
        effort: float,
        risk: float,
        reversible: bool = True,
    ) -> dict[str, Any]:
        """Evaluate an opportunity and recommend act, wait, ask, or abstain.

        The result never authorizes or executes an external action.
        """
        return service.evaluate_opportunity(
            opportunity_id=opportunity_id,
            title=title,
            evidence_count=evidence_count,
            confidence=confidence,
            value=value,
            effort=effort,
            risk=risk,
            reversible=reversible,
        )

    @server.tool()
    def ceunia_audit_tail(limit: int = 20) -> dict[str, Any]:
        """Read recent metadata-only events from the local in-memory audit chain."""
        return service.audit_tail(limit=limit)

    @server.tool()
    def ceunia_verify_audit_chain() -> dict[str, Any]:
        """Verify the local SHA-256 audit chain."""
        return service.verify_audit_chain()

    return server


def main() -> None:
    create_server().run(transport="stdio")


if __name__ == "__main__":
    main()
