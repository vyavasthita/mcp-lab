import os
import sys

from new_client import ROOT, ScaffoldError, remove_client


def main() -> int:
    name = os.environ.get("NAME", "")
    if not name:
        print("Usage: make remove-client NAME=python-client", file=sys.stderr)
        return 2

    try:
        remove_client(ROOT, name)
    except ScaffoldError as error:
        print(f"Could not remove client: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Could not remove client: {error}", file=sys.stderr)
        return 1

    print(f"Removed clients/{name}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
