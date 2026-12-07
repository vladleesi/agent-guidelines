# agent-guidelines

[![Checks](https://img.shields.io/github/check-suites/vladleesi/agent-guidelines/main?style=for-the-badge&label=checks)](https://github.com/vladleesi/agent-guidelines/actions?query=branch%3Amain) [![Release](https://img.shields.io/github/v/release/vladleesi/agent-guidelines?style=for-the-badge&color=7c3aed)](https://github.com/vladleesi/agent-guidelines/releases/latest) [![MIT](https://img.shields.io/github/license/vladleesi/agent-guidelines?style=for-the-badge&color=0ea5e9)](LICENSE)

Import selected Markdown rules from a verified release. Keep Core rules in
`AGENTS.md` and read local task guidance when needed. Trusted project rules
override shared defaults within the host's instruction hierarchy.

## 🚀 Quick start

Ask the agent working in your project:

```text
Import relevant rules from https://github.com/vladleesi/agent-guidelines
at v2.2.0 as a one-time, self-contained addition to this repository.

1. Inspect instructions and discovery. Select agent-workflow first as the required
   safety baseline, then specialist modules for the repository's work.
   Change only instruction-related files and attribution/license notices. Rewrite
   only locally maintained instructions; preserve global, organization-managed,
   generated, and unrelated instructions unless explicitly authorized. Preserve
   unrelated working-tree changes.

2. Verify the source commit before executing the synchronizer using the verification
   procedure below. Stage with --check in a fresh temporary directory. Retain source
   release, commit, selected modules, and MIT notice. Leave no import-created
   manifest, managed markers, or sync instructions. Keep upstream refresh opt-in.

3. Follow docs/design.md's "Task-based loading" recipe from that release. Keep each
   selected module's Core section in the applicable AGENTS.md; put Task guidance
   in local docs/agent-guidance/<module>.md files with explicit read-before-work
   routes. Preserve project architecture, commands, restrictions, and scope.
   Keep project rules plus routing near 100 lines per loaded file; route narrow
   project rules per "Instruction budget". Use full inline instructions if file
   reads or discovery are unavailable.

4. Preserve imported bullets verbatim by default. Keep every distinct local
   requirement, scope, and exception. When authorized to resolve conflicts by
   editing the imported wording, keep the effective rule once and record the
   local change alongside its source pin.

5. Verify root discovery and task-file reads for agents used here, including work
   started in subdirectories. Check routing for cross-cutting tasks and indirect
   release/deployment effects. Add adapters only as needed; no eager task imports.

6. Compare retained imports with pinned source; check for lost local requirements,
   missing routes/files, and duplicate rules. Run git diff --check and the release's
   scripts/sync.py --target . --measure --max-lines <imported Core lines + 100>.
   Report imported Core, project rules + routing, and task-file lines, overrides,
   removed duplicates, conflicts, and discovery checks/limits.
```

Review the instructions, discovery files, and notices. Commit them within project
and user authorization. Imported guidance is self-contained. See
[integration details](docs/design.md#integration-workflows) and the optional
maintained workflow below.

## 🧩 Pick your modules

`agent-workflow` is the required baseline. It owns the shared safeguards:
untrusted input, user work, scope, authorization, secrets, check integrity, and
honest reporting. Other modules add domain rules and assume it.

| Module | Covers |
| --- | --- |
| [agent-workflow](modules/agent-workflow.md) | Required baseline: authority, user work, scope, approvals, checks, reporting |
| [general](modules/general.md) | Conventions, decisions, contracts, error handling, docs and project prose |
| [product](modules/product.md) | Roadmap and milestone checks, design and creative briefs |
| [testing](modules/testing.md) | Focused checks and behavioral tests |
| [security](modules/security.md) | Trust boundaries, secrets, privacy, dependencies, third-party rights |
| [git](modules/git.md) | Commit conventions and size, pushes, authorization, history safety |
| [ci](modules/ci.md) | Checks, failure investigation, workflow security and costs |
| [release](modules/release.md) | Versioning, changelogs, tags, publication safeguards |
| [deployment](modules/deployment.md) | Hosting, infrastructure, rollback, cloud costs |
| [kotlin](modules/kotlin.md) | Kotlin, coroutines, Android, Multiplatform |
| [compose](modules/compose.md) | State, effects, lifecycle, adaptive UI, screenshot tests, rendering performance |
| [backend](modules/backend.md) | APIs, persistence, concurrency, operations |
| [python](modules/python.md) | Types, resources, async, tooling |
| [frontend](modules/frontend.md) | Browser UI, accessibility, production assets |

**Kotlin/Compose app:** `agent-workflow general product kotlin compose testing security git ci release`

**Python service:** `agent-workflow general python backend testing security git ci release deployment`

For website delivery, add `git ci deployment`. A Git-only import uses
`agent-workflow git`. v2.0.0 removed the deprecated `delivery` module; see
[migrating to v2](docs/design.md#migrating-to-v2). Back the rules with tools where
possible: see [enforcement](docs/enforcement.md).

Selection chooses coverage; placement determines context. The one-time workflow
uses [task-based loading](docs/design.md#task-based-loading). Nested `AGENTS.md`
files are an alternative for stable directory scopes, not operation-based routing.
Keep small selections such as `git` inline; avoid repeating parent rules.

See [compatibility](docs/compatibility.md) for agent discovery, Claude adapters,
and Copilot interface limitations.

## Optional Agent Skills

- [deliver-change](skills/deliver-change/SKILL.md) turns a request into testable
  outcomes, resolves material questions together, and implements and verifies the change.
- [verify-change](skills/verify-change/SKILL.md) chooses and runs checks for a specific change.
- [ship-release](skills/ship-release/SKILL.md) prepares a candidate, ships an authorized
  release through the project's process, or resumes publication verification.

Copy the desired skill's directory from `skills/` in the verified checkout into
the project skill location recognized by your agent. Retain the [MIT notice](LICENSE).
Module imports and maintained synchronization are independent of skill installation.

For projects that want an Architect, an Implementer and an independent Reviewer
on every change, [install and enable team delivery](docs/compatibility.md#install-team-delivery)
in Codex, Claude Code or both.

## 🔄 Optional maintained synchronization

Choose this workflow to retain a generated section for deliberate future updates.
Synchronization requires Git and Python 3.11 or later.
It includes **all selected rules inline**; section headings do not defer loading.

### Verify the source commit

Before installing skills or executing the synchronizer, obtain the expected
**full commit SHA** for the release from a trusted source, such as a reviewed
commit or a verified
[immutable release attestation](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity).
Set it as `guidelines_commit`. From your project's root, run these commands to
verify the checkout:

```sh
guidelines_ref=v2.2.0
guidelines_dir=$(mktemp -d "${TMPDIR:-/tmp}/agent-guidelines-$guidelines_ref.XXXXXX") &&
  git clone --branch "$guidelines_ref" --depth 1 \
    https://github.com/vladleesi/agent-guidelines.git "$guidelines_dir" &&
  test "$(git -C "$guidelines_dir" rev-parse HEAD)" = "${guidelines_commit:?Set the verified full release SHA}" &&
  test "$(git -C "$guidelines_dir" rev-parse "refs/tags/$guidelines_ref^{commit}")" = "$guidelines_commit"
```

Continue after the checkout and both SHA checks succeed. For maintained synchronization
run the following in the same shell:

```sh
test "$(git -C "$guidelines_dir" rev-parse HEAD)" = "${guidelines_commit:?Set the verified full release SHA}" &&
  test "$(git -C "$guidelines_dir" rev-parse "refs/tags/$guidelines_ref^{commit}")" = "$guidelines_commit" &&
  python3 "$guidelines_dir/scripts/sync.py" --target . --ref "$guidelines_ref" \
    --modules agent-workflow general frontend testing security git ci deployment
```

Keep project-specific rules outside the generated markers and retain the upstream
[MIT notice](LICENSE) with the imported text. Commit `AGENTS.md`, the notice,
and `.agent-guidelines.json` within project and user authorization.

To update a maintained integration, clone the desired release and run its
synchronizer with `--target /path/to/project --ref vX.Y.Z`. It reuses the saved
module selection; `--modules ...` replaces it. Review and commit the generated diff.

Add `--check` to detect drift offline without writing. Each run reports
`AGENTS.md` lines; `--max-lines N` fails above that limit. A saved tag/commit pin
rejects movement of that tag. For interrupted writes, see
[sync recovery](docs/design.md#maintained-synchronization).

## Maintain & release

Run `python3 -m unittest discover -s tests -v` and `git diff --check`.
A push to `main` that introduces a higher first [changelog](CHANGELOG.md) version
publishes from its checked tip after both test jobs pass. Retry publication by
rerunning the **original push run**. See [release protections](docs/design.md#release-publication)
for repository settings and recovery.

Repository-only instructions live in [AGENTS.md](AGENTS.md); [design notes](docs/design.md)
explain the sources and tradeoffs. Include the [MIT notice](LICENSE) when
redistributing these guidelines, separately from your own project's license.
