# Contributing

Thank you for contributing to OpenProcedures Core. This is a public open source repository and the shared protocol layer for OpenProcedures. Contributions must preserve draft-only execution, local airlock processing, client isolation, and auditability.

By participating you agree to follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [GOVERNANCE.md](GOVERNANCE.md), and [SECURITY.md](SECURITY.md).

## Before you start

1. Read [AGENTS.md](AGENTS.md), [SKILL.md](SKILL.md), and [GOVERNANCE.md](GOVERNANCE.md).
2. Confirm the change belongs in core. Country procedures, legal rule engines, conformance certification, and the global registry belong in other repositories.
3. Do not add verified legal claims, gazette identifiers, or country tax rules to core.
4. Do not add submission, signing, or automatic-payment capability.
5. Search existing issues and pull requests before opening a new one.

## Language policy

English is the main language of OpenProcedures. Write all core documentation, contribution and governance files, templates, messages, comments, and examples in English.

Do not include Catalan text in this repository.

Country repositories use the main local language of that country. For example, `openprocedures/es` is entirely in Spanish. Those repositories still keep core schema fields, protocol identifiers, and audit keys unchanged so country content remains interoperable with this English core.

Pull requests that add non-English core documentation or Catalan text will be rejected.

## No real client data

Do **not** share real client data in issues, pull requests, discussions, commits, fixtures, screenshots, logs, or chat with maintainers.

That prohibition includes tax identifiers, names, addresses, IBANs, payrolls, invoices, salts, vault files, and any other personal or firm-confidential material. Use synthetic fixtures such as `SYN-AB12CD34`. If a report cannot be reproduced without real data, stop and contact maintainers privately through the security process instead of posting the data.

## Fork-based contribution workflow

External contributors and anyone without write access use forks:

1. Fork `openprocedures/core` to your account.
2. Create a branch on the fork from the latest `main`.
3. Make the change, with tests and documentation updates where the contract changes.
4. Push the branch to your fork.
5. Open a pull request against `openprocedures/core` `main`.
6. Respond to review comments and keep the branch up to date.

Do not push directly to `main`. Maintainers also use pull requests for changes to `main`. Direct pushes, force pushes, and branch deletion on `main` are blocked by repository protection.

Keep Python logic in classes with static functions. Run the full test suite and CI checks locally before requesting review:

```bash
python3 -m pip install -e ".[dev]"
export OPENPROCEDURES_LOCAL_SALT="replace-with-a-local-secret-salt"
python3 scripts/ci_checks.py
python3 -m pytest
```

## Pull request expectations

Every pull request must:

- describe the problem and the compatibility impact for country repositories;
- include or update tests when behavior changes;
- keep documentation complete (no empty files or placeholder pages);
- use only synthetic data;
- disclose AI-assisted contribution as described below;
- pass the required `test` check and any other checks that run on the pull request.

Fill in the pull request template. Link related issues with `Closes #<number>` when the pull request completes that issue.

## Review and merge

- A maintainer reviews the pull request. CODEOWNERS requests review from `@acrespillo`.
- Review conversations must be resolved before merge.
- The required CI check `test` must pass.
- Maintainers do not merge their own unreviewed work when another maintainer is available. Until a second maintainer exists, `@acrespillo` records the review decision on the pull request.
- Failing checks are fixed in the implementation or the contract. Checks are not weakened to obtain a pass.
- Merge happens only after review, green required checks, and resolved conversations.

See [GOVERNANCE.md](GOVERNANCE.md) for decision-making, roles, and release rules.

## AI-assisted contributions

AI tools may be used to draft code, tests, or documentation. The human contributor remains responsible for the submission.

- Review every generated change before opening the pull request.
- Disclose material AI assistance in the pull request description.
- Do not paste real client data, salts, or secrets into an AI tool.
- Do not submit generated legal claims, verified normative identifiers, or filing-submission capability.
- AI-generated text in issues and pull requests must still follow the Code of Conduct.

Maintainers may reject contributions that the submitter cannot explain or that bypass required review.

## Tests

- Unit tests cover airlock formats, hashing, isolation, audit construction, schema validation, MCP tool boundaries, and the 422/402 client.
- The end-to-end test runs the local core flow with synthetic data.
- If a test fails, fix the implementation or the contract. Do not weaken a check to obtain a pass.

## Documentation

Documentation files must contain complete content. Empty files, TODO-only stubs, and placeholder pages are not accepted. User, agent, governance, community, and support documents listed in CI must remain present.

## Security

Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md). Do not file public issues that contain salts, raw identifiers, or exploit details.

## Support

Usage questions belong in [SUPPORT.md](SUPPORT.md). Conduct reports follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

By contributing, you agree that your contribution is licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE).
