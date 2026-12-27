# User guide

This guide is for people who run OpenProcedures Core locally: agent developers, integrators, and operators who prepare drafts for professional review.

## What you can do

- Validate canonical schemas.
- Anonymize local JSON, CSV, and plain text.
- Create an isolated workspace for one client hash.
- Generate a draft and an audit block.
- Start the thin MCP server.
- Run an HTTP 422 preflight against an endpoint you configure.

## What you cannot do

- Submit a filing or sign a document through this software.
- Rely on core for country legal calculations. Those belong in country repositories.
- Expect the interoperability client to pay for you.

## Install

```bash
python3 -m pip install -e ".[dev]"
```

Create a local salt and keep it off git:

```bash
mkdir -p .openprocedures
python3 - <<'PY'
from pathlib import Path
from openprocedures_core.salt import SaltStore
SaltStore.write_local(Path(".openprocedures/local_salt"), "replace-with-a-local-secret-salt")
PY
```

## Anonymize a file

```bash
python3 -m openprocedures_core.cli anonymize \
  --format json \
  --input examples/synthetic_input.json
```

The command prints anonymized content. It does not print the salt.

## Run the core flow

```bash
python3 -m openprocedures_core.cli run-flow \
  --tax-id SYN-AB12CD34 \
  --country ZZ \
  --procedure-id core.example.draft \
  --format json \
  --input examples/synthetic_input.json
```

The flow writes, under `workspace/clients/<client_ref>/`:

- `business_context.json`
- `vault.json`
- `drafts/core.example.draft.json`
- `audit_log.jsonl`

Review the draft and the human-review checklist before any official action outside this system.

## MCP server

```bash
openprocedures-core-mcp
```

The server speaks MCP over stdio and exposes only the tools listed in `docs/mcp-server.md`.

## Interoperability

Use `InteroperabilityClient.preflight` first. Read the 422 simulation. Approve only if the scope and requirements are acceptable. If a later call returns 402, inspect the x402 or MPP challenge. Supply payment headers only after a separate, explicit decision. Core will not create those headers.

## Data handling

Keep raw client files outside model context until the airlock has run. Do not copy `vault.json` or the salt into tickets, prompts, or commits. Delete local workspace directories according to your firm's retention rules.
