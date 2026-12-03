# Calculator MCP server

An independent FastMCP server project.

From the repository root:

```sh
uv sync --project servers/calculator
make test SERVER=calculator
make server SERVER=calculator
```

The server uses stdio by default. The root Compose stack runs it over Streamable HTTP for MCP Inspector at `http://calculator-server:8000/mcp`.

Add server-specific tools in `src/calculator/server.py` and tests under `tests/`.
