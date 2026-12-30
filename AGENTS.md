# Maintaining agent-guidelines

- Keep reusable rules in `modules/`. This file governs this repository only;
  never generate it into consumer instructions.
- Work only on `main`. Commit and push there directly, and create no branches or
  pull requests. A push still needs the user's request, and one with a new first
  changelog version publishes a release.
- When a change is ready for review, run `difficode --detach`, then start
  `difficode wait` in the background. End your message with a short report and
  the link, so I can open it. If you can't run commands in the background, send
  me the link in a message before you wait. If `difficode wait` exits with code
  3, run it again. When the review arrives, act on it: "approved" means
  continue, "changes requested" means fix every open thread first, and "comments
  only" means answer the questions before changing code. If you change anything
  after an approval, open another review before the commit. Run
  `difficode clean` only after the approved change is committed, or merged if I
  reviewed a whole branch.
- Give each rule one owning module. Agent workflow Core is the required baseline
  and sole owner of shared safeguards; other modules assume it, depend on nothing
  else, and do not repeat it. Split only for practical reuse.
- Keep security, authorization, and required-verification safeguards in Core.
  Task guidance needs explicit read-before-work routes; headings alone do not
  control loading. Validate placement and coverage when changing either section.
- Write direct, observable rules. Remove agent defaults unless they address a
  demonstrated failure or useful engineering constraint; state what goes wrong
  without the rule in `docs/design.md`, in the present tense and without task
  history. Probe a coding default as described there before cutting it.
  Prefer the tools in `docs/enforcement.md` over instruction text.
- Exclude project commands, infrastructure, personal details, and vendor
  adapters from modules. Verify technical claims against current primary
  sources.
- Keep vendor skills and MCP servers in `docs/external-skills.md` and
  `scripts/external-skills.json`, with the same full commit and the date it
  was read. Never copy their text into modules, name them there or let sync
  install them. For installer changes, run the tests as for sync.
- Keep sync dependency-free and deterministic. Preserve consumer bytes outside
  managed blocks; reject malformed markers and unsafe output paths.
- Update tests/docs for selection, output, or compatibility changes. For
  sync/module changes, run `python3 -m unittest discover -s tests -v`; for
  docs-only changes, review affected links/examples. Run `git diff --check`
  before delivery.
- Treat module names, CLI options, manifest fields, and managed markers as
  public interfaces; document migrations for incompatible changes. Removing or
  weakening a safeguard is incompatible.
- Version the collection together with immutable `vMAJOR.MINOR.PATCH` tags from
  `v1.0.0`: MAJOR for incompatibility, MINOR for compatible additions, PATCH for
  compatible fixes. Record material changes in `CHANGELOG.md` and name the
  changed modules, so consumers can skip a release that misses their selection.
- Batch compatible changes into at most one release a week. Release sooner only
  to fix a broken or unsafe rule or tool.
- Separate changelog entries into `### Reusable agent guidelines` and
  `### Repository updates`; omit empty sections.
- A main push introducing a higher first changelog version is a release candidate.
  Publish from its checked tip and verify the remote tag. Retry the original run.
  Never move published tags or replace release notes. Use a new version.
- Use one README shell version variable for checkout paths, clone refs, and sync
  refs; update it with the prompt pin. Use the release being prepared, or the
  latest published stable release for stale-example fixes. No version bump for
  README-only corrections.
- Keep README a short entry point; put discovery caveats and source rationale in
  existing docs.
