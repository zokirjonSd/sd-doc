---
sidebar_position: 6
title: Routing
---

# Routing

`sd-delivery` uses [auto_route](https://pub.dev/packages/auto_route)
(v7.8.4) for type-safe declarative navigation.

## Configuration

`lib/core/router/`:

```
app_router.dart        # @AutoRouterConfig — list of @AutoRoute(...)
app_router.gr.dart     # generated — DO NOT EDIT
```

`AppRouter` registers ~60 routes
(`lib/core/router/app_router.dart:11-65`):

- The initial route is `CheckSeverRoute` — the user picks / confirms
  the tenant URL before login.
- After login, the app pushes `MainRoute` which **hosts a nested
  router** with four children: `HomeRoute`, `OutletsRoute`,
  `TotalRoute`, `MoreMenuRoute`. See `app_router.dart:14-19`.
- All other routes (order detail, payment manage, debtor list,
  KPI, ...) sit at the root level.

## Adding a new route

1. Mark the page widget with `@RoutePage()`.
2. Add `AutoRoute(page: <NameRoute>.page)` to the routes list in
   `app_router.dart`.
3. Run `dart run build_runner build --delete-conflicting-outputs`.
4. Use `context.router.push(<Name>Route(...))` from anywhere.

## Guards

There is **no `AutoRouteGuard` subclass** today. Auth gating is
done by the entry route: `CheckSeverRoute` reads `FlavorConfig.isLogin`
and routes to either `LoginRoute` or directly into `MainRoute`.

If you need a finer guard (e.g. supervisor-only screens), add an
`AutoRouteGuard` subclass and attach it to the relevant route.

## Deep links / WebLinks

The `weblink` feature handles in-app deep navigation triggered by
push notifications or external URLs. See
[features/weblink](../features/weblink.md).

## Nested router pattern

```mermaid
flowchart LR
  Root[Root router] --> Main[MainRoute]
  Main --> Home[HomeRoute]
  Main --> Outlets[OutletsRoute]
  Main --> Total[TotalRoute]
  Main --> More[MoreMenuRoute]
  Root --> Order[OrderManageRoute]
  Root --> Client[ClientDetailRoute]
  Root --> Payment[PaymentManageRoute]
  Root --> Sync[SynchronizeRoute]
```

A child page can `context.router.parent()` to push into the root.

## See also

- [Presentation layer](./presentation-layer.md)
- [WebLink feature](../features/weblink.md)
- [Login feature](../features/login.md)

## Gotchas

- After editing `app_router.dart`, missing a `build_runner` run
  fails at runtime with `No route found for ...` — analyzer
  does not catch it.
- AutoRoute v7 routes use `<Name>Route` (camelCase suffix), not
  `<Name>RouteInfo`. The generator picks up the page class name.
- `context.router.replace` clears history — calling it during
  login flow on the wrong tick traps users on an empty stack with
  no back button.
