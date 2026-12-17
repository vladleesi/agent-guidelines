# Git operations

## Core

- Commit and push within user authorization, including triggered automation.
  Before committing, inspect the full intended diff and all staged content.
  Exclude unrelated work and accidental artifacts. Keep each commit coherent.
  Get authorization for changes to commit enforcement.
- Use the authorized Git identity, project-required metadata, and the project's
  attribution policy; get explicit approval before overriding identity or adding
  attribution the project does not require.
- After an authorized push, report the commit hash and result; a rejected push is
  a failure. Monitor CI, deployments, or releases afterward only on request or
  under an agreed workflow.

## Task guidance

- Use a concise, descriptive subject in the repository's adopted style. Consult
  local instructions, tooling, or relevant history when the style is unclear.
- If a change is large and the project reviews commits or pull requests
  individually, propose splitting it along dependency boundaries. Every commit
  must build and pass the checks the project runs per commit. Do not split one
  logical change only to meet a size target; report when a split is impractical.
- Commit regenerated artifacts (profiles, snapshot baselines, generated code) apart
  from hand-written changes and name the generator, unless the hand-written commit
  needs them to build or pass checks. Keep a lockfile with the manifest change
  that requires it.
- When commits are rebuilt from saved states or partial staging, first replay
  them in a disposable clone and compare its final tree with the intended tree,
  including deletions, modes, and symbolic links.
- Under Conventional Commits, classify the whole diff. Split independent types
  where practical and mark and describe incompatible changes.
