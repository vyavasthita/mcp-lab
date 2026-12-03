COMPOSE_FILE ?= compose.yaml
SERVER ?=
SERVER_DIR := servers/$(SERVER)
PYTHON_MODULE := $(subst -,_,$(SERVER))

export NAME

.DEFAULT_GOAL := help

.PHONY: help
help:
	@echo "MCP Learning"
	@echo ""
	@echo "  up             Build and start servers and Inspector"
	@echo "  inspector-restart  Restart Inspector to reload its server config"
	@echo "  down               Stop and remove the Compose services"
	@echo "  logs               Follow Compose service logs"
	@echo "  ps                 Show Compose service status"
	@echo "  test               Test all servers and the scaffold"
	@echo "  server SERVER=name Run a server on the host over stdio"
	@echo "  lock SERVER=name   Update a server's uv.lock"
	@echo "  new-server NAME    Scaffold and register a new server"
	@echo "  remove-server NAME Remove a server and its registrations"
	@echo ""
	@echo "Select one server with: make test SERVER=expense-tracker"

.PHONY: up
up:
	docker compose -f $(COMPOSE_FILE) up --build -d --remove-orphans

.PHONY: inspector-restart
inspector-restart:
	docker compose -f $(COMPOSE_FILE) restart inspector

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
	@if [ -n "$(SERVER)" ]; then \
		uv run --project "$(SERVER_DIR)" python -m unittest discover -s "$(SERVER_DIR)/tests" -p 'test_*.py'; \
	else \
		for project in servers/*; do \
			if [ -f "$$project/pyproject.toml" ]; then \
				echo "[test] $$project"; \
				uv run --project "$$project" python -m unittest discover -s "$$project/tests" -p 'test_*.py'; \
			fi; \
		done; \
	fi
	python3 -m unittest discover -s scripts/tests -p 'test_*.py'

.PHONY: server
server:
	@test -n "$(SERVER)" || { echo "Set SERVER=<server-name>"; exit 2; }
	uv run --project $(SERVER_DIR) python -m $(PYTHON_MODULE).server

.PHONY: lock
lock:
	@test -n "$(SERVER)" || { echo "Set SERVER=<server-name>"; exit 2; }
	uv lock --project $(SERVER_DIR)

.PHONY: new-server
new-server:
	python3 scripts/new_server.py

.PHONY: remove-server
remove-server:
	python3 scripts/remove_server.py
