---
sidebar_position: 51
title: Troubleshooting
---

# Troubleshooting

Field-tested fixes for common issues.

## App won't start after upgrade

**Symptom:** crashes immediately, or shows "DatabaseException".

**Cause:** Floor schema changed without a migration.

**Fix:**
1. Add the missing `Migration(N-1, N, ...)` in
   `data/data_source/database/migration/`.
2. Bump `@Database(version: N)`.
3. Register the migration in `database_module.dart`.
4. Regenerate: `dart run build_runner build --delete-conflicting-outputs`.

For affected users: wipe app data (last resort).

## `No route found for ...` at runtime

**Cause:** Missed `build_runner` after adding `@RoutePage`.

**Fix:** Run `dart run build_runner build --delete-conflicting-outputs`.

## "MissingPluginException"

**Cause:** Plugin not registered for the current platform, or the
build hasn't picked it up after `pubspec` change.

**Fix:**
1. `flutter clean`
2. `flutter pub get`
3. `cd ios && pod install && cd ..`
4. Hot restart (not hot reload).

## Login succeeds but every screen crashes after

**Cause:** Phoenix restart did not run after login, so DI is still
in the anonymous branch (no DB module).

**Fix:** Verify the login success path calls
`Phoenix.rebirth(context)`. The DB must be opened in
`databaseModule`, which runs only in the logged-in DI branch
(`main.dart:75`).

## Sync silently succeeds but the UI is empty

**Cause:** A `pull*UseCase` mapped DTO → entity without a required
field, leaving rows with `null`. The DAO query filters them out.

**Fix:** Inspect the mapper (`domain/mapper/<name>/`) and run a
re-sync after fixing.

## "Order saved" toast but order missing on server

**Cause:** Local insert succeeded, server push failed and the row
is stuck `pending=true`.

**Fix:** Trigger a manual sync. If repeat-failing, inspect
Chucker / API logs for the actual 4xx/5xx reason.

## BT printer "OK" but no paper out

**Cause:** Printer is connected, paper is out / wrong code page.

**Fix:** Load paper, re-pair if needed, verify code page in the
template. Add a post-print confirm dialog for QA workflows.

## Camera scanner won't open

**Cause:** Camera permission denied or permanently denied.

**Fix:** App settings → Permissions → enable camera. Use
`app_settings.openAppSettings()` from inside the app to shortcut.

## Background location stops after a while

**Cause:** Battery optimisation killed the foreground service
(Android) or the user denied "Always" location (iOS).

**Fix:** Walk the user through OS-specific battery / location
settings. Surface a warning banner when the service is suspended.

## Crashlytics shows no reports

**Cause:** Running a debug build, or symbols not uploaded.

**Fix:** Use `--release`. Verify
`GoogleService-Info.plist` / `google-services.json` are present.

## See also

- [Error handling](./architecture/error-handling.md)
- [Crashlytics monitoring](./devops/crashlytics-monitoring.md)
- [Log feature](./features/log.md)
- [Sync feature](./features/synchronize.md)
- [Local setup](./getting-started/local-setup.md)
