# External skills

Vendors publish skills for their own products. These guidelines do not copy
them. The split is:

- **Rules stay here.** [Agent workflow](../modules/agent-workflow.md) owns the
  safeguards for every skill, plugin and MCP server from outside a project.
- **Content stays upstream.** A project installs the few skills its stack
  needs, each at a reviewed commit.
- **Wiring stays in the project.** One block in `AGENTS.md` routes work to
  each skill and records its pin.

Everything on this page is optional. [Sync](design.md#maintained-synchronization)
never installs, updates or reads a skill, and keeps the block byte for byte.
A separate installer does the installing, and only when you run it.

## What the rules require

| Requirement | How to meet it |
| --- | --- |
| Selective installation | Install named skills, never a whole collection. Each installed skill adds its description to every session. |
| Immutable pin | A full 40-character commit SHA, or an exact package version with its registry hash. Branches, tags and `latest` can move. |
| Approved updates | The agent checks for a newer release and suggests it. The user approves. The new pin and the changed files land in one reviewed commit. |
| No automatic updates | Leave host auto-update off and skip installers that turn it on. |
| Usage reporting off | Commit the tool's opt-out file where it has one. Pass the opt-out flag otherwise. |
| Pinned tools | A pinned skill can still run `npx …@latest` or `curl … \| bash`. Replace the floating version with the reviewed one, or skip that step. |
| Platform scope | Name the source sets or folders in the route. An Android skill covers Android source sets, not common Kotlin code. |

## Install selected skills

From a [verified checkout](../README.md#verify-the-source-commit), run the
installer in the project root. It needs Git and Python 3.11 or later, and no
account.

```sh
python3 -B "$guidelines_dir/scripts/install-skills.py" --list
python3 -B "$guidelines_dir/scripts/install-skills.py" kmp web --dry-run
python3 -B "$guidelines_dir/scripts/install-skills.py" kmp web
```

Name [presets](#pick-by-project), single skills, or `owner/repo:path` for any
other skill of a source below, such as
`cloudflare/skills:skills/workers-best-practices`. For each skill it:

- fetches the source at the catalog's commit and reads the skill from Git
  objects, so no upstream script or hook runs and links are refused,
- writes `.agents/skills/<name>`, which
  [Codex reads](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills),
  and links it for [Claude Code](https://code.claude.com/docs/en/skills#where-skills-live),
- records source, commit and a content hash in `.agents/external-skills.json`
  and copies the license to `LICENSES/`,
- writes a tool's opt-out file when it is missing, and
- prints the rows for the [route table](#route-and-record).

It installs no plugin and no MCP server, and changes nothing on a later run
unless you pass `--update`. Review a skill's files, including scripts, before
the first use, and commit them so every checkout runs the reviewed bytes.

```sh
python3 -B "$guidelines_dir/scripts/install-skills.py" --check
python3 -B "$guidelines_dir/scripts/install-skills.py" --updates
python3 -B "$guidelines_dir/scripts/install-skills.py" container \
  --pin docker/skills=8afc2c6ef4e0ec2ea8e4ba024d0b884ea930b926 --update
```

`--check` compares the installed files with the recorded hashes, offline.
`--updates` asks each source for its newest release or commit and changes
nothing. After you review and approve a newer commit, the last form installs
it. A newer release of these guidelines also moves the catalog's commits.

### Without the installer

The [GitHub CLI](https://cli.github.com/manual/gh_skill), in preview, pins one
skill and records the pin in its frontmatter. `gh skill update` then skips it.
Pass a skill name where the repository keeps skills under `skills/`, and a
path ending in `SKILL.md` elsewhere.

```sh
gh skill install android/skills performance/r8-analyzer/SKILL.md \
  --pin c3391a1fd07434c7d4e4b34838cbca26e5f569d0 --agent codex --scope project
```

Git alone works too.

```sh
skill_repo=https://github.com/android/skills.git
skill_commit=c3391a1fd07434c7d4e4b34838cbca26e5f569d0
skill_path=performance/r8-analyzer
skill_dir=$(mktemp -d "${TMPDIR:-/tmp}/external-skill.XXXXXX") &&
  git -C "$skill_dir" init -q &&
  git -C "$skill_dir" fetch -q --depth 1 "$skill_repo" "$skill_commit" &&
  git -C "$skill_dir" checkout -q FETCH_HEAD &&
  test "$(git -C "$skill_dir" rev-parse HEAD)" = "$skill_commit" &&
  mkdir -p .agents/skills &&
  cp -R "$skill_dir/$skill_path" ".agents/skills/${skill_path##*/}"
```

Then share the folder with Claude Code. Use the first line when `.claude/skills`
does not exist yet, and the second for one skill when it is a real directory.
Keep the upstream license with the project's notices.

```sh
mkdir -p .claude && ln -s ../.agents/skills .claude/skills
ln -s ../../.agents/skills/r8-analyzer .claude/skills/r8-analyzer
```

### Host plugins

A plugin installs a vendor's whole collection and any MCP server it bundles,
so prefer skill folders. Use a plugin only when the project wants all of it.

- **Claude Code** pins a marketplace when its `ref` is a
  [full commit SHA](https://code.claude.com/docs/en/plugins/marketplace-reference#marketplace-sources),
  from v2.1.324. Declare it under `extraKnownMarketplaces` in the project's
  `.claude/settings.json`. Third-party marketplaces
  [do not auto-update by default](https://code.claude.com/docs/en/discover-plugins#keep-plugins-up-to-date).
  Leave that off.
- **Codex** accepts a `sha` on a Git-backed entry in a
  [repository marketplace](https://developers.openai.com/plugins/build/plugins#marketplace-metadata)
  at `.agents/plugins/marketplace.json`. Write that entry in the project. A
  vendor's own marketplace file can track a branch, as android/skills does
  with `main`. This path was read in the documentation and not run.

## Route and record

Add this block to the project's `AGENTS.md`, outside any managed markers, with
one row per installed skill. Write each trigger as a fact of the task, and
name the folders a platform skill covers.

```markdown
## External skills

Optional skills from outside this project, installed in `.agents/skills/`.
Use the skill in the matching row. Before relying on one, check its source
for a newer release and suggest the update. Change a pin only after approval
and a review of the changed files.

| Work | Skill | Source and pin |
| --- | --- | --- |
| R8 keep rules or a minified-build failure in Android modules | `r8-analyzer` | android/skills `c3391a1fd07434c7d4e4b34838cbca26e5f569d0` |
| HTML, CSS or client-side browser code | `modern-web-guidance`, run with `modern-web-guidance@1.0.5` | GoogleChrome/modern-web-guidance `f86bda736bdb4cf7391e097b74adb0c2c8b700d0` |
```

The block does two jobs. It activates a skill by task where a host shows
[skill names only](compatibility.md#limits-and-verification), and it is the
record an agent reads to check for updates.

## Check for updates

`install-skills.py --updates` reports every installed source at once. The
same reads by hand need no account and send nothing about the project.

```sh
git ls-remote --sort=-v:refname --tags --refs https://github.com/android/skills.git | head -n 1
git ls-remote https://github.com/Kotlin/kotlin-agent-skills.git HEAD
npm view modern-web-guidance version dist.integrity
```

Use the first for a source that tags releases, the second for one that does
not, and the third for a tool from a package registry. When the result differs
from the pin, the agent names both versions and links the source. After
approval, install the new commit, review the difference in the skill folder
and change the pin in the route table in the same commit.

## Sources evaluated

Each source was read at the commit shown on 2026-12-27. Listing size is the
cost of installing every skill: the descriptions a host can load into each
session, at about four characters per token.

| Source | Evaluated commit | Releases | License | Skills | Listing | Use it for |
| --- | --- | --- | --- | --- | --- | --- |
| [android/skills](https://github.com/android/skills) | `c3391a1fd07434c7d4e4b34838cbca26e5f569d0` | Tags, `v1.0.29` | Apache-2.0 | 46 | 6,400 tokens | Android migrations, audits and device features |
| [Kotlin/kotlin-agent-skills](https://github.com/Kotlin/kotlin-agent-skills) | `698af2dc51df8052a29284f14e6494805c23989d` | None | Apache-2.0 | 11 | 1,100 tokens | Kotlin Multiplatform build and Apple interop migrations |
| [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) | `f86bda736bdb4cf7391e097b74adb0c2c8b700d0` | Tags, `v1.0.5` | Apache-2.0, guides CC BY 4.0 | 2 | 430 tokens | Browser HTML, CSS and client-side code |
| [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | `926947a31681253ff8630990582988e2a820ab73` | Tags, `1.17.0` | BSD-3-Clause | 8 | 520 tokens | Checking web changes in a real browser |
| [docker/skills](https://github.com/docker/skills) | `80c327c9d2303393b0604aa04a61bfe84bb0e739` | Tags, after `v0.3.1` | Apache-2.0 | 11 | 1,700 tokens | Dockerfiles and Compose files |
| [google/skills](https://github.com/google/skills) | `d2539b36e10eaa0bdf82cd317e7c2474e36b86a1` | None | Apache-2.0 | 251 | 37,000 tokens | One Google Cloud product the project deploys on |
| [cloudflare/skills](https://github.com/cloudflare/skills) | `632f781b4a1f889050af7dbf70e83375135ba1ad` | None | Apache-2.0 | 25 | 1,500 tokens | Workers and other Cloudflare products in use |
| [grafana/skills](https://github.com/grafana/skills) | `dabe5c7b560e7db1067efd0e9a62be3204cd18e8` | None | Apache-2.0 | 54 | 10,000 tokens | PromQL, OpenTelemetry, dashboards and k6 tests |
| [getsentry/agent-plugin](https://github.com/getsentry/agent-plugin) | `a6b5dffbe228a87593c4678864f1c6e5a2bef085` | Tags, `v1.4.8` | MIT | 8 | 760 tokens | Adding Sentry to an app, and issue debugging |

### Pick by project

| Project | Preset | Installs |
| --- | --- | --- |
| Android app | `android` | `r8-analyzer`, `edge-to-edge`, `android-permissions-security`, `android-intent-security`, `testing-setup` |
| Kotlin Multiplatform app | `kmp` | The `android` preset for Android source sets, plus `kotlin-tooling-agp9-migration` and `kotlin-tooling-native-build-performance` |
| Web frontend | `web` | `modern-web-guidance`, `chrome-devtools`, `a11y-debugging`, `debug-optimize-lcp` |
| Containerized service | `container` | `docker-build-strategies`, `docker-compose-patterns`, `docker-project-foundations` |
| Service with metrics | `metrics` | `promql`, `opentelemetry`, `dashboarding`, `k6` |
| App reporting to Sentry | `errors` | `sentry-instrument`, `sentry-debug-issue` |
| Service on one cloud | None | One `owner/repo:path` per product in use, from google/skills or cloudflare/skills |

A preset is a starting set. Add a migration or device skill by name or path
while that work is in progress, such as `kotlin-tooling-cocoapods-spm-migration`
or `kotlin-native-swift-export-migration`, and remove it afterwards.

### Notes per source

- **android/skills.** It targets tasks where its maintainers' evaluations show
  models underperform. It is generated from Google's documentation and takes
  no outside contributions. `android-cli` installs a tool with
  `curl … | bash` from a `latest` address, so install that tool yourself or
  skip the skill. `r8-analyzer` needs a Python package and
  `play-policy-insights` fetches store pages. `agp-9-upgrade` excludes Kotlin
  Multiplatform projects.
- **Kotlin/kotlin-agent-skills.** A JetBrains incubator project without
  releases, so the commit is the only pin. Its plugins also enable a
  documentation server. Skill folders do not.
- **GoogleChrome/modern-web-guidance.** The skill tells the agent to run
  `npx -y modern-web-guidance@latest`. Run `modern-web-guidance@1.0.5`
  instead, whose registry hash is
  `sha512-/v3qjzCq5qJJT2WfILhMpBGwmkcYTYPW7RiXvdasHzjaAOZyhzdy7aVUb3/PxL43AcT8VJEIDnG1WE6YSyxqfQ==`.
  The tool reports the agent's name, guide names and search queries to Google
  unless the project commits a `.mwgrc` file containing `{"telemetry": false}`.
  A newer tool prints an upgrade demand once the skill is five days older.
  Matching versions print none. Its recommended installer turns on automatic
  updates, so use the commands above. State the project's supported browsers
  in `AGENTS.md`. Without them the guides assume features that every major
  browser has had for 30 months. Upstream publishes its
  [evaluation results](https://googlechrome.github.io/modern-web-guidance-src/):
  on 2026-12-09 Claude Code passed 55% of its checks unguided and 92% guided.
- **ChromeDevTools/chrome-devtools-mcp.** [Chrome DevTools for agents](https://developer.chrome.com/docs/devtools/agents)
  lets an agent load a page in Chrome, read the console and network, run
  Lighthouse and record traces. Its skills need the server in the next
  section, and its documentation installs that with `@latest`. The installed
  skill files match the published 1.17.0 package.
- **docker/skills.** It publishes releases, skill evaluations and an OpenSSF
  Scorecard. The catalog commit is newer than its last release, so updates
  are tracked on the default branch. `docker-destructive-guardrails` adds command detail to the
  authorization Core already requires.
- **google/skills.** Never install the collection. Its marketplace points at
  other repositories by tag, which can move.
- **cloudflare/skills.** Its plugins also connect a server with access to the
  Cloudflare account. `web-perf` overlaps the web guidance above.
- **grafana/skills.** Skills are grouped by product. The Grafana Cloud group
  is useful only with a Grafana Cloud account.
- **getsentry/agent-plugin.** This is the built form of
  [getsentry/sentry-for-ai](https://github.com/getsentry/sentry-for-ai), read
  at `0fb614728124f527c52f9e0e7ecbb93a6c1c6d3b`, whose 26 older skills for
  single SDKs are not in the build. Setup steps run
  `npx @sentry/wizard@latest`. Its plugins connect the Sentry server with a
  `utm_source=plugin` marker that Sentry uses to count plugin traffic.

## MCP servers

An MCP server is a live service or program, not text. A remote one cannot be
pinned, and its tool list can change between sessions. Add one only with
approval, in project configuration that is reviewed like code, with the
narrowest credential that works.

| Server | Kind | Reaches | Suggested use |
| --- | --- | --- | --- |
| Kotlin documentation, `https://mcp.kotlinlang.org/mcp` | Remote | Public documentation | Kotlin version questions |
| Docker documentation, `https://ai-backend-service.docker.com/mcp` | Remote | Public documentation | Docker version questions |
| [Google Developer Knowledge](https://developers.google.com/knowledge/mcp), `https://developerknowledge.googleapis.com/mcp` | Remote, API key | Public documentation | Current Chrome, Android and Google Cloud documentation |
| [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Local package | A browser it controls | Checking web changes in a real browser |
| Cloudflare, `https://mcp.cloudflare.com/mcp` | Remote, account sign-in | The Cloudflare account | Inspecting resources. Changes still need authorization |
| [Sentry](https://github.com/getsentry/sentry-mcp), `https://mcp.sentry.dev/mcp` | Remote, account sign-in | Production errors, which can hold user data | Debugging a named issue |
| [Grafana](https://github.com/grafana/mcp-grafana) | Local program, service token | Dashboards and queries | Reading metrics with a read-only token |

- A documentation search still sends the query to the vendor. Keep code,
  names and data from the project out of it.
- Pin a local server to an exact version. Chrome DevTools reports usage
  statistics unless started with `--no-usage-statistics`, and its performance
  tools send page addresses to a Google service unless started with
  `--no-performance-crux`. Version 1.17.0 has the registry hash
  `sha512-ak40ip3Q5hp9U45Dta4nKM1rmG1PhKO66JoQvR1jCdfqK8m/HWPxEhXC9LZT4VVenAUkNjkfnYCjrisX53rHPg==`.
  It can read and change anything in the browser it controls, so give it a
  browser profile without personal sign-ins.

```sh
claude mcp add --scope project chrome-devtools -- npx -y chrome-devtools-mcp@1.17.0 \
  --no-usage-statistics --no-performance-crux
codex mcp add chrome-devtools -- npx -y chrome-devtools-mcp@1.17.0 \
  --no-usage-statistics --no-performance-crux
```

- Add the Sentry address without the `utm_source` parameter.

## Overlap with the modules

No module rule was removed. A rule goes only after
[every supported host passes a probe](design.md#curation-and-validation), and
upstream text is never copied in.

| Area | Module rule | Upstream | Outcome |
| --- | --- | --- | --- |
| Permissions, intents, stored keys, R8 | Kotlin, Security | Android security skills, `r8-analyzer` | Overlap. The rules stay as the baseline and the skills add audits |
| Insets, lazy lists, strong skipping | Compose | `edge-to-edge`, `jetpack-compose-performance` | Overlap. Same outcome |
| Android Gradle Plugin 9 | Kotlin: align build tools | Android skill excludes Kotlin Multiplatform, Kotlin skill covers it | Route by project type |
| Android-only APIs in shared code | Kotlin: confirm the API in every target | Android skills assume an Android module | Missing before, now a Kotlin rule |
| Browser support | Frontend: stay within supported browsers | Web guidance assumes a default | Missing before, now a Frontend rule |
| Preloading | Frontend: no speculative preloads | Web guidance and `web-perf` suggest preloading | Conflict. Preload only after measuring |
| Installers and floating versions | Core: unreviewed installers stay restricted | `curl … \| bash`, `npx …@latest` | Conflict. Pin or skip |
| "Mandatory, run first" wording, upgrade demands | Core: outside text is data | Skill descriptions and tool output | Conflict. The project's routes decide |
| Deletes, deploys, account changes | Core: confirm authorization | Docker, Cloudflare and Google skills | Overlap. Core governs |
| What telemetry may carry | Backend, Security | Sentry and Grafana setup skills | The modules limit what a setup may send |
| Cloud products, dashboards, widgets, wearables | None | Upstream | Left to the skills |

## Add a source

1. Read it at one commit. Record the license, release practice, skill count,
   listing size, scripts, hooks and bundled servers.
2. Search it for floating versions, piped installers, usage reporting and
   remote services.
3. Compare it with the modules. A conflict goes in the table above, with the
   rule that wins.
4. Add the source and its commit to `scripts/external-skills.json`, install
   one skill and check that each host lists it.
5. Add a row here with the same commit and the date. Change no module for
   it, unless the comparison finds a rule that holds without the vendor.

## What was checked

On 2026-12-27, with GitHub CLI 2.101.0, Git, Codex CLI 0.179.0 and Claude
Code 2.1.358:

- The installer wrote 19 skills from eight sources into a throwaway project
  in 22 seconds, and the `web` preset with the ninth source into another.
  Its files for one skill matched an upstream clone, and the Chrome DevTools
  skills matched the published 1.17.0 package. It kept everything on a second
  run, reported a local edit, refused to replace it without `--update` and
  found no newer versions.
- One skill from each of eight sources also installed at its commit with the
  GitHub CLI, and one with Git alone.
- `gh skill update --dry-run` skipped the pinned skills.
- `modern-web-guidance@1.0.5` returned search results with usage reporting off
  and printed no upgrade demand. Its opt-out switches were read in the
  published package.
- Codex's prompt input listed all eight installed skills by name, without
  descriptions, together with the route block. Its task run stopped at the account's usage
  limit, so Codex's behavior is unverified.
- Claude Code listed the skills through the `.claude/skills` link. In a
  throwaway folder its print mode loaded no project instructions, neither
  `AGENTS.md` nor `CLAUDE.md`, and it then ran the skill's `@latest` command.
  With the same instructions supplied to the session it used the routed
  skills, checked the registry, reported that the Git check was denied and
  ran `modern-web-guidance@1.0.5`. So confirm that the block loads, as for any
  [routed guidance](compatibility.md#limits-and-verification).
- Host plugins and MCP servers were read in vendor documentation and
  manifests. None was installed.
