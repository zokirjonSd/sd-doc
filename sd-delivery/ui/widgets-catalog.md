---
sidebar_position: 2
title: Widgets catalog
---

# Widgets catalog

A partial catalog of cross-feature widgets — anything used by two
or more unrelated features.

## Where they live

```
lib/widgets/                     # truly cross-feature only
lib/presentation/base/           # shared base primitives (BaseBloc, BaseStateMixin, ...)
lib/presentation/support/        # shared support widgets (full-screen loaders, errors)
```

> Reminder: **feature-only widgets do NOT live in `lib/widgets/`.**
> See [presentation-layer](../architecture/presentation-layer.md#widget-placement-rule).

## Common widgets

| Widget | Lives in | Used by |
|---|---|---|
| `TopSnackbar` (success / info) | `lib/widgets/` | many |
| `ErrorSnackbar` helper | `lib/widgets/` | all error flows |
| `EmptyState` | `lib/widgets/` | list pages |
| `LoadingIndicator` | `lib/presentation/support/` | most pages |
| `RetryView` | `lib/presentation/support/` | network-bound pages |
| `ActionTile` | `lib/presentation/features/client/info/` | client photo sheet (feature-local — see commit `e4d277631`) |

## `showErrorSnackBar`

The canonical error-display helper. Treat any call site as a
**user-visible error**. See
[error-handling](../architecture/error-handling.md).

## `ActionTile` (case study in placement)

Earlier in the project, the client photo action sheet was a
candidate for `lib/widgets/`. It was correctly moved into
`presentation/features/client/info/widgets/` because it is only
used inside the client feature. Commit `e4d277631` documents the
move; the rule is **stay in the feature folder unless and until a
second unrelated caller emerges**.

## See also

- [Design system](./design-system.md)
- [Client feature](../features/client.md)
- [Presentation layer](../architecture/presentation-layer.md)

## Gotchas

- Adding a widget to `lib/widgets/` "just in case" creates phantom
  reuse — other features start importing it, then it can't be moved
  back.
- A widget that takes a feature-specific model as a parameter
  belongs in that feature; abstract it through a primitive type if
  it really is shared.
