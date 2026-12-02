# Git operations

## Core

- Commit and push only within user authorization. Account for automation triggered
  by the push. Before committing, run applicable project-required checks and inspect
  the working tree, full intended diff, and all staged content. Exclude unrelated/
  accidental edits and unintended generated output; keep each commit focused on
  one logical change and follow commit conventions.
- Use the authorized Git identity and project-required metadata. Get explicit
  approval before overriding identity or adding optional attribution.
- After an authorized push, report the locally known commit hash and result.
  Treat rejected pushes as failures. Stop push-only tasks; fetch remote refs or
  monitor CI, deployments, releases, or promotions only on request or under an
  agreed workflow.
- Preserve staged, unstaged, and untracked user work. Get explicit permission
  before overwriting it, force-pushing, rewriting published history, or bypassing
  branch protection.

## Task guidance

- Use a concise, descriptive subject in the repository's adopted style. Consult
  local instructions, tooling, or relevant history when the style is unclear.
  Changes to commit enforcement or release automation require authorization.
- Represent types and breaking-change status accurately. For incompatible changes
  under Conventional Commits, put `!` immediately before `:` (e.g., `feat(api)!:`)
  or add a `BREAKING CHANGE: <description>` footer separated by a blank line;
  either or both may be used. Describe the incompatibility.
