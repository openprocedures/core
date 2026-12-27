# Thin MCP server specification

This document specifies the thin Model Context Protocol server shipped with `openprocedures/core`. The server is a local stdio process. It exists so agents can discover and call draft-only core tools without receiving submission capability.

## Discovery

Agents discover the server through:

- `.well-known/mcp.json` at the repository root
- `manifest.json`, which declares `execution_mode: DRAFT_ONLY`
- `llms.txt` and `AGENTS.md`

The discovery descriptor lists the local tools and an explicit `out_of_scope_tools` array. Submission tools are not registered.

Transport:

- type: stdio
- command: `openprocedures-core-mcp`
- protocol: JSON-RPC 2.0 MCP messages, one JSON object per line

## Initialization

On `initialize`, the server returns:

- `protocolVersion`: `2024-11-05`
- `capabilities.tools`
- `serverInfo.name`: `openprocedures-core`
- instructions stating draft-only operation, airlock-first handling, and the absence of submission, signing, and automatic-payment tools

`tools/list` returns only the tools in the next section.

## Tool boundaries

The server may expose only these tools:

| Tool | Boundary |
| --- | --- |
| `schema_validate` | Local JSON Schema validation against canonical core schemas |
| `airlock_anonymize` | Local anonymization of JSON, CSV, or plain text |
| `workspace_resolve` | Resolve a relative path inside `workspace/clients/<client_ref>/` or reject escape |
| `draft_generate` | Produce a local draft envelope for human review |
| `audit_build` | Build the canonical audit block |
| `interoperability_preflight` | Perform HTTP 422 preflight against a caller-supplied endpoint; return the simulation; do not pay |

Each tool runs in-process on the local machine, except `interoperability_preflight`, which may contact a caller-configured endpoint solely to obtain the 422 simulation. That tool still cannot approve, pay, sign, or submit.

## Out of scope

The following tools are out of scope and must not be registered:

- `submit_filing`
- `sign_document`
- `automatic_payment`
- `settle_payment`
- any tool that lodges a return, presents a filing, or performs an irreversible administration action

If a client calls an unknown or out-of-scope tool, the server returns an error result. It does not fall back to a submission path.

## Data handling

- The airlock tool loads the local salt and never returns the salt.
- The airlock tool returns anonymized content and a token count. It does not return the vault.
- Workspace resolution rejects absolute paths, `..` segments, and symlink escape.
- Draft generation refuses submission actions.
- Audit construction requires 3 to 5 human-review checklist items.

## Error behavior

Tool failures are returned as MCP tool results with `isError: true` and a text message. Protocol errors use JSON-RPC error objects. The server fails closed: a validation, isolation, salt, or draft-only error stops the call.

## Implementation

The reference implementation is `openprocedures_core.mcp_server.McpServer`. Country repositories may wrap this server, but they must not add submission tools to the core tool list.
