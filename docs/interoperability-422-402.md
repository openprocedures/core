# HTTP 422/402 interoperability client (x402/MPP)

`openprocedures/core` includes a client for optional external interoperability. Local core operations do not need this client. When a caller configures an external endpoint, the client enforces a fixed sequence and never pays automatically.

## Purpose

Some operations cannot be completed from local open-source engines alone because they depend on an external service. The core client provides a safe way to:

1. simulate scope, requirements, and cost with an HTTP **422** preflight;
2. wait for explicit approval;
3. interpret an HTTP **402** payment challenge in the x402 and/or MPP formats;
4. retry only when the caller supplies payment headers after approval.

The client does not submit filings. The client does not hold wallets or signing keys. The client does not settle payments.

## Required sequence

```
caller                InteroperabilityClient                 endpoint
  |  preflight(payload)          |                              |
  |----------------------------->|  POST + preflight header     |
  |                              |----------------------------->|
  |                              |  422 + simulation body       |
  |                              |<-----------------------------|
  |  422 simulation              |                              |
  |<-----------------------------|                              |
  |  human/caller approval       |                              |
  |  invoke(..., approval)       |                              |
  |----------------------------->|  POST + approval header      |
  |                              |----------------------------->|
  |                              |  402 + x402/MPP challenge    |
  |                              |<-----------------------------|
  |  challenge, paid=false       |                              |
  |<-----------------------------|                              |
```

If the caller later supplies payment headers, `invoke` may retry with those headers. The client still does not create them.

## HTTP 422 preflight

`InteroperabilityClient.preflight` sends `POST` to the configured endpoint with:

- `Content-Type: application/json`
- `X-OpenProcedures-Preflight: simulate`

The server must respond with HTTP **422** and a JSON body that validates against `schemas/preflight.schema.json`:

- `preflight_id`
- `scope`
- `requirements`
- `cost_simulation.amount`
- `cost_simulation.asset`
- optional `payment_protocols` (`x402`, `mpp`)
- `automatic_payment` is treated as false

Any status other than 422 is a hard failure. The client does not continue to a paid call without this simulation.

The 422 body is a simulation, not an approval and not a payment.

## Explicit approval

`InteroperabilityClient.invoke` requires:

- a prior preflight result with status 422;
- `approval.approved == true`;
- `approval.preflight_id` equal to the simulation `preflight_id`.

Missing or mismatched approval raises an error. There is no default approval and no background payment worker.

## HTTP 402 challenges

If the approved call returns HTTP **402**, the client parses:

### x402

- Response header `PAYMENT-REQUIRED`: Base64-encoded JSON `PaymentRequired` object (x402 v2 HTTP transport).
- If the header is absent, a JSON body containing `x402Version` or `accepts` is accepted as a fallback challenge document.

The client decodes the challenge and returns it. It does not emit `PAYMENT-SIGNATURE`.

### MPP (Machine Payments Protocol)

- Response header `WWW-Authenticate` using the `Payment` authentication scheme, with parameters such as `id`, `realm`, `method`, `intent`, and `request`.

The client parses the challenge parameters and returns them. It does not emit `Authorization: Payment`.

A 402 response that contains neither an x402 nor an MPP challenge is an error.

When no caller-supplied payment headers are present, `invoke` returns:

```json
{
  "status": 402,
  "paid": false,
  "automatic_payment": false,
  "challenge": {},
  "next_step": "human_or_caller_must_supply_payment_headers"
}
```

## What the client refuses

- Submission actions in the payload (`submit`, `file`, `sign`, `lodge`)
- Invoke without a 422 preflight
- Invoke without explicit approval
- Automatic construction of payment signatures or MPP credentials
- Treating a 422 simulation as authorization to pay

## Local versus external boundary

Local OSS capabilities (schema validation, airlock, workspace isolation, draft generation, audit) run without this client. The interoperability client is the only core component that may open a network connection, and only when the caller provides an endpoint. Airlock processing still happens first: raw identifiers must not be sent in the preflight payload.

## Tests

Unit tests use an in-process transport double. They assert that:

- preflight requires HTTP 422;
- invoke without approval fails;
- HTTP 402 returns a challenge and does not pay;
- submission payloads are refused.
