---
sidebar_position: 23
title: settings
---

# `settings` feature

In-app settings: theme, language, active direction, printer
preferences, support contact, logout.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Settings | `SettingsRoute` | All app preferences | all |

## Folder

```
lib/presentation/features/settings/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `SettingsRequested` | `SettingsLoaded` | reads all prefs |
| `SettingsThemeChanged(mode)` | re-emits | `AdaptiveTheme.toggle` |
| `SettingsLanguageChanged(code)` | re-emits + restart prompt | `context.setLocale` |
| `SettingsActiveDirectionChanged(id)` | re-emits | preference |
| `SettingsLogout` | navigates out | clears token + restart |

## Domain dependencies

| Usecase | Repository |
|---|---|
| `GetSettingsUseCase` | n/a — reads preferences directly |
| `LogoutUseCase` | `AuthRepository` |
| `SwitchDirectionUseCase` | `DirectionRepository` |

## Key flow — logout

```mermaid
sequenceDiagram
  participant U as User
  participant P as SettingsPage
  participant B as SettingsBloc
  participant UC as LogoutUseCase
  participant FC as FlavorConfig
  participant Ph as Phoenix
  U->>P: tap Logout
  P->>B: SettingsLogout
  B->>UC: call
  UC->>FC: updateIsLogin(false), updateToken('')
  Ph-->>App: rebirth → re-init DI (anonymous branch)
```

## Local persistence

Preferences read/written:
- `settings.theme`
- `language.code`
- `route.activeDirectionId`
- `printer.lastDevice`

## See also

- [Theming and localization](../architecture/theming-and-localization.md)
- [Login feature](./login.md)
- [Direction feature](./direction.md)

## Gotchas

- Logout must wipe the token AND the saved DB name, otherwise the
  next user's first login opens the previous user's DB file.
- Language switch via `context.setLocale` updates the tree, but
  cached translated strings in BLoC states won't refresh — a
  `Phoenix.rebirth` is the clean option.
