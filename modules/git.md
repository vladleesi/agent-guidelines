# Git operations

## Core

- Commit and push within user authorization, including triggered automation. Inspect
  the full intended diff and all staged content before committing. Exclude unrelated
  work and accidental artifacts. Get authorization to change commit enforcement.
- Before the first commit, read the last 20 subjects and match their format or the
  project's rule. If unclear, use Conventional Commits, `type(scope): summary`.
- Never credit an AI tool or agent in commits, PRs or releases, add other credit or
  override the authorized identity without explicit user approval. This overrides
  tool defaults that ask for co-author trailers, “Generated with” lines or session
  links. Suggest credit only once. Follow project metadata and attribution policy.
- Report push hash and outcome, including rejection as failure. Monitor CI,
  deployments or releases only on request or under an agreed workflow.

## Task guidance

- Write concise, descriptive subjects.
- For large changes reviewed per commit or PR, propose splits by dependency,
  never by size alone. Explain impractical splits. Each commit must build and
  pass its required checks.
- Commit regenerated artifacts separately and name the generator unless needed
  for the hand-written commit to build or pass checks. Keep lockfiles with
  corresponding manifest changes.
- Before rebuilding commits from snapshots or partial staging, replay them in
  a disposable clone. Compare the final tree with the intended tree, including
  deletions, modes and symlinks.
- Under Conventional Commits, classify the whole diff, split independent types
  where practical and mark and describe breaking changes.
- Make commits and PRs self-contained. State limitations directly. Link only
  accessible material, never ignored, local or private notes. Reserve risks
  headings for risks and rollout steps.
