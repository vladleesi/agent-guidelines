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
- When approaches differ, choose the one with fewer security and performance
  risks. State the trade-off.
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
- Name parameters, properties, locals, and test helpers for their values.
  Name collections for their elements. Distinguish values of the same kind
  in one scope by role. Never reuse a domain term for a different kind of
  value. Review every new or changed name before handoff.
- Name source files for the declared type or the shared purpose of their
  functions. Put helpers that no feature depends on in a generically named
  file at the lowest level that uses them. Never put them in a feature's file.
- In code comments and API docs, explain why the code exists or departs from
  the obvious. Describe how it works only when the code cannot show it.
- Match project prose to its audience and established voice. Keep prerequisites
  near the steps that need them and use examples you have run. Update generated
  specifications at their source and check affected links, anchors, and examples.
