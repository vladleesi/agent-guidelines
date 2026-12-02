# Testing and validation

## Core

- Keep routine tests deterministic and isolated from live services and user data.
  Use dedicated environments and approved credentials for required live checks.
  Control clocks and synchronize concurrency tests through events where practical.
- Check affected cancellation, retry, authorization-failure, and data-loss paths;
  verify migrations with representative disposable data.
- Validate distributables when build output or delivery changes; a dev server
  cannot establish production behavior/performance.
- Exercise changed interactive workflows in a suitable runtime on the project's
  test matrix. Verify visible results, relevant failure states, and runtime errors.
  Use physical hardware when simulation cannot represent the changed behavior.
  Report unavailable checks and the user-visible behavior that remains unverified.
- Run applicable project-required checks. Fix introduced failures and report
  evidenced baseline failures. Change assertions or budgets only when the contract
  and evidence justify it.

## Task guidance

- Focus additional checks on changed behavior; broaden for shared APIs, packaging,
  or platform changes. Docs-only edits normally need link, example, and diff review
  unless project policy requires more.
- Test observable success, boundary, and failure contracts, not incidental structure.
  Reproduce bugs and add regression tests when practical; cover shared causes and
  affected integrations beyond the symptom.
- Mock external boundaries where appropriate; retain integration coverage for
  serialization, persistence, framework behavior, and contracts mocks can hide.
