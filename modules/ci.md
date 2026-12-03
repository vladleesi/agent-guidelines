# CI workflows

## Core

- For CI verification, inspect checks and report status. For CI fixing,
  investigate, fix, validate locally, then push and monitor within authorization
  until checks pass or a blocker remains. CI tasks grant no deployment or release
  authority.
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

- Distinguish introduced, pre-existing, and infrastructure failures. Avoid redundant
  polling, unchanged checks, unbounded retries, and unrelated fixes.
- Pin supported toolchains and restore dependencies reproducibly. Key caches by
  relevant inputs; support misses. Set timeouts; cancel obsolete checks without
  interrupting releases requiring serialization.
