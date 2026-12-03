# MCP transports

## stdio

Use stdio when the client launches and owns a local server process. It is the simplest fit for desktop integrations such as Claude Desktop. The example defaults to stdio when run without arguments:

```sh
uv run --project servers/hello-world python -m hello_world.server
```

The server must keep stdout available for MCP protocol messages; avoid printing application logs directly to stdout.

## Streamable HTTP

Use Streamable HTTP when a server should remain available to multiple clients or run as a container/service. The example's Compose command listens on `0.0.0.0:8000`, and its MCP endpoint is `http://hello-server:8000/mcp` from another Compose container.

The Inspector UI runs on the host at `http://localhost:6274` by default. `hello-server` is the Compose DNS name; it is not normally resolvable from the host. For other network clients outside Compose, publish the server port deliberately and add appropriate authentication and network controls before exposing it beyond a trusted local environment.

Use HTTP for remote deployment, and stdio for local process integration; these are transport choices for the same server logic, not separate server implementations.
