# Kotlin, Android, and Multiplatform

## Core

- Verify dependency/API support for every affected target and source set; compile
  affected source sets. One target's success does not establish others' compatibility.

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
- Declare one top-level class, interface, or object per file and name the
  file after it, so a type is found by its file name. Kotlin's conventions
  allow related declarations together, and this is stricter on purpose. Nest
  the subtypes of a sealed type inside it. A private type that only that file
  uses may stay with it.
- Before upgrading a library, check the Kotlin version that built it. Kotlin does
  not guarantee forward binary compatibility, so a library built by a newer
  compiler can break native targets and raises the standard library version.
- On Android, Java APIs newer than `minSdk`, such as `java.time` below API 26,
  need core library desugaring. Run code that newly reaches them on a `minSdk`
  device.
