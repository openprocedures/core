# SKILL.md — OpenProcedures core execution protocol

Use this protocol whenever an agent operates on `openprocedures/core` or on a country repository that inherits the core contract.

## When to use this skill

- Discovering what the core repository can do
- Validating anonymized business context or draft outputs
- Anonymizing local JSON, CSV, or plain text
- Creating an isolated client workspace
- Generating a draft and audit block for human review
- Running an HTTP 422 preflight against a configured interoperability endpoint

Do **not** use this skill to submit filings, sign documents, or pay automatically.

## Required session setup

1. Read [AGENTS.md](AGENTS.md) and obey the draft-only directive.
2. Load `manifest.json` and `.well-known/mcp.json`. Confirm `execution_mode` is `DRAFT_ONLY` and that `submission_tools` is empty.
3. Load the local salt from `OPENPROCEDURES_LOCAL_SALT` or the git-ignored salt file. Never print the salt.
4. Confirm the airlock pattern file. If a country repository is in use, load that repository's patterns. Core example patterns are synthetic fixtures only.

## Execution steps

### 1. Identify the client without exposing the raw identifier

Compute `client_ref = sha256(<tax_id> + local_salt)` with `IdentifierHasher.client_ref`. Use only `client_ref` in paths, logs, and model-visible documents.

### 2. Open the isolated workspace

Call `ClientWorkspace.client_directory` for `workspace/clients/<client_ref>/`. Reject any path that is absolute, contains `..`, or resolves outside that directory.

### 3. Airlock every input

Route JSON, CSV, and plain text through `Airlock` before the content enters model context or a draft. Persist the local vault only inside the client directory. Do not send the vault to a model or to an interoperability endpoint.

### 4. Validate schemas

Validate the anonymized `business_context` against `schemas/business_context.schema.json`. Validate the core input envelope against `schemas/input.schema.json`. If validation fails, stop and report the schema error.

### 5. Check normative freshness without inventing it

If a country `manifest.json` is present, read `normative_version`, `effective_from`, `effective_to`, `last_verified_normative_id` (or the country alias), and `liability_backed`. If the requested date falls outside a supplied verified window, halt and emit a structured warning. If core is used alone, treat normative status as unknown: core does not invent verification identifiers.

### 6. Generate a draft only

Call `DraftGenerator.generate`. The output status is always `draft`. If the caller asks to submit, file, or sign, refuse with a draft-only error.

### 7. Attach the audit block

Every output must include:

- `input_hash`
- `rules_version`
- `output_hash`
- `verification_timestamp`
- `human_review_checklist` with 3 to 5 items

Validate the output against `schemas/output.schema.json` and append the audit record to `audit_log.jsonl` inside the client workspace.

### 8. Optional interoperability (never automatic)

If the caller configured an external endpoint:

1. Call `InteroperabilityClient.preflight`. The server must return HTTP 422 with scope, requirements, and a cost simulation.
2. Present the 422 body to the human or calling budget owner.
3. Continue only if the caller supplies explicit approval matching `preflight_id`.
4. If the subsequent call returns HTTP 402, parse the x402 `PAYMENT-REQUIRED` header and/or the MPP `WWW-Authenticate: Payment` challenge and return them.
5. Retry with payment headers only when the caller supplies those headers after approval.
6. Never generate a payment signature, never settle, and never submit a filing.

## Outputs

Return the draft envelope, the client reference, and the audit block. State clearly that a human professional must review the draft before any official action outside this system.

## Failure handling

Stop on missing salt, airlock failure, schema failure, path escape, missing audit fields, missing 422 preflight, missing approval, or any request for irreversible execution. Do not weaken a check to make a flow succeed.
