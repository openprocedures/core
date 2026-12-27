from __future__ import annotations

import hashlib

import pytest

from openprocedures_core.errors import SaltError
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.salt import SaltStore


def test_client_ref_is_sha256_of_tax_id_plus_salt(salt: str) -> None:
    tax_id = "SYN-AB12CD34"
    expected = hashlib.sha256(f"{tax_id}{salt}".encode("utf-8")).hexdigest()
    assert IdentifierHasher.client_ref(tax_id, salt) == expected


def test_client_ref_changes_when_salt_changes() -> None:
    tax_id = "SYN-AB12CD34"
    first = IdentifierHasher.client_ref(tax_id, "synthetic-local-salt-value")
    second = IdentifierHasher.client_ref(tax_id, "another-local-salt-value")
    assert first != second


def test_missing_salt_is_rejected() -> None:
    with pytest.raises(SaltError):
        IdentifierHasher.client_ref("SYN-AB12CD34", "")


def test_salt_store_reads_environment(monkeypatch: pytest.MonkeyPatch, salt: str) -> None:
    monkeypatch.setenv(SaltStore.ENV_NAME, salt)
    assert SaltStore.load() == salt


def test_short_salt_is_rejected(tmp_path) -> None:
    path = tmp_path / "local_salt"
    path.write_text("too-short", encoding="utf-8")
    with pytest.raises(SaltError):
        SaltStore.load(path)
