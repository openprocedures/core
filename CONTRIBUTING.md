# Contributing

Thank you for contributing to OpenProcedures Core. This repository is the shared protocol layer. Contributions must preserve draft-only execution, local airlock processing, client isolation, and auditability.

## Before you start

1. Read [AGENTS.md](AGENTS.md), [SKILL.md](SKILL.md), and [GOVERNANCE.md](GOVERNANCE.md).
2. Confirm the change belongs in core. Country procedures, legal rule engines, conformance certification, and the global registry belong in other repositories.
3. Do not add verified legal claims, gazette identifiers, or country tax rules to core.
4. Do not add submission, signing, or automatic-payment capability.

## Development setup

```bash
python3 -m pip install -e ".[dev]"
export OPENPROCEDURES_LOCAL_SALT="replace-with-a-local-secret-salt"
pytest
python3 scripts/ci_checks.py
```

Use synthetic identifiers such as `SYN-AB12CD34`. Never commit real client data, salts, vault files, or workspace client directories.

## How to propose a change

1. Create a branch from the default branch.
2. Keep Python logic in classes with static functions.
3. Update schemas, documentation, and tests together when the contract changes.
4. Run the full test suite and CI checks locally.
5. Open a pull request that explains the compatibility impact for country repositories.

## Tests

- Unit tests cover airlock formats, hashing, isolation, audit construction, schema validation, MCP tool boundaries, and the 422/402 client.
- The end-to-end test runs the local core flow with synthetic data.
- If a test fails, fix the implementation or the contract. Do not weaken a check to obtain a pass.

## Documentation

Documentation files must contain complete content. Empty files, TODO-only stubs, and placeholder pages are not accepted. User, agent, governance, and community documents listed in CI must remain present.

## Security

Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md). Do not file public issues that contain salts, raw identifiers, or exploit details.

## Conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

By contributing, you agree that your contribution is licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE).
