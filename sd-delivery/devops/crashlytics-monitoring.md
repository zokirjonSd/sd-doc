---
sidebar_position: 2
title: Crashlytics monitoring
---

# Crashlytics monitoring

How crashes and non-fatal errors are surfaced from field devices.

## What gets reported

- Uncaught Flutter framework errors → `recordFlutterFatalError`
  (`lib/main.dart:62`)
- Manual `recordError(...)` calls (add at strategic catch sites if
  you want sub-fatal visibility)
- (Optional) Zone errors via `runZonedGuarded` — not currently
  wired

## When it's OFF

`!kDebugMode` gate in `main.dart:59`. Debug builds do not report.
Always validate in `--release` builds on real devices before a
store push.

## Triaging

| Field | Look at |
|---|---|
| Stack trace top frame | usually the entry to the bug |
| Custom keys (if added) | `flavor`, `tenant`, `user_role` — helpful filters |
| Affected versions | regression detection |
| Devices / OS | platform-specific issues (iOS 17, Android 14) |

## Common categories

- `MissingPluginException` — plugin not registered (often after
  build_runner skipped).
- `DatabaseException: no migration path` — missing Floor migration
  after schema change.
- `_TypeError: type 'Null' is not a subtype` — DTO field that
  the server changed.
- Background isolate crashes — `onBackgroundMessage` handler must
  be top-level; closures break.

## Symbolication

- iOS: dSYMs uploaded by Xcode build phase. Verify in Firebase
  console "Crashlytics → Symbol files" tab.
- Android: R8 mapping uploaded via Crashlytics Gradle plugin.
  Verify with a deobfuscated stack trace on a test crash.

## See also

- [Firebase Crashlytics integration](../integrations/firebase-crashlytics.md)
- [Error handling](../architecture/error-handling.md)
- [CI/CD](./ci-cd.md)
- [Release checklist](../quality/release-checklist.md)

## Gotchas

- A missing symbol file produces stack traces with raw addresses /
  obfuscated names — fix the upload pipeline before triaging.
- Some "crashes" are actually ANR (Android Not Responding) — they
  show up via Play Console vitals, not Crashlytics. Cross-check
  both consoles for full picture.
- High-velocity crash counts often come from a single bad device
  in a loop — group by `device_id` before raising an incident.
