# Compose UI

## Core

- Exercise affected interactions, transitions and scrolling on the supported
  runtime test matrix. Validate hosts after integration changes. Report device
  and emulator gaps.
- Base Android rendering claims on physical-device before/after measurements
  with the same device, journeys and release or equivalently optimized build
  settings. Exclude debug and emulator timings. Identify unmeasured effects.

## Task guidance

- Render state and emit events. Hoist to the lowest owner needing control.
  Pass reusable components values and callbacks instead of screen dependencies.
- Keep side effects outside composable bodies. Key effects by restart inputs,
  dispose resources and listeners, and refresh callbacks without restarting.
- Use `remember` within composition, saveable state for suitable recreation
  needs and scoped holders for screen or business work. Keep state that must
  outlive a background action in the holder. Preserve back navigation,
  restoration and deep links.
- Design for available space, text scaling, localization, input methods and insets.
  Apply each window inset once, consuming what a parent already applied.
  Verify semantics, actions, focus and targets. Exercise relevant inputs and
  assistive technology when semantics or announcements change.
- Virtualize with lazy layouts when needed. Give heterogeneous items content
  types. Scope opt-ins narrowly.
- Lazy items compose before they are visible. Count impressions and start
  per-item work from visibility, not from an item's effects. Keep subcomposition,
  such as `BoxWithConstraints`, out of lazy items.
- Keep containers needed for semantics, clipping, insets or touch targets.
  Size image requests for display. Preserve variant, freshness and cache keys.
- Prefer existing modifiers. For custom behavior prefer `Modifier.Node` over
  `Modifier.composed`. Avoid unnecessary offscreen rendering while scrolling.
- For expensive recomposition, move work out or cache by input. Check compiler
  settings before memoizing. Verify declared stability. With strong skipping
  on, leave models holding collections unannotated unless a measurement shows
  a gain. Defer scroll, animation and pointer reads to layout or draw where
  possible. Use derived state for decisions changing less often than inputs.
- Attribute slow frames with matched Android runs and traces. Use overdraw
  diagnostically. Remove fills only with correct visual coverage through
  startup, transitions and insets.
- When journeys affect existing Baseline Profiles, update coverage and regenerate
  or report the gap.
- With screenshot tests, cover supported themes, font scales and window classes
  for changed shared components and screens. Review image diffs before accepting
  intentional changes only.
