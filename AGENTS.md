# AGENTS.md — OpenProcedures Core operational contract

## 1. Draft-only directive (first rule)

Every operation in this repository is limited to reading, validating, anonymizing, and generating **local drafts and reports for human review**.

This core **cannot** submit filings, lodge returns, sign documents, or perform any irreversible action against a public administration, registry, bank, or professional body. No tool, CLI command, MCP method, or interoperability path in this repository has submission capability. Digital certificates, final review, and official filing remain exclusively with a licensed human professional.

If a requested action would submit, file, sign, pay automatically, or otherwise create an irreversible external effect, **halt**. Emit a structured draft-only refusal. Do not invent a workaround.

## 2. Airlock first

Never read raw client files from a firm filesystem into model context.

All ingestion of JSON, CSV, and plain text **must** pass through the local airlock (`openprocedures_core.airlock.Airlock`) before any content is shown to a language model or written into a draft. The airlock:

- runs locally;
- makes no network calls;
- replaces configured identifier and personal-data patterns with deterministic referential tokens;
- pseudonymizes tax identifiers with `sha256(<tax_id> + local_salt)`.

The local salt is loaded from the environment or a git-ignored local file. It is never committed, never logged, and never written into audit records.

Country repositories supply their own identifier patterns. This core does not define verified national identifier rules.

## 3. Client isolation

Confine every read and write to `workspace/clients/<client_ref>/`, where `client_ref` is the salted SHA-256 hash of the active tax identifier.

Reject path escape, absolute paths, `..` segments, and symlink breakout. Do not open or write files that belong to a different client hash. Do not mix client workspaces during a session.

## 4. Audit trail on every output

A procedure or core flow is incomplete unless it produces the canonical audit block:

- `input_hash` — SHA-256 of the anonymized input
- `rules_version` — version of the rules or protocol applied
- `output_hash` — SHA-256 of the draft output
- `verification_timestamp` — UTC timestamp of the local verification
- `human_review_checklist` — 3 to 5 concrete review points for the human professional

Append the same record to `workspace/clients/<client_ref>/audit_log.jsonl`. Do not mark work complete without this block.

## 5. No invented legal verification

This repository contains **no country legal rules** and **no verified normative identifiers**.

Do not invent BOE, gazette, statute, or circular identifiers. Do not set `liability_backed` to true. Do not claim that a calculation, draft, or schema is legally verified. If a country repository has not supplied a verified normative window, treat freshness as unknown and continue only in draft-only mode with an explicit human-review warning.

## 6. Local OSS versus HTTP 422/402 interoperability

Local core capabilities (schema validation, airlock, workspace isolation, draft generation, audit) run without network access.

Calls to an external interoperability endpoint, when a caller configures one, **must**:

1. send an HTTP **422 preflight** that returns a simulation of cost, scope, and requirements;
2. stop and return that simulation to the caller;
3. proceed only after an explicit approval token that matches the preflight;
4. treat HTTP **402** as a payment challenge under x402 and/or MPP;
5. **never** sign, submit, or settle a payment automatically.

This client does not submit filings. Payment credentials, if any, must be supplied explicitly by the caller after human approval. Absence of approval is a hard stop.

## 7. Schema validation

Validate `business_context` against `schemas/business_context.schema.json` before using it. Validate every completed output against `schemas/output.schema.json` and the embedded audit block against `schemas/audit.schema.json`. Reject invalid documents; do not coerce them.

## 8. MCP and tool boundaries

The thin MCP server may expose only local tools for discovery, validation, anonymization, workspace isolation, draft generation, audit construction, and non-paying interoperability preflight.

Submission tools, signing tools, automatic-payment tools, and irreversible administration tools are out of scope and must not be registered.

## 9. Secrets and logs

Never log the local salt, raw tax identifiers, IBANs, personal names, or vault mappings. Logs and audit records may contain salted hashes, token identifiers, and anonymized payloads only.

## 10. Implementation style

Python logic in this repository is organized as classes with static functions. Do not add piles of module-level helper functions.

## 11. What this repository is not

This core is not a country procedure catalog, not a conformance certification suite, and not a global registry. Do not add those systems here. Do not commit business-strategy documents, pricing schedules, or the architecture blueprint PDF.

## 12. Public collaboration hygiene

This is a public open source repository. Never place real client data, salts, vault files, or secrets in issues, pull requests, discussions, commits, fixtures, or CI logs. Use synthetic data only. Follow [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [GOVERNANCE.md](GOVERNANCE.md). Do not weaken the required `test` check.

## 13. Language policy

English is the main language of OpenProcedures. All documentation, contribution and governance files, templates, messages, comments, and examples in this core repository must be in English.

Do not add Catalan text to core.

Country repositories use the main local language of that country. For example, the Spain repository is entirely in Spanish. Country repositories must still keep the core schema field names, protocol identifiers, audit field names, and `DRAFT_ONLY` execution mode unchanged so they remain interoperable with core.
