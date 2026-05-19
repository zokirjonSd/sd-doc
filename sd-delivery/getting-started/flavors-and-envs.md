---
sidebar_position: 3
title: Flavors and environments
---

# Flavors and environments

`sd-delivery` does not use Flutter flavors in the
classic `--flavor prod` sense — the active API base URL, tenant,
language, and login state are stored in `SharedPreferences` and
read at boot through `FlavorConfig`.

## `FlavorConfig` at a glance

```
lib/data/utils/flavor/
├── flavor_config.dart      # static facade
└── flavor_values.dart      # holds raw values, loaded from SharedPreferences
```

Initialisation: `FlavorConfig.initialize()` is called once from
`main.dart:38`, before any DI module is registered.

### Exposed getters

| Getter | Type | Source |
|---|---|---|
| `apiBaseUrl` | `String` | preference `auth.baseUrl` |
| `token` | `String` | preference `auth.token` |
| `isLogin` | `bool` | preference `auth.isLogin` |
| `hasUsers` | `bool` | runtime flag (does the DB have any user rows) |
| `databaseName` | `String` | preference `auth.databaseName` (per-tenant) |
| `isNewDay` | `bool` | derived from `sync.lastSyncTime` |
| `langCode` | `String` | preference `language.code` |

See `lib/data/utils/flavor/flavor_config.dart:1-100`.

## How environments switch

There is no dedicated "dev / staging / prod" enum. Instead:

1. The server selector screen
   (`presentation/features/server/check_sever_page.dart`) lets the
   user paste / pick a base URL.
2. That URL is persisted via `FlavorConfig.updateApiBaseUrl(...)`
   (`flavor_config.dart:44`).
3. The Dio `BaseUrlInterceptor` is hot-patched in the same call so
   every subsequent request goes to the new tenant.

```mermaid
sequenceDiagram
  participant U as User
  participant CS as CheckSeverPage
  participant FC as FlavorConfig
  participant BUI as BaseUrlInterceptor
  participant SP as SharedPreferences

  U->>CS: enters / scans tenant URL
  CS->>FC: updateApiBaseUrl(url)
  FC->>BUI: updateBaseUrl(url)
  FC->>SP: setString(auth.baseUrl)
```

## Per-tenant database name

Each tenant gets its own SQLite file. The DB name is derived from
the chosen URL and stored in `databaseName`. Switching tenants
means switching DB files — there is **no cross-tenant data leak**
through SQLite, but the user must log out + back in for the new
DB to be opened (see [offline-and-sync](../architecture/offline-and-sync.md)).

## Build modes

| Mode | When | Crashlytics | Logging |
|---|---|---|---|
| `flutter run` (debug) | dev | off (`!kDebugMode` gate in `main.dart:59`) | `pretty_dio_logger`, `chucker_flutter` on |
| `flutter run --profile` | perf | off | minimal |
| `flutter run --release` | release | on | minimal |

## See also

- [Build and release](./build-and-release.md)
- [Offline and sync](../architecture/offline-and-sync.md)
- [Security](../security.md)

## Gotchas

- `FlavorConfig` getters return defaults if you read them before
  `initialize()`. Never call them from a top-level `final` outside
  the bootstrap.
- Changing the base URL **at runtime** updates the interceptor but
  **does not** close existing Dio CancelTokens — in-flight requests
  finish against the old host.
- The `isNewDay` flag is recalculated from `lastSyncTime` whenever
  it is read — a paused app at midnight will silently flip and
  trigger a "new day" sync prompt.
