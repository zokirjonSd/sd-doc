---
sidebar_position: 3
title: Store publishing
---

# Store publishing

How a build gets to users.

## Android — Play Console

1. Build an `.aab`:
   ```bash
   flutter build appbundle --release
   ```
2. Upload to **Internal testing** track first.
3. Promote through Closed → Open → Production once smoke-tested.
4. Use Play Console "Vitals" to watch ANR rate and crash rate.

## iOS — TestFlight + App Store Connect

1. Build an `.ipa`:
   ```bash
   flutter build ipa --release
   ```
2. Upload via Xcode Organizer or `xcrun altool` /
   `xcrun notarytool`.
3. TestFlight picks it up; internal testers get it within minutes.
4. Promote to App Store via App Store Connect after review.

## Versioning

`pubspec.yaml` → `version: marketing+buildNumber`.

- Android `versionCode` = build number → must increase monotonically.
- iOS `CFBundleVersion` = build number → must increase per release
  in App Store Connect.

## Release notes

Maintain a `CHANGELOG.md` (if not present, start one). Each store
upload reuses the same notes.

## Phased rollout

- Android: start at 10% via Play Console.
- iOS: phased release over 7 days (default opt-in).

Both let you halt if Crashlytics spikes.

## See also

- [Build and release](../getting-started/build-and-release.md)
- [CI/CD](./ci-cd.md)
- [Crashlytics monitoring](./crashlytics-monitoring.md)
- [Release checklist](../quality/release-checklist.md)

## Gotchas

- Forgetting to bump the build number → store rejects upload with
  no clear hint until you read the email.
- iOS export options plist drift causes silent enterprise vs.
  app-store mismatches. Pin one per build target.
- Phased rollouts on Android pause auto-promote — you must
  explicitly resume after watching vitals.
