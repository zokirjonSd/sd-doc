---
sidebar_position: 1
title: Design system
---

# Design system

`sd-delivery` uses a light theme as primary and a dark theme via
`adaptive_theme`. Tokens (colors, spacing, typography) live in
`lib/core/themes/` and `lib/core/colors/`.

## Colour tokens

Defined in `lib/core/colors/`. The brand palette covers:

- Primary (action) — brand blue
- Success — green (paid / completed)
- Warning — amber (pending / partial)
- Danger — red (errors, debt)
- Neutral 50–900 — text, dividers, surfaces

Always reference tokens, never hex codes inline. A misnamed token
caught in review is cheap; an inline hex propagated to ten widgets
is expensive.

## Typography

Material text theme defined in `lib/core/themes/`. Use semantic
slots (`titleLarge`, `bodyMedium`, etc.) over arbitrary sizes.

## Spacing

A small set of constants (`Spacing.s4`, `s8`, `s12`, `s16`, `s24`,
`s32`) — found in `lib/core/extensions/` or `lib/const/`. Custom
in-line values should be code-review red flags.

## Icons

Mixed: `cupertino_icons` for system, `flutter_svg` for custom brand
icons (in `assets/icons/`). Bottom-bar, header, main, more-menu
icons are grouped under `assets/icons/`.

## Components

Cross-feature widgets live in `lib/widgets/` and shared base
widgets in `lib/presentation/base/` and `lib/presentation/support/`.

> Feature-only widgets do NOT live in `lib/widgets/`. See
> [presentation-layer](../architecture/presentation-layer.md#widget-placement-rule).

## See also

- [Widgets catalog](./widgets-catalog.md)
- [Theming and localization](../architecture/theming-and-localization.md)
- [Presentation layer](../architecture/presentation-layer.md)

## Gotchas

- `adaptive_theme` swaps the theme at the top of the tree; widgets
  that capture colors into local final fields freeze on first
  build. Re-read on rebuild via `Theme.of(context)`.
- Dark mode coverage drifts over time — every new screen needs a
  dark-mode pass.
- SVGs through `flutter_svg` render but **do not** cache cross-platform
  paths efficiently in lists — consider a `RepaintBoundary` for
  long scrolling pages.
