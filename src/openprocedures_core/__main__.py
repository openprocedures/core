"""Allow `python3 -m openprocedures_core` to launch the CLI."""

from openprocedures_core.cli import Cli

raise SystemExit(Cli.main())
