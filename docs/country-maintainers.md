# Country maintainer guide

Country repositories implement jurisdiction procedures on top of this core. This guide describes the dependency, not the legal content of any country.

## Inherit the canonical schemas

Import or vendor these files and keep required core fields intact:

- `schemas/business_context.schema.json`
- `schemas/audit.schema.json`
- `schemas/input.schema.json`
- `schemas/output.schema.json`

Country schemas may add procedure-specific input and output documents. Those documents still embed the core audit block and still use `client_ref` rather than a raw tax identifier.

## Supply identifier patterns

Core does not define verified national identifier rules. A country repository provides its own airlock pattern file for local tax identifiers, account numbers, and other personal-data shapes used in that jurisdiction. Patterns remain local configuration for the airlock.

## Keep the protocol invariants

A compatible country repository:

- declares `execution_mode: DRAFT_ONLY`;
- requires the airlock before model context;
- hashes identifiers with `sha256(<tax_id> + local_salt)`;
- isolates clients under `workspace/clients/<client_ref>/`;
- emits the core audit fields;
- exposes no filing-submission tool in the open core of that repository.

## Normative metadata

Country repositories may publish verified normative identifiers, versions, and effective windows in their own manifests after their maintainers have actually verified them. Core leaves those fields null and does not invent them. If a country repository sets `liability_backed`, that claim belongs to the country or oracle layer that can support it. Local core drafts keep `liability_backed: false`.

## Interoperability

If a country repository configures an external endpoint, agents must use the core HTTP 422/402 client sequence: preflight, explicit approval, challenge handling, no automatic payment, no submission.

## Language

Country repositories use the main local language of that country. Human documentation, templates, and examples in a country repository are written in that local language. For example, the Spain repository is entirely in Spanish.

Interoperability does not depend on translating core. Keep canonical schema field names, protocol identifiers, audit keys, and the `DRAFT_ONLY` execution mode exactly as defined by this English core. Do not rename those machine-readable keys into the local language.

Core itself stays in English and does not include Catalan text.

## Compatibility

Follow [GOVERNANCE.md](../GOVERNANCE.md) when core schemas change. Pin the core schema version you implement and add regression fixtures that validate against that version.
