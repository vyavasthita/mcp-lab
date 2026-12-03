import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER_START = "  # BEGIN MCP SERVER SERVICES"
SERVER_END = "  # END MCP SERVER SERVICES"
DEPENDENCY_START = "    # BEGIN MCP SERVER DEPENDENCIES"
DEPENDENCY_END = "    # END MCP SERVER DEPENDENCIES"
SERVER_NAME_PATTERN = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")


class ScaffoldError(Exception):
    pass


def replace_marked_block(
    text: str,
    start_marker: str,
    end_marker: str,
    addition: str,
) -> str:
    if text.count(start_marker) != 1 or text.count(end_marker) != 1:
        raise ScaffoldError(f"Expected one pair of {start_marker!r}/{end_marker!r} markers.")

    start = text.index(start_marker) + len(start_marker)
    end = text.index(end_marker)
    if start > end:
        raise ScaffoldError(f"Markers are out of order: {start_marker!r}/{end_marker!r}.")

    return text[:end].rstrip() + "\n" + addition.rstrip() + "\n" + text[end:]


def remove_marked_entry(text: str, entry_start: str, entry_end: str) -> str:
    if text.count(entry_start) != 1 or text.count(entry_end) != 1:
        raise ScaffoldError(f"Expected one pair of {entry_start!r}/{entry_end!r} markers.")

    start = text.index(entry_start)
    end = text.index(entry_end) + len(entry_end)
    if start > end:
        raise ScaffoldError(f"Markers are out of order: {entry_start!r}/{entry_end!r}.")
    if text[end : end + 1] == "\n":
        end += 1
    return text[:start] + text[end:]


def compose_service_for_project(compose_text: str, name: str) -> str:
    service_pattern = re.compile(
        r"^  # BEGIN MCP SERVER SERVICE: (?P<service>[a-z0-9-]+)\n"
        r"(?P<body>.*?)"
        r"^  # END MCP SERVER SERVICE: (?P=service)$",
        re.MULTILINE | re.DOTALL,
    )
    for match in service_pattern.finditer(compose_text):
        if f"context: ./servers/{name}" in match.group("body"):
            return match.group("service")
    raise ScaffoldError(f"Compose has no managed service for {name!r}.")


def atomic_write(path: Path, contents: str) -> None:
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(contents)
        if path.exists():
            temporary_path.chmod(stat.S_IMODE(path.stat().st_mode))
        temporary_path.replace(path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def add_server(root: Path, name: str) -> Path:
    if not SERVER_NAME_PATTERN.fullmatch(name):
        raise ScaffoldError("Server name must be lowercase kebab-case, e.g. weather or expense-tracker.")

    server_dir = root / "servers" / name
    template_dir = root / "templates" / "server"
    service_name = f"{name}-server"
    package_name = name.replace("-", "_")
    display_name = name.replace("-", " ").title()
    compose_path = root / "compose.yaml"
    config_path = root / "infrastructure" / "inspector" / "mcp.json"

    if server_dir.exists():
        raise ScaffoldError(f"Server directory already exists: {server_dir}")

    compose_text = compose_path.read_text(encoding="utf-8")
    config_text_original = config_path.read_text(encoding="utf-8")
    try:
        config = json.loads(config_text_original)
    except json.JSONDecodeError as error:
        raise ScaffoldError(f"Inspector config is not valid JSON: {error}") from error

    servers = config.get("mcpServers") if isinstance(config, dict) else None
    if not isinstance(servers, dict):
        raise ScaffoldError("Inspector config must contain an object named 'mcpServers'.")
    if re.search(rf"^  {re.escape(service_name)}:$", compose_text, re.MULTILINE):
        raise ScaffoldError(f"Compose already contains service name {service_name!r}.")
    if name in servers:
        raise ScaffoldError(f"Inspector config already contains server name {name!r}.")

    substitutions = {
        "__SERVER_NAME__": name,
        "__PACKAGE_NAME__": package_name,
        "__DISPLAY_NAME__": display_name,
        "__SERVICE_NAME__": service_name,
    }

    shutil.copytree(template_dir, server_dir)
    try:
        for path in sorted(server_dir.rglob("*"), key=lambda item: len(item.parts), reverse=True):
            renamed = path.name
            for placeholder, value in substitutions.items():
                renamed = renamed.replace(placeholder, value)
            if renamed != path.name:
                path.rename(path.with_name(renamed))

        for path in server_dir.rglob("*"):
            if path.is_file():
                contents = path.read_text(encoding="utf-8")
                for placeholder, value in substitutions.items():
                    contents = contents.replace(placeholder, value)
                path.write_text(contents, encoding="utf-8")

        subprocess.run(["uv", "lock", "--project", str(server_dir)], cwd=root, check=True)

        service_block = f"""  # BEGIN MCP SERVER SERVICE: {service_name}
  {service_name}:
    build:
      context: ./servers/{name}
    expose:
      - "8000"
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import socket; socket.create_connection(('127.0.0.1', 8000), timeout=1).close()"
      interval: 5s
      timeout: 2s
      retries: 10
      start_period: 5s
  # END MCP SERVER SERVICE: {service_name}"""
        dependency_entry = f"""      # BEGIN MCP SERVER DEPENDENCY: {service_name}
      {service_name}:
        condition: service_healthy
      # END MCP SERVER DEPENDENCY: {service_name}"""

        new_compose = replace_marked_block(
            compose_text,
            SERVER_START,
            SERVER_END,
            service_block,
        )
        dependency_start = new_compose.index(DEPENDENCY_START) + len(DEPENDENCY_START)
        dependency_end = new_compose.index(DEPENDENCY_END)
        dependency_section = new_compose[dependency_start:dependency_end]
        dependency_block = dependency_entry
        if "    depends_on:" not in dependency_section:
            dependency_block = "    depends_on:\n" + dependency_entry
        new_compose = replace_marked_block(
            new_compose,
            DEPENDENCY_START,
            DEPENDENCY_END,
            dependency_block,
        )

        servers[name] = {
            "type": "streamable-http",
            "url": f"http://{service_name}:8000/mcp",
        }
        config_text = json.dumps(config, indent=2) + "\n"

        atomic_write(compose_path, new_compose)
        try:
            atomic_write(config_path, config_text)
        except OSError:
            atomic_write(compose_path, compose_text)
            raise
    except (OSError, subprocess.CalledProcessError, ScaffoldError):
        shutil.rmtree(server_dir)
        raise

    return server_dir


def remove_server(root: Path, name: str) -> None:
    if not SERVER_NAME_PATTERN.fullmatch(name):
        raise ScaffoldError("Server name must be lowercase kebab-case, e.g. weather or expense-tracker.")

    servers_root = root / "servers"
    server_dir = servers_root / name
    compose_path = root / "compose.yaml"
    config_path = root / "infrastructure" / "inspector" / "mcp.json"

    if server_dir.is_symlink() or not server_dir.is_dir():
        raise ScaffoldError(f"Server directory does not exist: {server_dir}")

    compose_text = compose_path.read_text(encoding="utf-8")
    config_text_original = config_path.read_text(encoding="utf-8")
    try:
        config = json.loads(config_text_original)
    except json.JSONDecodeError as error:
        raise ScaffoldError(f"Inspector config is not valid JSON: {error}") from error

    servers = config.get("mcpServers") if isinstance(config, dict) else None
    if not isinstance(servers, dict):
        raise ScaffoldError("Inspector config must contain an object named 'mcpServers'.")
    service_name = compose_service_for_project(compose_text, name)
    endpoint = f"http://{service_name}:8000/mcp"
    inspector_name = next(
        (key for key, entry in servers.items() if isinstance(entry, dict) and entry.get("url") == endpoint),
        None,
    )
    if inspector_name is None:
        raise ScaffoldError(f"Inspector config has no server for Compose service {service_name!r}.")

    service_start = f"  # BEGIN MCP SERVER SERVICE: {service_name}"
    service_end = f"  # END MCP SERVER SERVICE: {service_name}"
    dependency_start = f"      # BEGIN MCP SERVER DEPENDENCY: {service_name}"
    dependency_end = f"      # END MCP SERVER DEPENDENCY: {service_name}"

    new_compose = remove_marked_entry(compose_text, service_start, service_end)
    new_compose = remove_marked_entry(new_compose, dependency_start, dependency_end)
    dependency_start_index = new_compose.index(DEPENDENCY_START) + len(DEPENDENCY_START)
    dependency_end_index = new_compose.index(DEPENDENCY_END)
    dependency_section = new_compose[dependency_start_index:dependency_end_index]
    if "BEGIN MCP SERVER DEPENDENCY:" not in dependency_section:
        dependency_section = dependency_section.replace("    depends_on:\n", "", 1)
        new_compose = (
            new_compose[:dependency_start_index]
            + dependency_section
            + new_compose[dependency_end_index:]
        )

    del servers[inspector_name]
    config_text = json.dumps(config, indent=2) + "\n"

    quarantine_dir = Path(tempfile.mkdtemp(prefix=f".{name}.remove-", dir=servers_root))
    quarantine_dir.rmdir()
    server_dir.rename(quarantine_dir)
    try:
        atomic_write(compose_path, new_compose)
        atomic_write(config_path, config_text)
    except OSError:
        atomic_write(compose_path, compose_text)
        atomic_write(config_path, config_text_original)
        quarantine_dir.rename(server_dir)
        raise

    try:
        shutil.rmtree(quarantine_dir)
    except OSError as error:
        raise ScaffoldError(f"Server is unregistered, but files remain at {quarantine_dir}: {error}") from error


def main() -> int:
    name = os.environ.get("NAME", "")
    if not name:
        print("Usage: make new-server NAME=weather", file=sys.stderr)
        return 2

    try:
        server_dir = add_server(ROOT, name)
    except ScaffoldError as error:
        print(f"Could not scaffold server: {error}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"uv lock failed with exit code {error.returncode}; removed the incomplete server.", file=sys.stderr)
        return error.returncode or 1
    except OSError as error:
        print(f"Could not scaffold server: {error}", file=sys.stderr)
        return 1

    print(f"Created {server_dir.relative_to(ROOT)}.")
    print("Registered it in compose.yaml and infrastructure/inspector/mcp.json.")
    print(f"Run: make test SERVER={name}")
    print("Then run: make up && make inspector-restart")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
