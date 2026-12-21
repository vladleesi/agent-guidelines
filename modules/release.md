# Versioning and releases

## Core

- Inspect and follow version, tag, changelog and publication conventions.
  Require user approval to change conventions or release automation.
- Update notes as the release process expects. Skip manual entries for changelogs
  generated from commits. Bump versions only by policy or explicit authorization.
- Before publishing, verify checks and artifacts for the release revision.
  Verify the published identifier resolves to it after publication.
- Publish only within granted authorization. Preserve published tags, notes
  and assets. Correct via new releases unless explicitly authorized to edit history.

## Task guidance

- Under SemVer 2.0.0 from `1.0.0`, classify public API changes as MAJOR for
  incompatibility, MINOR for compatible additions or deprecations, PATCH for
  compatible fixes. Document user-visible changes and migrations.
