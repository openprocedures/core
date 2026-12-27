"""Repository path resolution for schemas, patterns, and workspace roots."""

from __future__ import annotations

import os
from pathlib import Path


class Paths:
    """Locate core assets without relying on the process working directory."""

    @staticmethod
    def repo_root() -> Path:
        override = os.environ.get("OPENPROCEDURES_CORE_ROOT")
        if override:
            return Path(override).expanduser().resolve()

        here = Path(__file__).resolve()
        for candidate in (here.parents[2], here.parents[1], Path.cwd()):
            if (candidate / "schemas" / "business_context.schema.json").is_file():
                return candidate
        return Path.cwd().resolve()

    @staticmethod
    def schemas_dir() -> Path:
        return Paths.repo_root() / "schemas"

    @staticmethod
    def default_patterns_path() -> Path:
        return Paths.repo_root() / "airlock" / "patterns.example.yaml"

    @staticmethod
    def default_workspace_root() -> Path:
        override = os.environ.get("OPENPROCEDURES_WORKSPACE")
        if override:
            return Path(override).expanduser().resolve()
        return Paths.repo_root() / "workspace"
