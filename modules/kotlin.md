# Kotlin, Android, and Multiplatform

## Core

- Verify dependency and API support for every affected target and source set.
  For each target, compile affected source sets.

## Task guidance

- Keep platform APIs out of common source sets. Use small interfaces or
  `expect`/`actual` only when shared code needs platform behavior.
- Own structured concurrency for the work's lifetime; keep blocking I/O off UI/event
  loops and inject dispatchers for substitution. Never bypass lifecycle cancellation
  with unowned scopes.
- In suspend code, do not let `runCatching` or broad `catch` blocks swallow
  `CancellationException`; rethrow it. Catch expected recoverable exceptions,
  propagate unexpected failures, release resources, and define overlapping
  requests' effects on state.
- Expose read-only state with owner-controlled, atomic updates.
- Respect Android lifecycle, process recreation, permissions, and background limits.
  Persist only necessary recreation state; never retain activities/views in longer-lived owners.
- Reuse Gradle wrapper, catalog, and conventions; align plugin, Kotlin, runtime, SDK,
  and compiler compatibility. Scope experimental opt-ins narrowly; verify migrations
  on supported targets.
- Test portable behavior in common tests and platform contracts in platform tests.
- Declare one top-level class, interface, or object per file. Name the file
  after that type. Nest the subtypes of a sealed type inside it. A private type
  used only in that file may stay alongside the main type.
- Write each condition so it reads in one pass. Negate with `!`, not with
  `.not()` at the end of a call chain, and give a compound, null-chained, or
  multi-line condition a named `val` before the `if` or `when`.
- Before upgrading a library, check which Kotlin compiler version built it.
- On Android, use core library desugaring for Java APIs newer than `minSdk`.
  Run any code path that newly reaches those APIs on a `minSdk` device.
