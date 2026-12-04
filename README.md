# MCP Learning

A learning-first monorepo for independent [FastMCP](https://gofastmcp.com/) servers and MCP clients, managed with [`uv`](https://docs.astral.sh/uv/) and Docker Compose.

## Repository layout

```text
mcp-learning/
├── clients/                   # Independent client projects
├── docs/                      # Architecture, setup, transports, deployment
├── infrastructure/
│   ├── docker/                # Local container workflow notes
│   └── inspector/             # MCP Inspector workflow notes
├── scripts/                   # Repository automation
├── servers/
│   └── expense-tracker/
│       ├── src/expense_tracker/
│       ├── tests/
│       ├── Dockerfile
│       ├── pyproject.toml
│       └── uv.lock
├── templates/
│   ├── client/                # Starter project used by the client scaffold
│   └── server/                # Starter project used by the server scaffold
├── .env.example
├── compose.yaml
└── Makefile
```

Each server and client is an independently managed project with its own `pyproject.toml` and `uv.lock`. This monorepo keeps examples easy to learn together while allowing their dependencies, runtimes, and eventual deployments to remain independent. Use the scaffolds to add projects; use `make remove-server` or `make remove-client` to remove one. There is no `shared/` package until there is actual code that needs to be shared.

## Run the server and Inspector

Prerequisites: Docker with the Compose plugin, GNU Make, `uv`, and Python 3.11 or newer.

```sh
cp .env.example .env
make up
```

Open [http://localhost:6274](http://localhost:6274). Select `expense-tracker` from the Inspector server list and connect. Server entries are loaded from [infrastructure/inspector/mcp.json](infrastructure/inspector/mcp.json), mounted read-only by Compose. The Inspector port is published on loopback only. If `6274` is in use, set `INSPECTOR_PORT=6276` in `.env`, then open [http://localhost:6276](http://localhost:6276).

| Command | Purpose |
| --- | --- |
| `make help` | List targets |
| `make up` | Build and start server and Inspector |
| `make inspector-restart` | Restart Inspector to reload its server list |
| `make down` | Stop and remove services |
| `make logs` | Follow container logs |
| `make ps` | Show service status |
| `make test` | Run all server, client, and scaffold tests |
| `make test SERVER=expense-tracker` | Test a selected server and the scaffold |
| `make test CLIENT=python-client` | Test a selected client and the scaffold |
| `make server SERVER=expense-tracker` | Run a selected server on the host over stdio |
| `make client CLIENT=python-client SERVER=expense-tracker` | Run a client against a repo server over stdio |
| `make new-client NAME=python-client` | Create an independent Python MCP client |
| `make lock SERVER=expense-tracker` | Update a selected server's lockfile |
| `make new-server NAME=weather` | Create and register a new server |
| `make remove-server NAME=weather` | Delete a server and unregister it |
| `make remove-client NAME=python-client` | Delete a client project |

## Scaffold a server

Create a new server from the common template:

```sh
make new-server NAME=weather
```

Names must be lowercase kebab-case. The command creates `servers/weather/` with an independent `pyproject.toml`, generated `uv.lock`, FastMCP code, tests, Dockerfile, and README. It also registers `weather-server` in Compose and adds its Streamable HTTP endpoint to the Inspector's read-only config. It refuses to overwrite an existing server.

Then test and start it:

```sh
make test SERVER=weather
make up
make inspector-restart
```

Select `weather-server` in Inspector and click Connect; you do not need to type its URL. Restarting Inspector reloads the read-only config. The scaffold runs `uv lock`, so `uv` must be installed. To update Compose and Inspector after future template changes, existing servers are not retroactively modified.

## Scaffold a client

Create a Python MCP client from the shared template:

```sh
make new-client NAME=python-client
make test CLIENT=python-client
make client CLIENT=python-client SERVER=expense-tracker
```

The starter client launches the selected repo server over stdio, lists its
tools, and can call a selected tool with `--call` and `--arguments`. For a
reachable Streamable HTTP server, use
`make client CLIENT=python-client SERVER_URL=<url>`. Clients are independent
host-run projects and are not added to Compose or Inspector configuration.

For example, invoke the Calculator's `add` tool after scaffolding:

```sh
uv run --project clients/python-client python -m python_client.main \
  --server calculator --call add --arguments '{"a": 2, "b": 3}'
```

## Remove a client

Remove a client project and its local environment:

```sh
make remove-client NAME=python-client
```

This removes only the selected directory under `clients/`. It does not affect
server, Compose, or Inspector configuration.

## Remove a server

Remove a server project and its Compose and Inspector registrations by name:

```sh
make remove-server NAME=weather
make up
make inspector-restart
```

The removal command deletes that server's project directory. `make up` removes its now-orphaned container while keeping other servers running; restarting Inspector reloads the updated server list. Local Docker images may remain cached.

## Run Client Locally
From root, run following command
uv run --project clients/first-client python -m first_client.main

## Claude Desktop (stdio)

For the local Claude Desktop integration, sync a server project with `uv sync --project servers/expense-tracker` and add an entry like this to Claude Desktop's MCP configuration, replacing the example paths with the absolute path to this checkout:

```json
{
  "mcpServers": {
    "expense-tracker": {
      "command": "uv",
      "args": [
        "run",
        "--project",
        "/absolute/path/to/mcp-learning/servers/expense-tracker",
        "python",
        "-m",
        "expense_tracker.server"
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
