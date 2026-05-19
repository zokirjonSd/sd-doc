---
sidebar_position: 1
title: sd-delivery overview
audience: [mobile-engineers, qa, product, ops]
summary: Flutter mobile thick-client for sd-main/api3, used by field agents, expeditors, and supervisors for orders, visits, payment collection, scanning, and offline sync.
topics: [mobile, flutter, clean-architecture, offline-first, bloc, floor]
---

# `sd-delivery` (SD Delivery 2.0)

`sd-delivery` is the Flutter mobile application (`app_sales_doctor_delivery`,
v1.0.6+8) used in the field by **Sales Agents**, **Expeditors**, and
**Supervisors**. It is a thick client of the `sd-main/api3` backend:
read traffic is served from a local Floor / SQLite cache, and writes
are mirrored to the API. The app must remain usable when offline
(no signal in trade zones, basements, freezers), so almost every
screen reads from local DB first and reconciles with the server in
the background through the `synchronize` feature.

```mermaid
flowchart LR
  classDef action fill:#cfe2ff,stroke:#0d6efd,color:#000
  classDef success fill:#d1e7dd,stroke:#198754,color:#000
  classDef external fill:#e9ecef,stroke:#6c757d,color:#000

  Mobile["sd-delivery (Flutter app)"]:::action
  API["sd-main / api3"]:::success
  DB[(MySQL)]:::success
  FCM["Firebase Cloud Messaging"]:::external
  Crashlytics["Firebase Crashlytics"]:::external
  Yandex["Yandex MapKit / OSM"]:::external
  Printer["ESC/POS Thermal Printer (BT)"]:::external
  Scanner["QR / Barcode / CIS Scanner"]:::external

  Mobile -- HTTPS / Dio --> API
  API --> DB
  FCM -. push .-> Mobile
  Mobile -. crash reports .-> Crashlytics
  Mobile -- tile / geocode --> Yandex
  Mobile -- ESC/POS over BT --> Printer
  Scanner -. camera frames .-> Mobile
```

## Key features

| Feature | What it does | Owner role(s) |
|---|---|---|
| Order taking | Multi-line order with stock check, price types, discount, tara | Agent |
| Order delivery / pending | Drop-off, signature, partial returns, payment | Expeditor |
| Visits & routing | Daily route, check-in geofence, missed-visit reasons | Agent, Supervisor |
| Payment collection | Cash / card / consignment receipts | Expeditor |
| Debtor management | Outstanding invoices, partial debt clearing | Expeditor, Supervisor |
| Defect / exchange / return | Pickup of damaged goods, exchange flows | Expeditor |
| KPI dashboard | Daily plan vs. fact, leaderboard | Agent, Supervisor |
| Tara (returnable packaging) | Track and reconcile crates / pallets | Expeditor |
| Equipment audit | Fridges & coolers at outlets, photo-evidence reports | Agent, Supervisor |
| CIS / mark codes | Scan honest-sign codes, return-flow reconciliation | Agent, Expeditor |
| Offline sync | Outbox + replay on reconnect; full catalog snapshot at start of day | All |
| Scanner-for-refund | Validate marking codes before accepting a return | Expeditor |

## Where it lives

```
lib/
├── core/                         # cross-cutting: router, themes, ext, utils, formatters
├── data/                         # Floor entities, DAOs, Dio services, repository impls
│   ├── data_source/
│   │   ├── database/             # Floor DB, DAOs, entities, migrations, relations
│   │   ├── service/              # Dio API services per domain (auth, order, client, ...)
│   │   ├── provider/dio/         # Dio client + interceptors
│   │   └── preference/           # SharedPreferences-backed config
│   ├── repository_impls/         # 30+ repository implementations
│   ├── error/                    # AppException hierarchy
│   └── utils/                    # FlavorConfig, helpers
├── domain/
│   ├── usecase/                  # ~30 usecase folders, one per domain
│   ├── repositories/             # repository interfaces
│   ├── mapper/                   # DTO ↔ entity ↔ domain model mappers
│   ├── model/                    # domain models
│   ├── common/                   # Stream controllers (event bus)
│   └── manager/                  # location manager and similar
├── presentation/
│   ├── app.dart                  # MaterialApp + theme + router
│   ├── application/di/           # GetIt + Injectable modular setup
│   ├── features/                 # 25 feature folders (BLoC + pages + widgets)
│   ├── base/                     # shared base widgets, base BLoC primitives
│   └── support/                  # shared support widgets
├── printer/                      # ESC/POS templates and printing service
├── widgets/                      # truly cross-feature widgets only
├── utils/                        # cross-cutting helpers
├── const/                        # constants
└── main.dart                     # entrypoint
```

See `lib/main.dart:24-67` for the bootstrap sequence and
`lib/core/router/app_router.dart:1-66` for the route registry.

## Tech-stack callouts

| Area | Choice | Version |
|---|---|---|
| Framework | Flutter | ≥ 3.3.1 (Dart 3.3) |
| State mgmt | `flutter_bloc` | 8.1.4 |
| Routing | `auto_route` | 7.8.4 |
| DI | `get_it` + `injectable` | 7.6.7 / 2.3.5 |
| Local DB | `floor` (SQLite) | 1.5.0 |
| HTTP | `dio` + `pretty_dio_logger` | 5.4.1 |
| L10n | `easy_localization` | 3.0.7+1 |
| Theme | `adaptive_theme` | 3.7.1+2 |
| Maps | `flutter_map` + `flutter_map_marker_cluster` | 7.0.2 |
| Geocoding / launch | `map_launcher`, `geolocator`, `location` | — |
| Scanner | `mobile_scanner` | 7.0.1 |
| Printer | `esc_pos_utils_plus`, `printing` | — |
| Crash | `firebase_crashlytics` | 4.1.0 |
| Background | `flutter_background_service`, `flutter_foreground_task` | — |

Full inventory: [tech-stack](./architecture/tech-stack.md).

## See also

- Backend reference: sd-main api3 docs (`docs/api/overview.md` in sd-doc).
- Architecture deep-dives: [architecture/overview](./architecture/overview.md).
- Feature index: [features/overview](./features/overview.md).
- QA mobile pages: `quality/*-mobile.md` (in sd-doc).

## Gotchas

- `FlavorConfig.initialize()` MUST run before any DI module reads its
  values — see `lib/main.dart:38`. Reading `FlavorConfig.isLogin`
  before init returns the default of the unset field.
- DI graph differs between logged-in and not — only logged-in users
  get the database, location, and full service modules. See
  `lib/main.dart:69-86`.
- Firebase initialisation is gated by `!kDebugMode`
  (`lib/main.dart:59`), so Crashlytics is **disabled in debug**;
  do not rely on it to verify error reporting locally.
