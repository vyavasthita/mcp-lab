# MCP transports

## stdio

Use stdio when the client launches and owns a local server process. It is the simplest fit for desktop integrations such as Claude Desktop. Generated servers default to stdio when run without arguments:

```sh
make server SERVER=expense-tracker
```

Scaffolded clients can launch a repo server over stdio and connect to it directly:

```sh
make client CLIENT=python-client SERVER=expense-tracker
```

The server must keep stdout available for MCP protocol messages; avoid printing application logs directly to stdout.

## Streamable HTTP

Use Streamable HTTP when a server should remain available to multiple clients or run as a container/service. Each generated server's Compose service listens on `0.0.0.0:8000`; from another Compose container, connect to `http://<server-name>-server:8000/mcp` (for example, `http://expense-tracker-server:8000/mcp`).

The Inspector UI runs on the host at `http://localhost:6274` by default. Compose service names resolve inside the Compose network; they are not normally resolvable from the host. For other network clients outside Compose, publish the server port deliberately and add appropriate authentication and network controls before exposing it beyond a trusted local environment.

Scaffolded clients can connect to any host-reachable Streamable HTTP endpoint with `make client CLIENT=python-client SERVER_URL=<url>`.

Use HTTP for remote deployment, and stdio for local process integration; these are transport choices for the same server logic, not separate server implementations.
