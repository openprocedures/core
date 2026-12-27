"""OpenProcedures universal core.

Draft-only, local-first protocol primitives: airlock, salted identifier
hashing, client workspace isolation, audit trails, schema validation,
and an HTTP 422/402 interoperability client that never pays automatically.
"""

from openprocedures_core.airlock import Airlock
from openprocedures_core.audit import AuditTrail
from openprocedures_core.draft import DraftGenerator
from openprocedures_core.flow import CoreFlow
from openprocedures_core.hashing import IdentifierHasher
from openprocedures_core.interoperability import InteroperabilityClient
from openprocedures_core.salt import SaltStore
from openprocedures_core.schemas import SchemaValidator
from openprocedures_core.workspace import ClientWorkspace

__all__ = [
    "Airlock",
    "AuditTrail",
    "ClientWorkspace",
    "CoreFlow",
    "DraftGenerator",
    "IdentifierHasher",
    "InteroperabilityClient",
    "SaltStore",
    "SchemaValidator",
]

__version__ = "0.1.0"
