import unittest

from fastmcp import Client

from calculator.server import mcp


class ServerTests(unittest.IsolatedAsyncioTestCase):
    async def test_greet_tool_uses_supplied_name(self) -> None:
        async with Client(mcp) as client:
            result = await client.call_tool("greet", {"name": "Ada"})

        self.assertEqual(result.content[0].text, "Hello from Calculator, Ada!")

    async def test_greet_tool_has_default_name(self) -> None:
        async with Client(mcp) as client:
            result = await client.call_tool("greet", {})

        self.assertEqual(result.content[0].text, "Hello from Calculator, world!")


if __name__ == "__main__":
    unittest.main()
