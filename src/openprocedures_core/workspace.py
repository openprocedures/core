"""Client workspace isolation under workspace/clients/<hash>/."""

from __future__ import annotations

import re
from pathlib import Path

from openprocedures_core.errors import IsolationError

CLIENT_REF_RE = re.compile(r"^[a-f0-9]{64}$")


class ClientWorkspace:
    """Confine reads and writes to a single salted client directory."""

    @staticmethod
    def validate_client_ref(client_ref: str) -> str:
        if not client_ref or not CLIENT_REF_RE.fullmatch(client_ref):
            raise IsolationError("client_ref must be a 64-character lowercase hex hash")
        return client_ref

    @staticmethod
    def clients_root(workspace_root: Path) -> Path:
        return Path(workspace_root).resolve() / "clients"

    @staticmethod
    def client_directory(workspace_root: Path, client_ref: str, create: bool = True) -> Path:
        ClientWorkspace.validate_client_ref(client_ref)
        root = Path(workspace_root).resolve()
        clients = ClientWorkspace.clients_root(root)
        directory = (clients / client_ref).resolve()
        if directory.parent != clients.resolve():
            raise IsolationError("client directory escaped the workspace clients root")
        if create:
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "drafts").mkdir(exist_ok=True)
        return directory

    @staticmethod
    def resolve_inside(
        workspace_root: Path,
        client_ref: str,
        relative_path: str,
        create_parents: bool = False,
    ) -> Path:
        if relative_path is None or str(relative_path).strip() == "":
            raise IsolationError("relative path is required")
        raw = Path(relative_path)
        if raw.is_absolute():
            raise IsolationError("absolute paths are not allowed inside a client workspace")
        if any(part == ".." for part in raw.parts):
            raise IsolationError("path escape is not allowed")

        client_dir = ClientWorkspace.client_directory(workspace_root, client_ref, create=True)
        candidate = (client_dir / raw).resolve()
        try:
            candidate.relative_to(client_dir.resolve())
        except ValueError as exc:
            raise IsolationError("resolved path escaped the client workspace") from exc

        if candidate.exists() and candidate.is_symlink():
            real = candidate.resolve()
            try:
                real.relative_to(client_dir.resolve())
            except ValueError as exc:
                raise IsolationError("symlink escaped the client workspace") from exc

        if create_parents:
            candidate.parent.mkdir(parents=True, exist_ok=True)
        return candidate

    @staticmethod
    def write_text(
        workspace_root: Path,
        client_ref: str,
        relative_path: str,
        content: str,
    ) -> Path:
        target = ClientWorkspace.resolve_inside(
            workspace_root, client_ref, relative_path, create_parents=True
        )
        target.write_text(content, encoding="utf-8")
        return target

    @staticmethod
    def read_text(workspace_root: Path, client_ref: str, relative_path: str) -> str:
        target = ClientWorkspace.resolve_inside(workspace_root, client_ref, relative_path)
        if not target.is_file():
            raise IsolationError("requested client file does not exist")
        return target.read_text(encoding="utf-8")
