---
sidebar_position: 3
title: Firebase Crashlytics
---

# Firebase Crashlytics

Crash and error reporting for release builds.

## Initialisation

`lib/main.dart:59-63`:

```dart
if (!kDebugMode) {
  await Firebase.initializeApp();
  FlutterError.onError = FirebaseCrashlytics.instance.recordFlutterFatalError;
}
```

**Crashlytics is OFF in debug.** Test against a `--release` build
on a connected device.

## Where errors come from

- Uncaught Flutter framework errors via `FlutterError.onError`.
- (Optional) Zone errors if you wrap `runApp` in a `runZonedGuarded`.
- Manual `FirebaseCrashlytics.instance.recordError(...)` calls.

## Config files

- `android/app/google-services.json`
- `ios/Runner/GoogleService-Info.plist`

Both **must** be checked in. Do not regenerate them per developer.

## dSYM / mapping

- iOS dSYMs are uploaded automatically by the Xcode build phase.
- Android mapping files (R8 / ProGuard) are uploaded via the
  Crashlytics Gradle plugin — verify the plugin is enabled in
  `android/app/build.gradle` for `release`.

## See also

- [Error handling](../architecture/error-handling.md)
- [Devops / crashlytics-monitoring](../devops/crashlytics-monitoring.md)
- [Build and release](../getting-started/build-and-release.md)

## Gotchas

- `kDebugMode` gates Firebase init — Crashlytics will appear "not
  working" in debug. This is intentional.
- A missing `google-services.json` causes an Android build failure
  at the `processGoogleServices` step.
- Uploading symbols requires network access from CI; firewall
  blocks have caused silent missing-symbol Crashlytics reports in
  the past.
