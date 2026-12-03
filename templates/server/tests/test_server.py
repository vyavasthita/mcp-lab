import unittest

from fastmcp import Client

from __PACKAGE_NAME__.server import mcp


class ServerTests(unittest.IsolatedAsyncioTestCase):
    async def test_greet_tool_uses_supplied_name(self) -> None:
        async with Client(mcp) as client:
            result = await client.call_tool("greet", {"name": "Ada"})

        self.assertEqual(result.content[0].text, "Hello from __DISPLAY_NAME__, Ada!")

    async def test_greet_tool_has_default_name(self) -> None:
        async with Client(mcp) as client:
            result = await client.call_tool("greet", {})

        self.assertEqual(result.content[0].text, "Hello from __DISPLAY_NAME__, world!")


if __name__ == "__main__":
    unittest.main()
