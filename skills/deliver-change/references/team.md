# Coordinate a change with the team

The top-level agent coordinates. Read the applicable trusted project
instructions and [host guidance](hosts.md). Use the installed
`change-architect`, `change-implementer`, and `change-reviewer` profiles with
their configured models and effort. Scope each delegation to the same requested
change and wait for its result before starting the next dependent stage.

1. **Establish the target.** Identify the repository root, worktree and base
   revision. Inspect staged, unstaged and untracked paths to establish which work
   predates the task. Share the user's request and applicable constraints with
   each role, including subsequent user decisions. Pass only the source excerpts,
   paths and evidence needed for its work. Keep the current specification and
   handoffs in context or the plan the task already uses.
2. **Ask the Architect to specify the change.** Delegate the request, target
   and known constraints to [the Architect](roles/architect.md). Wait for
   numbered criteria, evidence needed and any genuine user decision. Resolve
   remaining user-owned questions in one batch where possible. Supply the answers
   to the Architect if they change the approach. Keep each criterion traceable to
   what the user asked for.
3. **Give the Implementer the edit.** Send the agreed specification, target,
   existing work, expected checks and authorized scope to
   [the Implementer](roles/implementer.md). Keep one writer per worktree.
   Wait for the Implementer to finish editing and report the resulting state
   with check results. If delegation uses a different working directory, ensure
   the resulting changes reach the intended review target with existing work
   intact before starting review.
4. **Get independent review.** Start [the Reviewer](roles/reviewer.md) in a
   fresh, non-forked context with access to the actual implementation target.
   Give it the user's request, agreed criteria, constraints, baseline and
   resulting working state, changed paths including untracked files, and brief
   check evidence. Record the state reviewed, such as the base revision, diff
   and untracked file contents or hashes. Leave out the other agents'
   conversation and conclusions about readiness. Wait for review and confirm
   that its inputs still match the current state. Mark the change ready for the
   user's acceptance only if the Reviewer approves the current state, every
   criterion has evidence, and every applicable required check passed.
5. **Resolve findings.** Return actionable blockers to the Implementer for
   correction and affected checks. If new evidence invalidates the design,
   return it to the Architect before authorizing changes to the specification.
   Escalate material changes to the user's scope, outcome or authority to the
   user. Ask the Reviewer to recheck the corrected state and any evidence the
   fixes affect. Allow two follow-up rounds total. Count reviews of a changed
   target and returns to the Architect or Implementer before the first review.
   A correction round includes all stages needed to resolve that handoff.
   Carry the count through specification changes and resumptions. Stop sooner
   if the same blocker recurs without a new way to resolve it. Report remaining
   blockers and the decision or evidence needed to continue.
6. **Report the outcome.** Map the criteria to changes and observed checks.
   Summarize decisions, the review verdict and resolved findings. Name any
   open blockers, assumptions, unavailable checks or steps, what remains
   uncertain and any user action needed. Preserve the verifier's suggested
   commit subject if its success conditions hold. Team delivery ends at the
   report for the user. Commits, merges, publication and deployment are outside
   these roles' assignments.

If a required profile, configured model or effort, tool, independent context, or
access to the target is unavailable, identify the affected stage and finish
independent work within scope. If discovered before implementation, pause the
team edit. If discovered later, report the result as awaiting that stage. A
host default, a role played in the parent session, an implementer's self-check,
or a review of a different tree cannot count as independent team verification.
Use standalone delivery for this task only if the user expressly authorizes the
exception and project policy permits it. Keep any findings and test evidence
that still cover the delivered state.
