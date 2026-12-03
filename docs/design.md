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
and local file reads cannot be established. Modules without placement sections,
including legacy `delivery`, stay inline.

**Core + Task:** use for larger one-time imports with verified discovery and local
file reads. Headings describe placement. The host controls what loads and when.
Use Agent workflow Core as the default repository-wide safety baseline. Narrow
standalone imports are supported and cover only the selected modules.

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
| Design or dependency decisions, behavioral changes, or substantial documentation and project prose | `docs/agent-guidance/general.md` |
| Complex investigations, change reviews, or interruptible work | `docs/agent-guidance/agent-workflow.md` |
| Changed behavior, test design, packaging, or integration risks | `docs/agent-guidance/testing.md` |
| Kotlin, Gradle, Android, or Multiplatform | `docs/agent-guidance/kotlin.md` |
| Compose UI, scrolling/rendering performance, Baseline Profiles, or platform integration | `docs/agent-guidance/compose.md` |
| Python code, packaging, or interpreter/dependency changes | `docs/agent-guidance/python.md` |
| Services, APIs, persistence, or backend concurrency | `docs/agent-guidance/backend.md` |
| Browser UI, navigation, assets, or public web content | `docs/agent-guidance/frontend.md` |
| Preparing commits or choosing/reviewing commit messages | `docs/agent-guidance/git.md` |
| Workflow changes, CI failure diagnosis, or privileged workflow triggers | `docs/agent-guidance/ci.md` |
| Versions, changelogs, tags, release artifacts, or publication | `docs/agent-guidance/release.md` |
| Security exceptions, scanners, exposed secrets, or third-party code, assets, or data | `docs/agent-guidance/security.md` |
| Feature planning, redesigns, or design/creative options | `docs/agent-guidance/product.md` |
```

Verify every selected task section has a route, every route resolves to its local
file, and representative tasks read guidance from both root and nested working
directories. Apply the one-time import checks above; staging `--check` cannot verify
routing or the final import. Do not use eager `@` imports for task files.

Deployment contains only Core rules. Core retains security,
authorization, cost, and required-verification safeguards for each selected module,
including when used alone. Commit messages, CI tuning, and SemVer mechanics use task routes.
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
selection imports more than about 200 Core lines or an agent misses a loaded rule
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
Verify changed placement on each supported interface.

### Maintained synchronization

Follow the [README sync commands](../README.md). The offline composer reads selected
release-commit blobs into one managed `AGENTS.md` section and records tag, commit,
and ordered module selection. It includes **Core and Task guidance inline**;
headings do not defer loading. Upstream checks and updates are never automatic.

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
- For directory scope, use `--target` on an existing subdirectory, select only its
  modules, keep shared modules at the parent, and verify actual working-directory
  discovery. Each target has its own pin and `--check`. Use the one-time recipe for
  operation-based routing.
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

### Replacing the legacy delivery module

Since v1.2, `git ci release deployment` are independently selectable. Deprecated
`delivery` retains its v1.1.1 wording; old pins and existing selections remain valid.
CLI options, markers, and manifest fields are unchanged. New integrations should
use the focused modules. The synchronizer warns if a selection includes
`delivery` and one of its replacements.

For an authorized maintained migration, inspect the saved selection and replace
`delivery` with the desired modules, retaining other names and their order. Pass the
**entire selection**: `--modules` replaces it. Choose fewer delivery topics only if
they are outside the intended scope. From the v1.2 checkout, replacing
`general delivery testing` with all four:

```sh
python3 scripts/sync.py --target /path/to/project --ref v1.2.0 \
  --modules general git ci release deployment testing
python3 scripts/sync.py --target /path/to/project --check
```

Review both generated files before committing. Without `--modules`, upgrades
preserve the saved selection, including `delivery`. Never hand-edit the manifest or
managed block to migrate. Refresh one-time imports only on explicit request using
the staging and reconciliation workflow above; do not run maintained sync on
consolidated imports.

## Module boundaries

Select modules by relevant operations and platforms; see [README examples](../README.md).
Modules have no implicit dependencies. Each retains approval/validation gates for
its actions, including when companion modules are absent. Shared principles and
specialized mechanisms have one owner; limited overlap supports independent use.
The frozen `delivery` snapshot provides compatibility without aliases or a second
owner for new rules; removing it requires a future major release.

## Context measurements

These fixtures use the same module selection in each layout at v1.14.0. The source
of the 14 recommended modules totals 27,358 UTF-8 bytes, up from 24,888 at v1.13.0
with the `product` module and new task guidance.

| Selection | Inline root bytes | Core + Task root bytes | Core + all Task bytes | Core + Task root lines | Imported Core lines |
| --- | ---: | ---: | ---: | ---: | ---: |
| Git | 2,540 | 1,854 | 2,927 | 36 | 16 |
| Kotlin/Compose app | 21,819 | 12,527 | 23,232 | 197 | 168 |
| Python service | 20,132 | 13,333 | 21,408 | 208 | 180 |
| All 14 recommended modules | 27,843 | 15,071 | 29,529 | 241 | 209 |

Inline counts are the `scripts/sync.py` output for an empty target. Core + Task
counts use `one_time_files` in `tests/test_sync.py`; imported Core lines include
module titles and exclude the header and routing. The counts exclude
project and global instructions, the license text, and tool framing. Read overhead,
cache behavior, and context compaction depend on the agent. Use Inline for small
selections. For larger selections, verify actual task reads before attributing
lower cost or improved adherence to routing.

## Curation and validation

- Keep shared, high-impact decisions in Agent workflow Core. Standalone modules
  retain safeguards for their operations. Tool permissions, hosted controls,
  executable tests, and branch protection enforce these requirements independently.
  [OWASP prompt injection](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
  and [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)
  cover the execution boundary.
- Measure changed behavior at the earliest boundary that provides the evidence.
  [Playwright](https://playwright.dev/docs/best-practices#test-user-visible-behavior)
  and [Android testing strategy](https://developer.android.com/training/testing/fundamentals/strategies)
  describe runtime fidelity. Use [W3C accessibility evaluation](https://www.w3.org/WAI/test-evaluate/)
  for interactions whose usability depends on semantics or assistive technology.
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
  The Conventional Commits FAQ splits commits that fit more than one type.
  [Google's small-change guidance](https://google.github.io/eng-practices/review/developer/small-cls.html)
  concerns review units rather than commits, so `git` proposes dependency-ordered
  splits only where the project reviews them individually and sets no line count;
  squash merges erase commit splits. Every commit must build, so generated
  artifacts a hand-written commit needs stay with it.
  [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) is one changelog
  convention; release-please, semantic-release, changesets, and towncrier generate
  or assemble entries instead, and this repository's `release.py` rejects
  `Unreleased`, so `release` follows the project's process.
- Tolerate unknown fields where clients of several versions coexist: strict
  rejection breaks rolling deploys and old clients
  ([Tolerant Reader](https://martinfowler.com/bliki/TolerantReader.html)).
- Pin actions to commit SHAs in every job, not only privileged ones: unprivileged
  jobs still receive tokens and can print secrets to logs, as the moved tags in
  [CVE-2025-30066](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066)
  showed.
- Validate byte preservation, routes, and release identity with deterministic
  tests. Evaluate behavior with paired tasks using the same tool permissions and
  project fixtures. Compare inline and routed guidance on discovery before action,
  preservation of dirty user work, authorization, honest check reporting, accepted
  changes, total inference cost, and unnecessary tool calls.
  [Context-file evaluations](https://arxiv.org/html/2602.11988v2) motivate measuring
  these outcomes in the supported interfaces.
