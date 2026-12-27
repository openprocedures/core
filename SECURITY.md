# Security Policy

OpenProcedures Core is a public open source repository. It handles protocol primitives that sit next to sensitive firm data. This policy describes supported versions, how to report a vulnerability, and the security properties the core is required to keep.

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |

## Reporting a vulnerability

Report security issues privately. Do **not** open a public issue, discussion, or pull request for an unfixed vulnerability.

Preferred channel: GitHub private vulnerability reporting on `openprocedures/core`  
https://github.com/openprocedures/core/security/advisories/new

Include:

- the affected component (airlock, salt handling, workspace isolation, MCP server, interoperability client, schemas, or CI);
- a description of the impact;
- reproduction steps that use synthetic data only.

Do not include real tax identifiers, IBANs, client files, local salts, or other real client data. If a reproduction seems to require real data, describe the shape of the data with synthetic values and wait for maintainer instructions.

Maintainers will acknowledge the report, investigate, and coordinate a fix. Please give maintainers a reasonable window before any public disclosure.

## No real client data

Real client data must never be posted to this public repository. That rule applies to vulnerability reports that are accidentally filed in public, to proof-of-concept fixtures, and to CI logs. Use synthetic identifiers only.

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

## Repository security controls

The following controls are configured on GitHub for this public repository. They are described in full in [docs/repository-security.md](docs/repository-security.md):

- `main` requires pull requests, the passing `test` check, and resolved conversations;
- protection applies to administrators;
- force pushes and deletion of `main` are blocked;
- secret scanning and push protection are enabled;
- Dependabot alerts and security updates are enabled;
- private vulnerability reporting is enabled;
- default workflow tokens are read-only;
- first-time external contributors need approval before workflow runs.

Repository workflows use least-privilege permissions, pin third-party actions to full commit SHAs, and do not use `pull_request_target` to execute untrusted fork code.

## Out of scope reports

Reports that ask the project to add filing submission, automatic payment, or remote processing of raw client data are product-scope requests, not vulnerabilities.

## Dependency updates

Keep `jsonschema` and `PyYAML` on supported releases. Dependabot opens update pull requests for Python dependencies and GitHub Actions. CI installs declared dependencies and runs the test suite on each pull request to `main`. Code scanning and dependency review run as separate workflows.
