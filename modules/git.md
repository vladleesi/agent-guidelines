# Git operations

## Core

- Commit and push only within user authorization, and account for automation the
  push triggers, such as releases or deployments. Before committing, inspect the
  working tree, full intended diff, and all staged content. Exclude unrelated or
  accidental edits and unintended generated output; keep each commit to one
  logical change and follow commit conventions.
- Use the authorized Git identity, project-required metadata, and the project's
  attribution policy; get explicit approval before overriding identity or adding
  attribution the project does not require.
- After an authorized push, report the commit hash and result; a rejected push is
  a failure. Monitor CI, deployments, or releases afterward only on request or
  under an agreed workflow.

## Task guidance

- Use a concise, descriptive subject in the repository's adopted style. Consult
  local instructions, tooling, or relevant history when the style is unclear.
  Changes to commit enforcement or release automation require authorization.
- If a change is large and the project reviews commits or pull requests
  individually, propose splitting it along dependency boundaries. Every commit
  must build and pass the checks the project runs per commit. Do not split one
  logical change only to meet a size target; report when a split is impractical.
- Commit regenerated artifacts (profiles, snapshot baselines, generated code) apart
  from hand-written changes and name the generator, unless the hand-written commit
  needs them to build or pass checks. Keep a lockfile with the manifest change
  that requires it.
- Under Conventional Commits, choose the type from the whole diff and prefer
  splitting commits that need more than one type. Mark incompatible changes with
  `!` immediately before `:` (e.g., `feat(api)!:`) or a `BREAKING CHANGE:` footer
  separated by a blank line; either or both may be used. Describe the
  incompatibility.
