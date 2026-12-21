# CI workflows

## Core

- For CI fixes, validate locally and monitor the authorized push until checks
  pass or a blocker remains. For status inquiries, inspect only. Read Task
  guidance before pushing for required local checks.
- Check PRs and each published or deployed revision. Build once and promote
  the checked artifact where practical. Never rely on another commit's status.
- Minimize CI permissions and secrets. Separate untrusted contribution checks
  from privileged publication. Never run untrusted code or artifacts with
  privileged `pull_request_target` or `workflow_run` credentials.
- Pass untrusted events as data arguments or quoted environment variables
  without shell evaluation or ambiguous option parsing. Disable unnecessary
  persisted checkout credentials.
- Pin actions and reusable workflows to verified full commit SHAs in every job.
  Update via reviewed automated PRs and inspect source diffs.

## Task guidance

- Distinguish introduced, pre-existing and infrastructure failures before
  retrying or modifying checks.
- Match CI's file scope for local linters and analyzers. Exclude ignored folders.
- Pin supported toolchains and restore dependencies reproducibly. Key caches by
  inputs and handle misses. Set timeouts. Cancel obsolete checks without
  interrupting serialized releases.
- Before pushing, use CI's tool versions to run applicable checks omitted
  locally, including workflow linters. Always rerun applicable advisory and
  image scans. For CI fixes, inspect every failed job log and run skipped
  or cancelled checks locally.
