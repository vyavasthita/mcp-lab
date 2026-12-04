# Architecture

This repository is a learning monorepo, not a single Python application. Each project under `servers/` and `clients/` owns its Python package, dependencies, `pyproject.toml`, and `uv.lock`. Root-level Compose and Make provide convenience for local workflows without merging the projects' dependency environments. The server scaffold creates a new project from `templates/server/` and registers its container and HTTP endpoint. The client scaffold creates a host-run project from `templates/client/`; clients do not need Compose or Inspector registration.

Each generated FastMCP server supports stdio for locally launched clients and Streamable HTTP for a service that can be shared by the MCP Inspector or other network clients. Generated clients can start a repo server over stdio or connect to a reachable Streamable HTTP URL. Compose starts the configured servers and Inspector on a private network; only the Inspector UI is published on host loopback. `make remove-server NAME=<name>` removes a project and its generated Compose/Inspector registrations.

Add a shared package only when multiple projects need the same maintained code. Otherwise, keeping examples independent is easier to understand and later extract.
