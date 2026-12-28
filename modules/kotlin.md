# Kotlin, Android, and Multiplatform

## Core

- Verify dependency and API support for every affected target and source set.
  For each target, compile affected source sets.
- In mobile apps, protect stored keys and tokens with the platform key store.
  Keep them, and data only that device can decrypt, out of backups and device
  transfers.
- Treat intents and deep links from other apps as untrusted at every entry
  point, including delivery to a running screen. Never take the sender's
  identity from the message.

## Task guidance

- Keep platform APIs out of common sources. Use small interfaces or
  `expect`/`actual` only for required platform behavior.
- Apply guidance written for one platform, such as an Android skill or
  document, only in that platform's source sets and modules. Before using it
  in common code, confirm the API in every declared target. Prefer a
  multiplatform migration path where one exists.
- Scope structured concurrency to the work's lifetime. Preserve lifecycle
  cancellation, inject dispatchers and keep blocking I/O off UI and event loops.
- In suspend code, rethrow `CancellationException` even with `runCatching` or
  broad catches. Handle expected recoverable errors, propagate unexpected ones
  and release resources. Define how overlapping requests affect state.
- Expose read-only state. Keep updates atomic and owner-controlled.
- Respect Android lifecycle, permissions and background limits. Save only
  necessary process recreation state. Never retain activities or views in
  longer-lived owners. Fix state loss by saving state, not by opting out of
  activity recreation or locking orientation.
- On Android, request a runtime permission where its feature starts, and prefer
  a system picker that needs none. Check the grant at each use instead of
  caching it. Handle denial without asking again in a loop.
- Add an R8 keep rule only for a failure reproduced in a minified build, scoped
  to the members that need it, with the reason. Never keep whole packages,
  repeat a library's own rules or switch shrinking, optimization or
  obfuscation off globally.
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
