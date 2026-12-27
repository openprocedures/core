"""Exception types for the OpenProcedures core."""


class OpenProceduresError(Exception):
    """Base error for core protocol failures."""


class DraftOnlyError(OpenProceduresError):
    """Raised when a caller requests an irreversible or submission action."""


class AirlockError(OpenProceduresError):
    """Raised when local anonymization cannot be completed safely."""


class IsolationError(OpenProceduresError):
    """Raised when a path would escape the active client workspace."""


class SaltError(OpenProceduresError):
    """Raised when the local salt is missing or unusable."""


class SchemaError(OpenProceduresError):
    """Raised when a document fails canonical schema validation."""


class AuditError(OpenProceduresError):
    """Raised when an audit block is incomplete or invalid."""


class InteroperabilityError(OpenProceduresError):
    """Raised when the HTTP 422/402 client cannot complete a safe exchange."""


class ApprovalRequiredError(InteroperabilityError):
    """Raised when a paid or external call is attempted without explicit approval."""


class PaymentChallengeError(InteroperabilityError):
    """Raised when a 402 challenge is returned and no caller-supplied payment is present."""
