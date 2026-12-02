# Versioning and releases

## Core

- Inspect and follow versioning, tag, release, changelog, and publication conventions.
  Introduce/change them or release automation only with user approval; suggest absent
  conventions only with a relevant, briefly explained benefit. Increment versions
  only under existing policy or explicit authorization.
- Keep release work out of ordinary changes: add changelog entries under
  `Unreleased` and change versions only in a dedicated release commit, unless project
  policy explicitly requires per-change versions. Propose `Unreleased` if absent.
- Before publishing, verify project-required checks and artifacts for the intended
  release revision. Verify that the published identifier resolves to that revision.
- Publish only within granted authorization. Preserve published tags, notes, and
  assets; correct via a new release unless explicitly authorized to change history.
  New paid publication services or recurring cost increases require explicit approval.

## Task guidance

- Where SemVer 2.0.0 is adopted, classify the declared public API from `1.0.0`:
  MAJOR for incompatible changes, MINOR for compatible additions/deprecations,
  PATCH for compatible fixes. Reset lower components on MAJOR/MINOR increments;
  `0.y.z` offers no stable API guarantee. Document user-visible changes and migrations.
- Where the project uses SemVer pre-releases, apply the leading-zero restriction
  to numeric pre-release identifiers. Build metadata does not affect precedence.
