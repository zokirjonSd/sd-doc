---
sidebar_position: 4
title: FCM push
---

# Firebase Cloud Messaging (FCM)

Push notifications for supervisor messages, task updates, and
forced refreshes.

## Packages

| Package | Version | Role |
|---|---|---|
| `firebase_core` | 3.4.0 | Init |
| `firebase_messaging` | (intended; verify in pubspec) | FCM SDK |
| `flutter_local_notifications` | 17.1.0 | Foreground display |

> Note: the current `pubspec.yaml` lists `firebase_core` and
> `firebase_crashlytics`. Confirm whether `firebase_messaging` is
> already added — if not, this section is the planning anchor for
> wiring it.

## Architecture

```mermaid
sequenceDiagram
  participant Srv as sd-main / api3
  participant FCM as FCM
  participant App as sd-delivery
  participant Notif as flutter_local_notifications
  participant WL as weblink resolver
  Srv->>FCM: send(payload)
  FCM-->>App: onMessage / onBackgroundMessage
  App->>Notif: display banner
  App->>WL: resolve payload.url → route
```

## Topics / tokens

- The FCM token is registered with sd-main on login.
- Topics are used for broadcast messages (e.g. `tenant_<id>_broadcasts`).

## Permission

On iOS, request user permission via the FCM plugin. On Android 13+,
declare `POST_NOTIFICATIONS` and request at runtime via
`permission_handler`.

## See also

- [WebLink feature](../features/weblink.md)
- [Platform permissions](../platform/permissions.md)
- [Task feature](../features/task.md)

## Gotchas

- iOS background pushes require the `aps-environment` entitlement
  and the correct APNs key uploaded to Firebase. Easy to miss
  during first iOS setup.
- The `onBackgroundMessage` handler must be a **top-level function**,
  not a closure — Dart background isolates can't see lexical scope.
- Token rotation can silently invalidate the device's identity
  server-side; re-register on every cold start.
