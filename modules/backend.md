# Backend services

## Core

- Reject invalid inputs at entry. Define unknown-field and unknown-enum handling
  for supported clients. Return stable protocol errors without internal details.
- Preserve API and schema contracts. Check production migration locks and data
  volume. Verify mixed-version reads and writes during coexistence, restartable
  backfills and recovery before destructive changes.
- Never edit or delete a migration possibly applied in a shared environment.
  Add one. Expand then contract so deployments work across schema transitions.
- Share only contract-approved cache entries keyed by representation and
  security variants. Keep private responses out by default.

## Task guidance

- Set timeouts and resource limits for requests, upstream calls, queues and
  connections. Propagate cancellation. Close clients, sessions and background
  tasks on shutdown.
- Fit timeouts and retries within caller deadlines. Retry eligible failures
  at one layer with backoff and jitter where synchronization matters. Make
  replayable mutations idempotent. Test duplicate delivery or timeout after
  commit. Acknowledge only durable, recoverable effects.
- Enforce cross-write invariants with shared storage constraints and concurrency
  controls. Paginate growing collections with bounded pages and stable ordering
  including tie-breakers as needed.
- Distinguish UTC instants from local dates and times in APIs and storage.
  Specify precision and ordering explicitly.
- Publish all enforced limits and units in machine-readable API contracts,
  including body size, item count and text length. Test limits on server and
  clients. Reject oversized bodies consistently with or without declared length.
- For containers, derive runtime memory settings from the container limit.
  Verify effective values inside a container running with production limits.
- Verify in-memory state works across replicas or use shared storage.
- Separate liveness from readiness. Expose new failure paths with request
  context, bounded metric labels and no sensitive fields. Report latency,
  error and saturation effects as unmeasured without telemetry.
