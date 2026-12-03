# MCP Inspector

The root [Compose file](../../compose.yaml) runs the official MCP Inspector image alongside the example server and mounts [mcp.json](mcp.json) as the Inspector's read-only config. Start both from the repository root with `make up`; open the host port configured by `INSPECTOR_PORT` (default `6274`). The `hello-server` entry is preloaded, so you do not need to add the URL manually in the UI.

To add another server, add a named entry under `mcpServers` in `mcp.json`, using `"type": "streamable-http"` and that server's Compose URL, then restart Inspector with `docker compose restart inspector`. Compose service names resolve inside the Compose network; `localhost` from the Inspector container refers to Inspector itself.

The config is read-only in the Inspector UI by design. Edit the checked-in JSON to manage the server list. Use Inspector's writable catalog instead if you want to add and manage servers interactively in the UI.

The Inspector's published host port is bound to `127.0.0.1`, not all host interfaces. The Inspector is a development tool; do not expose it publicly.
