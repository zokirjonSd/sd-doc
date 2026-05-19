---
sidebar_position: 1
title: Architecture overview
audience: [mobile-engineers, tech-leads]
summary: Three-layer Clean Architecture (Presentation → Domain ← Data) with BLoC state, Floor offline cache, Dio API, and GetIt + Injectable DI gated by login state.
topics: [architecture, clean, bloc, floor, dio, di]
---

# Architecture overview

`sd-delivery` is a **Clean-Architecture Flutter app** in three rings:

```
Presentation  (BLoC + pages + widgets)
   ↓ depends on
Domain        (usecases + repository interfaces + models + mappers + streams)
   ↑ implements
Data          (repository impls + Floor DAOs + Dio services + DTOs)
```

Domain is the **stable centre** — it depends on nothing else.
Presentation and Data both depend on Domain, never on each other.

```mermaid
flowchart LR
  classDef pres fill:#cfe2ff,stroke:#0d6efd,color:#000
  classDef dom  fill:#fff3cd,stroke:#ffc107,color:#000
  classDef data fill:#d1e7dd,stroke:#198754,color:#000
  classDef ext  fill:#e9ecef,stroke:#6c757d,color:#000

  subgraph Presentation
    UI[Pages / Widgets]:::pres
    BLOC[BLoC: events / states]:::pres
  end
  subgraph Domain
    UC[Usecases]:::dom
    REPO[Repository interfaces]:::dom
    MAP[Mappers, models]:::dom
    STREAM[Stream controllers]:::dom
  end
  subgraph Data
    RIMPL[Repository impls]:::data
    DAO[Floor DAOs]:::data
    DIO[Dio services]:::data
    DTO[DTOs / entities]:::data
  end
  NET[(sd-main / api3)]:::ext
  SQL[(SQLite)]:::ext
  PLAT[Platform: BT printer, camera, GPS, FCM]:::ext

  UI --> BLOC --> UC --> REPO
  REPO --> RIMPL
  RIMPL --> DAO --> SQL
  RIMPL --> DIO --> NET
  RIMPL --> PLAT
  STREAM -. cross-feature events .- BLOC
```

## Tiers

### Presentation

- **Location:** `lib/presentation/`
- **Pattern:** one folder per feature (`features/<name>/`) with a
  `bloc/` subfolder, a `pages/` subfolder, and feature-local widgets.
- **Routing:** AutoRoute, 60+ routes registered in
  `lib/core/router/app_router.dart:1-66`.
- **App shell:** `lib/presentation/app.dart` wires
  `MaterialApp.router` with `AdaptiveTheme` and `EasyLocalization`.

### Domain

- **Location:** `lib/domain/`
- **Pieces:** `usecase/`, `repositories/`, `mapper/`, `model/`,
  `common/` (stream controllers), `manager/` (e.g. location manager).
- Usecases are stateless callables consumed by BLoCs. Repositories
  are abstract; impls live in `data/repository_impls/`.

### Data

- **Location:** `lib/data/`
- **Local cache:** Floor (SQLite) — DB class and DAOs in
  `lib/data/data_source/database/`.
- **Network:** Dio with interceptors (auth, base-URL,
  pretty logger, Chucker).
- **Errors:** `lib/data/error/` — repositories translate
  `DioException` and `DatabaseException` into the
  `AppException` hierarchy.

### Platform

- Direct plugin use is isolated in dedicated services under
  `lib/data/data_source/service/printer/`, `service/location/`, etc.
- Cross-cutting platform helpers live in `lib/utils/` and
  `lib/core/`.

## Feature inventory

The 25 feature folders under `lib/presentation/features/`, grouped:

| Group | Features |
|---|---|
| **Foundational** | `login`, `main`, `synchronize` |
| **Sales** | `order`, `client`, `product`, `payment`, `debtor`, `tara` |
| **Field ops** | `revise`, `defect`, `exchange`, `return`, `equipment`, `marking`, `qrcode` |
| **Planning** | `direction`, `task`, `kpi`, `board`, `total` |
| **Cross-cutting** | `location`, `check` (server), `bill`, `user`, `settings`, `support`, `weblink`, `log`, `home`, `more`, `selection`, `report` |

Full inventory with per-feature deep dives: [features/overview](../features/overview.md).

## Cross-cutting components

| Component | Where | Why it exists |
|---|---|---|
| `FlavorConfig` | `lib/data/utils/flavor/flavor_config.dart` | Per-tenant base URL, token, DB name. |
| Dio interceptors | `lib/data/data_source/provider/dio/interceptor/` | Auth header, base URL, logging, Chucker. |
| `AppDatabase` | `lib/data/data_source/database/app_database.dart` | Floor DB instance, migrations. |
| Stream controllers | `lib/domain/common/stream/` | Cross-feature event bus (`UpdateOrderStatusStreamController`, `LocationServiceStreamController`, ...). |
| `LocationManager` | `lib/domain/manager/location/` | Foreground / background GPS handling. |
| Printer service | `lib/data/data_source/service/printer/` and `lib/printer/` | ESC/POS templates + BT discovery. |
| DI modules | `lib/presentation/application/di/` | GetIt + Injectable, login-conditional graph. |
| Error mapping | `lib/data/error/` | Dio / DB / domain exception hierarchy. |

## Why this stack

- **Floor** over raw `sqflite`: type-safe DAOs, schema-versioned
  migrations, generated boilerplate.
- **BLoC** over `Provider` / `Riverpod`: event-sourced state model
  matches the offline-first sync flow (events queue, replay).
- **AutoRoute** over `go_router`: type-safe `@RoutePage` codegen
  and nested router for the bottom-bar in `main`.
- **GetIt + Injectable** over manual locator: gated module
  registration based on login state (see `lib/main.dart:69-86`).

ADR drafts: see
[`adr/flutter-clean-architecture.md`](../../adr/flutter-clean-architecture.md)
and [`adr/floor-vs-sqflite.md`](../../adr/floor-vs-sqflite.md).

## See also

- [Clean architecture](./clean-architecture.md)
- [Data layer](./data-layer.md)
- [Domain layer](./domain-layer.md)
- [Presentation layer](./presentation-layer.md)
- [DI](./di.md)
- [Offline and sync](./offline-and-sync.md)

## Gotchas

- The presentation → domain → data dependency direction is enforced
  only by code review — there is no `dependency_validator` check.
  A BLoC importing from `data/` is a smell; refactor through a
  usecase.
- "Feature-local widget" vs. "cross-feature widget" matters: see
  [presentation-layer](./presentation-layer.md#widget-placement-rule).
  When in doubt, keep it under `presentation/features/<f>/widgets/`.
- The DI graph differs by login state. If you add a new repository
  that needs the DB, register it in the **logged-in** branch in
  `lib/main.dart:69-86`, or it will crash on first call.
