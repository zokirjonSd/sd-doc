---
sidebar_position: 22
title: user
---

# `user` feature

User list / switching on shared devices. Some routes (delivery
trucks) share a tablet between expeditors.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| User list | `UserListRoute` | Pick a saved user | anonymous |

## Folder

```
lib/presentation/features/user/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `UsersRequested` | `UsersLoading → UsersLoaded` | reads saved-user preference |
| `UserPicked(id)` | navigates to `LoginRoute` (prefilled) | hand-off |
| `UserRemoved(id)` | re-emits | wipes saved-user record |

## Domain dependencies

| Usecase | Repository | Purpose |
|---|---|---|
| `ListSavedUsersUseCase` | `UserRepository` | local preference list |
| `RemoveSavedUserUseCase` | `UserRepository` | local |

## Key flow

```mermaid
flowchart LR
  Start --> UserList[UserListRoute]
  UserList -- pick --> Login[LoginRoute prefilled]
  UserList -- new --> Login
```

## Local persistence

Preference: `user.savedUsers` (JSON-encoded list of `{id, name,
tenant}`). No DB writes — the per-user DB only opens after login.

## See also

- [Login feature](./login.md)
- [Flavors and envs](../getting-started/flavors-and-envs.md)
- [Security](../security.md)

## Gotchas

- Saved users may have tokens; if the device is lost, the user list
  is what an attacker sees first. The token must be wiped on
  explicit logout (not just "switch user").
- Per-tenant DB names mean **switching user across tenants opens a
  different SQLite file**. Do not assume the DB is the same after
  a switch.
