# Security and dependencies

## Core

- Validate untrusted config, paths, URLs, payload sizes and responses at trust
  boundaries. Parse safely, parameterize queries and escape for the destination
  even after filtering.
- Enforce authentication and resource-level authorization server-side across
  transports. Deny by default. Never rely on UI, CORS or hidden endpoints
  for access control.
- Never commit credentials. Exclude secrets from URLs, bundles, logs, errors
  and public artifacts. Use managed secrets, least privilege and limited lifetimes
  where supported. Access only necessary secrets. Verify redaction before sharing.
- When a change adds collected data, a device permission or a third-party SDK,
  update the privacy policy and store data declarations with it.
- Before commits or sharing, run configured secret scans and review all changed
  content including ignored files, config, fixtures, logs and generated artifacts
  for secrets and private identifiers. Use synthetic data or placeholders,
  preserving intentional public contacts.
- Report exposed secrets' locations without values. Recommend revoking or
  rotating even after removal. History cleanup requires separate explicit authorization.
- Use maintained cryptography and authentication. Preserve secure randomness,
  required constant-time checks and certificate validation. Never invent protocols
  or disable protections to fix integration failures.
- Before adding a dependency, verify in its official registry that the package
  exists and is the intended project. Never add it solely because generated
  code imports it. Follow the ecosystem's lockfile workflow. Review resolved
  changes, advisories, install hooks and licenses before adoption or upgrade.
- Distinguish failed scans from clean results and never suppress findings to pass CI.
  For accepted risks, use one exception per finding. Require user approval,
  a recorded reason and scanner-enforced expiry for each. State the last
  covered day and revisit exceptions.

## Task guidance

- Use safe DOM sinks, a restrictive content security policy, secure cookie
  attributes and CSRF defenses where appropriate. Decide whether and where
  authenticated responses may be cached. Never rely on browser storage to
  protect secrets.
- Verify rights to use and redistribute copied code, assets and data separately
  from the project license. Record provenance, licenses and required notices
  through project mechanisms.
- Generate data derived from external standards with a checked-in script from
  a pinned, hash-verified source, and check it for drift in the project's
  automated checks where it has them.
- Prioritize exploitable vulnerabilities and affected deployments. Reuse
  existing checks. Propose a new scanner only for a specific risk or coverage
  gap. Avoid duplicate checks and unnecessary configuration.
