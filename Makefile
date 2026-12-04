COMPOSE_FILE ?= compose.yaml
SERVER ?=
SERVER_DIR := servers/$(SERVER)
PYTHON_MODULE := $(subst -,_,$(SERVER))
CLIENT ?=
CLIENT_DIR := clients/$(CLIENT)
CLIENT_MODULE := $(subst -,_,$(CLIENT))
SERVER_URL ?=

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
	@echo "  test               Test all servers, clients, and scaffolds"
	@echo "  server SERVER=name Run a server on the host over stdio"
	@echo "  client CLIENT=name Connect a client to SERVER=name or SERVER_URL=url"
	@echo "  lock SERVER=name   Update a server's uv.lock"
	@echo "  new-server NAME    Scaffold and register a new server"
	@echo "  new-client NAME    Scaffold a new Python MCP client"
	@echo "  remove-server NAME Remove a server and its registrations"
	@echo "  remove-client NAME Remove a client project"
	@echo ""
	@echo "Examples: make client CLIENT=demo SERVER=expense-tracker"
	@echo "          make test CLIENT=demo"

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
	elif [ -n "$(CLIENT)" ]; then \
		uv run --project "$(CLIENT_DIR)" python -m unittest discover -s "$(CLIENT_DIR)/tests" -t "$(CLIENT_DIR)" -p 'test_*.py'; \
	else \
		for project in servers/* clients/*; do \
			if [ -f "$$project/pyproject.toml" ]; then \
				echo "[test] $$project"; \
				case "$$project" in \
					clients/*) uv run --project "$$project" python -m unittest discover -s "$$project/tests" -t "$$project" -p 'test_*.py' ;; \
					*) uv run --project "$$project" python -m unittest discover -s "$$project/tests" -p 'test_*.py' ;; \
				esac; \
			fi; \
		done; \
	fi
	python3 -m unittest discover -s scripts/tests -p 'test_*.py'

.PHONY: server
server:
	@test -n "$(SERVER)" || { echo "Set SERVER=<server-name>"; exit 2; }
	uv run --project $(SERVER_DIR) python -m $(PYTHON_MODULE).server

.PHONY: client
client:
	@test -n "$(CLIENT)" || { echo "Set CLIENT=<client-name>"; exit 2; }
	@test -f "$(CLIENT_DIR)/pyproject.toml" || { echo "Client project not found: $(CLIENT_DIR)"; exit 2; }
	@if [ -n "$(SERVER)" ] && [ -n "$(SERVER_URL)" ]; then \
		echo "Set either SERVER=<server-name> or SERVER_URL=<url>, not both"; exit 2; \
	elif [ -n "$(SERVER_URL)" ]; then \
		uv run --project "$(CLIENT_DIR)" python -m "$(CLIENT_MODULE).main" --url "$(SERVER_URL)"; \
	elif [ -n "$(SERVER)" ]; then \
		uv run --project "$(CLIENT_DIR)" python -m "$(CLIENT_MODULE).main" --server "$(SERVER)"; \
	else \
		echo "Set SERVER=<server-name> or SERVER_URL=<reachable-mcp-url>"; exit 2; \
	fi

.PHONY: lock
lock:
	@test -n "$(SERVER)" || { echo "Set SERVER=<server-name>"; exit 2; }
	uv lock --project $(SERVER_DIR)

.PHONY: new-client
new-client:
	python3 scripts/new_client.py

.PHONY: new-server
new-server:
	python3 scripts/new_server.py

.PHONY: remove-server
remove-server:
	python3 scripts/remove_server.py

.PHONY: remove-client
remove-client:
	python3 scripts/remove_client.py
