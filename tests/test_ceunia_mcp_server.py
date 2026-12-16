import importlib.util
import unittest

from ceunia_mcp.server import create_server

MCP_AVAILABLE = importlib.util.find_spec("mcp") is not None


@unittest.skipUnless(MCP_AVAILABLE, "optional MCP SDK is not installed in the core test environment")
class CEUNIAMCPServerTests(unittest.TestCase):
    def test_server_can_be_constructed_without_starting_transport(self):
        server = create_server()
        self.assertIsNotNone(server)


if __name__ == "__main__":
    unittest.main()
