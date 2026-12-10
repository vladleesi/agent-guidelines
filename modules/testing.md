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
  behavior. Identify the user-visible behavior each missing runtime leaves unverified.
- Identify pre-existing failures. Change assertions or budgets only for an
  intended contract change.

## Task guidance

- Focus additional checks on changed behavior; broaden for shared APIs, packaging,
  or platform changes. Docs-only edits normally need link, example, and diff review
  unless project policy requires more.
- Test observable success, boundary, and failure contracts, not incidental structure.
  Reproduce bugs and add regression tests when practical; cover shared causes and
  affected integrations beyond the symptom.
- Mock external boundaries where appropriate; retain integration coverage for
  serialization, persistence, framework behavior, and contracts mocks can hide.
  Test an interface that crosses a language, process, or build boundary (an
  exported facade, FFI, IPC, a generated client) through the built artifact as its
  consumer calls it. Cover value identity, change notification, unsubscribing and
  disposal, and how nulls and errors cross.
- Show that each new test fails under a named deliberate fault made in a
  disposable copy. Report any fault no test catches, and why it is unreachable or
  covered elsewhere.
- Run CI-equivalent validation from a clean copy of tracked and unignored files,
  without local credentials or ignored configuration. Local configuration can hide
  build failures and enable side effects CI never runs, such as artifact uploads.
- Wait for asynchronously set state, such as effects, lazily loaded code, and
  timers, before asserting it. Treat a test that fails only in CI as a race until
  shown otherwise: in a disposable copy, delay the suspected step until the test
  fails locally, and show the fix holds under that delay. Never rerun a race until
  it passes.
- Point checks of a deployed environment at the addresses its users open and
  confirm each serves the revision under test. Before such a check first runs,
  confirm the environment accepts it as it will run, including its access and
  CORS policies.
