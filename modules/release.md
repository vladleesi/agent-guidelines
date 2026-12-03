# Versioning and releases

## Core

- Inspect and follow versioning, tag, release, changelog, and publication
  conventions. Change them or release automation only with user approval, and
  increment versions only under existing policy or explicit authorization.
- Add changelog entries the way the project's release process expects: an
  `Unreleased` section, fragment files, or none when a tool generates the
  changelog from commits. Change versions only as that process requires.
- Before publishing, verify required checks and artifacts for the release
  revision, and verify that the published identifier resolves to it.
- Publish only within granted authorization. Preserve published tags, notes, and
  assets; correct via a new release unless explicitly authorized to change history.

## Task guidance

- Where SemVer 2.0.0 is adopted, classify the declared public API from `1.0.0`:
  MAJOR for incompatible changes, MINOR for compatible additions/deprecations,
  PATCH for compatible fixes. Reset lower components on MAJOR/MINOR increments;
  `0.y.z` offers no stable API guarantee. Document user-visible changes and migrations.
