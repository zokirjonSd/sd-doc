---
sidebar_position: 5
title: Presentation layer
---

# Presentation layer

`lib/presentation/` — every screen, every BLoC, every page widget.

## Folder shape

```
lib/presentation/
├── app.dart                       # MaterialApp.router + theme + l10n
├── application/
│   └── di/                        # GetIt modules (see di.md)
├── base/                          # shared base BLoC primitives, base widgets
├── support/                       # shared support widgets (loaders, etc.)
└── features/<name>/
    ├── bloc/
    │   ├── <name>_event.dart
    │   ├── <name>_state.dart
    │   └── <name>_bloc.dart
    ├── pages/                     # one page per route
    └── widgets/                   # feature-local widgets ONLY
```

## BLoC contract

Per feature:

- **Events** are sealed inputs from the UI (`Submit`, `Refresh`,
  `Pick(x)`, `Reset`).
- **States** are observable outputs (`Loading`, `Loaded(...)`,
  `Failure(...)`, often + a sub-state machine).
- **The BLoC** holds dependencies on **usecases** only — never on
  Dio, never on a DAO.

```dart
class OrderBloc extends Bloc<OrderEvent, OrderState> {
  final CreateOrderUseCase _create;
  final GetOrderUseCase _get;
  OrderBloc(this._create, this._get) : super(OrderInitial()) {
    on<OrderLoadRequested>(_onLoad);
    on<OrderSubmitted>(_onSubmit);
  }
  // ...
}
```

## Pages

- One `@RoutePage()` class per route.
- Holds `BlocProvider` for its feature's BLoC.
- Reads `Bloc` state via `BlocBuilder` / `BlocConsumer`.
- Triggers events via `context.read<MyBloc>().add(...)`.

## Widget placement rule

This is the **one rule** that drifts most often without enforcement:

> **Feature-only widgets live in `presentation/features/<f>/widgets/`,
> NOT in `lib/widgets/`.**

`lib/widgets/` is reserved for widgets used by **two or more
unrelated features**. Examples that belong there: a `TopSnackbar`
wrapper, a generic `EmptyState`, the brand button styles. Anything
that only exists because of `order` belongs in
`presentation/features/order/widgets/`.

Why this matters: misplaced widgets bloat `lib/widgets/` over
time and create false re-use (other features start importing
order-specific widgets and grow accidental coupling).

## Navigation

- **AutoRoute.** All routes are listed in
  `lib/core/router/app_router.dart:1-66`.
- Inside `Main` (the bottom-bar shell), there is a **nested router**
  with `Home`, `Outlets`, `Total`, `MoreMenu` as children. See
  `app_router.dart:14-19`.
- Navigation calls use `context.router.push(MyRoute(...))` — never
  `Navigator.push` (that bypasses the generated arg typing).

## Theming & localization

- `AdaptiveTheme` reads the saved mode in `main.dart:36` and is
  applied by `App`.
- `EasyLocalization` is configured for `ru` and `uz` (Russian
  default, Uzbek alt). Translations live in
  `assets/translations/{ru,uz}.json`.
- New keys must be added to **both** language files. Use
  `context.tr('key')` or `'key'.tr()`.

See [theming-and-localization](./theming-and-localization.md).

## Cross-feature communication

Two channels:

1. **Stream controllers** (event bus, in `domain/common/stream/`).
2. **Re-reading Floor** — when a sibling feature persists, the
   current page can re-query via its repository on a `route resume`
   callback. This is the offline-safe option.

Avoid `setState` callbacks across features, and never share a BLoC
between two unrelated features.

## See also

- [Routing](./routing.md)
- [DI](./di.md)
- [Theming and localization](./theming-and-localization.md)
- [Error handling](./error-handling.md)
- [Widgets catalog](../ui/widgets-catalog.md)

## Gotchas

- `BlocProvider` placed too high in the tree → state outlives the
  page → stale state after navigation back. Provide each BLoC at
  the page that owns it.
- A misplaced widget under `lib/widgets/` cannot be safely
  refactored later — by the time it's noticed, other features
  depend on it. Reject in code review on day 1.
- `context.tr` resolution happens at build time; passing a
  translated string up through a constructor freezes it at first
  build and won't update on language change.
