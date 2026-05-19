---
sidebar_position: 19
title: location
---

# `location` feature

Foreground + background GPS, check-in geofence, manual location
pick. Drives visits, route logging, and equipment-audit photo
geo-tagging.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Selected location | `SelectedLocationRoute` | Pick a location on map | Agent |
| Selected manual locations | `SelectedManualLocationsRoute` | Manual lat/lng entry | Supervisor |

## Folder

```
lib/presentation/features/location/
├── bloc/
├── selected_manual/
│   └── selected_manual_locations_page.dart
├── pages/
└── widgets/
lib/domain/manager/location/
lib/data/data_source/service/location/
```

`LocationManager` (`lib/domain/manager/location/`) is the central
coordinator — wraps `location` + `geolocator`, exposes a single
stream of `LocationUpdate`s.

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `LocationRequested` | `LocationGranted / LocationDenied` | wraps `permission_handler` |
| `LocationManualPicked(latLng)` | `LocationPicked` | from a map screen |
| `LocationBackgroundEnabled(bool)` | re-emits | controls foreground service |

## Domain dependencies

| Usecase | Repository | Purpose |
|---|---|---|
| `GetCurrentLocationUseCase` | `LocationManager` | one-shot reading |
| `WatchLocationUseCase` | `LocationManager` | stream of updates |
| `LogVisitUseCase` | `ClientRepository` | persist a check-in (`POST /visits`) |

## Key flow — visit check-in

```mermaid
sequenceDiagram
  participant U as Agent
  participant P as ClientDetailPage
  participant LM as LocationManager
  participant DB as Floor
  participant API as api3
  U->>P: tap "check-in"
  P->>LM: getCurrent()
  LM-->>P: LocationUpdate(lat, lng)
  P->>DB: insert visit (pending=true)
  P->>API: POST /visits (async, fire-and-replay)
```

## Background tracking

`flutter_background_service` + `flutter_foreground_task`
keep a sticky foreground notification (Android) and a background
isolate alive for route logging. iOS uses background location
modes — see `ios/Runner/Info.plist` keys.

## Local persistence

Tables touched: `location` (route points), `client` (last-visit
timestamp).

## See also

- [Yandex Maps integration](../integrations/yandex-maps.md)
- [Platform permissions](../platform/permissions.md)
- [Client feature](./client.md)
- [Sync feature](./synchronize.md)

## Gotchas

- Permission is **not** "always" by default. The first time the
  user backgrounds the app, iOS prompts again; if denied,
  background route logging stops silently.
- Battery-saver modes on Android can suspend the foreground
  service after long idle — check `battery_plus` reading and warn
  the user when level is low.
- Manual lat/lng entry is for supervisor desk work — keep it
  guarded behind a role check.
