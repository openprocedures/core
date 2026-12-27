from __future__ import annotations

import json

import pytest

from openprocedures_core.audit import AuditTrail
from openprocedures_core.errors import AuditError, SchemaError
from openprocedures_core.paths import Paths
from openprocedures_core.schemas import SchemaValidator


def test_all_canonical_schemas_are_valid() -> None:
    loaded = SchemaValidator.validate_all_schemas()
    assert "business_context" in loaded
    assert "audit" in loaded


def test_business_context_rejects_raw_identifier() -> None:
    document = {
        "schema_version": "1.0.0",
        "client_ref": "SYN-AB12CD34",
        "jurisdiction": {"country_code": "ZZ"},
        "profile": {},
    }
    with pytest.raises(SchemaError):
        SchemaValidator.validate("business_context", document)


def test_audit_block_contains_required_fields() -> None:
    block = AuditTrail.build(
        anonymized_input={"tax_id": "TAXID:abc"},
        draft_output={"status": "draft"},
        rules_version="core-protocol-0.1.0",
        human_review_checklist=[
            "Check client workspace",
            "Check draft payload",
            "Confirm no submission occurred",
        ],
    )
    for field in (
        "input_hash",
        "rules_version",
        "output_hash",
        "verification_timestamp",
        "human_review_checklist",
    ):
        assert field in block
    SchemaValidator.validate("audit", block)


def test_audit_checklist_bounds() -> None:
    with pytest.raises(AuditError):
        AuditTrail.build(
            anonymized_input={},
            draft_output={},
            rules_version="core-protocol-0.1.0",
            human_review_checklist=["only", "two"],
        )


def test_manifest_validates() -> None:
    manifest = json.loads((Paths.repo_root() / "manifest.json").read_text(encoding="utf-8"))
    SchemaValidator.validate("manifest", manifest)
