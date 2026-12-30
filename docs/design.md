# Design notes

How to add the guidelines to a project, load them, keep them current and
[migrate older versions](#migration). The last part, for contributors, covers
[releases](#release-publication) and [how rules are chosen](#curation-and-validation).

## Integration workflows

Default to a [one-time import](../README.md#quick-start). Use
[maintained synchronization](#maintained-synchronization) only when requested.
Both approaches let agents read instructions offline.

1. [Verify the tag and checkout](../README.md#verify-the-source-commit) against
   a trusted full commit SHA before running upstream code or editing the project.
   Select `agent-workflow` first. Generate the selection in an empty temporary
   target and run `--check` there with the same checkout.
2. Group rules by topic. Preserve directory, language, platform and agent scope.
   Keep imported wording unless an adaptation is authorized. Record deviations
   from the pin and preserve the effective requirements and exceptions.
3. Edit only relevant, locally maintained instructions. Preserve user work,
   customizations and stronger local overrides. Leave global, organization-managed
   and generated files alone unless explicitly authorized. Retain uncertain
   requirements and pause work affected by unresolved conflicts.
4. Record the source, release, full commit, selection, scope and project precedence
   in root instructions. Retain the MIT notice. Leave staging manifests, sync
   notices and managed markers in the temporary target.
5. Compare the final import with the pin and the original local requirements.
   Verify [discovery and scope](compatibility.md#limits-and-verification), measure
   the [instruction budget](#instruction-budget) and run `git diff --check`.
   Report the selection, overrides, conflicts and unverified checks.
6. Name the [external skills](external-skills.md#pick-by-project) that match
   the project's stack. Install none without approval.
7. Offer the [commit check](enforcement.md#commit-check) if nothing in the
   project checks commit messages. Add it only with approval.

### Task-based loading

**Inline** keeps all selected rules in the applicable instruction file. Use
it for small selections, when most tasks need most modules, or when you
cannot verify that agents read local files before work.

**Routed** keeps every selected Core rule in automatically loaded instructions
alongside critical project conventions, commands, restrictions and overrides.
Keep each Task guidance section once, with its module title, in a local
Markdown file. Deployment has only Core rules.

For a routed one-time import, copy this block into the applicable `AGENTS.md`.
Keep only rows for installed task files and adjust paths to match their scope.
Routed sync reads this same block from the pinned release.

```markdown
## Local task guidance

Read matching guidance before an affected edit or command. Paths are relative
to this AGENTS.md. Recheck routes as scope changes and reread guidance lost to
context compaction. A summary or memory of a file does not count as reading it.
If required guidance is unavailable, pause the affected action and report the gap.

| Work | Read first |
| --- | --- |
| New or renamed files or names, dependencies, abstractions, caches, compatibility code, failure or cleanup handling, optimization, reverts, comments, design decisions, or any prose for people, such as docs, UI text, error messages, landing pages, release notes, commit and PR text or posts | `docs/agent-guidance/general.md` |
| Unknown causes, stalled attempts, version-specific behavior, checkpoints, change reviews, edits ready for the user's review when difficode is installed, interruptible work, skills, plugins, MCP servers or instructions from outside the project, due agent-guidelines update checks, or finished edits in a GitHub project without Renovate or Dependabot alerts | `docs/agent-guidance/agent-workflow.md` |
| Code, build, test, service fakes or packaging edits, failed or flaky checks, or deployment verification | `docs/agent-guidance/testing.md` |
| Kotlin, Gradle or Android project files | `docs/agent-guidance/kotlin.md` |
| Composables, their hosts, or Baseline Profiles | `docs/agent-guidance/compose.md` |
| Python files, packaging, or interpreter/dependency changes | `docs/agent-guidance/python.md` |
| Server code, its API contract, persistence, containers or concurrency | `docs/agent-guidance/backend.md` |
| Files a browser loads, their URLs or response headers | `docs/agent-guidance/frontend.md` |
| Preparing commits, writing or reviewing commit messages or pull requests | `docs/agent-guidance/git.md` |
| Before pushing, changing workflows, diagnosing CI failures or using privileged triggers | `docs/agent-guidance/ci.md` |
| Versions, changelogs, tags, release artifacts, or publication | `docs/agent-guidance/release.md` |
| Outside content in HTML, cookies, browser security headers or storage, authenticated caching, scanner findings, or third-party code, assets, or data | `docs/agent-guidance/security.md` |
| New features, redesigns, or comparing design/creative options | `docs/agent-guidance/product.md` |
```

Write each trigger as a fact of the task, such as a file it edits or a thing
it adds. Topics match too much and can load five guides for a one-line fix.
Verify that every task section has a route and every path resolves relative
to its owning `AGENTS.md`. Observe reads before representative tasks from root
and nested directories. A successful `--check` verifies files only. Do not use
eager `@` imports for task files. Rely on nested instructions only where all supported
workflows discover them, and retain root routes for agents starting elsewhere.

### Instruction budget

Aim for at most **100 lines of local rules and routing per automatically
loaded file**. Report imported Core separately. Keep narrow tool and workflow
rules in task files and decisions in the project's decision record. Never
defer Core or broaden a rule's scope to meet a budget.

Write no local rule that a configured check already enforces in full: enable
the matching rule in a tool the project already runs (see the
[linter rules](enforcement.md#linter-rules-for-task-guidance)) and let the
tool's configuration be the record. Keep only the part a tool cannot judge,
and the reason a matching rule stays off. Imported module text stays whole,
because a project's checks can change without the guidance noticing.

From the verified checkout, run
`python3 scripts/sync.py --target /path/to/project --measure --max-lines N`
with N set to the imported Core line count plus 100. Add `--max-bytes B` for
a byte budget. Both limits cover the entire target `AGENTS.md`. Measurement
requires no manifest and writes nothing.

When comparing layouts, count the root plus files read for a typical task.
Reading every routed file adds overhead. Allow room for other
[host instructions](compatibility.md#limits-and-verification). Revisit the
budget if a README selection exceeds 175 Core lines or agents miss loaded rules.

### Maintained synchronization

Follow the [README sync instructions](../README.md#maintained-synchronization)
from a trusted target directory. Sync reads pinned Git blobs offline and
[ignores replacement objects](https://git-scm.com/docs/git#Documentation/git.txt---no-replace-objects).
Keep local text outside managed blocks. Retain the MIT notice and review
`AGENTS.md`, `.agent-guidelines.json` and any generated task files together.

- **Inline** is the default. The manifest stores `ref`, `commit` and the ordered
  `modules` selection.
- **Routed** requires v4.5.0 or later. It adds `layout` and `tasks` to the
  manifest and writes task blocks under `docs/agent-guidance/<module>.md`.
  Reconcile any existing unmanaged files first. Verify
  [task discovery](#task-based-loading) before adopting this layout.

To switch an existing selection to routed loading, run these commands from
the consumer project in the same shell as the README example.

```sh
python3 "$guidelines_dir/scripts/sync.py" --target . --ref "$guidelines_ref" --layout routed
python3 "$guidelines_dir/scripts/sync.py" --target . --check
```

Omit `--modules` and `--layout` to reuse the saved settings. Passing `--modules` replaces
the whole selection. Use the current synchronizer with `--layout inline`
before returning to older tooling. Removing a module or switching back to
inline removes obsolete task blocks and deletes files containing only those
blocks. Local bytes outside managed blocks stay intact. Initial insertion
may add separating newlines.

`--check` detects drift without writing. Invalid manifests, malformed markers,
unknown modules, symlinked outputs, moved saved tags and exceeded size budgets
stop sync before writes. Never hand-edit managed blocks or manifests to migrate.

#### Recover an interrupted sync

Each file is replaced atomically, but an interruption can leave a partial
set. Coordinate with editors and other tools. The `.agent-guidelines.pending`
record blocks ordinary sync and checks until recovery. Keep it out of commits.

1. Confirm the original process has exited and inspect all outputs.
2. From the verified checkout containing the pending tag, run
   `python3 scripts/sync.py --target /path/to/project --recover`. Recovery
   accepts only the recorded before and after states.
3. If the record is damaged or files have changed, preserve user edits and
   reconcile against a verified pin in a separate directory before clearing
   the record. Finish with `--check` and review the diff.

### Update suggestions

After interactive edits, the top-level agent can check for a
[stable release](https://docs.github.com/en/rest/releases/releases#get-the-latest-release)
every 30 days, subject to local restrictions. [Local Git settings](https://git-scm.com/docs/git-config)
track attempts and offers across worktrees. Ignoring an offer skips that
version. Declining disables future suggestions.

- Disable with `git config --local agentGuidelines.updates off`.
- Resume with `git config --local --unset agentGuidelines.updates`.

The [workflow module](../modules/agent-workflow.md) works on its own.
Projects with a trusted checkout can configure the optional
[checker](../scripts/check-updates.py). From the consumer repository, use
the README variables for the installed release.

```sh
python3 -I "$guidelines_dir/scripts/check-updates.py" --current "$guidelines_ref"
```

The checker records due attempts, queries GitHub without credentials or
project data and prints only new offers. It never installs updates.
After explicit approval, [verify the new release](../README.md#verify-the-source-commit),
review migrations and repeat the original import or sync. Preserve selection,
scope and overrides. Refresh Core, routes and task files together. Review
the diff and report the new pin.

## Module boundaries

[Agent workflow Core](../modules/agent-workflow.md) owns shared safeguards
for trust, permissions, user work, cost, secrets, check integrity and reporting.
Each specialist module depends only on that baseline and owns its domain
rules. Keep security, authorization and required verification in Core.
Optional skills organize work within those limits.

### External skills

Vendors' skills change faster than these modules, so modules contain no vendor
text and name no vendor. Core sets the terms for anything from outside a
project. Your project chooses skills from the [catalog](external-skills.md),
installs them at reviewed commits and routes work to them in its own
`AGENTS.md`. Sync never touches a skill. The separate
[installer](external-skills.md#install-selected-skills) runs no upstream code
and never updates by itself.

### Browser review

[difficode](https://github.com/vladleesi/difficode) shows a local change as a
diff in the browser and prints the user's review for the agent. Modules
name it because the handoff is the same in every project and `agent-workflow` is
in every selection. The rule applies only where the command
is installed, so other projects see no change. With routed loading, the route
names finished edits, so agents open the task file before handing them over.

```sh
npm install -g difficode
```

Installing it is how you opt in. npm never updates an installed command, so an
agent that runs it directly keeps opening the review page of the day it was
installed. The rule therefore asks npm for the newest release each time, which
takes about a second, and uses the installed copy only when npm cannot be
reached. Each review then runs code published since you installed it. This is the
one exception to the exact versions required of outside tools: difficode has the
same owner as these guidelines and no dependencies. To stay on one version, add
“Run the installed `difficode`, not npx” to the local rules.

difficode keeps the last review and copies of the reviewed files in the git
directory, where nothing else removes them. `difficode clean`, new in 0.6.1,
does. The rule waits for the commit, or for the merge of a reviewed branch,
because agents often edit once more after an approval. With the copies the next
review shows only those edits; without them the user reads the whole change
again. Open threads survive the cleanup.

To turn it off in one project, add “Do not use difficode” to its local rules.

### Dependency updates

Without a rule, nobody notices that a project has no update or vulnerability
reports until a dependency breaks. Update bots usually answer with a stream of pull
requests. Agents therefore offer [Renovate](https://github.com/apps/renovate) with
the [shared preset](https://github.com/vladleesi/renovate-config) and Dependabot
alerts. Both end up in one Dependency Dashboard issue, and nothing opens a pull
request until someone ticks a box there. Dependabot itself cannot write issues, so
Renovate reads its alerts.

The agent asks first and changes nothing without approval. The preset follows its
default branch, so later changes to it reach the project without another review.
The hosted app needs write access to the repository, which only you can grant. To
use your own preset, add its name to the local rules.

- Disable with `git config --local agentGuidelines.renovate off`.
- Resume with `git config --local --unset agentGuidelines.renovate`.

### Team delivery

Use [team delivery](compatibility.md#install-team-delivery) when independent
review justifies the extra calls. The Architect defines observable criteria,
the Implementer owns edits and a fresh Reviewer checks the actual candidate,
including untracked files. The Reviewer also reports work nobody requested.
The coordinator verifies that the reviewed state still matches the worktree.
Only high-risk changes get a pre-implementation Reviewer.

Where events can arrive in any order, a decision table records the expected
result for each order. Full module builds complement CI, which can omit a
source set. See the [team procedure](../skills/deliver-change/references/team.md)
for handoffs and stopping conditions.

## Migration

### Migrating to v2

Put `agent-workflow` first. Replace the removed `delivery` module with the
needed topics from `git ci release deployment`. For one-time imports,
confirm the baseline loads before removing duplicate safeguards. Existing
v1 pins remain valid. See the [changelog](../CHANGELOG.md) for behavior changes.

### Migrating to v3

From v3 onward, sync rejects any selection without `agent-workflow` first,
including saved selections. To repair an older pin, use the verified checkout
and pass the desired release with the full corrected `--modules` list, then
run `--check`. Older releases retain their original pin behavior.

Each independently managed target needs its own baseline. To inherit a
parent's Core, verify discovery from every entry point and use a one-time
import for narrower rules. Convert a managed target only on explicit request.
For team skills, follow the [installer migration guide](compatibility.md#upgrade-team-skills-from-v3).

## Release publication

Enable [release immutability](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/prevent-release-changes)
and protect version tags against updates and deletion while allowing CI to
create missing tags. Require tests for changes to `main` and limit the release
token to repository contents.

The [release script](../scripts/release.py) takes the version and notes from
the first changelog entry. A push to `main` introducing a higher version
publishes from its tested tip. Land one release per push. An unchanged entry
or manual dispatch runs checks only.

For a failed or canceled publication, rerun the original push run. Verify
that the remote tag resolves to the tested commit. Investigate any mismatched
tag, changed notes or draft before retrying. Never move a published tag or
replace published notes. Issue corrections in a new version.

## Curation and validation

Give each rule one owner. Prefer [enforceable checks](enforcement.md) over
more instructions. Retain a rule when it addresses a concrete failure or
engineering constraint. Keep procedures and exceptions in their owning files.

### Test a rule before cutting it

Agents follow some rules without being told. To find out which, give each
supported host small tasks that never mention the rule, without guidelines, at
least three times each. Cut the rule only if every run follows it. Small, new
tasks are easier than real projects, so restore a rule if its failure returns.

| Rules | Status |
| --- | --- |
| Text encodings, closing files, a tie-breaker in ordered pages, lifecycle-aware collection, list keys, listener removal, passive scroll listeners | Left out. Sonnet 5.6 and `gpt-6.2-sol` follow them unguided. |
| Dispatcher injection, content types, exception chaining | Kept. At least one of those hosts misses each. |
| Android rules for stored tokens, links, attachments, R8, saved state, insets, impressions, list stability, test fakes and SDK declarations | Kept until every supported host passes. Sonnet 5.6 follows them unguided. |
| Version checks for outside skills, permission checks at each use, subcomposition in lazy items, prose | Kept. Untested. |

Leave out Android rules that Android Lint checks. Leave narrow areas such as
widgets or native code to [android/skills](https://github.com/android/skills),
the source of several Android rules.

### What the rules prevent

These are the less obvious reasons. Rules that explain themselves are not listed.

| Module | Without the rule |
| --- | --- |
| [Agent workflow](../modules/agent-workflow.md) | Cleanup deletes checkpoints needed to rebuild commits. Identifiers completed from memory are wrong. After a complaint about one rule, the agent fixes that point and leaves other breaches of the same module. The user reviews a finished change from a summary in the terminal, or an approved diff is taken as permission to push. Outside skills update themselves, run `npx …@latest` or `curl … \| bash`, report search queries by default and put upgrade demands into the agent's context. |
| [General](../modules/general.md) | Names hide value types or tie shared helpers to one feature. Comments leave out intent. Changed code gains unused parameters, conditions that are always true, unmarked compatibility code and third copies. One caller forgets a wrapper that all of them need. Hype and forced patterns hide what readers need, also in short text such as errors and commits. |
| [Kotlin](../modules/kotlin.md) | Grouped types are hard to find by filename, so the file rule is stricter than [Kotlin conventions](https://kotlinlang.org/docs/coding-conventions.html). A trailing `.not()` obscures a multi-line condition, and `else` hides which cases a `when` covers. Users can [revoke a permission between uses](https://developer.android.com/training/permissions/requesting). [Package-wide keep rules](https://developer.android.com/topic/performance/app-optimization/keep-rules-best-practices) limit optimization. Opting out of activity recreation hides state loss. [Backups include almost all app data](https://developer.android.com/identity/data/autobackup), while [Keystore keys](https://developer.android.com/privacy-and-security/keystore) cannot leave the device, so a restored token is stale or unreadable. A link opened in a running screen skips checks made at launch. Android guidance reaches common code, where some of its libraries do not exist for other targets. |
| [Frontend](../modules/frontend.md) | Startup routing discards URL values before they are read. Navigation tests miss direct entry. Outside web guidance assumes a default browser target when the project names none. |
| [Testing](../modules/testing.md) | Fakes miss compiled exports and differ from real writes and pagination. A test still passes after the guard it covers is removed. Agents run the full suite after every edit, and break a fix again although its test already failed on the old code. Mocks only restate the calls a test expects, while a fake can simulate failures such as no connection. |
| [CI](../modules/ci.md) | Local analysis fails on ignored files that CI never sees. Other tool versions or inputs cause failures that appear only in CI. |
| [Git](../modules/git.md) | Agents treat their tool's built-in request for a co-author trailer as required, because a ban on “optional” credit does not seem to cover it. With routed loading, a subject rule outside Core is missed by agents that do not open the task file. Rebuilt commits contain unintended deletions. A pull request points to private notes for its limitations or lists features as risks. |
| [Backend](../modules/backend.md) | Clients meet undocumented limits. Oversized requests fail differently with and without a declared length. An override raises the effective heap limit. |
| [Security](../modules/security.md) | One advisory blocks a deployment, or a broad exception hides other findings. Generated imports name [nonexistent packages](https://arxiv.org/abs/2406.10279). Hand-encoded data cannot be reviewed and ships without its notice. Store listings miss data that leaves the device. |
| [Compose](../modules/compose.md) | A remembered flag is lost when the screen is recreated. Lazy layouts [precompose upcoming items](https://developer.android.com/develop/ui/compose/lists), so an item's effect runs before the item is seen. An inset applied by parent and child doubles the padding. Models holding collections get needless stability annotations, although strong skipping already compares instances. |
| [Release notes](../skills/ship-release/references/changelog.md) | Notes list commits and repeat features without explaining how to use them. Complete but unedited notes pass the format check and ship. |

### Evidence for safeguards

- Restrict authority at the [tool boundary](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/).
  [Prompt injection](https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection)
  can make an agent approve itself, and [retagged actions](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066)
  can expose CI secrets.
- [Test manipulation](https://arxiv.org/abs/2510.20270) can hide failures.
  Legitimate [test corrections](https://arxiv.org/abs/2511.21654) require
  user agreement under this project's rules.
- Choose checks that expose [user-visible behavior](https://playwright.dev/docs/best-practices#test-user-visible-behavior),
  [accessibility barriers](https://www.w3.org/WAI/test-evaluate/) and
  [device performance](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview).
- Evaluate recovery for [schema migrations](https://stripe.com/blog/online-migrations),
  [retries](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
  and [staged rollouts](https://sre.google/workbook/canarying-releases/).

Test byte preservation, route coverage and release identity deterministically.
For behavioral comparisons, use the same tasks, fixtures and permissions.
Check actual reads, preservation of user work, authorization, verification
claims, task outcomes and cost.
