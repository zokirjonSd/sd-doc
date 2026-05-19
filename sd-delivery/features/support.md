---
sidebar_position: 24
title: support
---

# `support` feature

In-app help / contact channel. Surfaces support phone number,
chat URL, and (optionally) a feedback form.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Support | `SupportRoute` | Contact info + actions | all |

## Folder

```
lib/presentation/features/support/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `SupportRequested` | `SupportLoaded(contacts)` | reads tenant-config contacts |
| `SupportPhoneTapped(number)` | launches dialer | `url_launcher` |
| `SupportChatTapped(url)` | launches Telegram/WhatsApp | `url_launcher` |

## Domain dependencies

| Usecase | Repository |
|---|---|
| `GetSupportContactsUseCase` | `ConfigRepository` |

## Key flow

```mermaid
flowchart LR
  S[SupportPage] -- tap phone --> URL[url_launcher: tel:]
  S -- tap chat --> URL2[url_launcher: https://t.me/...]
```

## Local persistence

Contacts are part of the tenant `config` (pulled by sync).

## See also

- [Sync feature](./synchronize.md)
- [Settings feature](./settings.md)

## Gotchas

- iOS blocks `tel:` URLs on iPad without cellular — guard the
  fallback gracefully.
- A bad contact URL silently fails through `url_launcher`. Wrap
  the launch in a try/catch and emit `showErrorSnackBar` on
  failure so users know the link is dead.
