import os
import sys

from new_server import ROOT, ScaffoldError, remove_server


def main() -> int:
    name = os.environ.get("NAME", "")
    if not name:
        print("Usage: make remove-server NAME=weather", file=sys.stderr)
        return 2

    try:
        remove_server(ROOT, name)
    except ScaffoldError as error:
        print(f"Could not remove server: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Could not remove server: {error}", file=sys.stderr)
        return 1

    print(f"Removed servers/{name} and its Compose/Inspector registrations.")
    print("Run: make up && make inspector-restart")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
