"""Record or compare SHA-256 digests of explicitly selected research artifacts."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def digest(root, name):
    path = Path(name)
    if not path.parts or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Use a path relative to the review directory: {name}")
    source = (root / path).resolve()
    source.relative_to(root)
    if not source.is_file():
        raise ValueError(f"File missing or not a regular file: {name}")
    hasher = hashlib.sha256()
    with source.open("rb") as stream:
        for chunk in iter(lambda: stream.read(128 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def read_pin(receipt):
    content = json.loads(receipt.read_text(encoding="utf-8"))
    if not isinstance(content, dict) or content.get("format") != "sha256-v1":
        raise ValueError("Expected a sha256-v1 review pin.")
    files = content.get("files")
    if not isinstance(files, dict) or not files:
        raise ValueError("The review pin needs at least one file.")
    for name, value in files.items():
        if not isinstance(value, str) or not re.fullmatch("[a-f0-9]{64}", value):
            raise ValueError(f"Invalid SHA-256 digest for {name}")
    return files


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pin = commands.add_parser("pin", help="Write a JSON manifest to stdout.")
    pin.add_argument("files", nargs="+", metavar="FILE")
    check = commands.add_parser("check", help="Compare files in the current directory to a saved manifest.")
    check.add_argument("receipt", type=Path)
    args = parser.parse_args(argv)
    root = Path.cwd().resolve()
    try:
        if args.command == "pin":
            files = {str(Path(name)): digest(root, name) for name in args.files}
            print(json.dumps({"format": "sha256-v1", "files": files}, indent=2, sort_keys=True))
            return 0
        files = read_pin(args.receipt)
        matches = True
        for name, expected in files.items():
            try:
                same = digest(root, name) == expected
            except (ValueError, OSError) as error:
                print(f"{name}: {error}", file=sys.stderr)
                matches = False
                continue
            print(f"{'match' if same else 'changed'}  {name}")
            matches = matches and same
        return 0 if matches else 1
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
