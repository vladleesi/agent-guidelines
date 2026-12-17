# Security and dependencies

## Core

- Validate untrusted config, paths, URLs, payload sizes, and external responses at
  trust boundaries. Parse safely, parameterize queries, and escape for the output
  destination; input filtering is insufficient.
- Enforce authentication and resource-level authorization on the trusted server
  across all transports for protected operations. Deny by default; client UI,
  CORS, and hidden endpoints cannot authorize access.
- Never commit credentials. Keep secrets out of URLs, client bundles, logs,
  errors, and public artifacts; use established secret management, least
  privilege, and limited lifetimes where supported. Access only task-required
  secrets and verify redaction before sharing.
- Before committing or sharing, run the project's secret scanner when present and
  review changed content, including config, fixtures, logs, and generated
  artifacts, for secrets and private identifiers; `.gitignore` is insufficient.
  Use placeholders or synthetic data; keep intentional public contacts.
- Report exposed secrets' locations without values and recommend revoking or
  rotating them; removing a secret from files or history does not invalidate it.
  History cleanup requires separate explicit authorization.
- Use maintained cryptography/authentication implementations; preserve secure
  randomness, required constant-time verification, and certificate validation.
  Never invent protocols or disable protections to fix integration failures.
- Before adding a dependency, confirm in its official registry that it exists and
  is the intended project; do not add a package only because generated code
  imports it. Use the ecosystem's lock workflow and review resolved changes,
  advisories, install hooks, and licenses before adoption or upgrades.
- Distinguish scanner failure from clean results; never suppress findings to pass CI.

## Task guidance

- Match browser defenses to threats: safe DOM sinks, restricted content policy,
  secure cookie attributes, CSRF protection, and deliberate authenticated-response
  caching. Browser storage is not a secret vault.
- Record provenance, licenses, and required notices for copied code, fonts, icons,
  assets, and data using existing project mechanisms. Verify intended use and
  redistribution permissions; the project license need not cover third-party work.
- Prioritize exploitable vulnerabilities and affected deployment paths; scope,
  justify, and revisit exceptions. Accept a scanner finding only with the user's
  approval, as an entry for that one finding with its reason and an expiry the
  scanner enforces. State the last day it covers. Reuse checks; propose scanners only for concrete
  risks or coverage gaps without overlapping checks/config noise.
