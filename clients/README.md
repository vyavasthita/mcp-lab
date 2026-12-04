# MCP clients

Each client is an independent Python project with its own `pyproject.toml` and
`uv.lock`. Create one from the shared template:

```sh
make new-client NAME=python-client
make test CLIENT=python-client
make client CLIENT=python-client SERVER=expense-tracker
```

The generated client starts a repository server over stdio and lists its tools.
Use `--call` and `--arguments` to invoke a tool. It can also connect to any
reachable Streamable HTTP URL:

```sh
make client CLIENT=python-client SERVER_URL=http://localhost:8000/mcp
```

Clients are run on the host by default and are not registered in Compose or
MCP Inspector. Host clients cannot resolve Compose-only service names; use
stdio locally or a host-reachable HTTP URL.

Remove a client project by name:

```sh
make remove-client NAME=python-client
```
