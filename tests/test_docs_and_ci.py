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
    assert CiChecks.check_collaboration_docs() == []
    assert CiChecks.check_workflow_security() == []
    assert CiChecks.check_language_policy() == []


def test_agents_md_opens_with_draft_only() -> None:
    lines = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("# AGENTS.md")
    assert "Draft-only directive" in lines[2]


def test_license_is_full_apache_2() -> None:
    text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Apache License" in text
    assert "END OF TERMS AND CONDITIONS" in text
    assert len(text) > 8000


def test_language_policy_is_documented_and_core_has_no_catalan_text() -> None:
    contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "English is the main language of OpenProcedures" in contributing
    assert "English is the main language of OpenProcedures" in agents
    assert "Country repositories use the main local language" in contributing
    assert CiChecks.check_language_policy() == []


def test_required_ci_check_runs_on_pull_requests_to_main() -> None:
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "pull_request:" in text
    assert "branches: [main]" in text
    assert "name: test" in text
    assert "pull_request_target" not in text
