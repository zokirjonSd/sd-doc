---
sidebar_position: 50
title: Security
audience: [mobile-engineers, security]
summary: Token handling, local data sensitivity, permission posture, and notable trust boundaries in sd-delivery.
topics: [security]
---

# Security

## Threat model in one line

A lost / stolen device with an unlocked OS user can read the
local SQLite, the SharedPreferences, and any saved tokens. The
backend treats every request as untrusted regardless of token —
authorisation happens server-side.

## Token storage

- Tokens are stored in `SharedPreferences` (not Keychain / Keystore).
- They are short-lived (server-controlled TTL).
- They are read on every request by `AuthInterceptor` — rotation
  during a session works without an app restart.

> Upgrade path: store the token in `flutter_secure_storage` to
> get OS-level encryption. Not currently wired — call out in
> security review.

## Local DB

- Per-tenant SQLite file in app-private storage.
- **Not encrypted at rest.** A rooted / jailbroken device can read
  the DB.
- Wiping app data wipes the DB.

## Logout wipe

`SettingsLogout` should:

- Clear `auth.token`
- Clear `auth.isLogin`
- Optionally clear the DB (drop and re-open) if the device may be
  handed to another user

If logout does not wipe the DB, **switching tenants does not
isolate data** beyond what the DB-name preference guarantees.

## Permissions posture

Lots of sensitive permissions are required:

- Background location (privacy review)
- Camera (PII via photo)
- Bluetooth (printer pairing)
- Notifications

See [platform/permissions](./platform/permissions.md).

## Transport

- All API traffic over HTTPS via Dio.
- No certificate pinning today. Add via Dio's `HttpClientAdapter`
  if compliance demands it.

## Sensitive content in logs

`logger` calls and `pretty_dio_logger` can capture tokens, phone
numbers, and amounts. Sanitize before log share — see
[features/log](./features/log.md).

## Third-party data egress

| Destination | What |
|---|---|
| Firebase Crashlytics | crash stack traces, device meta |
| FCM | push token registration |
| OSM tile servers (via `flutter_map`) | tile requests with rough geo coords |
| Yandex (if launched externally) | nav destinations |

## See also

- [Platform permissions](./platform/permissions.md)
- [Error handling](./architecture/error-handling.md)
- [FCM push integration](./integrations/fcm-push.md)
- [Flavors and envs](./getting-started/flavors-and-envs.md)

## Gotchas

- A stale token kept in `SharedPreferences` after server-side
  revocation will still reach `AuthInterceptor`; the resulting 401
  is handled as a generic network error today. Consider a global
  401 → force-logout interceptor.
- Logs can contain PII; QA should strip tokens before attaching log
  files to support tickets.
- `chucker_flutter` exposes request bodies in-app — disable in
  release builds (gate behind `kReleaseMode`).
