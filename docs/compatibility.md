# Instruction discovery

Discovery describes how guidance reaches an agent. Enforce permissions and
secrets isolation through the execution environment. The discovery matrix was
reviewed on 2026-12-02, with Codex and Claude Code revisited on 2026-12-07.
Verify the deployed version and settings.

| Agent/interface | Automatic discovery and scope | Referenced task guidance |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | Builds the Git-root-to-working-directory chain at session start; without a project root, checks only the working directory. At each level, `AGENTS.override.md` precedes `AGENTS.md`, then configured fallbacks. | Ordinary Markdown links do not extend that chain. Explicitly read relevant task files and deeper instructions before work there, even when starting at root. |
| [Claude Code](https://code.claude.com/docs/en/memory#agentsmd) | Since v2.1.277, follows its Project instructions setting. By default it reads ancestor/current `AGENTS.md` and `.claude/AGENTS.md` if no project Claude instruction file takes priority. Nested discovery can depend on a Read-tool access. Check `/memory` on versions that list direct AGENTS loads. | `@path` imports expand eagerly. Use explicit reads for deferred guidance. |
| [Cursor Agent](https://prod.cursor.com/docs/release-notes) | Vendor release notes confirm nested AGENTS loading on edits and file creation. Verify discovery, scope, and timing in the deployed interface, especially in multi-root and cloud workflows. | Use explicit task routes and verify reads before affected actions. |
| [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) | Combines applicable instruction files. Inspect the discovered files with `/instructions` and resolve precedence conflicts locally. | The CLI supports eager `@relative-path` imports. Use explicit local reads for deferred, portable guidance. |
| [Copilot in VS Code](https://code.visualstudio.com/docs/agent-customization/custom-instructions) | Instruction types and combination behavior depend on the selected harness. Check the current harness's diagnostics. | Verify actual reads for the selected harness. |

For other Copilot surfaces, check the [support matrix](https://docs.github.com/en/copilot/reference/custom-instructions-support).
GitHub.com Chat and some IDE/review interfaces use `.github/copilot-instructions.md`
without native AGENTS support. Attach the complete applicable instructions if the
interface supports file context, or use a supported agent. A pointer file cannot
guarantee loading without file-reading tools; no duplicate rule collection is supplied.

The optional [Claude adapter](../adapters/CLAUDE.md) contains only `@AGENTS.md`.
Copy to a new sibling `CLAUDE.md` or append without overwriting customizations when
native AGENTS loading is unavailable or existing Claude instructions supersede it.
Add nested sibling adapters only where required. Current Claude deduplicates imported
AGENTS. Keep task paths as ordinary paths, not eager imports. Cursor discovers
AGENTS without this adapter.

## Limits and verification

Codex defaults to **32 KiB of discovered project instructions** via
`project_doc_max_bytes`; nested files in the discovered chain share that budget.
Files explicitly read later still consume model context, although they are not part
of that discovery budget. Leave room for project rules and other instruction sources.

Claude's recommendation to keep CLAUDE files under 200 lines is not a universal
hard limit. Its current documentation specifies a 4 MiB skip threshold and separate
character limits for on-demand files; these are different from auto-memory limits.
Cursor and Copilot's linked guidance establishes no shared 32 KiB project budget.
Use the actual interface's limits and diagnostics, not an agent-independent size cap.
The [instruction budget](design.md#instruction-budget) is a recommended target for
project rules and routing that the import report shows, not a limit.

For the [one-time layout](design.md#task-based-loading), confirm root discovery and
observe explicit reads before a representative code, CI, release, and infrastructure
task. Repeat from a nested working directory and after context reset. Verify every
route resolves relative to its owning AGENTS, every task section has a route, and
critical rules are already in root context. Existing project decisions/overrides
must remain discoverable too. If that cannot be established, keep the applicable
guidance inline. A plain link, model assertion, or successful sync check alone is
not evidence of a file read.

In the v3 audit, Codex CLI 0.174.0 `debug prompt-input` included root guidance
from root and both instruction files from a nested directory. The skill body and
the contents of an ordinary referenced task file were absent. Since 0.176.0,
Codex [lists skills by name only](https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli),
confirmed on 0.179.0. Mention `$ship-release` for changelog work there, or set
`omit_skill_descriptions = false` under `[features]`. This probe measures
prompt construction. Autonomous reads and adherence require task runs. The
discovery table for other hosts describes documented behavior.
Regression fixtures also verify exact rule coverage and route/file correspondence.

Global settings, overrides, organization policies, disabled instructions, and
context truncation can change these results. Restart/refresh sessions as required.
Read deferred guidance again after it leaves context; no agent guarantees compliance.

## Install team delivery

With Git and Python 3.11+, [verify the checkout](../README.md#verify-the-source-commit).
From your project root, preview the changes, then rerun without `--dry-run`
to apply them.

```sh
python3 -B "$guidelines_dir/scripts/install-team.py" "$guidelines_commit" both --dry-run
```

`both` installs `deliver-change` and `verify-change` in
[Codex’s `.agents/skills/`](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills).
On fresh or matching installs, `.claude/skills` links to `../.agents/skills`.
**Future skills in that folder are shared too.** Editors may display both paths.

| Installer arguments | Result |
| --- | --- |
| `both` (default) | Share one folder when scopes match. Keep existing individual links or use them when either host has private skills. |
| `both --link-claude-skills` | [Link only the two team skills](https://code.claude.com/docs/en/skills#choose-where-skills-load). Leave other packages alone. |
| `both --link-claude-skills-folder` | Share the whole folder. Reconcile Claude-only skills first. |
| `codex` or `claude` | Install one host without links. Use `both` to add the other. |

Both hosts need a checkout that supports symlinks.
[Git writes plain files](https://git-scm.com/docs/git-config#Documentation/git-config.txt-coresymlinks)
with `core.symlinks=false`. Preview checks Git settings. Installation also
tests link creation.

On upgrade, the installer stops for review if an existing skill file differs
from the new release. Compare it with the previous pin, preserve local changes
separately and update the shared source or individual copies from the verified
release before retrying.

### Upgrade team skills from v3

Use the same command. The installer replaces matching Claude copies with links
and preserves model and effort overrides. It checks contents, permissions and
Git exclusions before merging custom skills. With separate folders, ignored
custom skills stay separate. Review conflicts or saved migration backups
outside the project before retrying. To switch from folder sharing to team
links, remove only the folder link first.

Review the diff. Include links, targets, three profiles per host and the MIT
notice. The installer reuses an identical notice in `LICENSES/`. Record the
release and full commit in project notices. Module selections stay unchanged.

### Install standalone skills

Copy the verified `skills/<name>` directory into `.agents/skills/` for Codex
or `.claude/skills/` for Claude Code. Retain the MIT notice. For both hosts,
copy once for Codex. If the Claude folder already links there, you’re done.
For a new `ship-release` link, run this only if `.claude/skills/` is a local
directory and the destination is unused.

```sh
ln -s ../../.agents/skills/ship-release .claude/skills/ship-release
```

Skills from other vendors follow [external skills](external-skills.md).

### Choosing a workflow

Codex has a built-in checkout review. Claude Code bundles app launch and
runtime verification skills. Use those directly for a review or an app run.
The optional portable verifier adds a decision across multiple evidence sources,
including data left behind by a denied operation or a partial migration.
Claude's bundled verifier can write a launch recipe. Use a disposable copy for
that operation during read-only review. The project-local `verify-change`
identity matters when another skill with a similar name is installed.
[Codex code review](https://learn.chatgpt.com/docs/code-review) ·
[Claude Code bundled skills](https://code.claude.com/docs/en/skills#bundled-skills)

### Enable and check team delivery

Scope activation to changes that need independent review. The example below
keeps routine changes standalone. To require a team for every change, replace
the opening condition with “For every top-level change request”. Use only
the paths for installed hosts in trusted root project instructions.
Confirm that Claude Code reads the instructions
through native discovery or the [Claude adapter](../adapters/CLAUDE.md).

```markdown
For top-level changes to authorization, persisted data formats or public APIs,
or when the user requests team delivery, use the team delivery
procedure in the trusted project-local deliver-change skill before editing.
Read .agents/skills/deliver-change/SKILL.md in Codex or
.claude/skills/deliver-change/SKILL.md in Claude Code. Delegate to the configured
change-architect, change-implementer and change-reviewer profiles. Delegated
agents follow their assigned role and do not start a new team workflow.
```

Start a new session in the project and check that it sees the instruction,
`deliver-change`, `verify-change` and the three agents. In a disposable repository
with that setup, ask “Use team delivery to add a brief usage example in a new
`docs/example.md`.” Check the native agent activity for the Architect's criteria
before writing, one Implementer, and a distinct Reviewer that reads the new
untracked file and uses `verify-change`. Read the final report for criteria,
checks, and the verdict on the resulting state. Repeat from a nested directory
if that is a supported entry point. Profile listing verifies discovery. The task
run verifies delegation, waiting, file access and the review handoff.

The documentation example should need only the final Reviewer. Test the
high-risk workflow with a reproducible defect that depends on event order.
Check that the Architect specifies the resulting state, a read-only Reviewer
proposes a test, and the Implementer shows the failure before the fix and
success afterward. Confirm a fresh Reviewer independently checks the result.
Only the final review issues a verdict.

With either link layout, Codex CLI 0.177.4 prompt input and Claude Code
2.1.346 startup metadata listed each skill once at root and in a subdirectory.

Codex CLI 0.174.0 and Claude Code 2.1.337 each discovered all three team profiles
and both skills from the root and a subdirectory. A disposable Codex task with
per-invocation registration of the installed profiles produced the requested
code change, a passing regression test and a reported independent approval.
The authenticated Claude Code trial reached its account's weekly usage limit
before delegation. Its end-to-end handoff remains unverified.

| Role | Codex model and effort | Claude Code model and effort |
| --- | --- | --- |
| Architect | `gpt-6.3-astra`, high | `claude-opus-5-6`, high |
| Implementer | `gpt-6.2-sol`, high | `claude-sonnet-5-6`, high |
| Reviewer | `gpt-6.3-astra`, high | `claude-opus-5-6`, high |

Claude Code profiles use [full model IDs](https://platform.claude.com/docs/en/models/overview)
because a [subagent alias](https://code.claude.com/docs/en/sub-agents#model)
can inherit the parent’s version of the same model family. The installer preserves
existing `model` and `effort` values. To adopt these versions, update `model` in
each installed `.claude/agents/change-*.md` file using the table above.

Model names age. Before relying on team delivery, check the host's current model
list for newer models for each role and ask the agent to suggest profile updates.
Apply an update only after confirming the model is available in the client and
suits the role.

Change models and effort in the installed native profiles. For Codex, use
`model` and `model_reasoning_effort` in each `.codex/agents/` profile. Ensure the
project is trusted, subagents are enabled and the models are available in the
client. Codex subagents inherit the parent's sandbox and approvals. Enforce
sensitive access in the session environment. [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) ·
[Codex skills](https://learn.chatgpt.com/docs/build-skills)

For Claude Code, use `model` and `effort` in each `.claude/agents/` profile. Start
the interactive CLI with `CLAUDE_CODE_FORK_SUBAGENT=0 claude` so it can wait for
the named agents. Use the equivalent host-approved setting for other interactive
clients. Bash remains available to read-only roles. Check the effective model
and effort because allowlists, `CLAUDE_CODE_SUBAGENT_MODEL` and
`CLAUDE_CODE_EFFORT_LEVEL` can affect them. Confirm changes to the configured
defaults with the project owner before treating a substituted configuration
as the team run.
[Claude Code subagents](https://code.claude.com/docs/en/sub-agents) ·
[Claude Code skills](https://code.claude.com/docs/en/skills)

### Other hosts

Use [the team procedure](../skills/deliver-change/references/team.md) and its
role files as the shared contract. To add another host, supply thin native
profiles with local role-file pointers and host-supported model settings.
Verify explicit delegation, waiting, a fresh Reviewer, access to the candidate
including untracked work, and discovery of trusted instructions and skills.
Where any required capability is missing, the team review stays unavailable.

Cursor supports subagents and skills. Check these capabilities in the specific
editor or CLI and its deployment settings before enabling team delivery.
Copilot CLI custom agents use `.github/agents/` and require
`include-custom-instructions: true` to receive repository instructions when
delegated. Check other Copilot surfaces independently for equivalent support.
[Cursor subagents and skills](https://cursor.com/changelog/2-4) ·
[Copilot CLI custom agents](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli)
