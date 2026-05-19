---
sidebar_position: 3
title: Coding standards
---

# Coding standards

Conventions that keep the codebase coherent across many features.

## Linting

`flutter_lints` is the baseline (declared in
`dev_dependencies` and `analysis_options.yaml`). Anything analyzer
flags must be fixed or explicitly suppressed with a justification.

```bash
flutter analyze
```

## Layering

- Domain → no Flutter, no Dio, no Floor.
- Data ← only used by repositories. Don't import DAOs from a BLoC.
- Presentation ← imports `domain/` and `core/`, not `data/`.

See [clean-architecture](../architecture/clean-architecture.md).

## Widget placement

**Feature-only widgets live in `presentation/features/<f>/widgets/`,
not in `lib/widgets/`.** See
[presentation-layer](../architecture/presentation-layer.md#widget-placement-rule).

## BLoC conventions

- One BLoC per feature surface. Don't share BLoCs across unrelated
  features.
- Events / states are `Equatable`.
- States are sealed-like (one base class, several subtypes).
- Side effects go through usecases, not directly in the BLoC.

## Error conventions

`showErrorSnackBar` is the **error indicator**. Don't repurpose
it for warnings or info. See
[error-handling](../architecture/error-handling.md).

## Money / decimals

Use the `decimal` package for prices, quantities, and totals.
`double` is acceptable for display strings only.

## Localization

Every user-facing string goes through `tr()`. Two language files
(`ru.json`, `uz.json`) must be updated together. See
[theming-and-localization](../architecture/theming-and-localization.md).

## Code generation

Run `dart run build_runner build --delete-conflicting-outputs`
after touching:

- A Floor entity / DAO
- A `@RoutePage`
- An `@injectable` class

Generated files are not edited by hand.

## Naming

| Concept | Convention |
|---|---|
| Files | `snake_case.dart` |
| Classes | `UpperCamelCase` |
| Vars / fns | `lowerCamelCase` |
| Const ints / strings | `lowerCamelCase` (not SCREAMING_SNAKE) |
| BLoC events | `<Feature><Action>` past tense (`OrderSubmitted`) |
| BLoC states | `<Feature><State>` (`OrderSubmitting`, `OrderSubmitted`) |

## Comments

Default to **no comments**. Only explain a non-obvious *why* —
hidden constraint, ordering requirement, gotcha that bit someone.

## Imports

- Prefer relative imports inside the same feature.
- Absolute (`package:app_sales_doctor_delivery/...`) for
  cross-feature.

## See also

- [Architecture overview](../architecture/overview.md)
- [Presentation layer](../architecture/presentation-layer.md)
- [Testing](./testing.md)

## Gotchas

- Mixed absolute / relative imports in one file makes auto-fix
  rewrites unstable. Pick one style per file.
- `Equatable` requires `props` — forgetting it means BLoC
  state diffing silently fails to deduplicate emits.
- `analyzer` won't catch a missing `build_runner` run; CI should
  fail if `.g.dart` files are out of sync.
