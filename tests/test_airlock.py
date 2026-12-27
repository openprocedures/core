from __future__ import annotations

import json

from openprocedures_core.airlock import Airlock
from openprocedures_core.hashing import IdentifierHasher


def test_anonymize_text_replaces_synthetic_identifiers(patterns, salt: str) -> None:
    vault: dict[str, str] = {}
    text = "Contact ops@example.test about SYN-AB12CD34 and IBAN ZZ0012345678901234567890."
    result = Airlock.anonymize_text(text, patterns, salt, vault)
    assert "ops@example.test" not in result
    assert "SYN-AB12CD34" not in result
    assert "ZZ0012345678901234567890" not in result
    digest = IdentifierHasher.client_ref("SYN-AB12CD34", salt)
    assert f"TAXID:{digest}" in result
    assert vault


def test_anonymize_json_walks_nested_strings(patterns, salt: str) -> None:
    document = {
        "client": {"email": "ops@example.test", "tax_id": "SYN-AB12CD34"},
        "items": ["Call +15550100"],
    }
    vault: dict[str, str] = {}
    result = Airlock.anonymize_json(document, patterns, salt, vault)
    dumped = json.dumps(result)
    assert "ops@example.test" not in dumped
    assert "SYN-AB12CD34" not in dumped
    assert "+15550100" not in dumped


def test_anonymize_csv_preserves_structure(patterns, salt: str) -> None:
    raw = "name,tax_id,email\nExample,SYN-AB12CD34,ops@example.test\n"
    result = Airlock.anonymize_csv(raw, patterns, salt, {})
    assert result.splitlines()[0] == "name,tax_id,email"
    assert "SYN-AB12CD34" not in result
    assert "ops@example.test" not in result


def test_airlock_is_deterministic(patterns, salt: str) -> None:
    text = "SYN-AB12CD34 ops@example.test"
    first = Airlock.anonymize_text(text, patterns, salt, {})
    second = Airlock.anonymize_text(text, patterns, salt, {})
    assert first == second


def test_airlock_module_has_no_network_helpers() -> None:
    source = Airlock.anonymize_text.__code__.co_names
    assert "urlopen" not in source
    assert "requests" not in source
