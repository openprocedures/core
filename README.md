# OpenProcedures Core

Universal core for OpenProcedures: canonical schemas, the base agent execution protocol, a local privacy airlock, client workspace isolation, audit trails, a thin MCP server, and an HTTP 422/402 interoperability client (x402/MPP).

This repository is the Phase 1 scaffold of the shared protocol. It does **not** contain country procedures, a conformance certification suite, or a global registry. Country repositories depend on the schemas and protocol defined here and supply their own legal rules, identifier patterns, and verified normative metadata.

## Who this is for

- **Agent developers** who need a deterministic, draft-only contract before an LLM or MCP client touches procedural data.
- **ERP integrators** who want local anonymization, isolated client workspaces, and importable draft artifacts without migrating firm systems.
- **Country maintainers** who inherit `business_context.schema.json`, the audit schema, and the execution protocol when they create a jurisdiction repository.

## Guarantees

**Draft-only.** Core can read, validate, anonymize, and generate local drafts and reports for human review. It cannot submit filings, sign documents, or perform irreversible actions against any administration.

**Local airlock first.** JSON, CSV, and plain text are anonymized on the local machine before content can reach an external model. The airlock makes no network calls. Tax identifiers are pseudonymized with `sha256(<tax_id> + local_salt)`. The salt stays local, is never committed, and is never logged.

**Client isolation.** Files are confined to `workspace/clients/<client_ref>/`. Path escape is rejected.

**Audit trail.** Every completed output includes `input_hash`, `rules_version`, `output_hash`, `verification_timestamp`, and a `human_review_checklist` of 3 to 5 points.

**No invented legal verification.** Core ships no country legal rules and no verified gazette or statute identifiers. `liability_backed` is false for local drafts.

**HTTP 422/402 interoperability without automatic payments.** The included client can run an HTTP 422 preflight (scope, requirements, and cost simulation) and parse HTTP 402 challenges for x402 and MPP. It never signs or settles a payment on its own, and it never submits a filing.

## How country repositories depend on core

A country repository imports the canonical schemas from this repository, especially:

- `schemas/business_context.schema.json`
- `schemas/audit.schema.json`
- `schemas/input.schema.json`
- `schemas/output.schema.json`

Country maintainers add jurisdiction-specific identifier patterns, procedure rules, and normative metadata. They must keep `execution_mode` set to `DRAFT_ONLY`, keep the airlock mandatory, and preserve the audit fields required by core. Schema changes in core follow [GOVERNANCE.md](GOVERNANCE.md).

## Repository map

| Path | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Operational contract for AI agents |
| [SKILL.md](SKILL.md) | Base agent execution protocol |
| [llms.txt](llms.txt) | Compact map for model context windows |
| [manifest.json](manifest.json) | Draft-only capability declaration |
| [.well-known/mcp.json](.well-known/mcp.json) | MCP discovery descriptor |
| [docs/mcp-server.md](docs/mcp-server.md) | Thin MCP server specification |
| [docs/interoperability-422-402.md](docs/interoperability-422-402.md) | HTTP 422/402 client (x402/MPP) |
| [schemas/](schemas/) | Canonical JSON Schema files |
| [src/openprocedures_core/](src/openprocedures_core/) | Python implementation |
| [airlock/](airlock/) | Example patterns and vault policy |

## Quick start

```bash
python3 -m pip install -e ".[dev]"
export OPENPROCEDURES_LOCAL_SALT="replace-with-a-local-secret-salt"
python3 -m openprocedures_core.cli validate-schemas
pytest
```

Run the local core flow with synthetic data:

```bash
python3 -m openprocedures_core.cli run-flow \
  --tax-id SYN-AB12CD34 \
  --country ZZ \
  --procedure-id core.example.draft \
  --format json \
  --input examples/synthetic_input.json
```

## Contributing, security, and support

This is a public open source project. Contributions use forks and pull requests against `main`. Read [CONTRIBUTING.md](CONTRIBUTING.md), [GOVERNANCE.md](GOVERNANCE.md), [SECURITY.md](SECURITY.md), [SUPPORT.md](SUPPORT.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Do not post real client data. Security reports go through private vulnerability reporting. Usage questions go to GitHub Discussions.

English is the main language of OpenProcedures. This core repository is written in English. Country repositories use the main local language of that country and keep the core schema and protocol identifiers unchanged.

## License

Apache License 2.0. See [LICENSE](LICENSE) for the full text.

## Status

This is the initial universal-core scaffold. Local protocol primitives, documentation, tests, and CI are present. Country procedure engines, certification, and registry publication belong in other repositories.
