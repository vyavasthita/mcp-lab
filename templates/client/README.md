# __DISPLAY_NAME__ MCP client

An independent Python MCP client project.

Connect to a server in this repository over stdio:

```sh
make client CLIENT=__CLIENT_NAME__ SERVER=expense-tracker
```

Connect to a reachable Streamable HTTP server:

```sh
make client CLIENT=__CLIENT_NAME__ SERVER_URL=http://localhost:8000/mcp
```

Host-run clients cannot resolve Compose service names such as
`expense-tracker-server`. Use stdio for local servers, or a URL reachable from
the host. The Compose stack does not publish MCP server ports by default.

The starter client lists available tools. To call one, pass its name and a JSON
object of arguments:

```sh
uv run --project clients/__CLIENT_NAME__ python -m __PACKAGE_NAME__.main \
  --server calculator --call add --arguments '{"a": 2, "b": 3}'
```

Add more MCP operations in `src/__PACKAGE_NAME__/main.py`.
