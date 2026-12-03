# Expense Tracker MCP server

An independent FastMCP server project.

From the repository root:

```sh
uv sync --project servers/expense-tracker
make test SERVER=expense-tracker
make server SERVER=expense-tracker
```

The server uses stdio by default. The root Compose stack runs it over Streamable HTTP for MCP Inspector at `http://expense-tracker-server:8000/mcp`.

Add server-specific tools in `src/expense_tracker/server.py` and tests under `tests/`.
