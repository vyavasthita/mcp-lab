COMPOSE_FILE ?= compose.yaml
SERVER_DIR := servers/hello-world

.DEFAULT_GOAL := help

.PHONY: help
help:
	@echo "MCP Learning"
	@echo ""
	@echo "  up      Build and start the example server and Inspector"
	@echo "  down    Stop and remove the Compose services"
	@echo "  logs    Follow Compose service logs"
	@echo "  ps      Show Compose service status"
	@echo "  test    Test the example server tools in-process"
	@echo "  server  Run the example server on the host over stdio"
	@echo "  lock    Resolve/update the example server's uv.lock"

.PHONY: up
up:
	docker compose -f $(COMPOSE_FILE) up --build -d

.PHONY: down
down:
	docker compose -f $(COMPOSE_FILE) down

.PHONY: logs
logs:
	docker compose -f $(COMPOSE_FILE) logs -f

.PHONY: ps
ps:
	docker compose -f $(COMPOSE_FILE) ps

.PHONY: test
test:
	uv run --project $(SERVER_DIR) python -m unittest discover -s $(SERVER_DIR)/tests -p 'test_*.py'

.PHONY: server
server:
	uv run --project $(SERVER_DIR) python -m hello_world.server

.PHONY: lock
lock:
	uv lock --project $(SERVER_DIR)
