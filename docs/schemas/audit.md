# audit.schema.json

Canonical schema: [`schemas/audit.schema.json`](../../schemas/audit.schema.json)

Every completed OpenProcedures draft output embeds this traceability block. Core defines the structure. Core does not invent legal verification values.

## Required fields

| Field | Meaning |
| --- | --- |
| `input_hash` | SHA-256 of the canonical anonymized input. |
| `rules_version` | Version of the protocol or country rules applied. Core uses a protocol version such as `core-protocol-0.1.0`. |
| `output_hash` | SHA-256 of the canonical draft body, excluding the audit block itself. |
| `verification_timestamp` | UTC timestamp of local verification, in `date-time` form. |
| `human_review_checklist` | Array of 3 to 5 non-empty strings. A human professional uses this list before relying on the draft. |
| `execution_mode` | Always `DRAFT_ONLY`. |

## Optional fields

| Field | Meaning |
| --- | --- |
| `client_ref` | Salted client hash for the workspace that owns the draft. |
| `procedure_id` | Procedure or core-operation identifier. |
| `liability_backed` | Boolean. Local core drafts set this to `false`. |
| `normative_version` | Country-supplied normative version, or `null`. |
| `effective_from` / `effective_to` | Country-supplied validity window, or `null`. |
| `last_verified_normative_id` | Country-supplied verification identifier, or `null`. Core does not invent gazette or statute identifiers. |

## Constraints

- Hashes are 64-character lowercase hex.
- The checklist cannot contain fewer than 3 or more than 5 items.
- `additionalProperties` is false.

## Persistence

`AuditTrail.append_log` writes the validated block as one JSON line to `workspace/clients/<client_ref>/audit_log.jsonl`. The salt and raw identifiers are not written to the log.
