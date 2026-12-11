# General engineering

## Core

- Follow conventions and recorded decisions, including rejected directions.
  Reopen one only on request or when new evidence changes correctness or risk.
  Explain why. Get approval for project-wide convention changes.
- Update callers, configuration, and docs affected by a change. Before changing
  public APIs, commands, configuration, events, or persisted formats, identify
  callers and supported contracts; preserve supported old inputs and
  mixed-version behavior, or follow an approved migration with user-facing notes.
- Do not replace failures with successful-looking defaults, placeholder data, or
  swallowed exceptions; propagate or report errors with their context.
- Keep safety, security, and data-loss warnings, recovery steps, copyright and
  license notices, attribution, and release notes; add no unsupported claims.

## Task guidance

- When the user makes or rejects a project-level decision and the project keeps a
  decision record, add it there with the reason. Create no record unasked.
- Before adding a dependency, service, or abstraction, identify the concrete
  constraint the existing implementation cannot meet.
- Preserve distinctions callers rely on between absent, empty, invalid, and
  failed results. Give shared resources a cleanup owner and define what happens
  when operations overlap or are cancelled.
- Measure optimizations on the affected workload. Define cache lifetime, keys
  and invalidation. Get approval for material architecture, dependency, or
  operational risk.
- When reverting a change, remove code used only by that change and validate
  the restored behavior.
- Name parameters, properties, locals, and test helpers for the value they hold.
  Name a collection for its elements, and when a scope holds several values of
  one kind, name each for its role. Never reuse a domain term for a different
  kind of value. Check every name you add or change before handing work back.
- In code comments and API docs, state why the code exists or departs from the
  obvious, such as the failure it prevents or the platform behavior it works
  around. Describe how only where the code cannot show it.
- Match project prose to its audience and established voice. Keep prerequisites
  near the steps that need them and use examples you have run. Update generated
  specifications at their source and check affected links, anchors, and examples.
