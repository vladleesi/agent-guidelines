# Web frontend

## Core

- For public indexable pages, validate output and links; never invent facts or
  freshness signals.

## Task guidance

- Prefer semantic HTML and native controls. Verify accessible names, focus,
  keyboard use, and relevant loading, empty, invalid, and failure states.
  Exercise assistive technology when semantics or announcements change. Run the
  project's accessibility checks when configured.
- Lay out by available space and content; check text zoom, contrast, reduced motion,
  themes, and input methods. Preserve essential content/links without JavaScript
  where progressive enhancement is supported. Reuse existing design tokens and
  components.
- Where visual regression tests exist, cover the supported themes, viewport
  widths, and zoom levels for changed shared components or pages. Update
  baselines only for intended changes after reviewing the image diffs.
- Clean up listeners, observers, timers, and obsolete requests; prevent duplicate
  subscriptions and stale responses overwriting new state. Isolate storage/network
  failures from unrelated interactions. Register scroll, touch, and wheel listeners
  as passive unless they call `preventDefault()`.
- Derive values from component inputs and shared state during rendering.
  Do not copy them into local state. Run work triggered by a user action in
  its event handler. Reserve effects and watchers for external systems.
- Define components at module scope.
- Preserve history, reloadable deep links, and URL/base-path contracts. Persist
  the navigation information needed after reload.
- At startup, read one-shot URL values once before routing or history
  synchronization rewrites the address. Then remove those values from the URL.
  Test by loading the URL directly.
- Measure production output before optimizing. Reserve media dimensions, size/
  compress assets, and defer noncritical work; avoid speculative preloading/caching.
  Use immutable caching only for URLs whose contents never change. Set HTML
  freshness and asset retention so supported clients can load the URLs they receive.
- Verify how the deployed host applies generated rules, including headers,
  redirects, and routes. Never rely on the host merging duplicate rules for
  one path pattern.
- For public indexable pages, keep titles, descriptions, canonicals, structured
  data, feeds, and sitemaps accurate and consistent with visible content.
