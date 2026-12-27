"""Draft-only output generation. This module cannot submit filings."""

from __future__ import annotations

from typing import Any

from openprocedures_core.audit import AuditTrail
from openprocedures_core.errors import DraftOnlyError
from openprocedures_core.schemas import SchemaValidator

FORBIDDEN_ACTIONS = {
    "submit",
    "file",
    "filing",
    "sign",
    "lodge",
    "present",
    "send_to_administration",
}


class DraftGenerator:
    """Produce local draft envelopes for human review."""

    DEFAULT_CHECKLIST = [
        "Confirm the anonymized client reference matches the intended client workspace.",
        "Review the draft payload for completeness and obvious data errors.",
        "Confirm no filing, signature, or irreversible submission has been attempted.",
        "Apply professional judgment before any official presentation outside this system.",
    ]

    @staticmethod
    def generate(
        procedure_id: str,
        client_ref: str,
        anonymized_payload: Any,
        rules_version: str = "core-protocol-0.1.0",
        summary: str | None = None,
        checklist: list[str] | None = None,
        requested_action: str = "draft",
    ) -> dict[str, Any]:
        DraftGenerator.refuse_if_irreversible(requested_action)
        if not procedure_id:
            raise DraftOnlyError("procedure_id is required")
        draft_body = {
            "status": "draft",
            "summary": summary
            or "Local draft prepared for human review. This system cannot submit filings.",
            "payload": anonymized_payload,
        }
        audit = AuditTrail.build(
            anonymized_input=anonymized_payload,
            draft_output=draft_body,
            rules_version=rules_version,
            human_review_checklist=checklist or DraftGenerator.DEFAULT_CHECKLIST,
            client_ref=client_ref,
            procedure_id=procedure_id,
        )
        output = {
            "schema_version": "1.0.0",
            "execution_mode": "DRAFT_ONLY",
            "procedure_id": procedure_id,
            "client_ref": client_ref,
            "draft": draft_body,
            "audit": audit,
        }
        SchemaValidator.validate("output", output)
        return output

    @staticmethod
    def refuse_if_irreversible(action: str) -> None:
        normalized = (action or "").strip().lower().replace("-", "_").replace(" ", "_")
        if normalized in FORBIDDEN_ACTIONS or normalized.startswith("submit"):
            raise DraftOnlyError(
                "draft-only mode refuses submission, signing, and irreversible actions"
            )
