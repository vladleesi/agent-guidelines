# Versioning and releases

## Core

- Inspect and follow versioning, tag, release, changelog, and publication
  conventions. Get user approval to change conventions or release automation.
- Add changelog entries the way the project's release process expects: an
  `Unreleased` section, fragment files, or none when a tool generates the
  changelog from commits. Increment versions only under existing policy or
  explicit authorization.
- Before publishing, verify required checks and artifacts for the release
  revision, and verify that the published identifier resolves to it.
- Publish only within granted authorization. Preserve published tags, notes, and
  assets; correct via a new release unless explicitly authorized to change history.

## Task guidance

- Where SemVer 2.0.0 is adopted, classify the declared public API from `1.0.0`:
  MAJOR for incompatibility, MINOR for compatible additions or deprecations,
  PATCH for compatible fixes. Document user-visible changes and migrations.
