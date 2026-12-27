# Governance

This document describes how OpenProcedures Core is maintained as a public open source project: roles, decision-making, review and merge rules, schema compatibility, releases, and versioning.

## Scope

`openprocedures/core` owns:

- canonical JSON Schema files under `schemas/`
- the draft-only execution protocol in `AGENTS.md` and `SKILL.md`
- the local airlock, salted hashing, workspace isolation, and audit contract
- the thin MCP server specification and discovery descriptor
- the HTTP 422/402 interoperability client (x402/MPP) that never pays automatically
- the collaboration, security, and CI rules for this repository

Country repositories own jurisdiction procedures, identifier patterns, and verified normative metadata. The conformance suite and the global registry are separate repositories and are not governed as part of this core tree.

English is the main language of OpenProcedures and the only language used in this core repository. Country repositories use the main local language of that country while preserving the core machine-readable contract. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roles

- **Maintainers** have write or admin access. They triage issues, review pull requests, cut releases, and enforce the Code of Conduct and security policy. The current maintainer and CODEOWNER is `@acrespillo`.
- **Country maintainers** consume core schemas and report incompatibilities. They do not gain merge rights on core by maintaining a country repository.
- **Contributors** propose changes through fork-based pull requests that include tests.
- **Users** ask usage questions through the support channels in [SUPPORT.md](SUPPORT.md).

No role in this repository is authorized to add filing-submission capability.

## Decision-making

1. Routine fixes and documentation clarifications are decided by maintainer review on the pull request.
2. Schema, protocol, or safety-invariant changes are discussed on the pull request or a GitHub issue before merge. The discussion records the compatibility impact.
3. Maintainers seek consensus. If consensus is not reached, `@acrespillo` makes the final decision and records the reason on the issue or pull request.
4. A proposal that weakens draft-only execution, airlock requirements, salt handling, client isolation, audit requirements, or the ban on automatic payments is rejected.
5. Conduct and security decisions follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md). Security reports stay private until a fix is available.

## Schema and protocol changes

1. Open a pull request that describes the compatibility impact.
2. Classify the change as patch, additive, or breaking.
3. Update the affected schema `schema_version` or document version notes.
4. Add or adjust tests that fail if the contract is weakened.
5. Record the change in `CHANGELOG.md`.

### Compatibility rules

- **Patch:** documentation clarifications, tests, and implementation fixes that do not change accepted documents.
- **Additive:** new optional fields. Existing valid documents remain valid. Country repositories may ignore unknown optional fields only when a schema sets `additionalProperties` accordingly. Core schemas that set `additionalProperties: false` require an explicit schema revision before new fields are accepted.
- **Breaking:** removing a required field, tightening a pattern in a way that rejects previously valid core documents, changing hash construction, relaxing draft-only or airlock requirements, or adding submission tools. Breaking changes require a new major schema version and a migration note for country repositories.

Country repositories must pin or otherwise record the core schema version they implement. A country repository is compatible when:

- its `business_context` documents validate against the core schema or a documented country extension that preserves required core fields;
- its outputs include the core audit fields;
- its agent contract remains draft-only and airlock-first;
- its identifier pseudonyms use `sha256(<tax_id> + local_salt)`.

## Draft-only and safety invariants

The following invariants cannot be removed by an ordinary feature change:

- no submission, signing, or irreversible administration tools;
- airlock before model context;
- local salt never committed or logged;
- client path isolation;
- mandatory audit block;
- HTTP 422 preflight before interoperability invoke;
- no automatic payments;
- no real client data in the public repository, issues, or pull requests.

## Review and merge rules

`main` is protected. Changes land through pull requests.

- Pull requests require review before merge.
- Review conversations must be resolved.
- The required status check is named `test` and must pass.
- Protection applies to administrators.
- Force pushes and deletion of `main` are blocked.
- CI must be green. Reviewers check that tests were not weakened to obtain a pass, that documentation remains complete, and that no country legal verification was invented in core.
- CODEOWNERS assigns review of every path to `@acrespillo`.

The repository settings that enforce these rules are documented in [docs/repository-security.md](docs/repository-security.md).

## Releases and versioning

Core versions follow semantic versioning of the protocol and schemas:

- **MAJOR** for breaking schema or protocol changes.
- **MINOR** for additive, backward-compatible contract changes.
- **PATCH** for fixes that do not change accepted documents.

A release is a tagged commit on `main` after the required checks have passed. Release notes in `CHANGELOG.md` list schema versions, protocol changes, and compatibility notes for country maintainers. Release notes stay technical.

Maintainers do not publish a release from an unreviewed branch.

## Security and conduct

Security reports follow [SECURITY.md](SECURITY.md). Community participation follows [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Contribution mechanics are in [CONTRIBUTING.md](CONTRIBUTING.md). Support channels are in [SUPPORT.md](SUPPORT.md).
