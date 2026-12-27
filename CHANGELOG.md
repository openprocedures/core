# Changelog

All notable technical changes to OpenProcedures Core are recorded here.

## 0.1.0 — Initial universal core scaffold

- Canonical country-neutral schemas for business context, audit, input, output, preflight, and manifest.
- Draft-only agent contract (`AGENTS.md`, `SKILL.md`, `llms.txt`, `manifest.json`, MCP discovery).
- Local airlock for JSON, CSV, and plain text with configurable patterns and salted identifier hashing.
- Client workspace isolation and append-only audit logs.
- Thin MCP server limited to local validation, anonymization, draft generation, audit, and non-paying preflight.
- HTTP 422/402 interoperability client for x402 and MPP without automatic payments.
- Governance, contributing, security, and conduct documentation.
- CI checks, unit tests, and an end-to-end core-flow test.
- Public open source collaboration docs, issue forms, pull request template, CODEOWNERS, Dependabot, CodeQL, dependency review, and least-privilege CI with actions pinned to commit SHAs.
- Language policy: core is English-only, Catalan text is excluded, and country repositories use the main local language of that country while keeping core identifiers unchanged.
