"""Repository CI checks that must not be weakened to obtain a pass."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from openprocedures_core.mcp_server import McpServer  # noqa: E402
from openprocedures_core.schemas import SchemaValidator  # noqa: E402

REQUIRED_NONEMPTY = [
    "LICENSE",
    "NOTICE",
    "README.md",
    "AGENTS.md",
    "SKILL.md",
    "llms.txt",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "GOVERNANCE.md",
    "CHANGELOG.md",
    "manifest.json",
    ".well-known/mcp.json",
    "docs/README.md",
    "docs/mcp-server.md",
    "docs/interoperability-422-402.md",
    "docs/airlock.md",
    "docs/user-guide.md",
    "docs/country-maintainers.md",
    "docs/schemas/business_context.md",
    "docs/schemas/audit.md",
    "schemas/business_context.schema.json",
    "schemas/audit.schema.json",
    "schemas/input.schema.json",
    "schemas/output.schema.json",
    "schemas/preflight.schema.json",
    "schemas/manifest.schema.json",
    "airlock/patterns.example.yaml",
    "airlock/vault_policy.example.json",
]

LICENSE_MARKERS = [
    "Apache License",
    "Version 2.0, January 2004",
    "TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION",
    "END OF TERMS AND CONDITIONS",
    "APPENDIX: How to apply the Apache License to your work.",
]

FORBIDDEN_TOOL_NAMES = {
    "submit_filing",
    "sign_document",
    "automatic_payment",
    "settle_payment",
}


class CiChecks:
    """Fail the build when documentation, license, schemas, or draft-only declarations are missing."""

    @staticmethod
    def main() -> int:
        failures: list[str] = []
        failures.extend(CiChecks.check_required_files())
        failures.extend(CiChecks.check_license())
        failures.extend(CiChecks.check_draft_only_declarations())
        failures.extend(CiChecks.check_schemas())
        failures.extend(CiChecks.check_mcp_tools())
        failures.extend(CiChecks.check_forbidden_artifacts())
        if failures:
            sys.stderr.write("CI checks failed:\n")
            for item in failures:
                sys.stderr.write(f"- {item}\n")
            return 1
        sys.stdout.write("CI checks passed\n")
        return 0

    @staticmethod
    def check_required_files() -> list[str]:
        failures = []
        for relative in REQUIRED_NONEMPTY:
            path = ROOT / relative
            if not path.is_file():
                failures.append(f"missing required file: {relative}")
                continue
            if path.stat().st_size == 0 or not path.read_text(encoding="utf-8").strip():
                failures.append(f"required file is empty: {relative}")
        return failures

    @staticmethod
    def check_license() -> list[str]:
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        return [f"LICENSE missing marker: {marker}" for marker in LICENSE_MARKERS if marker not in text]

    @staticmethod
    def check_draft_only_declarations() -> list[str]:
        failures = []
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        if "Draft-only directive" not in agents.splitlines()[2]:
            failures.append("AGENTS.md must open with the draft-only directive")
        if "DRAFT_ONLY" not in agents and "Draft-only" not in agents:
            failures.append("AGENTS.md must declare draft-only execution")
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        if manifest.get("repository", {}).get("execution_mode") != "DRAFT_ONLY":
            failures.append("manifest.json must declare execution_mode DRAFT_ONLY")
        if manifest.get("capabilities", {}).get("submission_tools") != []:
            failures.append("manifest.json must expose no submission tools")
        interoperability = manifest.get("capabilities", {}).get("interoperability_x402_mpp", {})
        if interoperability.get("automatic_payments") is not False:
            failures.append("manifest.json must disable automatic payments")
        mcp = json.loads((ROOT / ".well-known" / "mcp.json").read_text(encoding="utf-8"))
        if mcp.get("execution_mode") != "DRAFT_ONLY":
            failures.append(".well-known/mcp.json must declare DRAFT_ONLY")
        return failures

    @staticmethod
    def check_schemas() -> list[str]:
        try:
            SchemaValidator.validate_all_schemas(ROOT / "schemas")
            SchemaValidator.validate(
                "manifest",
                json.loads((ROOT / "manifest.json").read_text(encoding="utf-8")),
                ROOT / "schemas",
            )
        except Exception as exc:  # noqa: BLE001 - CI must surface any schema failure
            return [f"schema validation failed: {exc}"]
        return []

    @staticmethod
    def check_mcp_tools() -> list[str]:
        names = {tool["name"] for tool in McpServer.tool_definitions()}
        overlap = names & FORBIDDEN_TOOL_NAMES
        if overlap:
            return [f"MCP server registered forbidden tools: {sorted(overlap)}"]
        return []

    @staticmethod
    def check_forbidden_artifacts() -> list[str]:
        failures = []
        for path in ROOT.rglob("*"):
            if ".git" in path.parts:
                continue
            if path.suffix.lower() == ".pdf":
                failures.append(f"PDF must not be committed: {path.relative_to(ROOT)}")
            if path.name in {"local_salt", ".env"}:
                failures.append(f"secret file must not be committed: {path.relative_to(ROOT)}")
        clients = ROOT / "workspace" / "clients"
        if clients.exists() and any(clients.iterdir()):
            failures.append("workspace/clients must not contain committed client data")
        return failures


if __name__ == "__main__":
    raise SystemExit(CiChecks.main())
