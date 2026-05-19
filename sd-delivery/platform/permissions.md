---
sidebar_position: 3
title: Platform permissions
---

# Platform permissions

Runtime permissions the app requests, in approximately the order
the user encounters them.

| Permission | Requested by | When | Platform |
|---|---|---|---|
| Location (when-in-use) | location feature | first time map opened | both |
| Location (background / always) | location feature | when starting route tracking | both |
| Camera | scanner / photo features | first scan / take photo | both |
| Bluetooth (scan / connect) | printer feature | when listing printers | both |
| Notifications | FCM / local notifications | first sync that schedules a local notif | Android 13+, iOS |
| Photos (gallery) | photo upload | first time picking from gallery | both |
| Storage (legacy) | log share | first log export | Android < 11 |

## Implementation

`permission_handler` (v12) wraps the requests. `app_settings`
launches the system Settings screen for "denied permanently" cases.

```dart
final status = await Permission.camera.request();
if (status.isPermanentlyDenied) {
  await AppSettings.openAppSettings();
}
```

## Rationale screens

Each permission request is preceded (or followed-on-deny) by a
short rationale screen explaining **why** the app needs it.
Required by both Android UX guidelines and iOS app review.

## See also

- [Android platform](./android.md)
- [iOS platform](./ios.md)
- [Location feature](../features/location.md)
- [Bill / printer feature](../features/bill.md)
- [Scanner integration](../integrations/scanner-cis.md)

## Gotchas

- "Denied" and "permanently denied" look the same to the app on
  some Android versions; treat them with the same Settings deep
  link to be safe.
- Background location on iOS goes through two prompts at different
  times — the second one (~24h after first) cannot be re-triggered
  manually. Plan onboarding to capture it first.
- Notification permission on Android 13+ is **not** retroactive;
  apps installed pre-13 then upgraded need to request it explicitly.
