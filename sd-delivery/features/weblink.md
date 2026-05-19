---
sidebar_position: 25
title: weblink
---

# `weblink` feature

In-app launcher for external URLs and deep-link routing for
push-notification payloads.

## Folder

```
lib/presentation/features/weblink/
├── bloc/
├── pages/
└── widgets/
```

## Where it surfaces

`weblink` is not a primary navigation target; it's the **handler**
that takes a URL or a deep-link payload and routes the user to the
right page. Triggers:

- Push notifications with a `payload` field.
- Tapping a URL inside an in-app banner or support page.

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `WebLinkOpened(url)` | navigates to mapped route OR opens external | parses scheme / path |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `ResolveDeepLinkUseCase` | `ConfigRepository` | local (uses static map) |

## Key flow

```mermaid
flowchart LR
  FCM[FCM push] -- payload --> Router
  Banner -- url --> Router
  Router{weblink resolver} -- internal --> Route[push AutoRoute]
  Router -- external --> Browser[url_launcher]
```

## See also

- [FCM push integration](../integrations/fcm-push.md)
- [Routing](../architecture/routing.md)
- [Settings feature](./settings.md)

## Gotchas

- A deep link that targets a logged-out user is a dead end — the
  resolver should defer the navigation until login completes
  (otherwise it pushes a route over the login screen).
- External `https` links should be opened in an in-app
  webview when the content is yours (token-protected), but the
  current implementation uses `url_launcher` which delegates to
  the OS browser. Audit before adding any sensitive links.
