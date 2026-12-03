# MCP Learning

A learning-first monorepo for independent [FastMCP](https://gofastmcp.com/) servers and MCP clients, managed with [`uv`](https://docs.astral.sh/uv/) and Docker Compose.

## Repository layout

```text
mcp-learning/
├── clients/                   # Independent client projects (add as needed)
├── docs/                      # Architecture, setup, transports, deployment
├── infrastructure/
│   ├── docker/                # Local container workflow notes
│   └── inspector/             # MCP Inspector workflow notes
├── servers/
│   └── hello-world/
│       ├── src/hello_world/
│       ├── tests/
│       ├── Dockerfile
│       ├── pyproject.toml
│       └── uv.lock
├── .env.example
├── compose.yaml
└── Makefile
```

Each server and client is an independently managed project with its own `pyproject.toml` and `uv.lock`. This monorepo keeps examples easy to learn together while allowing their dependencies, runtimes, and eventual deployments to remain independent. Avoid creating placeholder services; add each when you start building it. There is no `shared/` package until there is actual code that needs to be shared.

## Run the server and Inspector

Prerequisites: Docker with the Compose plugin, GNU Make, `uv`, and Python 3.11 or newer.

```sh
cp .env.example .env
make up
```

Open [http://localhost:6274](http://localhost:6274). The `hello-server` endpoint is preconfigured in Inspector; select it, list the tools, and call `greet` with a name. Its configuration is in [infrastructure/inspector/mcp.json](infrastructure/inspector/mcp.json), mounted read-only by Compose. The Inspector port is published on loopback only. If `6274` is in use, set `INSPECTOR_PORT=6276` in `.env`, then open [http://localhost:6276](http://localhost:6276).

| Command | Purpose |
| --- | --- |
| `make help` | List targets |
| `make up` | Build and start server and Inspector |
| `make down` | Stop and remove services |
| `make logs` | Follow container logs |
| `make ps` | Show service status |
| `make test` | Run the server tool tests |
| `make server` | Run the server on the host over stdio |
| `make lock` | Update the server's lockfile |

## Claude Desktop (stdio)

For the local Claude Desktop integration, sync the server project with `uv sync --project servers/hello-world` and add this entry to Claude Desktop's MCP configuration, replacing the example paths with the absolute path to this checkout:

```json
{
  "mcpServers": {
    "hello-world": {
      "command": "uv",
      "args": [
        "run",
        "--project",
        "/absolute/path/to/mcp-learning/servers/hello-world",
        "python",
        "-m",
        "hello_world.server"
      ]
    }
  }
}
```

Restart Claude Desktop after editing its configuration. This is a separate host-launched stdio workflow; Claude Desktop does not need to join the Compose network.

## Runtime and repository choices

- Develop with `uv` on the host for quick iteration and debugging. Desktop integrations generally use stdio and launch the server locally.
- Use Compose for repeatable multi-service workflows; here it runs the HTTP server and Inspector on a private network.
- Containerize server services independently for deployment. Clients usually run wherever their consuming application runs; containerize one only when there is a specific service use case.
- Keep the learning projects in a monorepo with independent project metadata. Split one into a separate repository only if ownership, access control, or release cadence later requires it.
- Keep local Compose provider-neutral. Add platform-specific deployment files only when a target is selected.

See [docs/setup.md](docs/setup.md), [docs/transports.md](docs/transports.md), [docs/architecture.md](docs/architecture.md), and [docs/deployment.md](docs/deployment.md).
