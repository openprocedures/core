"""Shared synthetic fixtures. No real client data."""

from __future__ import annotations

from pathlib import Path

import pytest

from openprocedures_core.airlock import Airlock
from openprocedures_core.paths import Paths

SYNTHETIC_SALT = "synthetic-local-salt-value"
SYNTHETIC_TAX_ID = "SYN-AB12CD34"


@pytest.fixture
def salt() -> str:
    return SYNTHETIC_SALT


@pytest.fixture
def patterns():
    return Airlock.load_patterns(Paths.default_patterns_path())


@pytest.fixture
def workspace_root(tmp_path: Path) -> Path:
    root = tmp_path / "workspace"
    root.mkdir()
    return root
