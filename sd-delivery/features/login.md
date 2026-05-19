---
sidebar_position: 2
title: login
---

# `login` (auth) feature

User authentication and tenant selection. First touch-point before
any other feature is reachable. Lives under
`lib/presentation/features/auth/` (and the related `server` /
`user` pages used during entry).

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Server check | `CheckSeverRoute` (initial) | Pick / paste tenant URL, restore session | anonymous |
| Login | `LoginRoute` | Username + password | anonymous |
| User list | `UserListRoute` | Pick saved user on shared device | anonymous |

## Folder

```
lib/presentation/features/auth/
├── bloc/
│   ├── login_event.dart
│   ├── login_state.dart
│   └── login_bloc.dart
├── pages/
│   ├── login_page.dart
│   └── ...
└── widgets/
```

Related feature folders: `lib/presentation/features/user/`,
`lib/presentation/features/check/` (server selector).

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `LoginUsernameChanged` | `LoginState(form, status)` | local form update |
| `LoginPasswordChanged` | `LoginState(form, status)` | local form update |
| `LoginSubmitted` | `LoginLoading → LoginSuccess / LoginFailure` | drives Phoenix restart on success |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `LoginUseCase` | `AuthRepository` | `POST /api3/login` (or tenant-specific) |
| `FetchProfileUseCase` | `UserRepository` | `GET /api3/profile` |

## Key flow — login

```mermaid
sequenceDiagram
  participant U as User
  participant P as LoginPage
  participant B as LoginBloc
  participant UC as LoginUseCase
  participant R as AuthRepository
  participant API as api3
  participant FC as FlavorConfig
  participant Ph as Phoenix

  U->>P: enter username + password, tap Submit
  P->>B: LoginSubmitted
  B->>UC: call(credentials)
  UC->>R: login(creds)
  R->>API: POST /login
  alt 200
    API-->>R: { token, user }
    R-->>UC: Right(LoginResult)
    UC-->>B: Right(LoginResult)
    B->>FC: updateToken(token), updateIsLogin(true), updateDatabaseName(...)
    B-->>P: emit LoginSuccess
    P->>Ph: Phoenix.rebirth(context)  // re-runs DI with logged-in modules
  else error
    API-->>R: 401 / 5xx
    R-->>UC: Left(Failure)
    B-->>P: emit LoginFailure
    P->>P: showErrorSnackBar
  end
```

## Local persistence

| Preference key | Where | Set on |
|---|---|---|
| `auth.token` | SharedPreferences (via `FlavorConfig`) | login success |
| `auth.isLogin` | SharedPreferences | login success |
| `auth.databaseName` | SharedPreferences | first login per tenant |
| `auth.baseUrl` | SharedPreferences | server-check confirm |

No Floor tables touched directly during login itself — DB only
opens **after** Phoenix restart re-runs DI with `databaseModule`.

## See also

- [Flavors and envs](../getting-started/flavors-and-envs.md)
- [DI](../architecture/di.md)
- [User feature](./user.md)
- [Sync feature](./synchronize.md)

## Gotchas

- After login success, the app **must** restart via `Phoenix.rebirth`
  so DI re-runs with `databaseModule`. Skipping this works for the
  current screen but every later DAO resolution crashes.
- Token expiry isn't handled at the AuthRepository level — a 401
  on any request bubbles to `AppNetworkException` and is shown as
  a snackbar. The user re-logs in manually.
- Saving credentials to allow "switch user" on a shared device is
  in the `user` feature, not here.
