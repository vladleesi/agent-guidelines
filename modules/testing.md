# Testing and validation

## Core

- Keep routine tests deterministic and isolated from live services and user
  data; use dedicated environments and approved credentials for required live
  checks. Control clocks and synchronize concurrency tests through events.
- When a change affects cancellation, retries, authorization failures, or data
  loss, add or run tests for those paths; verify migrations on disposable data.
- Validate distributables when build output or delivery changes; a dev server
  cannot establish production behavior or performance.
- Exercise changed interactive workflows in a suitable runtime on the project's
  test matrix, using physical hardware when simulation cannot represent the
  behavior. Report unavailable checks and the user-visible behavior left unverified.
- Report pre-existing failures separately; update assertions or budgets only
  when the intended contract changes.

## Task guidance

- Focus additional checks on changed behavior; broaden for shared APIs, packaging,
  or platform changes. Docs-only edits normally need link, example, and diff review
  unless project policy requires more.
- Test observable success, boundary, and failure contracts, not incidental structure.
  Reproduce bugs and add regression tests when practical; cover shared causes and
  affected integrations beyond the symptom.
- Mock external boundaries where appropriate; retain integration coverage for
  serialization, persistence, framework behavior, and contracts mocks can hide.
