import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIENT_NAME_PATTERN = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")


class ScaffoldError(Exception):
    pass


def add_client(root: Path, name: str) -> Path:
    if not CLIENT_NAME_PATTERN.fullmatch(name):
        raise ScaffoldError("Client name must be lowercase kebab-case, e.g. demo or python-client.")

    client_dir = root / "clients" / name
    template_dir = root / "templates" / "client"
    if client_dir.exists():
        raise ScaffoldError(f"Client directory already exists: {client_dir}")

    substitutions = {
        "__CLIENT_NAME__": name,
        "__PACKAGE_NAME__": name.replace("-", "_"),
        "__DISPLAY_NAME__": name.replace("-", " ").title(),
    }

    shutil.copytree(
        template_dir,
        client_dir,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    try:
        for path in sorted(client_dir.rglob("*"), key=lambda item: len(item.parts), reverse=True):
            renamed = path.name
            for placeholder, value in substitutions.items():
                renamed = renamed.replace(placeholder, value)
            if renamed != path.name:
                path.rename(path.with_name(renamed))

        for path in client_dir.rglob("*"):
            if path.is_file():
                contents = path.read_text(encoding="utf-8")
                for placeholder, value in substitutions.items():
                    contents = contents.replace(placeholder, value)
                path.write_text(contents, encoding="utf-8")

        subprocess.run(["uv", "lock", "--project", str(client_dir)], cwd=root, check=True)
    except (OSError, UnicodeError, subprocess.CalledProcessError):
        shutil.rmtree(client_dir)
        raise

    return client_dir


def remove_client(root: Path, name: str) -> None:
    if not CLIENT_NAME_PATTERN.fullmatch(name):
        raise ScaffoldError("Client name must be lowercase kebab-case, e.g. demo or python-client.")

    client_dir = root / "clients" / name
    if client_dir.is_symlink() or not client_dir.is_dir():
        raise ScaffoldError(f"Client directory does not exist: {client_dir}")
    if not (client_dir / "pyproject.toml").is_file():
        raise ScaffoldError(f"Not a client project (pyproject.toml is missing): {client_dir}")

    shutil.rmtree(client_dir)


def main() -> int:
    name = os.environ.get("NAME", "")
    if not name:
        print("Usage: make new-client NAME=demo", file=sys.stderr)
        return 2

    try:
        client_dir = add_client(ROOT, name)
    except ScaffoldError as error:
        print(f"Could not scaffold client: {error}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"uv lock failed with exit code {error.returncode}; removed the incomplete client.", file=sys.stderr)
        return error.returncode or 1
    except OSError as error:
        print(f"Could not scaffold client: {error}", file=sys.stderr)
        return 1
    except UnicodeError as error:
        print(f"Could not process client template: {error}", file=sys.stderr)
        return 1

    print(f"Created {client_dir.relative_to(ROOT)}.")
    print(f"Run: make client CLIENT={name} SERVER=expense-tracker")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
