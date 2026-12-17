# Backend services

## Core

- Reject invalid inputs at the boundary. Define unknown-field and unknown-enum
  behavior for supported client versions. Return stable protocol errors without
  internal details.
- Preserve supported API and schema contracts. For production migrations, check
  lock and data-volume effects. Verify mixed-version reads and writes when versions
  coexist, restartability when backfilling, and recovery before destructive changes.
- Never edit or delete a migration that may have run in a shared environment; add
  a new one. Use expand/contract steps so each deployed version works with the
  schema before and after it.
- Cache only responses the contract permits in shared caches. Key permitted
  responses by representation and security variants. Keep private responses out by default.

## Task guidance

- Bound requests, upstream calls, queues, and connections with timeouts and
  resource limits. Propagate cancellation; close clients, sessions, and background
  tasks through the application lifecycle.
- Bound retries and timeouts by the caller's deadline, and retry at one layer
  only. Retry eligible failures with backoff and jitter where synchronized retries
  matter. Make replayable mutations idempotent and test duplicate delivery or
  timeout after commit. Acknowledge only once the recoverable effect is durable.
- Enforce cross-write invariants at the shared persistence boundary with suitable
  constraints and concurrency control. Give growing collections bounded pagination
  and stable ordering with a tie-breaker where needed.
- Distinguish UTC instants from local dates/times at storage/API boundaries;
  define precision and ordering rather than relying on driver defaults.
- State every enforced request limit in the API contract in machine-readable
  form: body size, item counts, and text lengths with their unit. Test each
  against the server and its clients. Refuse an oversized body the same way
  whether or not it declares its length.
- Derive runtime memory settings from the container limit. Verify the settings
  that take effect inside a container started with the production limits, since
  launcher and environment options can override each other.
- When state lives in process memory (caches, rate-limit counters, session or
  revocation lists), confirm it still holds with several replicas or use the
  shared store.
- Keep liveness and readiness checks purpose-specific. Make new failure paths
  observable with request context and no sensitive fields; keep metric labels
  bounded. State latency, error, and saturation effects as unmeasured unless
  telemetry shows them.
