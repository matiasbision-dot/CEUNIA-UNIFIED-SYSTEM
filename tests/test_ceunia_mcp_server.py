import unittest

from ceunia_mcp.server import create_server


class CEUNIAMCPServerTests(unittest.TestCase):
    def test_server_can_be_constructed_without_starting_transport(self):
        server = create_server()
        self.assertIsNotNone(server)


if __name__ == "__main__":
    unittest.main()
