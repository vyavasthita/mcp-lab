# Local setup

## Prerequisites

- Python 3.11 or newer
- [`uv`](https://docs.astral.sh/uv/)
- Docker Engine/Desktop with the Compose plugin
- GNU Make

## Start the example stack

From the repository root:

```sh
cp .env.example .env
make up
```

Open the Inspector at `http://localhost:6274` (or the configured `INSPECTOR_PORT`) and connect to `http://hello-server:8000/mcp` using Streamable HTTP. Invoke the `greet` tool.

To run focused local checks:

```sh
make test
make ps
make logs
```

Stop and remove the containers and network with `make down`. This does not remove named persistent data; the initial example has no data volumes.

## Run directly on the host

`make server` runs the example over stdio, which is appropriate for a client that starts the server process, including Claude Desktop. `uv sync --project servers/hello-world` prepares the isolated project environment.
