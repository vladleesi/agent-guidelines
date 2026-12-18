# Testing and validation

## Core

- Keep routine tests deterministic and isolated from live services and user
  data; use dedicated environments and approved credentials for required live
  checks. Control clocks and synchronize concurrency tests through events.
- When a change affects cancellation, retries, authorization failures, or data
  loss, add or run tests for those paths; verify migrations on disposable data.
- Validate distributables when build output or delivery changes. Do not infer
  production behavior or performance from a development server alone.
- Exercise changed interactive workflows in a suitable runtime on the project's
  test matrix, using physical hardware when simulation cannot represent the
  behavior. Identify the user-visible behavior each missing runtime leaves unverified.
- Identify pre-existing failures. Change assertions or budgets only for an
  intended contract change.

## Task guidance

- Focus on changed behavior. Broaden checks for shared APIs, packaging or platform
  changes. For docs alone, review links, examples and diffs unless more is required.
- Test observable success, boundary and failure cases. When practical, probe the
  riskiest case before and after changes, reproduce bugs and add regression tests.
  Confirm failure causes and check for them across affected paths and integrations.
- For stateful changes, test distinct results, next states and side effects by
  starting state and event order, including late results after edits or cancellation.
- Mock external boundaries where useful. Keep integration tests for serialization,
  persistence, framework behavior and contracts. Check project-owned service fakes
  against isolated real instances via shared tests or sanitized fixtures refreshed
  on contract changes. Include omissions, errors and paging where relevant.
- Test across language, process and build boundaries through the built artifact
  as consumers use it. Cover value identity, notifications, unsubscribing, disposal,
  nulls and errors.
- In a disposable copy, prove each new test fails for a named deliberate fault.
  Report missed faults and why they are unreachable or covered elsewhere.
- Run CI-equivalent checks and full builds of changed modules in a clean copy of
  tracked and unignored files without local credentials or ignored configuration.
- Await asynchronous state before asserting. Treat CI-only failures as races
  until disproved. In a disposable copy, delay the suspected step to reproduce
  the failure locally and verify the fix under that delay. Never retry to pass.
- Before checking a deployment, confirm the environment permits the planned
  checks, including access and CORS. Run them at user-facing addresses and
  verify each serves the revision under test.
