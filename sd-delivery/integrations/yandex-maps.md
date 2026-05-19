---
sidebar_position: 1
title: Yandex Maps / OSM
---

# Maps integration

The app uses **`flutter_map`** (OSM tiles) with marker clustering
plus **`map_launcher`** for external navigation. Yandex MapKit is
referenced as the original design intent but the active runtime is
`flutter_map`.

## Packages

| Package | Version | Role |
|---|---|---|
| `flutter_map` | 7.0.2 | OSM tile rendering |
| `flutter_map_animations` | 0.7.1 | Marker animation |
| `flutter_map_marker_cluster` | 1.4.0 | Clustering |
| `latlong2` | 0.9.1 | Coordinate maths |
| `map_launcher` | 3.5.0 | Open Google/Yandex/Apple Maps externally |
| `geolocator` | 14.0.2 | High-accuracy GPS |
| `location` | 8.0.1 | Lower-level location plugin |

## Where used

- `ClientListMapRoute` — today's outlets clustered
- `ClientMapRoute` — single outlet
- `SelectedLocationRoute` — pick a point on map
- `SelectedManualLocationsRoute` — manual lat/lng (supervisor)

## Key flow — open external nav

```mermaid
sequenceDiagram
  participant U as Agent
  participant P as ClientMapPage
  participant ML as map_launcher
  participant OS as OS map app
  U->>P: tap "Navigate"
  P->>ML: launchMap(target)
  ML-->>OS: open Google Maps / Yandex / Apple
```

## Tile source

OSM tile servers by default. For Yandex tiles, swap the
`TileLayer.urlTemplate` — note Yandex's TOS for tile usage; verify
licence before deploying.

## See also

- [Location feature](../features/location.md)
- [Platform permissions](../platform/permissions.md)
- [Client feature](../features/client.md)

## Gotchas

- High-frequency marker updates over `flutter_map` cause noticeable
  CPU on lower-tier devices. Use `flutter_map_animations` and
  clustering to keep redraws cheap.
- `map_launcher` requires the target app's URL scheme to be in iOS
  `LSApplicationQueriesSchemes` — see `ios/Runner/Info.plist`.
- Tile cache footprint can balloon — clamp via `cached_network_image`
  or a periodic clear in the settings page.
