"""CLI entry point for the synthetic vulnerability triage demo."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from triage import InputValidationError, triage_vulnerability


def load_json(path: Path) -> dict:
    try:
        with path.open(encoding="utf-8") as handle:
            payload = json.load(handle)
    except FileNotFoundError as exc:
        raise InputValidationError(f"input file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise InputValidationError(
            f"invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc

    if not isinstance(payload, dict):
        raise InputValidationError("input JSON must be an object")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Triage one synthetic vulnerability finding and emit JSON."
    )
    parser.add_argument("--input", required=True, help="Path to one input JSON file")
    parser.add_argument(
        "--compact", action="store_true", help="Emit compact JSON instead of indented JSON"
    )
    args = parser.parse_args()

    try:
        result = triage_vulnerability(load_json(Path(args.input)))
    except InputValidationError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2

    indent = None if args.compact else 2
    print(json.dumps(result, ensure_ascii=False, indent=indent, sort_keys=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
