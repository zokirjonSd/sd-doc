---
sidebar_position: 11
title: Tech stack
---

# Tech stack

Dependency inventory pinned by `pubspec.yaml`.

## Framework

| Package | Version | Role |
|---|---|---|
| `flutter` (SDK) | ≥ 3.3.1 (Dart 3.3) | UI framework |
| `cupertino_icons` | 1.0.6 | iOS-style icons |

## State management

| Package | Version | Role |
|---|---|---|
| `bloc` | 8.1.3 | Core state machine |
| `flutter_bloc` | 8.1.4 | Flutter bindings |
| `equatable` | 2.0.3 | Value-equality for events/states |
| `rxdart` | 0.28.0 | Combine streams (sync UI mostly) |

## Routing

| Package | Version | Role |
|---|---|---|
| `auto_route` | 7.8.4 | Type-safe declarative routing |
| `auto_route_generator` | 7.3.2 | codegen |

## Dependency injection

| Package | Version |
|---|---|
| `get_it` | 7.6.7 |
| `injectable` | 2.3.5 |
| `injectable_generator` | 2.5.1 |

## Local data

| Package | Version | Role |
|---|---|---|
| `floor` | 1.5.0 | SQLite ORM with codegen |
| `floor_generator` | 1.5.0 | codegen |
| `shared_preferences` | 2.5.3 | Key/value config |

## Network

| Package | Version | Role |
|---|---|---|
| `dio` | 5.4.1 | HTTP client |
| `pretty_dio_logger` | 1.3.1 | Request/response logging |
| `chucker_flutter` | 1.8.5 | In-app HTTP inspector |
| `connectivity_plus` | 6.1.4 | Connectivity stream |
| `internet_connection_checker` | 1.0.0+1 | Reachability probe |

## Localization & theme

| Package | Version | Role |
|---|---|---|
| `easy_localization` | 3.0.7+1 | EN/RU/UZ translations |
| `adaptive_theme` | 3.7.1+2 | Light/dark mode persistence |

## Maps & location

| Package | Version | Role |
|---|---|---|
| `flutter_map` | 7.0.2 | OSM map tiles |
| `flutter_map_animations` | 0.7.1 | Marker animation |
| `flutter_map_marker_cluster` | 1.4.0 | Clustering |
| `latlong2` | 0.9.1 | Coordinate maths |
| `map_launcher` | 3.5.0 | Launch external maps |
| `location` | 8.0.1 | Plugin abstraction |
| `geolocator` | 14.0.2 | High-accuracy GPS |

## Camera, scanner, media

| Package | Version | Role |
|---|---|---|
| `mobile_scanner` | 7.0.1 | QR / barcode / CIS scan |
| `image_picker` | 1.1.2 | Photo input |
| `flutter_image_compress` | 2.3.0 | Resize for upload |
| `cached_network_image` | 3.3.1 | Network image cache |
| `flutter_svg` | 2.0.10+1 | SVG icons |

## Printing

| Package | Version | Role |
|---|---|---|
| `esc_pos_utils_plus` | 2.0.4 | ESC/POS command builder |
| `printing` | 5.13.1 | PDF preview/print |
| `pdf` | 3.11.1 | PDF generation |
| `widgets_to_image` | 1.0.0 | Render widgets to image (slip) |

## Notifications & background

| Package | Version | Role |
|---|---|---|
| `flutter_local_notifications` | 17.1.0 | Local push |
| `flutter_background_service` | 5.1.0 | Background isolate |
| `flutter_foreground_task` | 9.2.0 | Foreground service (Android) |

## Firebase

| Package | Version | Role |
|---|---|---|
| `firebase_core` | 3.4.0 | Initialisation |
| `firebase_crashlytics` | 4.1.0 | Crash reports |

## Misc

| Package | Version | Role |
|---|---|---|
| `decimal` | 3.2.4 | Money / quantity arithmetic |
| `mask_text_input_formatter` | 2.9.0 | Input masks |
| `currency_text_input_formatter` | 2.2.3 | Currency input |
| `percent_indicator` | 4.2.3 | KPI progress bar |
| `infinite_scroll_pagination` | 4.0.0 | Long lists |
| `share_plus` | 11.0.0 | Share sheet |
| `url_launcher` | 6.3.0 | Open external URLs |
| `app_settings` | 5.1.1 | Deep-link to OS settings |
| `permission_handler` | 12.0.1 | Runtime permissions |
| `device_info_plus` | 10.1.0 | Device id/info |
| `battery_plus` | 6.0.2 | Battery level (route tracking) |
| `package_info_plus` | 9.0.0 | App version info |
| `flutter_native_splash` | 2.4.0 | Native splash |
| `flutter_launcher_icons` | 0.13.1 | Launcher icon gen |
| `flutter_phoenix` | 1.0.0 | App "restart" |
| `uuid` | 4.4.2 | Idempotency keys |
| `crypto` | 3.0.6 | Hashes |
| `pointycastle` | 4.0.0 | Crypto primitives |
| `excel` | 4.0.6 | Report export |
| `open_file` | 3.5.10 | Open downloaded files |
| `carousel_slider` | 5.0.0 | Tutorial carousels |
| `numberpicker` | 2.1.2 | Numeric pickers |
| `audioplayers` | 6.5.1 | Scanner beep |
| `top_snackbar_flutter` | 3.1.0 | Toast variants |
| `bottom_sheet` | 4.0.4 | Bottom sheet |
| `modal_bottom_sheet` | 3.0.0 | Modal bottom sheet |
| `restart` | 1.0.0+1 | App restart fallback |

## Dev / tooling

| Package | Version |
|---|---|
| `flutter_lints` | 3.0.0 |
| `build_runner` | 2.4.8 |
| `auto_route_generator` | 7.3.2 |
| `injectable_generator` | 2.5.1 |
| `floor_generator` | 1.5.0 |

## See also

- [Architecture overview](./overview.md)
- [Local setup](../getting-started/local-setup.md)

## Gotchas

- `pubspec.yaml` has `dependency_overrides` for `share_plus`,
  `archive`, `xml`. Removing them silently breaks the build on a
  fresh `pub get` once a transitive constraint floats.
- Some plugins (`mobile_scanner`, `location`) require platform
  permissions declared in `AndroidManifest.xml` and `Info.plist` —
  see [platform/permissions](../platform/permissions.md).
- `adaptive_theme` and `easy_localization` both read prefs at boot;
  reading their state synchronously before `main()` finishes leads
  to a flash of default theme/locale.
