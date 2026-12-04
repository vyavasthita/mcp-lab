import json
import os
import asyncio
import streamlit as st
from langchain_mcp_adapters.client import MultiServerMCPClient # To connect to multiple servers at once, if needed.
from langchain_groq import ChatGroq
from langchain_core.messages import ToolMessage


SERVERS = { 
    "math": {
        "transport": "stdio",
        "command": "/home/dilip/.local/bin/uv",
        "args": [
            "run",
            "fastmcp",
            "run",
            "/home/dilip/Documents/personal/source_code/mcp-learning/servers/calculator/src/calculator/server.py"
       ]
    },
    "expense": {
        "transport": "streamable_http",
        "url": "https://dilip-remote-expense-tracker.fastmcp.app/mcp"
    }
}


async def main():
    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools()

    named_tools = {}
    for tool in tools:
        named_tools[tool.name] = tool

    print("Available tools:")
    for tool in tools:
        print(f"- {tool.name}")

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        api_key=os.environ["GROQ_API_KEY"]
    )

    # Give llm the power of tools
    llm_with_tools = llm.bind_tools(tools)

    prompt = "Add an expense of Rs 9000 Rupee for rent on 1 Dec 2026."
    response = await llm_with_tools.ainvoke(prompt)

    # If no tool call need, then exit from here (LLM can answer itself)
    if not getattr(response, "tool_calls", None):
        print(f"LLM Response: {response.content}")
        return

    tool_messages = []

    for tool_message in response.tool_calls:
        # Get the tool name and arguments from the tool call
        selected_tool = tool_message["name"]
        selected_tool_args = tool_message.get("args") or {}
        selected_tool_id = tool_message["id"]

        # Call the tool and get the result
        result = await named_tools[selected_tool].ainvoke(selected_tool_args)
        tool_messages.append(ToolMessage(tool_call_id=selected_tool_id, content=json.dumps(result)))

    # We got result from mcp tool, now we need to give this result to LLM
    final_response = await llm_with_tools.ainvoke([prompt, response, *tool_messages])
    print(f"Final Response: {final_response.content}")

if __name__ == "__main__":
    asyncio.run(main())

# import argparse

# import json
# import re
# from pathlib import Path

# from fastmcp import Client, FastMCP
# from fastmcp.client.transports import StdioTransport


# ROOT = Path(__file__).resolve().parents[4]
# SERVER_NAME_PATTERN = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")
# ClientTransport = str | StdioTransport | FastMCP


# async def interact(
#     transport: ClientTransport,
#     tool_name: str | None = None,
#     arguments: dict[str, object] | None = None,
# ) -> tuple[list[str], list[str] | None]:
#     async with Client(transport) as client:
#         tools = await client.list_tools()
#         tool_names = [tool.name for tool in tools]
#         tool_result = None
#         if tool_name:
#             result = await client.call_tool(tool_name, arguments or {})
#             tool_result = [
#                 content.text if hasattr(content, "text") else str(content)
#                 for content in result.content
#             ]
#         return tool_names, tool_result


# def transport_for_server(server_name: str) -> StdioTransport:
#     if not SERVER_NAME_PATTERN.fullmatch(server_name):
#         raise ValueError("Server name must be lowercase kebab-case.")

#     server_dir = ROOT / "servers" / server_name
#     if not (server_dir / "pyproject.toml").is_file():
#         raise ValueError(f"No server project found at {server_dir}.")

#     return StdioTransport(
#         command="uv",
#         args=[
#             "run",
#             "--project",
#             str(server_dir),
#             "python",
#             "-m",
#             f"{server_name.replace('-', '_')}.server",
#         ],
#         cwd=str(ROOT),
#     )


# def main() -> None:
#     parser = argparse.ArgumentParser(description="Connect to an MCP server and use its tools.")
#     connection = parser.add_mutually_exclusive_group(required=True)
#     connection.add_argument("--server", help="Repo server name; launched locally over stdio.")
#     connection.add_argument("--url", help="Reachable Streamable HTTP server URL.")
#     parser.add_argument("--call", dest="tool_name", help="Call a tool after listing available tools.")
#     parser.add_argument("--arguments", default="{}", help="Tool arguments as a JSON object.")
#     args = parser.parse_args()

#     try:
#         if args.server:
#             transport = transport_for_server(args.server)
#         elif args.url:
#             transport = args.url
#         else:
#             parser.error("Provide either --server or --url.")
#         arguments = json.loads(args.arguments)
#         if not isinstance(arguments, dict):
#             parser.error("--arguments must be a JSON object.")
#         tools, result = asyncio.run(interact(transport, args.tool_name, arguments))
#     except ValueError as error:
#         parser.error(str(error))

#     if not tools:
#         print("The server has no tools.")
#     else:
#         print("Available tools:")
#         for tool_name in tools:
#             print(f"- {tool_name}")

#     if result is not None:
#         print("Tool result:")
#         for item in result:
#             print(item)


# if __name__ == "__main__":
#     main()
