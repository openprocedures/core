"""Local deterministic airlock for JSON, CSV, and plain text."""

from __future__ import annotations

import csv
import io
import json
import re
from pathlib import Path
from typing import Any

import yaml

from openprocedures_core.errors import AirlockError, SaltError
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.paths import Paths


class Airlock:
    """Anonymize local content before it can reach a model or a draft."""

    @staticmethod
    def load_patterns(path: Path | None = None) -> list[dict[str, Any]]:
        patterns_path = Path(path) if path is not None else Paths.default_patterns_path()
        if not patterns_path.is_file():
            raise AirlockError(f"pattern file missing: {patterns_path}")
        raw = patterns_path.read_text(encoding="utf-8")
        if patterns_path.suffix.lower() in {".yaml", ".yml"}:
            document = yaml.safe_load(raw)
        else:
            document = json.loads(raw)
        if not isinstance(document, dict) or not isinstance(document.get("patterns"), list):
            raise AirlockError("pattern file must contain a patterns list")
        compiled = []
        for item in document["patterns"]:
            Airlock._validate_pattern(item)
            compiled.append(
                {
                    "id": item["id"],
                    "kind": item["kind"],
                    "token_prefix": item["token_prefix"],
                    "regex": re.compile(item["regex"]),
                }
            )
        return compiled

    @staticmethod
    def anonymize_text(
        text: str,
        patterns: list[dict[str, Any]],
        local_salt: str,
        vault: dict[str, str] | None = None,
    ) -> str:
        Airlock._require_salt(local_salt)
        if text is None:
            raise AirlockError("plain text input is required")
        store = vault if vault is not None else {}
        result = str(text)
        for pattern in patterns:
            result = pattern["regex"].sub(
                lambda match, current=pattern: Airlock._replace_match(
                    match.group(0), current, local_salt, store
                ),
                result,
            )
        return result

    @staticmethod
    def anonymize_json(
        document: Any,
        patterns: list[dict[str, Any]],
        local_salt: str,
        vault: dict[str, str] | None = None,
    ) -> Any:
        Airlock._require_salt(local_salt)
        store = vault if vault is not None else {}
        return Airlock._walk_json(document, patterns, local_salt, store)

    @staticmethod
    def anonymize_csv(
        text: str,
        patterns: list[dict[str, Any]],
        local_salt: str,
        vault: dict[str, str] | None = None,
    ) -> str:
        Airlock._require_salt(local_salt)
        if text is None:
            raise AirlockError("CSV input is required")
        store = vault if vault is not None else {}
        reader = csv.reader(io.StringIO(text))
        output = io.StringIO()
        writer = csv.writer(output, lineterminator="\n")
        for row in reader:
            writer.writerow(
                [
                    Airlock.anonymize_text(cell, patterns, local_salt, store)
                    for cell in row
                ]
            )
        return output.getvalue()

    @staticmethod
    def detect_format(text: str) -> str:
        stripped = text.lstrip()
        if stripped.startswith("{") or stripped.startswith("["):
            try:
                json.loads(text)
                return "json"
            except json.JSONDecodeError:
                pass
        if "," in text and "\n" in text:
            return "csv"
        return "text"

    @staticmethod
    def anonymize(
        content: str,
        content_format: str,
        patterns: list[dict[str, Any]],
        local_salt: str,
        vault: dict[str, str] | None = None,
    ) -> Any:
        fmt = content_format.lower()
        if fmt == "json":
            document = json.loads(content) if isinstance(content, str) else content
            return Airlock.anonymize_json(document, patterns, local_salt, vault)
        if fmt == "csv":
            return Airlock.anonymize_csv(content, patterns, local_salt, vault)
        if fmt in {"text", "plain", "plain_text"}:
            return Airlock.anonymize_text(content, patterns, local_salt, vault)
        raise AirlockError(f"unsupported airlock format: {content_format}")

    @staticmethod
    def _walk_json(
        value: Any,
        patterns: list[dict[str, Any]],
        local_salt: str,
        vault: dict[str, str],
    ) -> Any:
        if isinstance(value, dict):
            return {
                key: Airlock._walk_json(item, patterns, local_salt, vault)
                for key, item in value.items()
            }
        if isinstance(value, list):
            return [Airlock._walk_json(item, patterns, local_salt, vault) for item in value]
        if isinstance(value, str):
            return Airlock.anonymize_text(value, patterns, local_salt, vault)
        return value

    @staticmethod
    def _replace_match(
        original: str,
        pattern: dict[str, Any],
        local_salt: str,
        vault: dict[str, str],
    ) -> str:
        if pattern["kind"] == "tax_id":
            digest = IdentifierHasher.client_ref(original, local_salt)
            token = f"{pattern['token_prefix']}:{digest}"
        else:
            digest = IdentifierHasher.token_digest(original, local_salt)
            token = f"{pattern['token_prefix']}:{digest}"
        vault[token] = original
        return token

    @staticmethod
    def _validate_pattern(item: Any) -> None:
        if not isinstance(item, dict):
            raise AirlockError("each pattern must be an object")
        for field in ("id", "kind", "token_prefix", "regex"):
            if not item.get(field):
                raise AirlockError(f"pattern missing {field}")
        if item["kind"] not in {"token", "tax_id"}:
            raise AirlockError(f"unsupported pattern kind: {item['kind']}")
        try:
            re.compile(item["regex"])
        except re.error as exc:
            raise AirlockError(f"invalid pattern regex for {item['id']}") from exc

    @staticmethod
    def _require_salt(local_salt: str) -> None:
        if not local_salt:
            raise SaltError("local salt is required for airlock processing")
