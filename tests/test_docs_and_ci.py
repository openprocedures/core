from __future__ import annotations

from pathlib import Path

from scripts.ci_checks import CiChecks

ROOT = Path(__file__).resolve().parents[1]


def test_ci_checks_pass() -> None:
    assert CiChecks.check_required_files() == []
    assert CiChecks.check_license() == []
    assert CiChecks.check_draft_only_declarations() == []
    assert CiChecks.check_schemas() == []
    assert CiChecks.check_mcp_tools() == []
    assert CiChecks.check_forbidden_artifacts() == []


def test_agents_md_opens_with_draft_only() -> None:
    lines = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("# AGENTS.md")
    assert "Draft-only directive" in lines[2]


def test_license_is_full_apache_2() -> None:
    text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Apache License" in text
    assert "END OF TERMS AND CONDITIONS" in text
    assert len(text) > 8000
