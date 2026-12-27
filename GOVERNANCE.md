# Governance

This document describes how the shared OpenProcedures core schemas and protocol change, and how country repositories stay compatible. It is a technical governance text.

## Scope

`openprocedures/core` owns:

- canonical JSON Schema files under `schemas/`
- the draft-only execution protocol in `AGENTS.md` and `SKILL.md`
- the local airlock, salted hashing, workspace isolation, and audit contract
- the thin MCP server specification and discovery descriptor
- the HTTP 422/402 interoperability client (x402/MPP) that never pays automatically

Country repositories own jurisdiction procedures, identifier patterns, and verified normative metadata. The conformance suite and the global registry are separate repositories and are not governed as part of this core tree.

## Roles

- **Core maintainers** review changes to schemas, protocol documents, and the Python implementation.
- **Country maintainers** consume core schemas and report incompatibilities.
- **Contributors** propose changes through pull requests that include tests.

No role in this repository is authorized to add filing-submission capability.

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
- no automatic payments.

A proposal that weakens an invariant is rejected.

## Review

Pull requests require maintainer review before merge. CI must be green. Reviewers check that tests were not weakened to obtain a pass, that documentation remains complete, and that no country legal verification was invented in core.

## Releases

Core versions follow semantic versioning of the protocol and schemas. A release notes file lists schema versions, protocol changes, and compatibility notes for country maintainers. Release notes stay technical.

## Security and conduct

Security reports follow [SECURITY.md](SECURITY.md). Community participation follows [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Contribution mechanics are in [CONTRIBUTING.md](CONTRIBUTING.md).
