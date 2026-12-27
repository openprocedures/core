"""Canonical JSON Schema loading and validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError as JsonSchemaError
from referencing import Registry, Resource

from openprocedures_core.errors import SchemaError
from openprocedures_core.paths import Paths


class SchemaValidator:
    """Validate documents against the country-neutral core schemas."""

    SCHEMA_FILES = {
        "business_context": "business_context.schema.json",
        "audit": "audit.schema.json",
        "input": "input.schema.json",
        "output": "output.schema.json",
        "preflight": "preflight.schema.json",
        "manifest": "manifest.schema.json",
    }

    @staticmethod
    def load_schema(name: str, schemas_dir: Path | None = None) -> dict[str, Any]:
        if name not in SchemaValidator.SCHEMA_FILES:
            raise SchemaError(f"unknown schema: {name}")
        path = (schemas_dir or Paths.schemas_dir()) / SchemaValidator.SCHEMA_FILES[name]
        if not path.is_file():
            raise SchemaError(f"schema file missing: {path.name}")
        with path.open(encoding="utf-8") as handle:
            schema = json.load(handle)
        try:
            Draft202012Validator.check_schema(schema)
        except JsonSchemaError as exc:
            raise SchemaError(f"invalid JSON Schema {path.name}: {exc.message}") from exc
        return schema

    @staticmethod
    def registry(schemas_dir: Path | None = None) -> Registry:
        resources = []
        directory = schemas_dir or Paths.schemas_dir()
        for name in SchemaValidator.SCHEMA_FILES:
            schema = SchemaValidator.load_schema(name, directory)
            schema_id = schema.get("$id")
            if schema_id:
                resources.append((schema_id, Resource.from_contents(schema)))
        return Registry().with_resources(resources)

    @staticmethod
    def validate(name: str, document: Any, schemas_dir: Path | None = None) -> None:
        schema = SchemaValidator.load_schema(name, schemas_dir)
        validator = Draft202012Validator(
            schema,
            registry=SchemaValidator.registry(schemas_dir),
        )
        errors = sorted(validator.iter_errors(document), key=lambda err: list(err.path))
        if errors:
            first = errors[0]
            location = "/".join(str(part) for part in first.path) or "<root>"
            raise SchemaError(f"{name} failed at {location}: {first.message}")

    @staticmethod
    def validate_all_schemas(schemas_dir: Path | None = None) -> list[str]:
        loaded = []
        for name in SchemaValidator.SCHEMA_FILES:
            SchemaValidator.load_schema(name, schemas_dir)
            loaded.append(name)
        return loaded
