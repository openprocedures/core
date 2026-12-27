"""Canonical audit block construction and append-only client logs."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from openprocedures_core.errors import AuditError
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.schemas import SchemaValidator
from openprocedures_core.workspace import ClientWorkspace


class AuditTrail:
    """Build and persist the required traceability block."""

    @staticmethod
    def canonical_hash(value: Any) -> str:
        payload = json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        return IdentifierHasher.sha256_hex(payload)

    @staticmethod
    def utc_timestamp() -> str:
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    @staticmethod
    def build(
        anonymized_input: Any,
        draft_output: Any,
        rules_version: str,
        human_review_checklist: list[str],
        client_ref: str | None = None,
        procedure_id: str | None = None,
        verification_timestamp: str | None = None,
    ) -> dict[str, Any]:
        if not rules_version:
            raise AuditError("rules_version is required")
        AuditTrail._validate_checklist(human_review_checklist)
        block = {
            "input_hash": AuditTrail.canonical_hash(anonymized_input),
            "rules_version": rules_version,
            "output_hash": AuditTrail.canonical_hash(draft_output),
            "verification_timestamp": verification_timestamp or AuditTrail.utc_timestamp(),
            "human_review_checklist": list(human_review_checklist),
            "execution_mode": "DRAFT_ONLY",
            "liability_backed": False,
            "normative_version": None,
            "effective_from": None,
            "effective_to": None,
            "last_verified_normative_id": None,
        }
        if client_ref:
            block["client_ref"] = client_ref
        if procedure_id:
            block["procedure_id"] = procedure_id
        SchemaValidator.validate("audit", block)
        return block

    @staticmethod
    def append_log(workspace_root: Path, client_ref: str, record: dict[str, Any]) -> Path:
        SchemaValidator.validate("audit", record)
        path = ClientWorkspace.resolve_inside(
            workspace_root, client_ref, "audit_log.jsonl", create_parents=True
        )
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
        return path

    @staticmethod
    def _validate_checklist(checklist: list[str]) -> None:
        if not isinstance(checklist, list):
            raise AuditError("human_review_checklist must be a list")
        if not 3 <= len(checklist) <= 5:
            raise AuditError("human_review_checklist must contain 3 to 5 items")
        if any(not isinstance(item, str) or not item.strip() for item in checklist):
            raise AuditError("human_review_checklist items must be non-empty strings")
