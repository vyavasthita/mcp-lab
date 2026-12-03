# MCP Inspector

The root [Compose file](../../compose.yaml) runs the official MCP Inspector image alongside configured servers and mounts [mcp.json](mcp.json) as the Inspector's read-only config. Start the stack from the repository root with `make up`; open the host port configured by `INSPECTOR_PORT` (default `6274`). The current `expense-tracker` entry is preloaded, so you do not need to add its URL manually in the UI.

Use `make new-server NAME=<name>` to add a project and register it in Compose and `mcp.json`. Use `make remove-server NAME=<name>` to remove its project and registrations. After either operation, run `make up` and `make inspector-restart` to apply the service changes and reload the Inspector server list. Compose service names resolve inside the Compose network; `localhost` from the Inspector container refers to Inspector itself.

The config is read-only in the Inspector UI by design. Edit the checked-in JSON to manage the server list. Use Inspector's writable catalog instead if you want to add and manage servers interactively in the UI.

The Inspector's published host port is bound to `127.0.0.1`, not all host interfaces. The Inspector is a development tool; do not expose it publicly.
