# Docker and Compose

The root [Compose file](../../compose.yaml) is the local integration stack. Each server has its own Dockerfile and build context so it can also be built and deployed independently.

Use `make up`, `make down`, `make logs`, and `make ps` from the repository root. Compose keeps the server and Inspector on a private network; only the Inspector's UI is published to the host, bound to loopback.

For host development, run the Python project with `uv` rather than rebuilding the container after every edit. Containerize a client only when it needs to run as a service.
