---
sidebar_position: 1
title: Android platform
---

# Android platform

Android-specific setup and quirks.

## Manifest

`android/app/src/main/AndroidManifest.xml` declares:

- `INTERNET`
- `ACCESS_FINE_LOCATION` / `ACCESS_COARSE_LOCATION` / `ACCESS_BACKGROUND_LOCATION`
- `CAMERA`
- `BLUETOOTH_CONNECT` / `BLUETOOTH_SCAN` (Android 12+)
- `POST_NOTIFICATIONS` (Android 13+)
- `RECEIVE_BOOT_COMPLETED` (for foreground location service)
- `FOREGROUND_SERVICE` and `FOREGROUND_SERVICE_LOCATION`

## Foreground service

`flutter_foreground_task` runs the GPS tracker as a sticky
foreground service. The persistent notification text must be set
intentionally — users see it for a full shift.

## Build configuration

- Min SDK 21 (Lollipop)
- Target SDK 34
- AGP 8.x, JDK 17
- Multidex enabled (large dependency set)

## Battery optimisation

Android battery savers can kill background services. The app
prompts the user to disable battery optimisation via
`permission_handler` / `app_settings`.

## See also

- [Platform permissions](./permissions.md)
- [iOS platform](./ios.md)
- [Location feature](../features/location.md)

## Gotchas

- Android 12+ requires the new BT permission split — using only
  the legacy `BLUETOOTH` causes runtime denials on newer phones.
- Background location now requires a separate "Allow all the time"
  step that the user must enable in OS settings; the in-app
  prompt only requests foreground.
- Doze mode can suspend the FCM connection for tens of minutes;
  rely on `data` payloads with high priority for time-sensitive
  messages.
