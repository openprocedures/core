"""End-to-end local core flow: hash, isolate, airlock, draft, audit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openprocedures_core.airlock import Airlock
from openprocedures_core.audit import AuditTrail
from openprocedures_core.draft import DraftGenerator
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.paths import Paths
from openprocedures_core.salt import SaltStore
from openprocedures_core.schemas import SchemaValidator
from openprocedures_core.workspace import ClientWorkspace


class CoreFlow:
    """Run the local draft-only core flow for one client."""

    @staticmethod
    def run(
        tax_id: str,
        raw_input: Any,
        input_format: str,
        procedure_id: str,
        country_code: str,
        workspace_root: Path | None = None,
        patterns_path: Path | None = None,
        local_salt: str | None = None,
        profile: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        salt = local_salt if local_salt is not None else SaltStore.load()
        client_ref = IdentifierHasher.client_ref(tax_id, salt)
        root = Path(workspace_root) if workspace_root is not None else Paths.default_workspace_root()
        client_dir = ClientWorkspace.client_directory(root, client_ref, create=True)

        patterns = Airlock.load_patterns(patterns_path)
        vault: dict[str, str] = {}
        anonymized = CoreFlow._anonymize_input(raw_input, input_format, patterns, salt, vault)

        business_context = {
            "schema_version": "1.0.0",
            "client_ref": client_ref,
            "jurisdiction": {"country_code": country_code, "subdivision_code": None},
            "profile": profile or {},
        }
        SchemaValidator.validate("business_context", business_context)

        core_input = {
            "schema_version": "1.0.0",
            "procedure_id": procedure_id,
            "client_ref": client_ref,
            "payload": anonymized,
            "business_context": business_context,
        }
        SchemaValidator.validate("input", core_input)

        output = DraftGenerator.generate(
            procedure_id=procedure_id,
            client_ref=client_ref,
            anonymized_payload=anonymized,
        )

        ClientWorkspace.write_text(
            root,
            client_ref,
            "business_context.json",
            json.dumps(business_context, indent=2, sort_keys=True) + "\n",
        )
        ClientWorkspace.write_text(
            root,
            client_ref,
            "vault.json",
            json.dumps(vault, indent=2, sort_keys=True) + "\n",
        )
        draft_name = f"drafts/{procedure_id.replace('/', '_')}.json"
        ClientWorkspace.write_text(
            root,
            client_ref,
            draft_name,
            json.dumps(output, indent=2, sort_keys=True) + "\n",
        )
        AuditTrail.append_log(root, client_ref, output["audit"])

        return {
            "client_ref": client_ref,
            "client_directory": str(client_dir),
            "business_context": business_context,
            "output": output,
        }

    @staticmethod
    def _anonymize_input(
        raw_input: Any,
        input_format: str,
        patterns: list[dict[str, Any]],
        salt: str,
        vault: dict[str, str],
    ) -> Any:
        fmt = input_format.lower()
        if fmt == "json":
            document = json.loads(raw_input) if isinstance(raw_input, str) else raw_input
            return Airlock.anonymize_json(document, patterns, salt, vault)
        if fmt == "csv":
            return Airlock.anonymize_csv(str(raw_input), patterns, salt, vault)
        if fmt in {"text", "plain", "plain_text"}:
            return Airlock.anonymize_text(str(raw_input), patterns, salt, vault)
        raise ValueError(f"unsupported input format: {input_format}")
