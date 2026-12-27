# Security Policy

OpenProcedures Core handles protocol primitives that sit next to sensitive firm data. This policy describes supported versions, how to report a vulnerability, and the security properties the core is required to keep.

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |

## Reporting a vulnerability

Report security issues privately to the repository maintainers through GitHub private vulnerability reporting or a private advisory on `openprocedures/core`. Include:

- the affected component (airlock, salt handling, workspace isolation, MCP server, interoperability client, schemas, or CI);
- a description of the impact;
- reproduction steps that use synthetic data only.

Do not include real tax identifiers, IBANs, client files, or local salts. Do not open a public issue for an unfixed vulnerability.

Maintainers will acknowledge the report, investigate, and coordinate a fix. Please give maintainers a reasonable window before any public disclosure.

## Security properties

The core is designed to keep the following properties:

- **Draft-only execution.** No tool submits filings or performs irreversible administration actions.
- **Local airlock.** Anonymization of JSON, CSV, and plain text runs locally and makes no network calls.
- **Salt confidentiality.** The local salt is loaded from the environment or a git-ignored file. It is never committed and never written to logs or audit records.
- **Salted hashing.** Client references and tax-identifier tokens use SHA-256 with the local salt.
- **Client isolation.** Reads and writes stay inside `workspace/clients/<client_ref>/`. Path escape and symlink breakout are rejected.
- **Audit integrity.** Completed outputs carry the canonical audit block and append to a client-local JSONL log.
- **No automatic payments.** The HTTP 422/402 client returns preflight simulations and payment challenges. It does not sign or settle payments.
- **Secret hygiene.** Vault mappings stay in the local client workspace and are excluded from model context.

## Out of scope reports

Reports that ask the project to add filing submission, automatic payment, or remote processing of raw client data are product-scope requests, not vulnerabilities.

## Dependency updates

Keep `jsonschema` and `PyYAML` on supported releases. CI installs declared dependencies and runs the test suite on each pull request.
