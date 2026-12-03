# Hello World MCP server

A minimal FastMCP server exposing the `greet(name)` tool.

From the repository root:

```sh
uv sync --project servers/hello-world
make test
make server
```

The server uses stdio by default for local MCP clients. For HTTP/Compose, run:

```sh
uv run --project servers/hello-world python -m hello_world.server --transport http --host 0.0.0.0
```

The Streamable HTTP endpoint is `/mcp`. The root Compose stack builds and runs this project for the MCP Inspector.
