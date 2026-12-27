from __future__ import annotations

import pytest

from openprocedures_core.draft import DraftGenerator
from openprocedures_core.errors import DraftOnlyError
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.mcp_server import McpServer


def test_draft_generator_refuses_submission(salt: str) -> None:
    client_ref = IdentifierHasher.client_ref("SYN-AB12CD34", salt)
    with pytest.raises(DraftOnlyError):
        DraftGenerator.generate(
            procedure_id="core.example.draft",
            client_ref=client_ref,
            anonymized_payload={"ok": True},
            requested_action="submit",
        )


def test_mcp_tools_exclude_submission() -> None:
    names = {tool["name"] for tool in McpServer.tool_definitions()}
    assert "submit_filing" not in names
    assert "automatic_payment" not in names
    listed = McpServer.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    listed_names = {tool["name"] for tool in listed["result"]["tools"]}
    assert listed_names == names


def test_mcp_rejects_out_of_scope_tool() -> None:
    response = McpServer.handle(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "submit_filing", "arguments": {}},
        }
    )
    assert response["result"]["isError"] is True
