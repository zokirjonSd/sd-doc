---
sidebar_position: 3
title: main
---

# `main` feature

The bottom-bar shell after login. Hosts a nested AutoRouter with
four children: `Home`, `Outlets`, `Total`, `MoreMenu`.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Main shell | `MainRoute` | Bottom-bar container | all |
| Home tab | `HomeRoute` | Day overview, KPI hero, quick actions | Agent, Expeditor |
| Outlets tab | `OutletsRoute` | Today's clients (list + map) | Agent, Expeditor |
| Total tab | `TotalRoute` | Day totals (orders, payments) | Agent, Expeditor |
| More menu | `MoreMenuRoute` | Settings, support, logout, secondary features | all |

## Folder

```
lib/presentation/features/main/
├── bloc/
├── pages/
│   └── main_page.dart
└── widgets/
lib/presentation/features/home/
lib/presentation/features/more/
```

Nested router config: `lib/core/router/app_router.dart:14-19`.

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `MainTabChanged(index)` | `MainState(activeTab)` | switches bottom-bar tab |
| `MainSyncIndicatorTapped` | navigates to `SynchronizeRoute` | sync entry-point |

## Domain dependencies

| Usecase | Repository | Purpose |
|---|---|---|
| `GetTodayPlanUseCase` | `KpiRepository` | drives Home hero |
| `GetTodayVisitsUseCase` | `ClientRepository` | drives Outlets tab |

## Key flow — entering Main after login

```mermaid
sequenceDiagram
  participant Ph as Phoenix
  participant Boot as main()
  participant FC as FlavorConfig
  participant Sync as SyncBloc
  participant M as MainPage

  Ph->>Boot: restart
  Boot->>FC: initialize()
  Boot->>Boot: _initializeGetIt(isLogin=true)
  Boot->>M: navigate to MainRoute
  alt isNewDay
    M->>Sync: trigger SyncRequested
  end
```

## Local persistence

- `SharedPreferences key `home.lastSeenTab`` (if implemented) —
  remember last active bottom-bar tab across cold starts.
- No DB writes from `main` itself.

## See also

- [Sync feature](./synchronize.md)
- [Home / KPI](./kpi.md)
- [Client feature](./client.md)
- [Routing](../architecture/routing.md)

## Gotchas

- The nested router is a separate `RouterDelegate` — popping past
  the bottom tabs lands on the root route stack, not on a previous
  bottom tab. Use `context.router.popUntilRoot()` carefully.
- The "sync indicator" in the top bar reads from the
  `SyncStateStreamController`. If the stream isn't registered in
  DI, the indicator silently shows the initial state.
