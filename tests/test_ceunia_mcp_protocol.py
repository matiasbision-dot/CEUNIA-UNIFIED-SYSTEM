"""End-to-end MCP stdio handshake against a real local server process."""
import asyncio
import importlib.util
import os
import sys
import unittest

MCP_AVAILABLE = importlib.util.find_spec("mcp") is not None

if MCP_AVAILABLE:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client


async def _handshake():
    env = os.environ.copy()
    current = os.getcwd()
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = current if not existing else current + os.pathsep + existing
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "ceunia_mcp.server"],
        env=env,
    )
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            listed = await session.list_tools()
            names = {tool.name for tool in listed.tools}
            expected = {
                "ceunia_capabilities",
                "ceunia_observe",
                "ceunia_meta_observe",
                "ceunia_evaluate_opportunity",
                "ceunia_audit_tail",
                "ceunia_verify_audit_chain",
            }
            if not expected.issubset(names):
                raise AssertionError(f"missing MCP tools: {sorted(expected - names)}")
            result = await session.call_tool("ceunia_capabilities", {})
            if result.isError:
                raise AssertionError("ceunia_capabilities returned an MCP tool error")
            return names


@unittest.skipUnless(MCP_AVAILABLE, "optional MCP SDK is not installed in the core test environment")
class CEUNIAMCPProtocolTests(unittest.TestCase):
    def test_stdio_handshake_and_tool_discovery(self):
        names = asyncio.run(_handshake())
        self.assertIn("ceunia_capabilities", names)
        self.assertIn("ceunia_evaluate_opportunity", names)


if __name__ == "__main__":
    unittest.main()
