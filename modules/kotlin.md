# Kotlin, Android, and Multiplatform

## Core

- Verify dependency and API support for every affected target and source set.
  For each target, compile affected source sets.

## Task guidance

- Keep platform APIs out of common sources. Use small interfaces or
  `expect`/`actual` only for required platform behavior.
- Scope structured concurrency to the work's lifetime. Preserve lifecycle
  cancellation, inject dispatchers and keep blocking I/O off UI and event loops.
- In suspend code, rethrow `CancellationException` even with `runCatching` or
  broad catches. Handle expected recoverable errors, propagate unexpected ones
  and release resources. Define how overlapping requests affect state.
- Expose read-only state. Keep updates atomic and owner-controlled.
- Respect Android lifecycle, permissions and background limits. Save only
  necessary process recreation state. Never retain activities or views in
  longer-lived owners.
- Reuse Gradle wrapper, catalog and conventions. Align plugins, Kotlin, runtime,
  SDK and compiler. Check library compiler versions before upgrades. Limit opt-ins
  and verify migrations on supported targets.
- Test portable behavior in common tests and platform contracts in platform tests.
- Name each file after its single top-level class, interface or object. Nest
  sealed subtypes inside their parent. Private types used only in that file
  may stay alongside the main type.
- Negate with `!` instead of a trailing `.not()`. Give compound, null-chained
  or multi-line conditions a named `val` before the `if` or `when`.
- When every branch of a `when` tests the same value, make it the subject:
  `when (stage)`, not `when { stage == … }`. Over a sealed type or enum, list
  the cases instead of `else` when a new one needs its own decision.
- Keep a call's only argument, or a short condition, on the same line when it
  fits: `.size(touchTarget)`, not three lines and a trailing comma.
- On Android, use core library desugaring for Java APIs newer than `minSdk`.
  Exercise newly affected paths on a `minSdk` device.
