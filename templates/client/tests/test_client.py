import unittest

from fastmcp import FastMCP

from __PACKAGE_NAME__.main import interact


mcp = FastMCP("Test Server")


@mcp.tool
def ping() -> str:
    """Return a simple response."""
    return "pong"


class ClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_lists_tools_and_calls_one(self) -> None:
        tools, result = await interact(mcp, "ping")

        self.assertEqual(tools, ["ping"])
        self.assertEqual(result, ["pong"])


if __name__ == "__main__":
    unittest.main()
