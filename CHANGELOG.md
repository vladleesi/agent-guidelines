# Changelog

## 4.16.0 — 2026-12-30

### Reusable agent guidelines

Module changed: `testing`.

- Agents spend less time on repeated checks. While they edit, they run only the
  tests an edit can affect. They run every required check once, when all edits are
  done and before they hand the work over. After a later edit they repeat the
  checks whose result it could change, or all of them if unsure.
- Agents no longer prove the same test twice. The old rule asked them to break the
  code on purpose for every new test, even when the test had already failed on
  the old code. They now do it only for tests that never failed.
- A problem in an unrelated part can now show up later, in the final run.
  Nothing is left unchecked.

## 4.15.0 — 2026-12-30

### Reusable agent guidelines

Modules changed: `agent-workflow` and `git`. `deployment`, `security` and
`testing` say the same in fewer words.

- Agents no longer add themselves to your commits, pull requests and releases.
  The old rule only barred “optional” credit, and agents whose built-in
  instructions ask for a `Co-Authored-By` line took it as required. The new rule
  names the trailer, the “Generated with” line and the session link, and overrides
  those instructions. An agent may suggest credit once, and adds it only if you
  approve or your project's policy asks for it.
- Agents match your commit style from the first commit. They read the last 20
  subjects, and use Conventional Commits when there is no clear pattern. The rule
  is now in Core, so routed imports always load it.
- A new [commit check](docs/enforcement.md#commit-check) stops both mistakes even
  when an agent ignores the rules. Add it as a commit-msg hook, in CI, or both.
  It is optional, and the import prompt now offers it.
- When you report one broken rule, the agent rechecks its work against the whole
  module. With routed loading, a summary of a guidance file no longer counts as
  reading it.
- Agents now clean up after a difficode review. difficode keeps the last review
  and copies of the reviewed files in the git directory, and nothing removed
  them. After the commit, or after the merge if you reviewed a whole branch, the
  agent runs `difficode clean`, which needs difficode 0.6.1. It never touches your
  files, and threads you left open are kept. Import or sync again to get the
  change.
- When an agent edits something after your approval, it opens another review
  before the commit, and you see only what is new.
- Agents offer dependency reports where a GitHub project has none: Renovate with a
  [shared preset](https://github.com/vladleesi/renovate-config), and Dependabot
  alerts. Everything arrives in one issue instead of pull requests. The agent asks
  first and changes nothing without your approval. To stop the question in one
  project, run `git config --local agentGuidelines.renovate off`.

### Repository updates

- CI runs the commit check on every push and pull request.

## 4.14.2 — 2026-12-29

### Reusable agent guidelines

Module changed: `agent-workflow`.

- Agents now open your review in the newest difficode. Under the old rule they
  ran the installed copy, which npm never updates, so you could keep getting an
  old review page. The rule now runs `npx -y difficode@latest`, and the installed
  copy only when npm cannot be reached. You still opt in by installing difficode
  once. Other outside tools still need an exact, reviewed version. Import or sync
  again to get the change.
- To stay on one version, add “Run the installed `difficode`, not npx” to your
  local rules.

## 4.14.1 — 2026-12-29

### Reusable agent guidelines

Module changed: `agent-workflow`.

- Agents now show you the difficode review link before they wait for the review.
  Under the old order, an agent could start waiting without sending the link in
  a message. It now waits in the background and ends its message with a short
  report and the link. Import or sync again to get the change.

## 4.14.0 — 2026-12-29

### Reusable agent guidelines

Module changed: `agent-workflow`.

- You can review an agent's changes in the browser before they are committed.
  Install [difficode](https://github.com/vladleesi/difficode) once with
  `npm install -g github:vladleesi/difficode`. In every project that uses these
  guidelines, the agent then gives you a link when a change is ready, waits for
  your comments and fixes the open threads.
- Approving a review accepts the diff only. The agent still needs your
  permission to commit, push or publish.
- Without difficode installed nothing changes, and agents never install it
  unasked. The rule is Task guidance. Import or sync again to get it and, with
  routed loading, its new route.

### Repository updates

- [Design notes](docs/design.md#browser-review) explain why this rule names a
  tool and how to turn it off in one project.

## 4.13.0 — 2026-12-28

### Reusable agent guidelines

Module changed: `general`.

- [General](modules/general.md) now tells agents how to write for people. The
  rules cover docs, UI text, errors, landing pages, release notes, commits, PRs
  and posts. Agents use concrete details in place of hype, cut filler and
  forced patterns, and never invent experiences or opinions. They leave out
  task history, such as who asked for a change.
- Articles, posts, landing pages and release highlights give readers a concrete
  reason to keep reading, from real situations, results and numbers. Agents tell
  a story only where it helps, and ask you only for facts the text cannot do
  without. Reference docs, errors and UI text stay plain.
- When agents edit your text, they keep your voice and leave good text alone.
- Agents reread new or materially changed prose once before delivery. The
  rules are signals for that edit. They ban no words, and an AI detection score
  never decides whether a text is accepted.
- With routed loading, sync or import again to get the new route too. The old
  one named only substantial documentation, and an agent asked for a commit
  message did not open the rules.

### Repository updates

- [Design notes](docs/design.md) are easier to read. They cover adding,
  loading and updating the guidelines first and maintenance last. Each reason
  says what goes wrong without the rule, and task history is gone.
- Tests check that each kind of prose routes to the rules.

## 4.12.0 — 2026-12-28

### Reusable agent guidelines

Module changed: `general`.

- [General](modules/general.md): protection that every use needs, such as
  containing a service's failure, checking access or retrying, goes inside the
  shared type or where it is built. An unprotected one should not compile where
  the types allow it. Before, agents could add a wrapper that every caller had
  to remember, and one forgotten call was unprotected.
- The rule is Task guidance. Import or sync again to get it.

### Repository updates

- [Curation](docs/design.md#curation-and-validation) records the failure behind
  the new rule.

## 4.11.0 — 2026-12-27

### Reusable agent guidelines

Modules changed: `agent-workflow`, `kotlin`, `frontend`.

- You no longer need to search for vendor skills. A new installer sets up
  evaluated skills for Android, Kotlin Multiplatform, web, containers, cloud
  and monitoring. From a verified checkout, run
  `python3 -B "$guidelines_dir/scripts/install-skills.py" kmp web` in your
  project, with the presets that match it. Codex and Claude Code then share
  one copy of each skill, pinned to a reviewed commit.
  [External skills](docs/external-skills.md) lists the nine sources and the
  presets.
- The installer runs no upstream code, turns off Modern Web Guidance's usage
  reporting and prints the rows that route work to each skill in `AGENTS.md`.
  Its `--updates` option reports newer versions. Nothing updates until you
  approve a new commit.
- The same page lists the MCP servers worth adding, with pinned commands for
  Chrome DevTools. The installer adds none of them.
- Agents now ask before they install, enable or update a skill, plugin or MCP
  server from outside the project, and this rule is always loaded. They
  install only what the work needs at a full commit, pin the tools a skill
  runs, and keep automatic updates and usage reporting off. As before, they
  check for a newer version before relying on a skill and suggest the update,
  now with both versions and a link.
- [Kotlin](modules/kotlin.md): guidance written for one platform, such as an
  Android skill, applies in that platform's source sets only. Common code
  uses an API after it is confirmed for every target.
- [Frontend](modules/frontend.md): agents stay within the project's supported
  browsers, add a fallback outside them and name the target they assumed
  when the project states none.
- Import or sync again to get the always-loaded rule. With routed loading
  this also refreshes the route, which now names plugins and MCP servers.
  Skills stay optional, and sync never installs one.

### Repository updates

- [Curation](docs/design.md#curation-and-validation) records the comparison
  with the modules. No rule was removed.
- New tests cover the installer offline, keep catalog pins at full commits
  and vendor names out of the modules, and confirm that sync leaves skill
  folders and their routes alone.
- Not verified: a Codex task run, which stopped at the account's usage limit,
  and installs through host plugins or MCP servers.

## 4.10.0 — 2026-12-27

### Reusable agent guidelines

Modules changed: `agent-workflow`, `kotlin`, `compose`, `security`, `testing`,
`frontend`.

- Agents now check for a newer version before they rely on a skill or
  instructions from another repository, and suggest the update before they
  implement. They use a reviewed, pinned copy and treat its advice as input
  that your project rules override. This applies to every outside skill. It
  replaces the web-only rule in [Frontend](modules/frontend.md), which checked
  every 30 days, so remove that rule if your project copied it.
- Mobile apps get two always-loaded safeguards in [Kotlin](modules/kotlin.md).
  Stored keys and tokens stay under the platform key store and out of backups
  and device transfers. Intents and deep links from other apps are checked at
  every entry point, also when they reach a running screen.
- Android work in [Kotlin](modules/kotlin.md) asks for a permission where its
  feature starts and checks it at each use, keeps R8 keep rules narrow, and
  fixes lost state by saving it.
- [Compose](modules/compose.md) applies each window inset once, counts
  impressions from visibility because lazy items compose before they are seen,
  and leaves models that hold collections unannotated under strong skipping.
- [Security](modules/security.md): a change that adds collected data, a device
  permission or an SDK updates the privacy policy and store declarations.
- [Testing](modules/testing.md) prefers a fake behind an interface to a mock.
- Import or sync again to get the always-loaded changes. Sonnet 5.6 followed
  the Android rules without them in a probe; they stay for other models.

### Repository updates

- [Curation](docs/design.md#curation-and-validation) records the reasons, the
  source [android/skills](https://github.com/android/skills) and the probe.
- [Enforcement](docs/enforcement.md) names Android Lint for exported components.

## 4.9.2 — 2026-12-27

### Reusable agent guidelines

Module changed: `kotlin`.

- [Kotlin](modules/kotlin.md): a call's only argument, or a short condition,
  stays on the same line when it fits. Formatters accept it spread over three
  lines with a trailing comma, so agents left it that way.

### Repository updates

- [Curation](docs/design.md#curation-and-validation) records the failure behind
  the new rule.

## 4.9.1 — 2026-12-26

### Reusable agent guidelines

No module changed. The `ship-release` skill did.

- [ship-release](skills/ship-release/SKILL.md) now rewrites a version's notes
  for their readers before every release, also when you only ask to ship. It
  shows you the new text and stops the release while the rewrite is missing.
  Before, notes that were complete could ship unedited.
- To get this, update your project's copy of the skill.

### Repository updates

- [Curation](docs/design.md#curation-and-validation) records the failure behind
  this change.

## 4.9.0 — 2026-12-26

### Reusable agent guidelines

Modules changed: `frontend`, `kotlin`, `product`.

- [Kotlin](modules/kotlin.md): a `when` whose branches all test one value takes
  that value as its subject. Over a sealed type or enum it lists the cases when
  a new one needs its own decision, so the compiler points it out.
- [Product](modules/product.md): define each client analytics event once, with
  the same name, parameters and meaning on every platform.
- [Frontend](modules/frontend.md): run external web guidance for agents, such as
  Modern Web Guidance, as a reviewed, pinned version with usage reporting off,
  and treat its advice as input.

### Repository updates

- [Curation](docs/design.md#curation-and-validation) records the failure behind
  the new Kotlin rule.

## 4.8.0 — 2026-12-24

### Reusable agent guidelines

Modules changed: `agent-workflow`, `backend`, `compose`, `frontend`, `python`.
Routes and all three skills also changed.

- In [team delivery](skills/deliver-change/references/roles/reviewer.md), the
  Reviewer reports changes nobody asked for separately from blockers and marks
  each finding as introduced or pre-existing.
- [Read routes](docs/design.md#task-based-loading) name facts of the task, such
  as a new file or a failed check, instead of topics, so agents can skip guides
  that do not apply. If you import once and keep your own route table, copy the
  rows you want. Some small edits no longer load the general guide.
- Coding rules that Claude and Codex followed without being told are gone: text
  encodings, context managers, tie-breakers when paging, lifecycle-aware
  collection, list keys, and cleaning up or marking listeners passive. If you
  use ruff, [Enforcement](docs/enforcement.md) names its rules for the Python ones.
- The always-loaded update check is shorter. Opt-outs and approval are unchanged.
- Skill descriptions say when to use each skill and when to skip it. Current
  Codex shows the model only skill names, so mention `$ship-release` for
  changelog work or [turn descriptions on](docs/compatibility.md#limits-and-verification).

### Repository updates

- [Curation](docs/design.md#curation-and-validation) records how coding defaults
  are probed before they are cut, with the first results and limits.
- Compatible changes are batched into at most one release a week, and each entry
  names the modules it changed.

## 4.7.0 — 2026-12-24

### Reusable agent guidelines

- Agents now leave no new compiler, linter or IDE warnings in the code they
  change, reuse existing abstractions and extract repeated code at its third
  copy. Compatibility code gets a deprecation note with the version and a
  removal condition, recorded in the project's plans where it keeps them.
- API docs now state results, failures and what null means, and overview docs
  such as security docs keep to guarantees and limits.
- Data taken from external standards is generated from a pinned source and
  checked for drift in the project's automated checks. Compose screens keep
  state that outlives a background action in their state holder.
  [Enforcement](docs/enforcement.md) lists tools for unused code and generated
  data.

### Repository updates

- [Enforcement](docs/enforcement.md#linter-rules-for-task-guidance) maps Task
  guidance to the linter rules that cover it. Each row quotes its bullet,
  names the tool and rule, and marks partial coverage with what the rule leaves
  unchecked. The section names each tool's checked release.
  `tests/test_enforcement.py` fails when a quoted bullet is missing from its
  module, a module names a listed tool, or a coverage cell is unmarked. The [instruction budget](docs/design.md#instruction-budget)
  asks projects that already run a tool to leave out local rules a configured
  check enforces in full. Projects without one follow the guidance as written.

## 4.6.0 — 2026-12-23

### Reusable agent guidelines

- New Claude Code profiles pin Opus 5.6 for the Architect and Reviewer and
  Sonnet 5.6 for the Implementer so a parent session using an older version
  won’t select it through an alias. Existing installations keep their settings.
  To upgrade, copy the [model IDs](docs/compatibility.md#install-team-delivery)
  into the corresponding `.claude/agents/` profiles.

## 4.5.0 — 2026-12-20

### Reusable agent guidelines

- [ship-release](skills/ship-release/SKILL.md) turns a draft changelog into a
  guide to what improves after upgrading. It combines related changes, explains
  how to use new features and describes the problems each fix solves. Ask for
  notes alone to update the draft without starting publication.
- Agents now compare CI inputs, environments and timing when a failure only
  happens in CI. They can reuse matching verification results where allowed
  and suggest commit messages only when you or your workflow request one.
- Shorter guidelines keep shared safeguards in Core. Updated
  [read routes](docs/design.md#task-based-loading) cover naming, pull request
  descriptions, pre-push checks and deployment verification.

### Repository updates

- For a smaller starting context, add [`--layout routed`](docs/design.md#maintained-synchronization)
  to sync after verifying that your agent reads local task files. Core stays in
  `AGENTS.md` and the agent reads specialist guidance as needed. Inline remains
  the default. Use `--max-bytes` to catch oversized instructions before writing.
- The optional [update checker](docs/design.md#update-suggestions) remembers
  which releases you've seen and checks at most once every 30 days. You still
  decide whether to upgrade.

## 4.4.0 — 2026-12-18

### Reusable agent guidelines

- [Git](modules/git.md) keeps commit and pull request text self-contained:
  limitations stated in the text, links only to material readers can open, and
  only risks and rollout steps under a risks heading.

## 4.3.0 — 2026-12-18

### Reusable agent guidelines

- [Kotlin](modules/kotlin.md) writes each condition to read in one pass:
  `!` instead of a trailing `.not()`, and a named value for a compound,
  null-chained, or multi-line condition.

## 4.2.1 — 2026-12-18

### Reusable agent guidelines

- Clarify existing module and skill instructions by stating the action,
  conditions and verification directly. Rule scope and exceptions are unchanged.

### Repository updates

- Condense past incidents into [brief reasons for retaining the rules](docs/design.md#curation-and-validation).

## 4.2.0 — 2026-12-17

### Reusable agent guidelines

- [Kotlin](modules/kotlin.md) declares one top-level type per file, and
  [general](modules/general.md) names files for their type or shared purpose,
  keeps feature-independent helpers out of feature files, and asks for the
  approach with fewer security and performance risks, with the trade-off stated.
- [Agent workflow](modules/agent-workflow.md) keeps checkpoints until their work
  is committed, and [git](modules/git.md) replays rebuilt commits in a disposable
  clone before staging them.
- [Backend](modules/backend.md) states enforced request limits in the API
  contract and tests them on both sides, and derives memory settings from the
  container limit and verifies them in a limited container.
- [Security](modules/security.md) accepts a scanner finding only as one approved
  entry with its reason and an enforced expiry.

### Repository updates

- Document the [failures behind these rules](docs/design.md#curation-and-validation).

## 4.1.0 — 2026-12-13

### Reusable agent guidelines

- [Testing](modules/testing.md) and [standalone delivery](skills/deliver-change/SKILL.md)
  cover event ordering, probes before implementation and recurring defects
  across implementations.
- [Team delivery](skills/deliver-change/references/team.md) adds decision tables
  for stateful changes. Only high-risk changes get a separate Reviewer to propose
  tests before implementation. Every change gets independent final review.
  Later roles check for the same failure in other paths.
- Build changed modules in full alongside applicable CI checks. Validate service
  fakes with shared contract tests or sanitized fixtures from the real service.

### Repository updates

- Document the [failures behind these rules](docs/design.md#team-delivery)
  and test the installed review stages and testing guidance route.

## 4.0.0 — 2026-12-12

### Reusable agent guidelines

- **Breaking change.** The [team installer](docs/compatibility.md#install-team-delivery)
  now requires symlinks for `both`. Matching skills share a folder. Individual
  links keep host-specific skills separate. Single-host installs still work
  without symlinks.
- [Preview upgrades](docs/compatibility.md#upgrade-team-skills-from-v3) with
  `--dry-run`. Migration preserves local models and effort settings.

## 3.5.0 — 2026-12-12

### Reusable agent guidelines

- Agents can [suggest updates](docs/design.md#update-suggestions) every 30 days.
  Updates require approval. Declining stops reminders in that clone.
- The [team installer](docs/compatibility.md#install-team-delivery) now accepts
  `--link-claude-skills` to share skills between Codex and Claude Code.

## 3.4.0 — 2026-12-11

### Reusable agent guidelines

- Update the Codex Architect and Reviewer profiles from `gpt-6.2-astra` to
  `gpt-6.3-astra`. Reinstall the profiles or change `model` locally to adopt it.

### Repository updates

- Tell users to check for newer role models and ask the agent to suggest profile
  updates in [compatibility notes](docs/compatibility.md).

## 3.3.0 — 2026-12-11

### Reusable agent guidelines

- Name parameters, properties, locals, and test helpers for the value they hold,
  and check every added or changed name before handing work back.

### Repository updates

- Record the failure behind the naming rule in [design notes](docs/design.md#curation-and-validation).

## 3.2.0 — 2026-12-10

### Reusable agent guidelines

- Before pushing a CI fix, read every failed job and run the checks of the jobs it
  skipped. Run locally the checks CI will run on a change that a build skips.
- Wait for asynchronous state in tests, and reproduce CI-only failures as races
  with a deliberate delay.
- Point checks of a deployed environment at its users' address, and confirm the
  environment accepts them before their first run.
- Check the Kotlin version that built a library before upgrading it, and run code
  that newly reaches Java APIs newer than Android's `minSdk` on a `minSdk` device.
- Derive rendered values instead of copying them into state, define components at
  module scope, register passive scroll listeners, and verify hosting rules as the
  host serves them.

## 3.1.0 — 2026-12-09

### Reusable agent guidelines

- Test interfaces that cross a language, process, or build boundary through the built
  artifact, prove each new test against a named deliberate fault, and run CI-equivalent
  validation from a clean copy without ignored local configuration.
- Scope local linters and analyzers to the files CI checks.
- Have code comments and API docs say why the code exists.
- Copy identifiers such as commit hashes from tool output instead of retyping them.

### Repository updates

- Record the failures behind the new rules in [design notes](docs/design.md#curation-and-validation).

## 3.0.1 — 2026-12-07

### Reusable agent guidelines

- Set the Implementer’s default effort to high in Codex and Claude Code.

## 3.0.0 — 2026-12-07

### Reusable agent guidelines

- Focus delivery roles on their handoffs and delegate risk-based evidence selection
  to the verifier. Consult host invocation details only when needed.
- Remove generic design and prose checklists, mandatory option counts, and
  repeated tool and commit-format instructions. Retain domain verification gates.

### Repository updates

- **Breaking:** sync rejects selections for v3 and later without a leading
  `agent-workflow`. Earlier release pins retain their previous behavior. See
  [Migrating to v3](docs/design.md#migrating-to-v3).
- Use the same replacement-free Git reads for pinned module and team imports.
- Update import instructions, host guidance, regression coverage and context measurements.

## 2.2.0 — 2026-12-07

### Reusable agent guidelines

- Add optional team delivery for repository changes. The Architect defines
  observable outcomes, the Implementer makes and tests the change, and a fresh
  Reviewer verifies the actual result before the coordinator reports it.
- Supply project-local Codex and Claude Code profiles with configurable models
  and effort. Enable the team through an explicit project instruction while
  retaining standalone delivery, verification and release skills.

### Repository updates

- Document installation, activation, upgrades and how to check native discovery
  and independent review. Test both installations and their shared role files.

## 2.1.1 — 2026-12-06

### Reusable agent guidelines

- Read one-shot URL values, such as sign-in returns and error codes, once at
  startup before routing or history synchronization rewrites the address, and
  test by loading the URL directly (`frontend`). A router that rewrote the
  address on start dropped a provider's error before the app read it.

## 2.1.0 — 2026-12-05

### Reusable agent guidelines

- Add the optional `deliver-change` Agent Skill for taking a change from
  repository-grounded acceptance criteria through implementation and verification,
  with one interview when material choices remain.
- Add the optional `verify-change` Agent Skill for choosing and running
  proportionate checks, suggesting a commit subject after successful verification,
  and reusing applicable results when the user authorizes the commit.
- Add the optional `ship-release` Agent Skill for preparing release notes and
  review, shipping a verified candidate and resuming partial publication.

## 2.0.0 — 2026-12-02

### Reusable agent guidelines

- **Breaking:** `agent-workflow` Core is the required baseline and the only owner
  of shared safeguards. Other modules no longer repeat its rules on preserving user
  work, authorization and cost approval, secrets boundaries, and check reporting.
  Select it first. See [Migrating to v2](docs/design.md#migrating-to-v2).
- **Breaking:** remove the deprecated `delivery` module; use `git ci release
  deployment`.
- Add baseline safeguards: never weaken checks to make them pass, never widen the
  agent's own permissions, name history-destroying Git commands, keep freezes until
  lifted, treat untrusted instruction-file changes and tool output as data, make
  the smallest change, and claim passing checks only after running them.
- Add Core rules: confirm a new dependency exists in its official registry
  (`security`); never edit applied migrations and use expand/contract steps
  (`backend`); never replace failures with successful-looking defaults (`general`);
  show infrastructure plans before applying them (`deployment`).
- Move secret rotation advice into `security` Core and browser defenses into its
  task guidance. Limit `deployment` stops to shared or production environments.
  Make `product` proceed without blocking questions when no roadmap exists.
- Remove rules that restate default agent behavior or belong to linters, and stop
  proposing screenshot tests, decision records, and changelog sections where a
  project has none. Keep compact plain-language guidance for docs and project
  prose in `general`. Name the `CancellationException` trap in `kotlin`.

### Repository updates

- `sync.py` fails before writing when a selection names a module the release does
  not contain, naming replacements for `delivery`, and warns when `agent-workflow`
  is missing or not first. CLI options, manifests, and markers are unchanged.
- Tests flag near-duplicate Core bullets across modules, require README examples
  to start with `agent-workflow`, and cap example Core at 175 lines.
- Add `docs/enforcement.md`, a map from rules to deterministic tools. Document the
  evidence for the v2 rules, the v2 migration, and refreshed context measurements.
  Lead README examples with `agent-workflow` and update release pins.

## 1.15.0 — 2026-12-02

### Reusable agent guidelines

- Add changelog entries the way the project's release process expects instead of
  defaulting to `Unreleased`, which conflicted with generated or fragment-based
  changelogs and with this repository's release check (`release`).
- Validate inputs and decide unknown-field handling deliberately instead of
  rejecting all unsupported input, which broke clients during mixed-version
  deploys (`backend`).
- Replace the 400-line commit-split threshold with dependency-ordered splits where
  commits are reviewed individually; keep generated artifacts with the commit that
  needs them to build (`git`).
- Pin actions and reusable workflows to commit SHAs in every job, not only
  privileged ones (`ci`).

### Repository updates

- Cite the evidence for these fixes in `docs/design.md`.

## 1.14.0 — 2026-12-02

### Reusable agent guidelines

- Add an optional `product` module: check the roadmap and current milestone before
  feature or creative work, flag off-milestone requests without refusing them, and
  collect constraints, references, an avoid-list, and selection criteria before
  offering design options.
- Record decisions and rejected directions in a decision record rather than chat,
  and reopen them only on request or changed evidence (`general`).
- Split large commits by layer, commit regenerated artifacts separately, and match
  the commit type to the whole diff (`git`). Regenerate Baseline Profiles in their
  own commit (`compose`).
- Default to `Unreleased` changelog entries with version changes only in dedicated
  release commits; per-change versions remain available as explicit project policy
  (`release`).
- Recommend screenshot or visual regression tests for frequently changed shared UI
  across themes and sizes (`compose`, `frontend`).
- Move secret-rotation advice, provenance records, and scanner selection from
  `security` Core to a routed task section. Exposure reporting, history-cleanup
  authorization, and honest scanner results stay in Core.

### Repository updates

- Add an instruction budget: about 100 lines of project rules plus routing per
  loaded file, reported alongside imported Core size as a target, not a limit.
  Revisit it and budget total loaded lines instead if a README example selection
  imports more than about 200 Core lines or an agent misses a loaded rule because
  of context crowding.
- `sync.py` reports `AGENTS.md` lines on every run, adds read-only `--measure` for
  one-time imports, and adds opt-in `--max-lines N`. Default `--check` exit status,
  CLI options, manifests, and markers remain compatible.
- Route the new `security` and `product` task files, update the import prompt and
  release pins, and refresh context measurements.

## 1.13.0 — 2026-12-02

### Reusable agent guidelines

- Make the default Core cover trusted instruction discovery, user changes,
  authorization, private data, and evidence for required checks.
- Strengthen contract compatibility, migration and rollout recovery, retries,
  accessibility, and artifact verification. Remove broad optimization, prose,
  commit-style, and Compose tuning prescriptions.

### Repository updates

- Check committed changes in CI and pin actions to verified commits. Publish only
  an intended version from the checked push tip and verify the remote tag and notes.
- Reject invalid saved pins before applying overrides. Record incomplete sync
  writes for explicit recovery and warn about overlapping legacy selections.
- Document verified release bootstrap, release protections, and sync recovery.
  Existing selections, manifests, and managed markers remain compatible.

## 1.12.0 — 2026-11-18

### Reusable agent guidelines

- Add plain-language guidance in `general` for docs and other project prose.
  Ground claims in specific details and edit out filler, hype, and forced patterns.

### Repository updates

- Extend the `general` task route to project prose, verify its placement, and
  update README release pins.

## 1.11.0 — 2026-11-14

### Reusable agent guidelines

- Recommend Conventional Commits in `git` with concise imperative subjects,
  meaningful scopes, common types, examples, and accurate breaking-change markers.
  Inspect instructions, tooling, history, and user preferences first; preserve
  established styles without explicit approval, avoid repeated suggestions, and
  never rewrite history merely to standardize messages.
- Keep guidance advisory: enforcement tooling requires explicit authorization;
  commit syntax does not adopt SemVer, authorize version bumps, or trigger releases.

### Repository updates

- Add explicit commit-message task routing and standalone Core placement coverage;
  document specification rationale and update README release pins. Existing inline
  and maintained imports remain compatible. When updating a Core + Task import,
  add the Git task file and route while retaining Git safeguards in Core.

## 1.10.0 — 2026-11-14

### Reusable agent guidelines

- Require runtime verification of changed interactive features in an appropriate
  browser, emulator, simulator, or physical device, including affected states and
  platforms, runtime errors, and explicit reporting of verification gaps.
- Add diff-scoped, evidence-backed review findings to `agent-workflow`, including
  indirect breakage, deduplication, and an explicit no-findings outcome.
- Extend long-task checkpoints with objectives, constraints, failed approaches,
  and evidence references while reusing existing task state.
- Tighten exploration and documentation guidance without removing constraints.
  Clarify that read-only reviews also protect new project files while permitting
  ordinary check artifacts, and keep required checks explicit in standalone testing
  guidance. Project policy can require repeated checks.

### Repository updates

- Document runtime verification, review, and checkpoint rationale, make review
  routing explicit, and refresh context measurements and README pins.
  Module selections, sync interfaces, and managed markers remain compatible.

## 1.9.0 — 2026-11-12

### Reusable agent guidelines

- Condense all recommended modules, merging related workflow, documentation,
  and exception-handling rules while preserving scope, approval gates, security,
  and validation requirements. Keep the legacy `delivery` snapshot unchanged.
- Extend `agent-workflow` with targeted reads/searches, bounded output, reuse of
  findings, batched independent operations, concise communication, and stopping
  criteria scaled to task complexity and risk.
- Keep backend/Python security and language, packaging, distributable, migration,
  and public-page verification safeguards in Core. Defer CI tuning and SemVer
  mechanics through existing task routes; preserve independent module use.
- Make Compose derived-state guidance account for supported versions, including
  `computedStateOf` for inexpensive derivations.

### Repository updates

- Update Core placement and standalone routing coverage, context measurements,
  source rationale, and README pins. Module names, selections, CLI options,
  manifest fields, markers, and synchronization behavior remain compatible.

## 1.8.0 — 2026-11-09

### Reusable agent guidelines

- Add Compose rendering and scrolling guidance: single background ownership,
  lazy keys, content types, and cache windows, composition work, deferred state
  reads, image sizing, modifier nodes, offscreen effects, and overdraw/frame
  investigation. Rules use each project's existing tokens, helpers, and loaders.
- Require explicit approval before rewrites, cleanups, or performance
  investigations such as profiling, tracing, or benchmarks beyond the requested
  change; agents suggest them with reasons and scope when evidence shows a need.
- Scope Compose rules to changed code and move platform checks to Core. Base
  Android rendering-performance claims on optimized physical-device before/after
  comparisons, state unmeasured effects, and remind users about Baseline Profile
  coverage.

### Repository updates

- Extend the Compose task route to performance work and Baseline Profiles; add
  Compose Core placement tests, source rationale, recomputed context
  measurements, and README release pins.

## 1.7.0 — 2026-10-31

### Reusable agent guidelines

- Require current Git author settings in `git` Core. Overriding author identity
  or adding co-author trailers, AI/tool attribution, or other optional commit
  metadata requires explicit user approval.

### Repository updates

- Update README release pins, context measurements, and Core placement coverage
  for the commit attribution safeguard.

## 1.6.0 — 2026-10-31

### Reusable agent guidelines

- Specify content-based parameter and property names in `general`; document
  parameters when their source or format is not clear from their names.
- Add a readability-based `runCatching` preference in `kotlin` for suitable
  non-suspending fallbacks. Retain `try`/`catch` for specific exceptions, cleanup,
  and rethrowing, with cancellation propagation preserved in either form.

### Repository updates

- Update README release pins, naming and exception-handling rationale, and
  context measurements. Existing general and Kotlin task routes cover the rules.

## 1.5.0 — 2026-10-30

### Reusable agent guidelines

- Add optimization safeguards to `general` Core: preserve the existing design,
  prefer the smallest local diff, and require explicit approval for new
  architecture, configuration schemes, dependencies, files, or surrounding
  component changes. Reuse existing approval; explain correctness limitations
  and propose the smallest alternative before editing beyond the original scope.
- When reverting an optimization, restore and validate the prior design and
  behavior, remove additions used only by that optimization, and preserve
  unrelated changes.

### Repository updates

- Update README release pins, optimization rationale, context measurements, and
  Core placement coverage for the new safeguards.

## 1.4.0 — 2026-10-29

### Reusable agent guidelines

- Add Core safeguards for read-only reviews and unavailable deployment guidance
  or settings. Clarify that optimization and deployment requests do not authorize
  higher recurring costs; resolve uncertain billing impact before applying changes.
- Extend `security` to cover provenance, notices, and use/redistribution permissions
  for copied code, fonts, icons, assets, and data without imposing a license or tool.
- Consolidate deployment preflight guidance and extend the existing `frontend`
  cache rule for fingerprinted static assets and revalidatable HTML entry points.

### Repository updates

- Update README release pins, source rationale, context measurements, and Core
  placement coverage for the new safeguards.

## 1.3.0 — 2026-10-28

### Reusable agent guidelines

- Extend `general` documentation rules for new and existing docs and published-site
  copy: write for intended readers, replace stale explanations, remove repetition,
  and exclude task history and unnecessary detail. Preserve essential contracts,
  safeguards, notices, release history, generated specifications, and agent
  instructions; verify affected links, anchors, and examples after restructuring.

### Repository updates

- Update README release pins, documentation curation rationale, context
  measurements, and Core placement coverage for documentation safeguards.

## 1.2.0 — 2026-10-26

### Reusable agent guidelines

- Add independently selectable `git`, `ci`, `release`, and `deployment` modules.
  Deprecate `delivery` but retain its published wording for compatibility.
  Retain action-specific authorization,
  validation, history protection, and cost approval without required companions.
- Restore qualifiers lost during compaction: applicable project checks, sequencing
  edits, repeated unchanged CI checks, and navigation state needed after reload.
  Clarify Compose interaction targets, README purpose, and authorized changes to
  existing release conventions.
- Mark Core and Task guidance within the 13 recommended modules for selective placement;
  preserve every rule verbatim and keep security and authorization gates in Core.

### Repository updates

- Document optional replacement of `delivery` and update README examples/pins.
  Existing selections remain valid; no automatic aliases, updates, or selection
  changes are introduced. Synchronizer interfaces and behavior are unchanged.
- Cover independent operational selections, legacy pins, compatible upgrades,
  and explicit selection changes with synchronization regression tests.
- Default new one-time imports to a local core plus explicitly routed task guidance
  when the agent can read local files. Document eager and directory-scoped fallbacks,
  discovery differences, context measurements, and import coverage checks. Keep the
  maintained synchronizer's full inline output and public interfaces unchanged.

## 1.1.1 — 2026-10-25

### Reusable agent guidelines

- Compact all ten modules while preserving requirements, authorization boundaries,
  security, cancellation, validation, and release safeguards. Keep modules
  independently usable and retain their names and scopes.

### Repository updates

- Shorten repository instructions, the import prompt, and integration documentation;
  retain verbatim pinned imports, project precedence, licensing, and both workflows.
- Clarify Codex's configurable 32 KiB project-instruction budget and refresh source
  references. Synchronization, manifests, markers, CI, and published releases remain
  unchanged.

## 1.1.0 — 2026-10-25

### Reusable agent guidelines

- Strengthen disclosure review, secret handling, privacy, and incident guidance while
  preserving legitimate public attribution and project metadata.
- Respect recorded user decisions, optional tooling, and existing version, tag,
  release, and action-pinning conventions; clarify adopted SemVer 2.0.0 rules.
- Require available project checks before readiness or commits, stop after push-only
  tasks, and support authorized CI investigation, fixing, and verification.
- Cover existing published websites and require authorization for deployments,
  infrastructure provisioning, paid services, and recurring cost increases.

### Repository updates

- Refresh module descriptions and source rationale without changing synchronization,
  discovery, module names, manifests, or managed markers.
- Read current `main` check-suite status in the README badge so queued or running
  checks are represented instead of reusing the previous workflow result.
- Set the README shell example's release in one variable, derive its versioned
  temporary checkout path, and record the convention in repository instructions.

## 1.0.3 — 2026-10-25

- Make the README prompt copyable and default to a self-contained, one-time import
  that preserves rule wording, removes equivalent duplicates, and retains
  project-specific constraints and overrides.
- Document temporary synchronization checks, final text and discovery verification,
  source attribution and licensing, and upstream access only on explicit request.
  Keep maintained synchronization as an optional workflow.
- Align README examples with `v1.0.3` and record repository guidance to update all
  release pins together without version bumps for README-only corrections.
- Keep the checks badge in the shared flat-square style and include all workflow
  events on `main`, with a matching branch-filtered workflow link.

## 1.0.2 — 2026-10-25

- Remove unrelated project references and research history from public design notes.

## 1.0.1 — 2026-10-25

- Create version tags and GitHub Releases from the changelog after both CI test
  jobs pass on the exact `main` commit; preserve existing releases on reruns.
- Refresh the README with flat-square badges, a clearer quick start, and concise
  guidance for module selection, local rules, and intentional updates.

## 1.0.0 — 2026-10-25

- Add ten independently selectable engineering and agent-workflow modules.
- Compose release-pinned instructions into a managed `AGENTS.md` section while
  preserving project rules and recording the source commit and selection.
- Add offline drift checks, Claude Code import adapter, compatibility guidance,
  synchronization regression tests, and MIT licensing.
