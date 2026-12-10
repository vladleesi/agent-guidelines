# CI workflows

## Core

- For a CI fix, validate locally and monitor the authorized push until checks
  pass or a blocker remains. A status inquiry calls for inspection only.
- Check pull requests and each published or deployed revision; build once and
  promote the checked artifact where practical, never relying on an unchecked tip
  or another commit's status.
- Minimize CI permissions and secrets; separate untrusted contribution checks from
  privileged publication. Never execute untrusted checkouts or artifacts with
  privileged `pull_request_target` or `workflow_run` credentials.
- Pass untrusted event values as data arguments or quoted environment variables
  without shell evaluation or ambiguous option parsing. Disable unneeded persisted
  checkout credentials.
- Pin actions and reusable workflows to verified full commit SHAs in every job;
  update them through reviewed automated pull requests and review source diffs.

## Task guidance

- Distinguish introduced, pre-existing, and infrastructure failures before
  retrying or modifying a check.
- Scope local linters and analyzers to the files CI checks, excluding ignored
  local folders, so local and CI results agree.
- Pin supported toolchains and restore dependencies reproducibly. Key caches by
  relevant inputs; support misses. Set timeouts; cancel obsolete checks without
  interrupting releases requiring serialization.
