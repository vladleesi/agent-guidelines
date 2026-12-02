# General engineering

## Core

- Preserve unrelated changes and out-of-scope behavior; update affected callers,
  configuration, and docs without incidental rewrites or upgrades.
- Follow project conventions and recorded decisions, including rejected directions.
  Reopen one only on request or when new requirements or evidence change correctness
  or risk; name the change. Check recorded context before asking what it answers.
  Get approval for project-wide convention changes and material scope expansion.
- Identify callers and supported contracts before changing public APIs, commands,
  configuration, events, or persisted formats. Preserve supported old inputs and
  mixed-version behavior, or follow an approved migration with verification and
  user-facing notes.
- For optimization, preserve behavior and prefer the smallest coherent change.
  Measure the affected path under representative conditions. Get approval before
  expanding scope or taking on material architecture, dependency, or operational risk.
- When asked to revert an optimization, restore the prior design and behavior,
  remove additions used solely by it, and validate the restored state.
- Keep docs accurate: preserve behavior, safeguards, API/protocol contracts,
  prerequisites, security limitations, data-loss warnings, and recovery steps;
  add no unsupported claims. Preserve license/copyright notices, attribution,
  published release history, and legitimate contributor and support information.
  Update generated specifications at their source. Keep agent instruction changes
  within scope. After restructuring, check affected links, anchors, and examples.

## Task guidance

- When a lasting decision is made or a direction rejected, record it with the
  reason in the project's decision record, not only in chat; propose one (e.g.,
  `docs/decisions.md`) if none exists. Keep agent instructions to rules and pointers.
  Create no files for trivial preferences.
- Name parameters/properties by content (`snapshotJson`, `gameId`); document
  sources or formats the name does not convey. Use clear control flow; explain
  non-obvious constraints rather than syntax.
- Separate independently changing concerns where it reduces coupling. Make
  consequential dependencies explicit and add layers only for a real boundary
  or substitution.
- Reuse suitable code, standard libraries, and platform APIs. Add or suggest tools,
  dependencies, abstractions, services, or processes only when current needs or
  concrete risks justify them; choose the simplest adequate solution. Do not repeat
  unrelated suggestions.
- Model meaningful states and failures; distinguish absent, empty, invalid, and
  failed results where needed. Never silently replace failures with successful
  defaults or discard error context.
- Give resources an owner and cleanup on success, failure, and cancellation;
  define ordering for shared mutable state and overlapping work.
- Optimize measured bottlenecks with representative workloads. Define cache
  lifetime, keys, and invalidation; avoid speculative complexity.
- Write for the intended audience in the project's established voice. Use concrete,
  supported claims and working examples. State uncertainty that affects decisions.
  Replace stale or repetitive explanations within scope and keep prerequisites
  where readers need them.
- Update affected docs and published content with changes to setup, usage,
  contracts, limitations, descriptions, examples, versions, and compatibility.
  Reuse site architecture, styling, generator, and validation; add no unrelated site.
