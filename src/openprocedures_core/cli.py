"""Command-line interface for the local draft-only core."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from openprocedures_core.airlock import Airlock
from openprocedures_core.errors import OpenProceduresError
from openprocedures_core.flow import CoreFlow
from openprocedures_core.mcp_server import McpServer
from openprocedures_core.salt import SaltStore
from openprocedures_core.schemas import SchemaValidator


class Cli:
    """Parse commands and dispatch to core classes."""

    @staticmethod
    def main(argv: list[str] | None = None) -> int:
        parser = Cli._parser()
        args = parser.parse_args(argv)
        try:
            result = Cli._dispatch(args)
        except OpenProceduresError as exc:
            sys.stderr.write(f"{exc}\n")
            return 2
        if result is not None:
            sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
        return 0

    @staticmethod
    def _parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            prog="openprocedures-core",
            description="Draft-only OpenProcedures core. No filing submission.",
        )
        sub = parser.add_subparsers(dest="command", required=True)

        sub.add_parser("validate-schemas", help="Validate canonical JSON Schema files.")

        anonymize = sub.add_parser("anonymize", help="Run the local airlock.")
        anonymize.add_argument("--format", required=True, choices=["json", "csv", "text"])
        anonymize.add_argument("--input", required=True, help="Path to the raw local file.")
        anonymize.add_argument("--patterns", default=None)

        flow = sub.add_parser("run-flow", help="Run the local draft-only core flow.")
        flow.add_argument("--tax-id", required=True)
        flow.add_argument("--country", required=True)
        flow.add_argument("--procedure-id", required=True)
        flow.add_argument("--format", required=True, choices=["json", "csv", "text"])
        flow.add_argument("--input", required=True)
        flow.add_argument("--workspace", default=None)
        flow.add_argument("--patterns", default=None)

        sub.add_parser("mcp", help="Start the thin stdio MCP server.")
        return parser

    @staticmethod
    def _dispatch(args: argparse.Namespace) -> Any:
        if args.command == "validate-schemas":
            return {"schemas": SchemaValidator.validate_all_schemas()}
        if args.command == "anonymize":
            salt = SaltStore.load()
            patterns = Airlock.load_patterns(Path(args.patterns) if args.patterns else None)
            content = Path(args.input).read_text(encoding="utf-8")
            vault: dict[str, str] = {}
            anonymized = Airlock.anonymize(content, args.format, patterns, salt, vault)
            return {"anonymized": anonymized, "token_count": len(vault)}
        if args.command == "run-flow":
            raw = Path(args.input).read_text(encoding="utf-8")
            payload: Any = json.loads(raw) if args.format == "json" else raw
            return CoreFlow.run(
                tax_id=args.tax_id,
                raw_input=payload,
                input_format=args.format,
                procedure_id=args.procedure_id,
                country_code=args.country,
                workspace_root=Path(args.workspace) if args.workspace else None,
                patterns_path=Path(args.patterns) if args.patterns else None,
            )
        if args.command == "mcp":
            McpServer.serve_stdio()
            return None
        raise OpenProceduresError(f"unknown command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(Cli.main())

