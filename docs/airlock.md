# Local airlock

The airlock is the mandatory local anonymizer for OpenProcedures. It processes JSON, CSV, and plain text before content can reach a language model, a draft, or an interoperability payload.

## Properties

- Runs locally.
- Makes no network calls.
- Uses configurable patterns. Country repositories supply national identifier patterns.
- Pseudonymizes tax identifiers with `sha256(<tax_id> + local_salt)`.
- Replaces other configured patterns with deterministic referential tokens derived from the value and the local salt.
- Writes the reverse vault only to the isolated client workspace.

Core example patterns in `airlock/patterns.example.yaml` are synthetic fixtures for tests and onboarding. They are not verified national identifier rules.

## Salt

Load the salt with `SaltStore`:

- environment variable `OPENPROCEDURES_LOCAL_SALT`, or
- git-ignored file `.openprocedures/local_salt`

The salt must be at least 16 characters. It is never committed, never logged, and never placed in audit records.

## API

`Airlock` exposes static functions:

- `load_patterns(path)`
- `anonymize_text(text, patterns, local_salt, vault)`
- `anonymize_json(document, patterns, local_salt, vault)`
- `anonymize_csv(text, patterns, local_salt, vault)`
- `anonymize(content, content_format, patterns, local_salt, vault)`

Pattern objects require `id`, `kind` (`token` or `tax_id`), `token_prefix`, and `regex`.

## Vault policy

See `airlock/vault_policy.example.json`. The vault maps tokens back to original values for local de-anonymization by the operator. The vault is not model context and is not committed.

## Failure

Missing salt, missing pattern files, invalid regular expressions, and unsupported formats raise errors. The airlock does not pass raw content through on failure.
