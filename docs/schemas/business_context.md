# business_context.schema.json

Canonical schema: [`schemas/business_context.schema.json`](../../schemas/business_context.schema.json)

This document describes an anonymized client profile that country repositories and agents can share. It is country-neutral. It does not encode legal classifications, tax regimes, or filing obligations.

## Required fields

| Field | Meaning |
| --- | --- |
| `schema_version` | Semantic version of the business-context document, for example `1.0.0`. |
| `client_ref` | 64-character lowercase hex digest of `sha256(<tax_id> + local_salt)`. Raw identifiers are invalid. |
| `jurisdiction.country_code` | ISO 3166-1 alpha-2 code supplied by the caller. Core stores the code and does not interpret legal meaning. |
| `profile` | Object of anonymized operational attributes. Core allows additional properties so country repositories can add local, still-anonymized fields. |

## Optional fields

| Field | Meaning |
| --- | --- |
| `jurisdiction.subdivision_code` | Optional subdivision code supplied by a country repository, or `null`. |
| `extensions` | Optional object for country-repository extensions that remain anonymized. |

## Constraints

- `additionalProperties` is false at the root. New root fields require a schema revision.
- `client_ref` must match `^[a-f0-9]{64}$`.
- Documents that contain raw tax identifiers in `client_ref` fail validation.

## Validation

```bash
python3 -m openprocedures_core.cli validate-schemas
```

Use `SchemaValidator.validate("business_context", document)` in Python.
