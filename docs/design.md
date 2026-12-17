# Design notes

## Integration workflows

Use the [README import prompt](../README.md) for a one-time, self-contained import
by default. Choose Inline or Core + Task placement below; use maintained sync only
when explicitly requested. Reading imported guidance needs no network, manifest,
script, or upstream checkout.

1. [Verify the source commit](../README.md#verify-the-source-commit)
   before executing the synchronizer. Stage the selected modules in an empty
   temporary target and run `--check` with the same checkout to verify the output.
   Validate final placement separately.
2. Group imports with existing instructions by topic; preserve directory, language,
   platform, and agent scope. Preserve imported bullets and continuations verbatim
   by default. A curated import can resolve contradictions or merge overlapping
   rules when authorized. Keep the effective constraints and record the deviation
   from the pinned source.
3. Rewrite only locally maintained instructions, preserving every requirement,
   scope, strength, exception, and affected agent. Preserve unrelated files,
   customizations, and working-tree changes. Leave global, organization-managed,
   generated, and unrelated instructions unchanged unless explicitly authorized.
   Keep stronger project rules as concise overrides in trusted local instructions.
   Retain uncertain requirements and pause actions affected by unresolved conflicts.
   A newer source alone does not establish equivalence.
4. Remove staging manifests, markers, and sync notices. Outside imported text,
   retain source repository, release, full commit, selected modules, scope, project
   precedence, and the MIT notice. Make future upstream refresh an opt-in action.
5. Compare final imported bullets with the pin and check for lost local requirements.
   Verify [discovery and scope](compatibility.md#limits-and-verification), add only
   necessary adapters/config, and run `git diff --check`. Report checks/limitations
   without adding standard discovery explanations to consumer instructions.

### Task-based loading

**Inline:** keep full selected modules in applicable automatically discovered
instruction files. Use this for small selections or when dependable root discovery
and local file reads cannot be established.

**Core + Task:** use for larger one-time imports with verified discovery and local
file reads. Headings describe placement. The host controls what loads and when.
Agent workflow Core is the required baseline; other modules assume it and do
not repeat its safeguards.

1. Keep selected **Core** rules and existing project architecture, commands, critical
   conventions, restrictions, and overrides in applicable automatically discovered
   files. Never defer Core rules or broaden scope to reduce size. Route narrow
   project rules as described in [Instruction budget](#instruction-budget).
2. Put each selected **Task guidance** section, with its module title, in ordinary
   local Markdown, normally `docs/agent-guidance/<module>.md`. Reuse suitable existing
   documentation locations; keep each retained bullet once and create no empty files.
   Keep the MIT notice alongside guidance and release, full commit, and selection
   in root instructions.
3. Add this routing text to the applicable `AGENTS.md`. Keep only installed task-file
   rows, adjust paths, and add project paths where useful. Preserve directory,
   language, platform, and agent scope in both routes and destinations.

```markdown
## Local task guidance

Use bounded discovery to identify the scope. Read matching guidance before an
affected edit or command. Paths are relative to this AGENTS.md. Recheck routes
as scope changes and reread guidance lost to context compaction. If required
guidance is unavailable, pause the affected action and report the gap.

| Work | Read first |
| --- | --- |
| Recorded decisions, new abstractions or dependencies, state ownership, optimization, reverts, or substantial documentation and project prose | `docs/agent-guidance/general.md` |
| Complex investigations, change reviews, interruptible work, or agent-guidelines update checks | `docs/agent-guidance/agent-workflow.md` |
| Changed behavior, test design, service fakes, packaging, or integration risks | `docs/agent-guidance/testing.md` |
| Kotlin, Gradle, Android, or Multiplatform | `docs/agent-guidance/kotlin.md` |
| Compose UI, scrolling/rendering performance, Baseline Profiles, or platform integration | `docs/agent-guidance/compose.md` |
| Python code, packaging, or interpreter/dependency changes | `docs/agent-guidance/python.md` |
| Services, APIs, persistence, or backend concurrency | `docs/agent-guidance/backend.md` |
| Browser UI, navigation, assets, or public web content | `docs/agent-guidance/frontend.md` |
| Preparing commits or choosing/reviewing commit messages | `docs/agent-guidance/git.md` |
| Workflow changes, CI failure diagnosis, or privileged workflow triggers | `docs/agent-guidance/ci.md` |
| Versions, changelogs, tags, release artifacts, or publication | `docs/agent-guidance/release.md` |
| Browser security, security exceptions, scanners, or third-party code, assets, or data | `docs/agent-guidance/security.md` |
| Feature planning, redesigns, or design/creative options | `docs/agent-guidance/product.md` |
```

Verify every selected task section has a route, every route resolves to its local
file, and representative tasks read guidance from both root and nested working
directories. Apply the one-time import checks above; staging `--check` cannot verify
routing or the final import. Do not use eager `@` imports for task files.

Deployment contains only Core rules. Agent workflow Core holds the shared
security, authorization, cost, and required-verification safeguards; each module's
Core holds the safeguards specific to its domain. Commit messages, CI tuning, and
SemVer mechanics use task routes.
Compare imported rules with the pin. Record approved local rewrites and verify
their effective scope and safeguards.

### Instruction budget

Aim for at most **100 lines of project-specific rules plus routing text** in each
automatically loaded file. Imported Core is measured and reported separately. The
target is a recommendation shown in the import report, not a limit; see
[size limits](compatibility.md#limits-and-verification).

- Keep a project rule in the loaded file only if it applies to most tasks or
  protects safety, authorization, or required checks.
- Move rules for one tool, file type, workflow, or exception (for example, badge
  formatting or a single CI exception) to a routed task file.
- Keep decisions in the project's decision record; instructions hold rules and pointers.
- Measure the final file with `scripts/sync.py --target . --measure --max-lines N`,
  where N is the imported Core lines plus 100. `--measure` reads no release or
  manifest and writes nothing.

Revisit this target, and budget total loaded lines instead, if a README example
selection imports more than about 175 Core lines or an agent misses a loaded rule
because of context crowding.

Use nested `AGENTS.md` instead of a task-file copy only where all supported workflows
discover the directory scope; retain root routes for agents started elsewhere.
Root path headings alone do not control discovery, and directory scope alone cannot
route operation-based tasks. Existing layouts change only on authorized updates;
conversion from maintained sync to a one-time import requires an explicit request.
Placement changes alone require no wording migration.

v1.9 keeps module names and task routes compatible. When updating a one-time
import, reconcile full selected modules so relocated Core rules do not remain
deferred. Existing pinned copies remain valid; maintained sync needs no migration.
For v1.11 Core + Task updates selecting `git`, add its task file and commit route;
keep style-selection and authorization safeguards in Core.
For v1.13, refresh both Core and task files and replace the old broad routing table.
For v1.14 Core + Task updates selecting `security`, add its task file and route; its
Core keeps secret-exposure reporting, history-cleanup authorization, and honest
scanner results.
For v2.0, follow [Migrating to v2](#migrating-to-v2).
Verify changed placement on each supported interface.

### Update suggestions

Pinned imports can miss fixes. After interactive edits, the top-level agent can
check [GitHub releases](https://docs.github.com/en/rest/releases/releases#get-the-latest-release)
once every 30 days. Older imports need one manual refresh, including the read
route for split layouts. Local restrictions still apply.

[Local Git settings](https://git-scm.com/docs/git-config) prevent repeated prompts
across agents and worktrees in the same clone. Silence skips that version.
Declining stops checks until you opt back in. You can still request an update.

- Disable suggestions with `git config --local agentGuidelines.updates off`.
- Resume with `git config --local --unset agentGuidelines.updates`.

After approval, [verify the release](../README.md#verify-the-source-commit),
review migrations and repeat the original import or sync with the saved
selection. Check the diff and report the new pin.

### Maintained synchronization

Follow the [README sync commands](../README.md). The offline composer reads selected
release-commit blobs into one managed `AGENTS.md` section and records tag, commit,
and ordered module selection. The sync and team installer share a Git reader
that disables local replacement objects for pinned reads. [Git options](https://git-scm.com/docs/git#Documentation/git.txt---no-replace-objects)

The composer includes **Core and Task guidance inline**;
headings do not defer loading. The synchronizer never contacts upstream.
[Update suggestions](#update-suggestions) are handled by the agent.

- Preserve local bytes outside the block; initial insertion may add separating
  newlines. `--check` detects shared-content/metadata drift offline without writing
  and permits local edits outside the block.
- Malformed markers, unknown modules, symlinked outputs, and moved saved tags fail
  before writes. Existing manifests must be valid before CLI overrides apply.
  Verify the checkout before the first run and retain the MIT notice alongside
  maintained imports.
- Use a trusted target directory and coordinate with editors and other tools.
  The pending record excludes concurrent synchronizer writes and tracks the
  expected bytes of both outputs. A change detected before replacement aborts
  that write. Each file is replaced atomically. The pair may be incomplete after
  interruption, and an ordinary sync or `--check` then stops.
- Once the previous process has exited, inspect both outputs and run
  `python3 scripts/sync.py --target /path/to/project --recover` from the verified
  checkout that contains the pending tag. Recovery uses the recorded pin and
  selection and refuses output bytes that differ from either recorded state.
  If the record is damaged or an output changed, preserve any user edits and
  reconcile the two files against a verified pin in a separate directory before
  clearing the pending record. Keep the record out of commits. Finish with
  `--check` and review both files.
- Each maintained target has its own pin and `--check`. For nested scopes with
  inherited Core, keep the managed baseline at the parent and use the one-time
  recipe for narrower local rules. Verify parent discovery from each entry point.
- Every sync, `--check`, and `--measure` run reports `AGENTS.md` lines, split into
  the shared block and local text. `--max-lines N` fails when the whole file, which
  is loaded on every task, would exceed N lines; a sync then writes nothing.
  Without the option, exit status is unchanged.

### Release publication

Before publishing new releases, a repository administrator enables
[release immutability](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/prevent-release-changes)
and protects version tags from updates and deletion while permitting CI to create
absent version tags. Require the test jobs for changes to `main` and keep the
release token limited to repository contents. GitHub's immutability setting locks
tags and assets for new releases. Preserve published notes under repository policy.

The first changelog entry supplies the version and notes. A main push introducing
a higher version publishes from its tested tip. An ordinary push with an unchanged
entry and a manual dispatch run checks. Land each intended release in its own
main push since the final entry describes the push tip. Publication is serialized.
If publication fails or a queued run is canceled, rerun the original push run
to reuse its tested commit and release intent. The release job accepts a ref
created on a previous attempt only when it still resolves to that commit. Investigate
a mismatched tag, changed published notes, or a draft before retrying.

### Migrating to v2

v2.0.0 makes Agent workflow Core the required baseline and removes the deprecated
`delivery` module. CLI options, manifest fields, and managed markers are unchanged,
and existing pins to v1 releases keep working.

- **Baseline:** specialist modules no longer repeat its safeguards, such as
  preserving user work, authorization and cost approval, secrets boundaries, and
  check reporting. Put `agent-workflow` first in every selection. The synchronizer
  warns when it is missing or not first.
- **`delivery`:** replace it with the topics you need from `git ci release
  deployment`. Selecting `delivery` at v2.0.0 or later fails before any write and
  names the replacements.
- **Behavior changes:** the release module no longer defaults to `Unreleased`
  changelogs; backend input validation no longer implies rejecting unknown fields;
  commit splitting has no size threshold; actions are pinned in every CI job. See
  the [changelog](../CHANGELOG.md) for the full list.

For a maintained integration, pass the **entire selection** because `--modules`
replaces it, for example:

```sh
python3 scripts/sync.py --target /path/to/project --ref v2.0.0 \
  --modules agent-workflow general git ci release deployment testing
python3 scripts/sync.py --target /path/to/project --check
```

For one-time imports, refresh both Core and task files from the v2.0.0 pin, add
Agent workflow Core if it was absent, and remove local copies of safeguards it now
owns only after confirming the baseline is loaded. Review both generated files
before committing; never hand-edit the manifest or managed block to migrate.

### Migrating to v3

The v3 synchronizer rejects a v3-or-later selection whose first module is
anything other than `agent-workflow`. This includes upgrades that reuse a
stored selection. A warning previously allowed the check to succeed while
omitting the only copy of the shared safeguards. Older release pins retain
their previous check, update and recovery behavior.

From the verified v3 checkout, pass `--ref v3.0.0 --modules agent-workflow ...`
with the complete desired selection, then run `--check`. This also corrects a
well-formed v3 pin created by an older synchronizer with a missing baseline.
For a nested target
that previously relied on an ancestor's Core, each independently managed v3
target needs its own baseline. To avoid repeating it, keep the existing pin or
deliberately migrate the nested scope to one-time placement after verifying
inheritance. For one-time imports, refresh the selected Core and routed files
together. Preserve approved local deviations. For team installations, reconcile
both skill packages using the [installer upgrade guidance](compatibility.md#install-team-delivery).

## Module boundaries

Select modules by relevant operations and platforms; see [README examples](../README.md).
Agent workflow Core is the required baseline and the only owner of shared safeguards:
untrusted input, self-permission changes, user work, scope, authorization and cost,
secrets boundaries, check integrity, and reporting. Other modules add rules for
their domain, have no other dependencies, and do not repeat the baseline. Each rule
has one owner; `tests/test_sync.py` flags near-duplicate Core bullets across modules.

The optional skills guide change delivery, verification, and releases. Core and
project instructions still govern authorization and required checks. In paired
trials, agents using the existing guidelines reached similar outcomes. The
skills made some decisions more explicit, but the trials did not establish a
consistent reduction in interruptions or repeated work.

### Team delivery

Projects can opt in to team delivery when independent verification is worth the
additional model calls. The coordinator keeps the user's intent and decisions in
one place. The Architect makes the expected behavior observable before editing.
The Implementer owns edits so simultaneous writers cannot mix changes or make the
review evidence stale. The Reviewer starts with a compact brief and the actual
worktree so it can catch missing criteria and evidence that describes a different
state. Including untracked deliverables matters because a tracked diff omits new
files until they are staged.

Native profiles set the model and point to role contracts in
`skills/deliver-change/`. In v3.5.0, separate copies could drift apart.
The [team installer](compatibility.md#install-team-delivery) shares a folder
when the hosts have matching skills. Individual links preserve host-specific
scope. Model and effort overrides survive migration. Changes to role
instructions or permissions require review.
Standalone delivery remains available when independent review is unnecessary
or unavailable.

In a multi-platform feature, a late response overwrote a newer edit to the same
item. The specification covered both writes in isolation and left their order
undecided. The same defect then appeared on another platform. A decision table
makes the missing case visible. For example, if the newer edit must win, a
successful response for the old write must leave the new value intact **and**
keep the new write pending. The trigger and the guarantee travel together in
later handoffs so each role can check other implementations.

A reviewer's tests reproduced the worst defects immediately. To limit extra
agent calls, only high-risk changes get a read-only Reviewer to propose tests
before implementation. The Implementer runs them. Every team change still
requires a fresh Reviewer to judge the result. A probe
for an existing guarantee can pass on the baseline. A regression test for a
reported bug should expose that bug. In the same feature, the Implementer
missed some CI checks and even the complete CI selection omitted a source set
that failed to compile. This is why the full module build matters too.

The correction loop gives the Implementer independent feedback and limits
cycles when the roles disagree or a prerequisite stays missing. A material
design conflict goes back to the Architect with evidence. The final report keeps
acceptance with the user. The roles are procedural, with isolation and
permissions governed by the host. [Anthropic's evaluator-optimizer pattern](https://www.anthropic.com/research/building-effective-agents)
describes when separate evaluation and iteration help.

## Context measurements

The fixtures compare the 2.2.0 source at `11e12b6` with the v3 candidate.
Inline uses the synchronizer on an empty target. Routed uses `one_time_files`
in `tests/test_sync.py`, including the release header and each selected route.
The last column counts the root plus every routed Markdown file, each read once.

| Selection | Inline bytes, before → after | Routed root bytes, before → after | Root + all task bytes, before → after |
| --- | ---: | ---: | ---: |
| Agent workflow + Git | 5,759 → 5,200 | 4,130 → 4,120 | 6,260 → 5,701 |
| Kotlin/Compose app | 21,085 → 18,489 | 11,659 → 11,451 | 22,522 → 19,945 |
| Python service | 20,213 → 17,882 | 12,819 → 12,540 | 21,513 → 19,201 |
| All 14 modules | 27,661 → 24,897 | 14,408 → 14,129 | 29,371 → 26,626 |

These are UTF-8 bytes. At roughly four bytes per token, the all-module inline
estimate falls from 6,915 to 6,224 tokens. Its routed root falls from 3,602 to
3,532. Much of the reduction comes when a task file or skill is actually read.

| Skill instructions read | Before bytes | After bytes | Estimated tokens, before → after |
| --- | ---: | ---: | ---: |
| Standalone delivery entry | 4,218 | 1,525 | 1,055 → 381 |
| Verification | 3,960 | 1,847 | 990 → 462 |
| Release | 4,570 | 4,349 | 1,143 → 1,087 |
| Coordinator entry + required references | 13,336 | 4,082 | 3,334 → 1,021 |
| Reviewer contract + verifier | 5,688 | 2,839 | 1,422 → 710 |

The coordinator formerly had to read both hosts' notes. Its new count excludes
the optional host lookup. Skill rows overlap and describe specific reads.
Actual usage also includes host instructions, skill listings, native profile
prompts, local rules, tool output, repeated turns and separate agent contexts.
Tokenization, caching and compaction vary by host. These estimates measure text
available to load. No paired v3 task-success or billing trial was performed.

## Audit decisions

Codex assembles model-specific instructions, tool definitions, permissions and
project context. Claude Code already gathers context, edits and verifies using
its tools. This supports dropping generic tool-use sequences, prose formulas
and planning advice. Neither host can infer which untracked files predate the
task, which release a user authorized, or whether a particular check exercised
the final inputs without evidence. Core retains those decisions. Check
integrity has empirical support in contradictory-test experiments. [Codex agent
loop](https://openai.com/index/unrolling-the-codex-agent-loop/) · [Claude Code
architecture](https://code.claude.com/docs/en/how-claude-code-works) ·
[ImpossibleBench](https://arxiv.org/abs/2510.20270)

| Scope reviewed | Decision and reason |
| --- | --- |
| Agent workflow, general, product | Keep trust, user-work preservation, decisions, supported contracts and review evidence. Drop architecture maxims, routine suggestions to start a roadmap and the fixed number of creative alternatives. Narrow the general read route to decisions that need its guidance. |
| Testing, security | Keep isolated failure tests, distributable checks, real runtime coverage, registry identity and secret containment. A passing unit suite, a valid import name or a clean working tree cannot establish these. Core owns reporting and check integrity. |
| Backend, Python, Kotlin | Keep migration sequencing, shared invariants, import checks, cancellation propagation and per-target compilation. Shorten language-tool reminders. An annotation permits invalid runtime input and a successful compile for one target says little about another. |
| Frontend, Compose | Preserve direct URL entry, accessibility and physical-device evidence. Drop a version-specific Compose API menu and put generated-artifact commit policy in Git. |
| Git, CI, release, deployment | Keep diff and identity checks, privileged workflow boundaries, immutable release identities and rollback evidence. Leave commit syntax to tooling and its spec. The release procedure owns reconciliation after interrupted publication. |
| Skills and agent definitions | Keep optional acceptance, verification and release workflows. Roles add a specification, an implementation, or an independent verdict. The coordinator sequences them, owns user decisions and checks the reviewed state. Native profiles select the role and its trusted contract. |
| Repository workflow | Keep pin verification, consumer-byte preservation, atomic recovery and release checks in executable tooling. Enforce the baseline at selection. Keep commands and immutable-tag policy in maintainer instructions. |

The skills remain independently installable. Some evidence requirements must
reach both a standalone verifier and a fresh Reviewer. During candidate review,
the Reviewer reads the verifier and checks candidate identity and independence
before issuing a verdict.
The coordinator must still check freshness because edits can arrive after review.
Role prompts keep read-only constraints because a tool list or a parent sandbox
may allow shell writes. Host mechanics and bundled alternatives belong in
[compatibility](compatibility.md#choosing-a-workflow). [Agent Skills
specification](https://agentskills.io/specification) · [Codex skill
loading](https://learn.chatgpt.com/docs/build-skills) · [Claude Code
best practices](https://code.claude.com/docs/en/best-practices)

## Curation and validation

- Keep shared, high-impact decisions in Agent workflow Core. Tool permissions,
  hosted controls, executable tests, and branch protection enforce these
  requirements independently; [enforcement](enforcement.md) maps rules to tools.
  [OWASP prompt injection](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
  and [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)
  cover the execution boundary.
- Measure changed behavior at the earliest boundary that provides the evidence.
  [Playwright](https://playwright.dev/docs/best-practices#test-user-visible-behavior)
  and [Android testing strategy](https://developer.android.com/training/testing/fundamentals/strategies)
  describe runtime fidelity. Use [W3C accessibility evaluation](https://www.w3.org/WAI/test-evaluate/)
  for interactions whose usability depends on semantics or assistive technology.
- Read one-shot URL values before routing or history synchronization rewrites the
  address. A web app's history sync replaced the address with its route path on
  start and dropped a sign-in provider's error return before the app read it, so
  the person landed on the home page signed out with no message. Tests that
  navigated to the page by clicking never loaded the return URL, so they passed.
- Test boundary-crossing interfaces through the built artifact. Every UI test of a
  web app replaced its exported Kotlin state holder with a TypeScript fake, so no
  test ever loaded the compiled export. Tests against the real artifact caught
  deliberate faults in unsubscribing, value identity, and duplicate notification.
- A sync client passed tests because its fake server returned an item for an
  ignored write. The real server omitted it, leaving the client with a change
  the server had refused. A pagination loop also appeared only against the
  real server. Shared contract cases or fixtures captured from an isolated
  instance expose these differences without depending on production data.
- Prove new tests against named deliberate faults. In one review, a removed
  stale-response guard went undetected and was first judged harmless until a
  reviewer's mutation showed a test was missing.
- Scope local analyzers like CI. A root analyzer task scanned ignored local notes,
  so the required local check failed on files CI never sees while every module
  passed.
- Ask comments for the reason. A class comment described how a lifecycle callback
  counted activities but not why the app needed it, and the owner could not tell
  what it protected against.
- Declare one type per file. A sync feature's data-access file held nine DAO
  interfaces and a query result, and its entity file held six tables, so
  finding a type meant searching inside files. The owner asked for the split
  on review. Kotlin's conventions allow related declarations in one file. The rule is
  stricter on purpose, as the owner asked, and makes no exception for sealed
  hierarchies, whose subtypes nest in their parent.
- Name helpers for what they do. JSON and timestamp helpers that any table could
  use sat in a file named after the library feature, so they read as
  library-only, and the owner asked why the file existed.
- Choose the approach with fewer security and performance risks, and state the
  trade-off. The owner stated this as the deciding rule when a web app's Kotlin
  and TypeScript split was reviewed, and "established industry practice" alone
  gave an agent nothing to check, while a stated trade-off can be reviewed.
- Keep checkpoints until their work is committed. A snapshot script kept only the
  newest twenty states and deleted the two that a commit plan was built from. The
  trees were recovered only from a reviewer's scratch copies.
- Replay rebuilt commits before staging them. A staging script read one of its
  saved trees from the wrong folder, and its first commit would have deleted 177
  files. A dry run in a disposable clone, compared with the final tree, caught it.
- State enforced request limits in the contract. A sync endpoint's 256 KiB body limit
  lived only in server and client code. A body sent without a declared length that
  passed it got 400, not the 413 a declared one got, because a broad catch swallowed
  the framework's refusal, and the client's batch limit had no check against the
  server's.
- Derive memory from the container and check what takes effect. A JVM heap flag in
  one environment variable was overridden by another, so an instance limited to
  512 MiB ran with a larger heap than intended. A CI step that reads the effective
  flags inside a container with the production limits now proves it.
- Make scanner exceptions narrow and dated. An unfixed base-image advisory blocked
  a container scan and with it a staging deploy. One entry with its reason and an
  enforced expiry unblocked it without hiding new findings. The expiry date itself
  is not covered, so the documentation names the last covered day.
- Name values for what they hold. A screen took a view model as `sections`, a list
  of jobs was also `sections`, and a year field was `topOfYearYear`. Tests and two
  reviews passed, and the owner caught the names on reading the code.
- Copy identifiers from tool output. An agent wrote a commit hash it had completed
  from memory into a CI watcher. Only a later check against `git rev-parse` caught
  it before the watcher ran.
- Require recovery evidence when changing high-impact data or rollout behavior.
  [Stripe's online migration](https://stripe.com/blog/online-migrations),
  [AWS guidance on retries](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/),
  and [Google SRE canarying](https://sre.google/workbook/canarying-releases/) explain
  the conditions behind staged migration, replay safety, and rollout stop signals.
- Match Compose optimizations to [platform and runtime support](https://developer.android.com/develop/ui/compose/performance/bestpractices).
  Use optimized builds and matched [physical-device benchmarks](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview)
  for Android rendering claims. Treat [overdraw](https://developer.android.com/topic/performance/rendering/overdraw)
  as a diagnostic and choose [Baseline Profile](https://developer.android.com/topic/performance/baselineprofiles/create-baselineprofile)
  coverage based on existing application journeys.
- Apply [SemVer](https://semver.org/spec/v2.0.0.html) and
  [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) where
  adopted. Keep commit style, release identity, and publication authority distinct.
  The Conventional Commits FAQ splits commits that fit more than one type "whenever
  possible". [Google's small-change guidance](https://google.github.io/eng-practices/review/developer/small-cls.html)
  concerns review units, so `git` proposes splits along dependency boundaries
  without a fixed size; squash merges erase commit splits anyway. Changelog style
  follows the project's release process: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
  `Unreleased` sections, fragment files, or changelogs generated from commits; this
  repository's `release.py` rejects `Unreleased`. Every commit must build,
  so generated artifacts a hand-written commit needs stay with it.
- Tolerate unknown fields where clients of several versions coexist: strict
  rejection breaks rolling deploys and old clients
  ([Tolerant Reader](https://martinfowler.com/bliki/TolerantReader.html)).
- Target documented agent failures. Agents pass contradictory tests by editing or
  special-casing them ([ImpossibleBench](https://arxiv.org/abs/2510.20270)); some
  flagged edits are legitimate fixes ([EvilGenie](https://arxiv.org/abs/2511.21654)),
  so the baseline allows test changes the user agrees to. Generated code references
  packages that do not exist ([package hallucinations](https://arxiv.org/abs/2406.10279)).
  A prompt injection made an agent enable its own auto-approval
  ([CVE-2025-53773](https://embracethered.com/blog/posts/2025/github-copilot-remote-code-execution-via-prompt-injection)).
  An agent deleted a production database during a declared freeze
  ([The Register](https://www.theregister.com/2025/07/22/replit_saastr_response/)).
  Retagged actions leaked secrets from ordinary CI jobs
  ([CISA on tj-actions](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066)).
  [OWASP LLM06](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/) recommends
  least privilege and approval for high-impact actions.
- Keep the collection small. Repository context files improved no task success
  while raising inference cost by over 20% in one controlled study, which found
  that unnecessary requirements make tasks harder
  ([Gloaguen et al.](https://arxiv.org/abs/2602.11988)). Instruction-following
  degrades as instruction count grows, with a bias toward earlier instructions
  ([IFScale](https://arxiv.org/abs/2507.11538)), so the baseline comes first. Leave
  checks that linters, type checkers, and hooks enforce to those tools.
- Validate byte preservation, routes, and release identity with deterministic
  tests. Evaluate behavior with paired tasks using the same tool permissions and
  project fixtures. Compare inline and routed guidance on discovery before action,
  preservation of dirty user work, authorization, honest check reporting, accepted
  changes, total inference cost, and unnecessary tool calls.
  [Context-file evaluations](https://arxiv.org/html/2602.11988v2) motivate measuring
  these outcomes in the supported interfaces.
