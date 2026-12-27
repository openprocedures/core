"""Salted identifier hashing for client isolation."""

from __future__ import annotations

import hashlib

from openprocedures_core.errors import SaltError


class IdentifierHasher:
    """Build deterministic client references from a tax identifier and a local salt."""

    @staticmethod
    def client_ref(tax_id: str, local_salt: str) -> str:
        """Return sha256(<tax_id> + local_salt) as lowercase hex.

        The salt is concatenated exactly as specified by the protocol. Callers
        must not log either argument.
        """
        if tax_id is None or str(tax_id).strip() == "":
            raise SaltError("tax identifier is required for client hashing")
        if local_salt is None or str(local_salt) == "":
            raise SaltError("local salt is required for client hashing")
        material = f"{tax_id}{local_salt}".encode("utf-8")
        return hashlib.sha256(material).hexdigest()

    @staticmethod
    def sha256_hex(payload: bytes) -> str:
        return hashlib.sha256(payload).hexdigest()

    @staticmethod
    def token_digest(value: str, local_salt: str, length: int = 16) -> str:
        if not local_salt:
            raise SaltError("local salt is required for token generation")
        digest = hashlib.sha256(f"{value}{local_salt}".encode("utf-8")).hexdigest()
        return digest[:length]
