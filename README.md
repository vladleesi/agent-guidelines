# agent-guidelines

[![Checks](https://img.shields.io/github/check-suites/vladleesi/agent-guidelines/main?style=for-the-badge&label=checks)](https://github.com/vladleesi/agent-guidelines/actions?query=branch%3Amain) [![Release](https://img.shields.io/github/v/release/vladleesi/agent-guidelines?style=for-the-badge&color=7c3aed)](https://github.com/vladleesi/agent-guidelines/releases/latest) [![MIT](https://img.shields.io/github/license/vladleesi/agent-guidelines?style=for-the-badge&color=0ea5e9)](LICENSE)

Reusable instructions for coding agents working in your repository. Start with
`agent-workflow` to protect user work, set approval boundaries, and require
evidence for completed checks. Add modules for the work your project actually does.
Your project’s trusted instructions take precedence over these shared defaults.

## Quick start

**For a one-time import**, paste the prompt below into your project’s coding agent.
The rules stay in your repository. You decide whether to accept
[update suggestions](docs/design.md#update-suggestions).
Use the README from the [latest published release](https://github.com/vladleesi/agent-guidelines/releases/latest).

```text
Import relevant modules from https://github.com/vladleesi/agent-guidelines
at v4.16.0 into this project as a one-time import.

Follow “Verify the source commit” in the upstream README. Verify the tag and
checkout against a trusted full commit SHA before running upstream code or editing this project.

Follow “Integration workflows” in the verified checkout’s docs/design.md.
Select agent-workflow first. Generate the selection in an empty temporary target
and run --check there. Preserve local instructions, their scope, and user work.

Keep Core in the applicable AGENTS.md. Route task guidance where you can verify
agents read it before use. Otherwise keep it inline. Preserve imported wording
unless an adaptation is authorized. Record the source, tag, SHA, selection and
MIT notice. Leave staging files in the temporary target.

Compare the import with the pin. Check discovery from root and nested directories,
measure the layout per the recipe, and run git diff --check. Report the selection,
overrides, conflicts and any checks you could not verify. Name the external
skills from docs/external-skills.md that fit this project. Install none unasked.
Offer the commit check from docs/enforcement.md and add it only if I agree.
```

## Choose modules

**Start with `agent-workflow` in v3 and later.** For Git guidance alone, use
`agent-workflow git`.

| When the work involves | Modules |
| --- | --- |
| Shared safeguards and verification claims | [agent-workflow](modules/agent-workflow.md) |
| Project decisions, prose, priorities, or behavioral tests | [general](modules/general.md), [product](modules/product.md), [testing](modules/testing.md) |
| Trust boundaries, secrets, or dependencies | [security](modules/security.md) |
| Web UI, services, or Python | [frontend](modules/frontend.md), [backend](modules/backend.md), [python](modules/python.md) |
| Kotlin, Android, or Compose UI | [kotlin](modules/kotlin.md), [compose](modules/compose.md) |
| Commits, CI, publication, or infrastructure | [git](modules/git.md), [ci](modules/ci.md), [release](modules/release.md), [deployment](modules/deployment.md) |

<details>
<summary>Example selections by project</summary>

**Kotlin/Compose app:** `agent-workflow general product kotlin compose testing security git ci release`

**Python service:** `agent-workflow general python backend testing security git ci release deployment`

</details>

For older module selections, see [migrating to v3](docs/design.md#migrating-to-v3).
For agent-specific discovery, see [compatibility](docs/compatibility.md).

## Optional workflows

- [deliver-change](skills/deliver-change/SKILL.md) implements a change against agreed criteria.
- [verify-change](skills/verify-change/SKILL.md) checks those criteria and reports evidence gaps.
- [ship-release](skills/ship-release/SKILL.md) writes the changelog for users
  and prepares, publishes or resumes an authorized release.

[External skills](docs/external-skills.md) installs evaluated vendor skills
for Android, Kotlin Multiplatform, web, containers, cloud and monitoring at
pinned commits, for Codex and Claude Code together, and lists the MCP servers
worth adding.

[Team delivery](docs/compatibility.md#install-team-delivery) shares the first two
skills between Codex and Claude Code, with separate Architect, Implementer and
Reviewer profiles. [Upgrade from 3.5.0](docs/compatibility.md#upgrade-team-skills-from-v3)
or [install standalone skills](docs/compatibility.md#install-standalone-skills).
Verify the source and retain the [MIT notice](LICENSE).

**Review in the browser:** install [difficode](https://github.com/vladleesi/difficode)
and agents that follow these guidelines hand you finished changes as a link,
then act on your comments. [How it works](docs/design.md#browser-review).

## Verify the source commit

Before running upstream scripts or installing skills, set `guidelines_commit` to
the **expected full commit SHA** from a trusted reviewed commit or a
[verified release attestation](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity).
From the root of your project, verify that both the checkout and tag resolve to it.

```sh
guidelines_ref=v4.16.0
guidelines_dir=$(mktemp -d "${TMPDIR:-/tmp}/agent-guidelines-$guidelines_ref.XXXXXX") &&
  git clone --branch "$guidelines_ref" --depth 1 \
    https://github.com/vladleesi/agent-guidelines.git "$guidelines_dir" &&
  test "$(git -C "$guidelines_dir" rev-parse HEAD)" = "${guidelines_commit:?Set the verified full release SHA}" &&
  test "$(git -C "$guidelines_dir" rev-parse "refs/tags/$guidelines_ref^{commit}")" = "$guidelines_commit"
```

## Maintained synchronization

Use sync to refresh instructions from a pinned release. You need Git and
Python 3.11 or later. After verifying the checkout above, run this example in
the same shell and adjust the module selection for your project.

```sh
test "$(git -C "$guidelines_dir" rev-parse HEAD)" = "${guidelines_commit:?Set the verified full release SHA}" &&
  test "$(git -C "$guidelines_dir" rev-parse "refs/tags/$guidelines_ref^{commit}")" = "$guidelines_commit" &&
  python3 "$guidelines_dir/scripts/sync.py" --target . --ref "$guidelines_ref" \
    --modules agent-workflow general frontend testing security git ci deployment
```

New syncs load all selected rules inline by default. For smaller initial
instructions, add [`--layout routed`](docs/design.md#maintained-synchronization)
after verifying that your agent reads local task files before work.

Keep local rules outside managed markers. Retain `AGENTS.md`, any generated
task files, `.agent-guidelines.json` and the upstream MIT notice. Review the
diff before committing. To update, verify the new release and run its
synchronizer with the new ref. Omit `--modules` and `--layout` to reuse both.

Use `--check` for a read-only drift check. See [sync and recovery](docs/design.md#maintained-synchronization)
for interrupted writes and [release protections](docs/design.md#release-publication)
for the maintainer workflow.
