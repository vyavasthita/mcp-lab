import argparse

from fastmcp import FastMCP

mcp = FastMCP("__DISPLAY_NAME__")


@mcp.tool
def greet(name: str = "world") -> str:
    """Greet someone by name."""
    return f"Hello from __DISPLAY_NAME__, {name}!"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the __DISPLAY_NAME__ MCP server.")
    parser.add_argument("--transport", choices=("stdio", "http"), default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run()
    else:
        mcp.run(transport="http", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
