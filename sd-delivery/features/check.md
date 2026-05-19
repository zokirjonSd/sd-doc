---
sidebar_position: 20
title: check (server)
---

# `check` feature (server / time check)

The first-touch screen of the app. Validates the tenant URL,
the device clock vs. server, and routes onward.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Server check | `CheckSeverRoute` (initial) | Validate / pick tenant URL | anonymous |
| Time zone helper | `TimeZoneHelperRoute` | Surface device clock skew | anonymous |

## Folder

```
lib/presentation/features/check/
├── bloc/
├── pages/
│   ├── check_sever_page.dart
│   └── time_zone_helper_page.dart
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `CheckServerStarted` | `CheckLoading → CheckReady` | reads saved base URL |
| `CheckServerUrlChanged(url)` | re-emits | local edit |
| `CheckServerSubmitted` | `CheckSubmitting → CheckSuccess / CheckFailure` | hits API ping, persists URL |
| `TimeSkewDetected` | navigates to `TimeZoneHelperRoute` | blocker |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `PingServerUseCase` | `AuthRepository` | `GET /ping` (or equivalent) |
| `CheckTimeSkewUseCase` | `AuthRepository` | `GET /time` (compare to device clock) |

## Key flow

```mermaid
sequenceDiagram
  participant U as User
  participant P as CheckSeverPage
  participant API as api3
  participant FC as FlavorConfig
  U->>P: enter / paste URL
  P->>API: GET /ping
  alt ok
    P->>FC: updateApiBaseUrl
    P->>API: GET /time
    alt skew < threshold
      P->>P: navigate to LoginRoute
    else skew > threshold
      P->>P: navigate to TimeZoneHelperRoute
    end
  else error
    P->>P: showErrorSnackBar
  end
```

## Local persistence

- Preferences: `auth.baseUrl`.
- Floor DB is **not** opened from here.

## See also

- [Login feature](./login.md)
- [Flavors and envs](../getting-started/flavors-and-envs.md)
- [Error handling](../architecture/error-handling.md)

## Gotchas

- Device clock skew > a few minutes will break token validity
  (JWT iat/exp checks). Block the user with the helper screen and
  point them at OS settings via `app_settings`.
- The "ping" should be lightweight — a 200 here is the contract
  for "this URL is a valid SD tenant". Don't call a heavy endpoint
  by accident.
