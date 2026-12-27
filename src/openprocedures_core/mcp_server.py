"""Thin local MCP server. Tools are limited to draft-only local operations."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from openprocedures_core.airlock import Airlock
from openprocedures_core.audit import AuditTrail
from openprocedures_core.draft import DraftGenerator
from openprocedures_core.errors import OpenProceduresError
from openprocedures_core.interoperability import InteroperabilityClient
from openprocedures_core.paths import Paths
from openprocedures_core.salt import SaltStore
from openprocedures_core.schemas import SchemaValidator
from openprocedures_core.workspace import ClientWorkspace

PROTOCOL_VERSION = "2024-11-05"


class McpServer:
    """JSON-RPC MCP server with no submission or automatic-payment tools."""

    @staticmethod
    def tool_definitions() -> list[dict[str, Any]]:
        return [
            {
                "name": "schema_validate",
                "description": "Validate a document against a canonical core schema.",
                "inputSchema": {
                    "type": "object",
                    "required": ["schema", "document"],
                    "properties": {
                        "schema": {"type": "string"},
                        "document": {},
                    },
                },
            },
            {
                "name": "airlock_anonymize",
                "description": "Anonymize JSON, CSV, or plain text locally.",
                "inputSchema": {
                    "type": "object",
                    "required": ["content", "format"],
                    "properties": {
                        "content": {},
                        "format": {"type": "string"},
                        "patterns_path": {"type": "string"},
                    },
                },
            },
            {
                "name": "workspace_resolve",
                "description": "Resolve a relative path inside an isolated client workspace.",
                "inputSchema": {
                    "type": "object",
                    "required": ["client_ref", "relative_path"],
                    "properties": {
                        "client_ref": {"type": "string"},
                        "relative_path": {"type": "string"},
                        "workspace_root": {"type": "string"},
                    },
                },
            },
            {
                "name": "draft_generate",
                "description": "Generate a local draft for human review.",
                "inputSchema": {
                    "type": "object",
                    "required": ["procedure_id", "client_ref", "payload"],
                    "properties": {
                        "procedure_id": {"type": "string"},
                        "client_ref": {"type": "string"},
                        "payload": {},
                    },
                },
            },
            {
                "name": "audit_build",
                "description": "Build the canonical audit block.",
                "inputSchema": {
                    "type": "object",
                    "required": [
                        "anonymized_input",
                        "draft_output",
                        "rules_version",
                        "human_review_checklist",
                    ],
                    "properties": {
                        "anonymized_input": {},
                        "draft_output": {},
                        "rules_version": {"type": "string"},
                        "human_review_checklist": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    },
                },
            },
            {
                "name": "interoperability_preflight",
                "description": "Run HTTP 422 preflight. Does not pay, sign, or submit.",
                "inputSchema": {
                    "type": "object",
                    "required": ["endpoint", "payload"],
                    "properties": {
                        "endpoint": {"type": "string"},
                        "payload": {"type": "object"},
                    },
                },
            },
        ]

    @staticmethod
    def handle(message: dict[str, Any]) -> dict[str, Any] | None:
        method = message.get("method")
        msg_id = message.get("id")
        if method == "notifications/initialized":
            return None
        if method == "initialize":
            return McpServer._result(
                msg_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "openprocedures-core", "version": "0.1.0"},
                    "instructions": (
                        "Draft-only local server. Airlock first. No submission, "
                        "signing, or automatic payment tools."
                    ),
                },
            )
        if method == "tools/list":
            return McpServer._result(msg_id, {"tools": McpServer.tool_definitions()})
        if method == "tools/call":
            params = message.get("params") or {}
            try:
                payload = McpServer.call_tool(params.get("name"), params.get("arguments") or {})
                return McpServer._result(
                    msg_id,
                    {
                        "content": [{"type": "text", "text": json.dumps(payload, sort_keys=True)}],
                        "isError": False,
                    },
                )
            except (OpenProceduresError, ValueError, KeyError, json.JSONDecodeError) as exc:
                return McpServer._result(
                    msg_id,
                    {
                        "content": [{"type": "text", "text": str(exc)}],
                        "isError": True,
                    },
                )
        if method == "ping":
            return McpServer._result(msg_id, {})
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "error": {"code": -32601, "message": f"method not found: {method}"},
        }

    @staticmethod
    def call_tool(name: str, arguments: dict[str, Any]) -> Any:
        if name in {"submit_filing", "sign_document", "automatic_payment", "settle_payment"}:
            raise OpenProceduresError("submission and automatic-payment tools are out of scope")
        if name == "schema_validate":
            SchemaValidator.validate(arguments["schema"], arguments["document"])
            return {"valid": True, "schema": arguments["schema"]}
        if name == "airlock_anonymize":
            salt = SaltStore.load()
            patterns = Airlock.load_patterns(
                Path(arguments["patterns_path"]) if arguments.get("patterns_path") else None
            )
            vault: dict[str, str] = {}
            result = Airlock.anonymize(
                arguments["content"]
                if isinstance(arguments["content"], str)
                else json.dumps(arguments["content"]),
                arguments["format"],
                patterns,
                salt,
                vault,
            )
            return {"anonymized": result, "token_count": len(vault)}
        if name == "workspace_resolve":
            root = Path(arguments.get("workspace_root") or Paths.default_workspace_root())
            path = ClientWorkspace.resolve_inside(
                root, arguments["client_ref"], arguments["relative_path"]
            )
            return {"path": str(path)}
        if name == "draft_generate":
            return DraftGenerator.generate(
                procedure_id=arguments["procedure_id"],
                client_ref=arguments["client_ref"],
                anonymized_payload=arguments["payload"],
            )
        if name == "audit_build":
            return AuditTrail.build(
                anonymized_input=arguments["anonymized_input"],
                draft_output=arguments["draft_output"],
                rules_version=arguments["rules_version"],
                human_review_checklist=arguments["human_review_checklist"],
            )
        if name == "interoperability_preflight":
            return InteroperabilityClient.preflight(arguments["endpoint"], arguments["payload"])
        raise OpenProceduresError(f"unknown or out-of-scope tool: {name}")

    @staticmethod
    def serve_stdio() -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            message = json.loads(line)
            response = McpServer.handle(message)
            if response is not None:
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

    @staticmethod
    def main() -> None:
        McpServer.serve_stdio()

    @staticmethod
    def _result(msg_id: Any, result: dict[str, Any]) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": msg_id, "result": result}


if __name__ == "__main__":
    McpServer.main()

