# Architecture

This repository is a learning monorepo, not a single Python application. Each project under `servers/` and `clients/` owns its Python package, dependencies, `pyproject.toml`, and `uv.lock`. Root-level Compose and Make provide convenience for local workflows without merging the projects' dependency environments.

The first example is a FastMCP server with a single `greet` tool. It supports stdio for locally launched clients and Streamable HTTP for a server process that can be shared by the MCP Inspector or other network clients. Compose starts the HTTP server and Inspector on a private network; only the Inspector UI is published on host loopback.

Add a shared package only when multiple projects need the same maintained code. Otherwise, keeping examples independent is easier to understand and later extract.
