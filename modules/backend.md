# Backend services

## Core

- Validate inputs at the boundary and reject invalid values. Decide unknown-field
  and unknown-enum handling deliberately; ignoring unknown fields keeps old and new
  clients working. Map failures to stable protocol errors without sensitive details.
- Preserve supported API and schema contracts. For production migrations, check
  lock and data-volume effects. Verify mixed-version reads and writes when versions
  coexist, restartability when backfilling, and recovery before destructive changes.
- Cache only responses the contract permits in shared caches. Key permitted
  responses by representation and security variants. Keep private responses out by default.

## Task guidance

- Define request/response contracts. Bound requests, upstream calls, queues, and
  connections with timeouts/resource limits. Propagate cancellation; close clients,
  sessions, and background tasks through the application lifecycle.
- Bound retries and timeouts by the caller's deadline. Retry eligible failures
  with backoff and jitter where synchronized retries matter. Make replayable
  mutations idempotent and test duplicate delivery or timeout after commit.
  Acknowledge only once the recoverable effect is durable.
- Enforce cross-write invariants at the shared persistence boundary with suitable
  constraints and concurrency control. Give growing collections bounded pagination
  and stable ordering with a tie-breaker where needed.
- Distinguish UTC instants from local dates/times at storage/API boundaries;
  define precision and ordering rather than relying on driver defaults.
- Preserve freshness, rate-limit, and session-revocation guarantees across replicas.
- Keep liveness and readiness checks purpose-specific. Verify affected latency,
  errors, saturation, and job progress through existing telemetry. Avoid sensitive
  fields and unbounded metric labels.
