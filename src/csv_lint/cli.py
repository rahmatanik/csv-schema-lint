from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from .core import validate_file


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="csv-lint", description="Validate a CSV file against a JSON spec.")
    ap.add_argument("csv")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max", type=int, default=50, help="max issues to print (text mode)")
    args = ap.parse_args(argv)
    issues = validate_file(args.csv, args.spec)
    if args.json:
        print(json.dumps([asdict(i) for i in issues], indent=2))
    else:
        for i in issues[: args.max]:
            print(i)
        if len(issues) > args.max:
            print(f"... and {len(issues) - args.max} more", file=sys.stderr)
        print(f"{len(issues)} issue(s)" if issues else "OK - no issues")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
