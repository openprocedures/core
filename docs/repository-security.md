# Repository security and branch protection

This document records the collaboration and security controls for the public `openprocedures/core` repository. Maintainers configured the GitHub settings. This file describes those settings; it does not change them.

## Branch protection on `main`

The default branch `main` is protected as follows:

- Changes land through pull requests. Direct pushes to `main` are not the contribution path.
- The required status check is named `test`. That check must pass before merge.
- Review conversations must be resolved before merge.
- Protection applies to administrators.
- Force pushes to `main` are blocked.
- Deletion of `main` is blocked.

The `test` job lives in `.github/workflows/ci.yml`. That workflow runs on every pull request targeting `main` and on pushes to `main`. The job installs the package, runs `scripts/ci_checks.py`, and runs the unit and end-to-end tests.

## GitHub security settings

The following repository settings are enabled:

- Secret scanning
- Secret scanning push protection
- Dependabot alerts
- Dependabot security updates
- Private vulnerability reporting
- GitHub Discussions
- Default workflow token permissions set to read-only
- Approval required before workflows run for first-time external contributors

Private vulnerability reports use https://github.com/openprocedures/core/security/advisories/new.

## Controls defined in this repository

These controls live in versioned files and are reviewed through pull requests:

- [CODEOWNERS](../.github/CODEOWNERS) requests review from `@acrespillo` for every path.
- Issue forms and the pull request template require synthetic data and a security checklist.
- [CONTRIBUTING.md](../CONTRIBUTING.md) requires fork-based contributions and prohibits real client data.
- Workflows set explicit least-privilege `permissions`.
- Third-party actions are pinned to full commit SHAs.
- Workflows use `pull_request`, not `pull_request_target`, so untrusted fork code does not run with a privileged base-repository token.
- Checkout does not persist credentials.
- Dependabot is configured in `.github/dependabot.yml` for `pip` and `github-actions`.
- CodeQL analysis runs from `.github/workflows/codeql.yml`.
- Dependency review runs on pull requests from `.github/workflows/dependency-review.yml`.

## What contributors must not do

- Do not commit salts, vault files, or workspace client directories.
- Do not paste real client data into issues, pull requests, discussions, or CI logs.
- Do not add `pull_request_target` workflows that check out and execute fork code.
- Do not weaken the required `test` check to make a failing change pass.

## Related documents

- [SECURITY.md](../SECURITY.md)
- [CONTRIBUTING.md](../CONTRIBUTING.md)
- [GOVERNANCE.md](../GOVERNANCE.md)
- [SUPPORT.md](../SUPPORT.md)
