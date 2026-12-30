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
| External skills, plugins and MCP servers | `agent-workflow` | The [skill installer](external-skills.md#install-selected-skills) accepts full commits only and records a hash per skill, and its `--check` fails on any difference. Commit the skill folders so review shows every change. Keep host auto-update off, commit the tool's opt-out file, and allow only the pinned command in permission rules. |
| Destructive commands, production access, self-permission changes | `agent-workflow` | Agent permission deny-lists, pre-tool hooks, sandbox and approval modes; agent and MCP config owned by protected paths (for example CODEOWNERS) |
| Force pushes, history rewrites, required checks | `agent-workflow`, `git` | Branch protection or rulesets with required status checks |
| Separate production data | `agent-workflow`, `deployment` | Separate development and production credentials and databases; protected deployment environments |
| Weakened tests and suppressions | `agent-workflow`, `testing` | Code owners for test and lint configuration; CI that fails on new skips or suppressions; coverage or mutation thresholds where the project uses them |
| Secrets in commits | `security` | Secret scanning in pre-commit (for example gitleaks or trufflehog) and on push (for example GitHub push protection) |
| Dependencies and advisories | `security` | Lockfiles, dependency review on pull requests, automated update PRs, registry allowlists or package-firewall tools |
| Workflow permissions, injection, action pinning | `ci` | Workflow linters (for example actionlint and zizmor), OpenSSF Scorecard, organization policy requiring SHA-pinned actions where available |
| Migration locks and applied-migration edits | `backend` | Migration linters (for example squawk for PostgreSQL or strong_migrations for Rails) and migration-tool checksum validation |
| Infrastructure changes | `deployment` | Plan output in pull requests and protected apply jobs |
| Commit message conventions, credit to AI tools | `git` | The [commit check](#commit-check) as a commit-msg hook and in CI, or commitlint for the format alone |
| Version syntax and release identity | `release` | Release tooling that parses versions and verifies tags against the checked commit |
| Unused code and constant conditions | `general` | Compiler warnings as errors, linter rules (for example detekt `UnusedParameter` and `UnusedPrivateMember`) and IDE inspections run in CI (for example Qodana) |
| Generated data drift | `security` | The generator's `--check` mode in CI, with the source pinned by hash |
| Language hygiene | `python`, `kotlin` | Formatters, linters, and type checkers (for example ruff, with `SIM115` for unclosed files and preview rule `PLW1514` for text encodings, and mypy or pyright; detekt and ktlint) with warnings as errors where practical |
| Exported Android components | `security` | Android Lint (for example `ExportedReceiver`, `ExportedService` and `ExportedContentProvider`) with warnings as errors where practical |
| Compose and web accessibility | `compose`, `frontend` | Compose lint checks, the Android Accessibility Test Framework, axe or eslint-plugin-jsx-a11y; automated tools find only some barriers |

### Commit check

Agents' built-in instructions can ask them to credit themselves in commits, and
an agent can skip a rule it has read.
[`check-commits.py`](../scripts/check-commits.py) fails when a subject is not
`type(scope): summary` or when a commit credits an AI tool with a co-author
trailer, a “Generated with” line or a session link. It needs Git and Python 3.11
or later and nothing else. Human co-authors pass.

From a [verified checkout](../README.md#verify-the-source-commit), run this in
your project root. It copies the script and adds a local hook, and stops if you
already have a commit-msg hook. In that case add the `python3` line to yours.
If `core.hooksPath` points to a folder shared by several repositories, use CI
alone, because the hook would run in all of them.

```sh
hook=$(git rev-parse --git-path hooks)/commit-msg
test ! -e "$hook" && mkdir -p scripts "$(dirname "$hook")" &&
  cp "$guidelines_dir/scripts/check-commits.py" scripts/ &&
  printf '#!/bin/sh\nexec python3 scripts/check-commits.py "$1"\n' > "$hook" &&
  chmod +x "$hook"
```

Git does not copy hooks to other clones, and `--no-verify` skips them, so run
the check in CI too. This GitHub Actions step covers the commits of a push or
pull request and the pull request's title and description. The checkout needs
`fetch-depth: 0`.

```yaml
- run: python3 scripts/check-commits.py --github
```

- On a new branch or after a force push, there is no earlier commit to compare
  with, so a push run checks the last commit only.
- GitHub does not rerun the check when someone edits the description, unless
  the workflow lists the `edited` type for `pull_request`.
- Elsewhere, pass the commits: `--range origin/main..HEAD`.
- For another format, pass a pattern for the whole subject, such as
  `--subject '[A-Z]+-[0-9]+ .+'`, in both the hook and CI.
- The check knows the common tools. It can miss a new one, or wording of the
  agent's own.

Claude Code can also leave the lines out at the source. Its
[attribution settings](https://code.claude.com/docs/en/settings-reference#attribution)
go in the project's `.claude/settings.json`:

```json
{ "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
```

### Linter rules for task guidance

These rules enforce a Task guidance bullet, or part of one, so a project that
already runs the tool can enable the rule and keep no local rule repeating
that part. Modules never name a tool: a project without one follows the bullet
itself. Each rule was checked in the release named here: detekt 1.23.8,
compose-rules 0.4.28, Biome 2.6.10, and ruff 0.17.8 (`ruff rule`). Coverage
starts with `Full`, or with `Partial:` and what the rule leaves unchecked.
[`tests/test_enforcement.py`](../tests/test_enforcement.py) checks that each
quoted bullet is in its module and that no module names a tool listed here.

| Module | Bullet | Tool | Rule | Coverage |
| --- | --- | --- | --- | --- |
| `kotlin` | "inject dispatchers" | detekt | `InjectDispatcher` | Partial: needs type resolution, so it checks only code analyzed in a JVM or Android compilation. That includes common Kotlin Multiplatform code compiled for Android, as with a type-resolved Android task, and not other platforms' source sets. It flags only `IO`, `Default` and `Unconfined` by default, so `Dispatchers.Main` passes, and a dispatcher used as a parameter's default passes. |
| `kotlin` | "rethrow `CancellationException`" | detekt | `SuspendFunSwallowedCancellation` | Partial: needs type resolution and finds only `runCatching`. |
| `kotlin` | "Name each file after its single top-level class, interface or object" | detekt | `MatchingDeclarationName` | Partial: checks the name only. |
| `kotlin` | "Give compound, null-chained or multi-line conditions a named `val`" | detekt | `ComplexCondition` | Partial: counts conditions. |
| `compose` | "prefer `Modifier.Node` over `Modifier.composed`" | compose-rules | `ModifierComposed` | Partial: flags a factory whose body is a `composed` call, and one inside a branch passes. |
| `compose` | "Pass reusable components values and callbacks instead of screen dependencies" | compose-rules | `ViewModelForwarding`, `ViewModelInjection` | Partial: view models only. |
| `python` | "Catch specific exceptions where possible, chain causes" | ruff | `BLE001`, `B904` | Partial: `BLE001` allows handlers that re-raise or log, and cancellation and termination signals are not checked. |
| `frontend` | "Define components at module scope" | Biome | `noComponentHookFactories`, `noNestedComponentDefinitions` | Full for React: the first is recommended once `package.json` lists React, and the second is opt-in. |
| `general` | "Leave no new compiler, linter or IDE warnings in changed code" | detekt | `UnusedParameter`, `UnusedPrivateProperty` | Partial: the rules find unused parameters and properties, and leave always-true conditions and other compiler or IDE warnings unchecked. Compiler warnings as errors cover the compiler's own, and IDE-only inspections need an inspection run. |

A rule that cannot see part of the code, such as an unused-parameter rule and
parameters read inside an embedded-language string, is excluded by path for
that rule only.

When adding a rule to a module, check this table first. If a tool can enforce it
reliably, prefer documenting the tool here over adding instruction text.
