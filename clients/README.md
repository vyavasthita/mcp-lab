# MCP clients

Each client belongs in its own directory, for example `clients/hello-client/`, with its own `pyproject.toml`, `uv.lock`, and README. Use `uv` to create and run the project independently of the server projects.

Prefer host execution for clients that start a local stdio server or integrate with desktop software. Use a container when the client is itself a long-running service that benefits from Compose or a separate deployment lifecycle.

No client implementation is included yet; the first milestone is the FastMCP server and Inspector workflow.
