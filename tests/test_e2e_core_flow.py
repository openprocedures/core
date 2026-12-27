"""End-to-end integration test for the local draft-only core flow."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from openprocedures_core.errors import IsolationError
from openprocedures_core.flow import CoreFlow
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.schemas import SchemaValidator
from openprocedures_core.workspace import ClientWorkspace

ROOT = Path(__file__).resolve().parents[1]


def test_e2e_core_flow_json(workspace_root: Path, salt: str) -> None:
    raw = json.loads((ROOT / "examples" / "synthetic_input.json").read_text(encoding="utf-8"))
    result = CoreFlow.run(
        tax_id="SYN-AB12CD34",
        raw_input=raw,
        input_format="json",
        procedure_id="core.example.draft",
        country_code="ZZ",
        workspace_root=workspace_root,
        local_salt=salt,
        profile={"segment": "synthetic"},
    )

    client_ref = IdentifierHasher.client_ref("SYN-AB12CD34", salt)
    assert result["client_ref"] == client_ref

    client_dir = workspace_root / "clients" / client_ref
    business_context = json.loads((client_dir / "business_context.json").read_text(encoding="utf-8"))
    draft = json.loads((client_dir / "drafts" / "core.example.draft.json").read_text(encoding="utf-8"))
    audit_lines = (client_dir / "audit_log.jsonl").read_text(encoding="utf-8").strip().splitlines()
    vault = json.loads((client_dir / "vault.json").read_text(encoding="utf-8"))

    SchemaValidator.validate("business_context", business_context)
    SchemaValidator.validate("output", draft)
    SchemaValidator.validate("audit", json.loads(audit_lines[0]))

    dumped = json.dumps(draft)
    assert "SYN-AB12CD34" not in dumped
    assert "ops@example.test" not in dumped
    assert salt not in dumped
    assert salt not in json.dumps(business_context)
    assert draft["execution_mode"] == "DRAFT_ONLY"
    assert draft["draft"]["status"] == "draft"
    assert 3 <= len(draft["audit"]["human_review_checklist"]) <= 5
    assert draft["audit"]["liability_backed"] is False
    assert draft["audit"]["last_verified_normative_id"] is None
    assert vault

    with pytest.raises(IsolationError):
        ClientWorkspace.resolve_inside(workspace_root, client_ref, "../escape.txt")


def test_e2e_core_flow_csv_and_text(workspace_root: Path, salt: str) -> None:
    csv_result = CoreFlow.run(
        tax_id="SYN-AB12CD34",
        raw_input="tax_id,email\nSYN-AB12CD34,ops@example.test\n",
        input_format="csv",
        procedure_id="core.example.csv",
        country_code="ZZ",
        workspace_root=workspace_root,
        local_salt=salt,
    )
    text_result = CoreFlow.run(
        tax_id="SYN-ZZ99YY88",
        raw_input="Notice for SYN-ZZ99YY88 sent to ops@example.test",
        input_format="text",
        procedure_id="core.example.text",
        country_code="ZZ",
        workspace_root=workspace_root,
        local_salt=salt,
    )
    assert csv_result["client_ref"] != text_result["client_ref"]
    assert "SYN-AB12CD34" not in json.dumps(csv_result["output"])
    assert "SYN-ZZ99YY88" not in json.dumps(text_result["output"])
