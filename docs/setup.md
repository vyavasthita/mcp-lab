# Local setup

## Prerequisites

- Python 3.11 or newer
- [`uv`](https://docs.astral.sh/uv/)
- Docker Engine/Desktop with the Compose plugin
- GNU Make

## Start the stack

From the repository root:

```sh
cp .env.example .env
make up
```

Open the Inspector at `http://localhost:6274` (or the configured `INSPECTOR_PORT`). Select `expense-tracker` and connect. Its endpoint is `http://expense-tracker-server:8000/mcp`.

To run focused local checks:

```sh
make test
make ps
make logs
```

`make test` runs tests for all server projects plus the scaffold tests. Select one server with `make test SERVER=expense-tracker`. Stop and remove the containers and network with `make down`.

## Add a server

Scaffold a new independent project and register it in Compose and Inspector:

```sh
make new-server NAME=weather
make test SERVER=weather
make up
make inspector-restart
```

The generated project uses its own `uv.lock`. The Inspector reads the checked-in server config at startup; restart it after scaffolding or changing that config to reload the server list.

Remove a server project and unregister it from Compose and Inspector with:

```sh
make remove-server NAME=weather
make up
make inspector-restart
```

`make up` removes orphaned containers left by removed Compose services. Cached images are not automatically deleted.

## Run directly on the host

Run a selected server over stdio with `make server SERVER=expense-tracker`. This is appropriate for a client that starts the server process, including Claude Desktop.
