"""Local salt loading. The salt is never committed and never logged."""

from __future__ import annotations

import os
from pathlib import Path

from openprocedures_core.errors import SaltError
from openprocedures_core.paths import Paths


class SaltStore:
    """Load the local salt from the environment or a git-ignored file."""

    ENV_NAME = "OPENPROCEDURES_LOCAL_SALT"
    RELATIVE_FILE = Path(".openprocedures") / "local_salt"

    @staticmethod
    def default_path() -> Path:
        return Paths.repo_root() / SaltStore.RELATIVE_FILE

    @staticmethod
    def load(path: Path | None = None) -> str:
        if path is not None:
            return SaltStore._load_file(Path(path))

        env_value = os.environ.get(SaltStore.ENV_NAME)
        if env_value:
            SaltStore._validate(env_value)
            return env_value

        return SaltStore._load_file(SaltStore.default_path())

    @staticmethod
    def _load_file(salt_path: Path) -> str:
        if not salt_path.is_file():
            raise SaltError(
                "local salt is missing; set OPENPROCEDURES_LOCAL_SALT or create "
                "the git-ignored salt file"
            )
        value = salt_path.read_text(encoding="utf-8").strip()
        SaltStore._validate(value)
        return value

    @staticmethod
    def write_local(path: Path, salt: str) -> None:
        SaltStore._validate(salt)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(salt, encoding="utf-8")
        os.chmod(path, 0o600)

    @staticmethod
    def _validate(salt: str) -> None:
        if salt is None or str(salt).strip() == "":
            raise SaltError("local salt must be a non-empty string")
        if len(str(salt).strip()) < 16:
            raise SaltError("local salt must be at least 16 characters")
