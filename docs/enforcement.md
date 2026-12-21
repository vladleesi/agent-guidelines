# Enforcement

Instructions are context, not controls: agents usually follow them, but no agent
guarantees it. Where a tool can check a rule deterministically, configure the tool
and keep the instruction to "run it; do not bypass it". The baseline already
forbids weakening checks, bypassing hooks, and widening the agent's own permissions.

Configure these in the consuming project. The tools named are examples; reuse
what the project already runs.

| Rule area | Module | Deterministic control |
| --- | --- | --- |
| Required baseline | Module selection | The v3 synchronizer validates the first selected module before writing. One-time layouts still need a discovery check. |
| Instruction size and placement | Maintained sync | Use `--check` with `--max-bytes` or `--max-lines` to limit the root and detect drift in managed files. Verify agent reads separately. |
| Update suggestions | Agent workflow | The optional [update checker](design.md#update-suggestions) handles the interval and deduplication. The user approves upgrades. |
| Destructive commands, production access, self-permission changes | `agent-workflow` | Agent permission deny-lists, pre-tool hooks, sandbox and approval modes; agent and MCP config owned by protected paths (for example CODEOWNERS) |
| Force pushes, history rewrites, required checks | `agent-workflow`, `git` | Branch protection or rulesets with required status checks |
| Separate production data | `agent-workflow`, `deployment` | Separate development and production credentials and databases; protected deployment environments |
| Weakened tests and suppressions | `agent-workflow`, `testing` | Code owners for test and lint configuration; CI that fails on new skips or suppressions; coverage or mutation thresholds where the project uses them |
| Secrets in commits | `security` | Secret scanning in pre-commit (for example gitleaks or trufflehog) and on push (for example GitHub push protection) |
| Dependencies and advisories | `security` | Lockfiles, dependency review on pull requests, automated update PRs, registry allowlists or package-firewall tools |
| Workflow permissions, injection, action pinning | `ci` | Workflow linters (for example actionlint and zizmor), OpenSSF Scorecard, organization policy requiring SHA-pinned actions where available |
| Migration locks and applied-migration edits | `backend` | Migration linters (for example squawk for PostgreSQL or strong_migrations for Rails) and migration-tool checksum validation |
| Infrastructure changes | `deployment` | Plan output in pull requests and protected apply jobs |
| Commit message conventions | `git` | commitlint or a commit-msg hook |
| Version syntax and release identity | `release` | Release tooling that parses versions and verifies tags against the checked commit |
| Language hygiene | `python`, `kotlin` | Formatters, linters, and type checkers (for example ruff and mypy or pyright; detekt and ktlint) with warnings as errors where practical |
| Compose and web accessibility | `compose`, `frontend` | Compose lint checks, the Android Accessibility Test Framework, axe or eslint-plugin-jsx-a11y; automated tools find only some barriers |

When adding a rule to a module, check this table first. If a tool can enforce it
reliably, prefer documenting the tool here over adding instruction text.
