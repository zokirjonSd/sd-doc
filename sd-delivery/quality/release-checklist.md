---
sidebar_position: 4
title: Release checklist
---

# Release checklist

Run through this before any store upload.

## Versioning

- [ ] `pubspec.yaml` version bumped (`marketing+buildNumber`)
- [ ] Changelog written (internal release notes)
- [ ] git tag matches version

## Builds

- [ ] `flutter clean && flutter pub get`
- [ ] `dart run build_runner build --delete-conflicting-outputs`
- [ ] `flutter analyze` — zero warnings or all suppressed with reason
- [ ] `flutter test` passes locally and on CI
- [ ] Android: `flutter build appbundle --release` succeeds
- [ ] iOS: `flutter build ipa --release` succeeds

## Smoke on physical device

- [ ] Cold start to login
- [ ] Login → day-start sync completes
- [ ] Create an order, save, push
- [ ] Take a payment, save, push
- [ ] BT printer: list, pick, print a test bill
- [ ] Camera scanner: scan a CIS code
- [ ] Background location: 5 minutes with screen off, points logged
- [ ] Force a network drop mid-flow, recover via sync

## Crashlytics

- [ ] Force a release build to verify reports flow
- [ ] dSYMs uploaded automatically (iOS)
- [ ] R8/ProGuard mapping uploaded (Android)

## Store metadata

- [ ] Screenshots up to date (new screens)
- [ ] Permissions rationale strings reviewed
- [ ] Privacy policy URL still valid
- [ ] Support contact still valid

## See also

- [Build and release](../getting-started/build-and-release.md)
- [Testing](./testing.md)
- [Crashlytics monitoring](../devops/crashlytics-monitoring.md)
- [Security](../security.md)

## Gotchas

- "It runs in debug" is not enough — many failures only surface in
  a release build (Crashlytics off in debug, log stripping, R8
  shrinking).
- Build number bump without a marketing version bump is allowed but
  confuses users. Communicate clearly.
- The iOS build can fail on CI but pass locally because of provisioning
  profile drift — verify the CI machine has fresh profiles.
