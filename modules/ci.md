# CI workflows

## Core

- For a CI fix, validate locally and monitor the authorized push until checks
  pass or a blocker remains. For a status inquiry, inspect only.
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
- Run local linters and analyzers on the same files as CI. Exclude ignored
  local folders.
- Pin supported toolchains and restore dependencies reproducibly. Key caches by
  relevant inputs; support misses. Set timeouts; cancel obsolete checks without
  interrupting releases requiring serialization.
- Before pushing a fix, read every failed job's log and locally run the checks
  from jobs cancelled or skipped because of the failure.
- Before pushing, use CI's tool versions to run any applicable CI checks the
  local build skips. Include workflow linters, advisory lookups, and image scans
  when applicable. Rerun advisory and image scans even if their inputs are unchanged.
