# __DISPLAY_NAME__ MCP server

An independent FastMCP server project.

From the repository root:

```sh
uv sync --project servers/__SERVER_NAME__
make test SERVER=__SERVER_NAME__
make server SERVER=__SERVER_NAME__
```

The server uses stdio by default. The root Compose stack runs it over Streamable HTTP for MCP Inspector at `http://__SERVICE_NAME__:8000/mcp`.

Add server-specific tools in `src/__PACKAGE_NAME__/server.py` and tests under `tests/`.
