"""HTTP 422/402 interoperability client for x402 and MPP.

The client performs a mandatory 422 preflight, requires explicit approval,
and never signs or settles a payment automatically. It cannot submit filings.
"""

from __future__ import annotations

import base64
import json
import re
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from openprocedures_core.errors import (
    ApprovalRequiredError,
    DraftOnlyError,
    InteroperabilityError,
    PaymentChallengeError,
)
from openprocedures_core.schemas import SchemaValidator

Transport = Callable[[str, str, dict[str, str], bytes | None], tuple[int, dict[str, str], bytes]]

MPP_PARAM_RE = re.compile(r'([A-Za-z0-9_-]+)=("(?:\\.|[^"\\])*"|[^,\s]+)')


class HttpTransport:
    """Minimal urllib transport used by the interoperability client."""

    @staticmethod
    def request(
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
    ) -> tuple[int, dict[str, str], bytes]:
        request = Request(url, data=body, method=method.upper())
        for key, value in headers.items():
            request.add_header(key, value)
        try:
            with urlopen(request, timeout=30) as response:
                return (
                    int(response.status),
                    {key.lower(): value for key, value in response.headers.items()},
                    response.read(),
                )
        except HTTPError as exc:
            return (
                int(exc.code),
                {key.lower(): value for key, value in exc.headers.items()},
                exc.read(),
            )
        except URLError as exc:
            raise InteroperabilityError(f"interoperability request failed: {exc.reason}") from exc


class InteroperabilityClient:
    """Discover cost and payment challenges without paying or submitting."""

    PREFLIGHT_HEADER = "X-OpenProcedures-Preflight"
    APPROVAL_HEADER = "X-OpenProcedures-Approval"

    @staticmethod
    def preflight(
        endpoint: str,
        payload: dict[str, Any],
        transport: Transport | None = None,
    ) -> dict[str, Any]:
        InteroperabilityClient._refuse_submission(payload)
        body = json.dumps(payload, sort_keys=True).encode("utf-8")
        status, headers, raw = InteroperabilityClient._send(
            "POST",
            endpoint,
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
                InteroperabilityClient.PREFLIGHT_HEADER: "simulate",
            },
            body,
            transport,
        )
        if status != 422:
            raise InteroperabilityError(
                f"HTTP 422 preflight is required before any interoperability call; got {status}"
            )
        document = InteroperabilityClient._decode_json(raw)
        document.setdefault("automatic_payment", False)
        SchemaValidator.validate("preflight", document)
        return {
            "status": 422,
            "preflight": document,
            "headers": headers,
            "approved": False,
            "paid": False,
        }

    @staticmethod
    def invoke(
        endpoint: str,
        payload: dict[str, Any],
        preflight_result: dict[str, Any],
        approval: dict[str, Any] | None,
        payment_headers: dict[str, str] | None = None,
        transport: Transport | None = None,
    ) -> dict[str, Any]:
        InteroperabilityClient._refuse_submission(payload)
        InteroperabilityClient._require_approval(preflight_result, approval)

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            InteroperabilityClient.APPROVAL_HEADER: str(approval["preflight_id"]),
        }
        if payment_headers:
            headers.update(payment_headers)

        body = json.dumps(payload, sort_keys=True).encode("utf-8")
        status, response_headers, raw = InteroperabilityClient._send(
            "POST", endpoint, headers, body, transport
        )

        if status == 402:
            challenge = InteroperabilityClient.parse_payment_challenge(response_headers, raw)
            if not payment_headers:
                return {
                    "status": 402,
                    "paid": False,
                    "automatic_payment": False,
                    "challenge": challenge,
                    "next_step": "human_or_caller_must_supply_payment_headers",
                }
            raise PaymentChallengeError(
                "payment headers were supplied but the server still returned HTTP 402"
            )

        if status >= 400:
            raise InteroperabilityError(f"interoperability call failed with HTTP {status}")

        return {
            "status": status,
            "paid": bool(payment_headers),
            "automatic_payment": False,
            "body": InteroperabilityClient._decode_json(raw) if raw else {},
            "headers": response_headers,
        }

    @staticmethod
    def parse_payment_challenge(headers: dict[str, str], body: bytes) -> dict[str, Any]:
        normalized = {key.lower(): value for key, value in headers.items()}
        challenge: dict[str, Any] = {
            "protocols": [],
            "x402": None,
            "mpp": None,
            "automatic_payment": False,
        }
        payment_required = normalized.get("payment-required")
        if payment_required:
            challenge["x402"] = InteroperabilityClient.decode_x402_payment_required(payment_required)
            challenge["protocols"].append("x402")
        www_authenticate = normalized.get("www-authenticate")
        if www_authenticate and www_authenticate.lower().startswith("payment"):
            challenge["mpp"] = InteroperabilityClient.parse_mpp_www_authenticate(www_authenticate)
            challenge["protocols"].append("mpp")
        if not challenge["protocols"] and body:
            document = InteroperabilityClient._decode_json(body)
            if "accepts" in document or document.get("x402Version"):
                challenge["x402"] = document
                challenge["protocols"].append("x402")
        if not challenge["protocols"]:
            raise InteroperabilityError("HTTP 402 response did not include an x402 or MPP challenge")
        return challenge

    @staticmethod
    def decode_x402_payment_required(header_value: str) -> dict[str, Any]:
        try:
            decoded = base64.b64decode(header_value, validate=False)
            document = json.loads(decoded.decode("utf-8"))
        except (ValueError, json.JSONDecodeError) as exc:
            raise InteroperabilityError("PAYMENT-REQUIRED header is not valid base64 JSON") from exc
        if not isinstance(document, dict):
            raise InteroperabilityError("PAYMENT-REQUIRED payload must be a JSON object")
        return document

    @staticmethod
    def parse_mpp_www_authenticate(header_value: str) -> dict[str, Any]:
        scheme, _, remainder = header_value.partition(" ")
        if scheme.lower() != "payment":
            raise InteroperabilityError("MPP challenge must use the Payment authentication scheme")
        params: dict[str, str] = {}
        for match in MPP_PARAM_RE.finditer(remainder):
            key = match.group(1)
            raw = match.group(2)
            if raw.startswith('"') and raw.endswith('"'):
                raw = bytes(raw[1:-1], "utf-8").decode("unicode_escape")
            params[key] = raw
        if "id" not in params:
            raise InteroperabilityError("MPP challenge is missing the id parameter")
        return {"scheme": "Payment", "params": params}

    @staticmethod
    def _require_approval(
        preflight_result: dict[str, Any] | None,
        approval: dict[str, Any] | None,
    ) -> None:
        if not preflight_result or preflight_result.get("status") != 422:
            raise ApprovalRequiredError("a successful HTTP 422 preflight is required before invoke")
        if not approval or approval.get("approved") is not True:
            raise ApprovalRequiredError(
                "explicit approval is required; the client never pays or proceeds automatically"
            )
        expected = preflight_result.get("preflight", {}).get("preflight_id")
        if not expected or approval.get("preflight_id") != expected:
            raise ApprovalRequiredError("approval preflight_id does not match the 422 simulation")

    @staticmethod
    def _refuse_submission(payload: dict[str, Any]) -> None:
        action = str(payload.get("action", "")).strip().lower()
        if action in {"submit", "file", "sign", "lodge"} or payload.get("submit") is True:
            raise DraftOnlyError("interoperability client refuses filing submission")

    @staticmethod
    def _send(
        method: str,
        url: str,
        headers: dict[str, str],
        body: bytes | None,
        transport: Transport | None,
    ) -> tuple[int, dict[str, str], bytes]:
        sender = transport or HttpTransport.request
        return sender(method, url, headers, body)

    @staticmethod
    def _decode_json(raw: bytes) -> dict[str, Any]:
        if not raw:
            raise InteroperabilityError("expected a JSON body")
        try:
            document = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise InteroperabilityError("response body is not valid JSON") from exc
        if not isinstance(document, dict):
            raise InteroperabilityError("response body must be a JSON object")
        return document
