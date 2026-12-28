# Testing and validation

## Core

- Keep routine tests deterministic and isolated from live services and user
  data. Control clocks and synchronize through events. Use dedicated environments
  and approved credentials for required live checks.
- Test affected cancellation, retries, authorization failures and data loss.
  Verify migrations on disposable data.
- Validate distributables when builds or delivery change. A dev server alone
  cannot establish production behavior or performance.
- Exercise changed interactions in a suitable runtime across the project matrix.
  Use physical hardware where simulation falls short. State which behaviors
  each missing runtime leaves unverified.
- Identify pre-existing failures. Change assertions or budgets only for intended
  contract changes.
- For code and tests, follow Task guidance for fault checks, clean builds and
  CI equivalents. For docs alone, review links, examples and diffs unless more
  is required.

## Task guidance

- Test observable success, boundaries and failures. Scale extra checks to
  risk, especially for shared APIs, packaging and platform changes. Where
  practical, probe high risks before and after, reproduce bugs and add
  regression tests. Check causes across integrations and affected paths.
- Test distinct outcomes, next states and effects by initial state and event
  order, including late results after edits or cancellation.
- Replace a slow or external dependency with a fake behind an interface. Mock
  only what cannot be faked.
- Keep integration tests for serialization, persistence, frameworks and contracts.
  Check service fakes against isolated real instances via shared tests or
  sanitized fixtures refreshed on contract changes. Cover omissions, errors
  and paging where relevant.
- Test across language, process and build boundaries using the built artifact.
  Cover identity, notifications, unsubscribing, disposal, nulls and errors.
- In a disposable copy, prove each new test fails for a named deliberate fault.
  Batch compatible probes. Explain why missed faults are unreachable or
  covered elsewhere.
- Run applicable CI equivalents and full builds of changed modules in a clean
  copy of tracked and unignored files without local credentials or ignored config.
  Reuse matching results on identical final inputs where allowed.
- Await async state. Compare CI inputs, environment and timing. For suspected
  races, reproduce and verify the fix with a delayed step in a disposable copy.
  Never retry to pass.
- Before deployment checks, confirm permission, access and CORS. Verify the
  tested revision at each user-facing address and run checks there.
