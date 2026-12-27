from __future__ import annotations

import base64
import json

import pytest

from openprocedures_core.errors import ApprovalRequiredError, DraftOnlyError, InteroperabilityError
from openprocedures_core.interoperability import InteroperabilityClient

PREFLIGHT_BODY = {
    "preflight_id": "pf-1",
    "scope": "synthetic interoperability probe",
    "requirements": ["anonymized payload", "explicit approval"],
    "cost_simulation": {"amount": "1", "asset": "TEST"},
    "payment_protocols": ["x402", "mpp"],
    "automatic_payment": False,
}


class FakeTransport:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, method, url, headers, body):
        self.calls.append({"method": method, "url": url, "headers": headers, "body": body})
        return self.responses.pop(0)


def test_preflight_requires_http_422() -> None:
    transport = FakeTransport([(200, {}, b"{}")])
    with pytest.raises(InteroperabilityError):
        InteroperabilityClient.preflight("https://example.test/op", {"action": "quote"}, transport)


def test_preflight_returns_simulation_without_approval() -> None:
    transport = FakeTransport([(422, {}, json.dumps(PREFLIGHT_BODY).encode("utf-8"))])
    result = InteroperabilityClient.preflight(
        "https://example.test/op", {"action": "quote"}, transport
    )
    assert result["status"] == 422
    assert result["approved"] is False
    assert result["paid"] is False
    assert transport.calls[0]["headers"]["X-OpenProcedures-Preflight"] == "simulate"


def test_invoke_without_approval_fails() -> None:
    preflight = {"status": 422, "preflight": PREFLIGHT_BODY}
    with pytest.raises(ApprovalRequiredError):
        InteroperabilityClient.invoke(
            "https://example.test/op",
            {"action": "quote"},
            preflight,
            approval=None,
            transport=FakeTransport([]),
        )


def test_http_402_returns_x402_and_mpp_challenge_without_paying() -> None:
    payment_required = base64.b64encode(
        json.dumps({"x402Version": 2, "accepts": [{"scheme": "exact"}]}).encode("utf-8")
    ).decode("ascii")
    transport = FakeTransport(
        [
            (
                402,
                {
                    "payment-required": payment_required,
                    "www-authenticate": 'Payment id="ch-1", realm="example", method="example"',
                },
                b"{}",
            )
        ]
    )
    result = InteroperabilityClient.invoke(
        "https://example.test/op",
        {"action": "quote"},
        {"status": 422, "preflight": PREFLIGHT_BODY},
        {"approved": True, "preflight_id": "pf-1"},
        transport=transport,
    )
    assert result["status"] == 402
    assert result["paid"] is False
    assert result["automatic_payment"] is False
    assert "x402" in result["challenge"]["protocols"]
    assert "mpp" in result["challenge"]["protocols"]
    assert "PAYMENT-SIGNATURE" not in transport.calls[0]["headers"]
    assert "Authorization" not in transport.calls[0]["headers"]


def test_preflight_refuses_submission_payload() -> None:
    with pytest.raises(DraftOnlyError):
        InteroperabilityClient.preflight(
            "https://example.test/op",
            {"action": "submit"},
            FakeTransport([]),
        )
