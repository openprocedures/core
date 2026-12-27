from __future__ import annotations

import pytest

from openprocedures_core.errors import IsolationError
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.workspace import ClientWorkspace


def test_client_directory_uses_hash(workspace_root, salt: str) -> None:
    client_ref = IdentifierHasher.client_ref("SYN-AB12CD34", salt)
    directory = ClientWorkspace.client_directory(workspace_root, client_ref)
    assert directory == (workspace_root / "clients" / client_ref).resolve()
    assert (directory / "drafts").is_dir()


def test_path_escape_is_rejected(workspace_root, salt: str) -> None:
    client_ref = IdentifierHasher.client_ref("SYN-AB12CD34", salt)
    with pytest.raises(IsolationError):
        ClientWorkspace.resolve_inside(workspace_root, client_ref, "../other/secret.txt")
    with pytest.raises(IsolationError):
        ClientWorkspace.resolve_inside(workspace_root, client_ref, "/etc/passwd")
    with pytest.raises(IsolationError):
        ClientWorkspace.resolve_inside(workspace_root, client_ref, "drafts/../../outside.txt")


def test_write_and_read_stay_inside_client(workspace_root, salt: str) -> None:
    client_ref = IdentifierHasher.client_ref("SYN-AB12CD34", salt)
    ClientWorkspace.write_text(workspace_root, client_ref, "drafts/note.txt", "draft")
    assert ClientWorkspace.read_text(workspace_root, client_ref, "drafts/note.txt") == "draft"


def test_invalid_client_ref_is_rejected(workspace_root) -> None:
    with pytest.raises(IsolationError):
        ClientWorkspace.client_directory(workspace_root, "not-a-hash")
