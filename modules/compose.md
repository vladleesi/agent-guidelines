# Compose UI

## Core

- Apply these rules to changed code. Get approval before broadening scope for
  unrelated UI cleanup or rendering investigation.
- Exercise affected interactions, transitions, and scrolling on the project's
  supported runtime test matrix. Validate platform hosts when integration changes.
  Report missing runtime evidence and investigate material jank regressions.
- Base Android rendering-performance claims on physical-device before/after
  comparisons with the same device, journeys, and release/equivalently optimized build
  settings. Debug/emulator timings do not establish production performance;
  state when effects are unmeasured.

## Task guidance

- Render state and emit events; hoist state to the lowest owner needing control.
  Pass values/callbacks to reusable components rather than acquiring screen dependencies.
- Keep external side effects out of composable bodies. Key effects by restart
  inputs; dispose listeners/resources and use updated callbacks without restarting.
- Match state lifetime: `remember` for composition, saveable state for suitable
  recreation needs, scoped holders for screen/business work. Collect with lifecycle
  awareness where supported; deliberately scope navigation-entry holders. Preserve
  back navigation, restoration, and deep links.
- Reuse theme tokens (including spacing/shapes), resources, and components. Lay
  out by available constraints; account for text scaling, localization, input
  methods, and window insets rather than device labels/assumed sizes.
- Verify affected semantics, actions, focus, and interaction targets. Exercise
  relevant input methods and assistive technology when semantics or announcements change.
- Use lazy layouts where collections need virtualization. Use stable unique keys
  for moving items and content types for heterogeneous structures. Tune supported
  cache windows against representative frame timing and memory. Scope opt-ins narrowly.
- Move costly repeated work out of composition or cache it with correct inputs.
  Check compiler settings before adding memoization. Honor stability contracts.
- Defer scroll/animation/pointer reads to layout/draw lambdas (`Modifier.offset { }`,
  `graphicsLayer { }`, `drawBehind { }`) when composition does not need them. Use
  derived state when composition decisions change less often than inputs:
  `derivedStateOf`, or `computedStateOf` for cheap derivations where supported.
- Keep wrappers that serve a layout or semantics purpose. Size image requests for
  the display and preserve the loader's variant, freshness, and cache key contracts.
- Prefer existing modifiers; implement custom behavior with `Modifier.Node` over
  `Modifier.composed`. Avoid unnecessary offscreen rendering in scrolling content
  (large translucent layers, blur, shadows, `CompositingStrategy.Offscreen`).
- During Android rendering investigations, use matched runs and traces to attribute
  slow frames. Use overdraw as a diagnostic. Remove redundant fills only when visual
  coverage remains correct through startup, transitions, and insets.
- When a changed application journey affects the existing Baseline Profile
  workflow, update its coverage and regenerate the profile in its own commit, or
  report the gap.
- Where shared components or screens change often, keep screenshot tests across
  supported themes, font scales, and window size classes; propose them before a
  broad redesign if absent. Update baselines only for intended changes after
  reviewing the image diffs.
