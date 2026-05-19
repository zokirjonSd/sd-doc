---
sidebar_position: 1
title: Prerequisites
---

# Prerequisites

What you need installed before cloning and running `sd-delivery`.

## Required

| Tool | Version | Notes |
|---|---|---|
| Flutter SDK | ≥ 3.3.1 (Dart 3.3) | Pinned by `pubspec.yaml:8` |
| Xcode | 15+ | iOS builds, simulators |
| Android Studio | Hedgehog+ | SDK 34, build-tools 34 |
| JDK | 17 | required by AGP 8 |
| CocoaPods | 1.14+ | iOS pod install |
| Git | any | repo access |

## Optional (recommended)

- **VS Code** with the Flutter and Dart extensions, plus
  `bloc` extension for snippets.
- **Chucker / Charles / mitmproxy** for inspecting Dio traffic
  (`chucker_flutter` is already wired in
  `lib/data/data_source/provider/dio/`).
- **`adb`** in `PATH` for log streaming.
- **`fvm`** if your team pins Flutter versions per project.

## Platform setup

### Android

1. Accept SDK licenses: `flutter doctor --android-licenses`.
2. Plug in a physical device (recommended — emulators can't open
   real camera frames for scanner testing).
3. Ensure your Google account has access to the Firebase project
   if you intend to test Crashlytics or FCM.

### iOS

1. `cd ios && pod install` after every `pubspec.yaml` change.
2. Open `ios/Runner.xcworkspace` in Xcode once to sign with your
   team profile before running on a device.

## Accounts & access

- **sd-main API access** — at least one test user provisioned in
  the QA realm; URL format `https://<tenant>.api3.salesdoctor.uz`.
- **Firebase console** — read access to `app-sales-doctor-delivery`
  to see Crashlytics issues.
- **Apple Developer / Google Play console** — release-track only.

## See also

- [Local setup](./local-setup.md)
- [Flavors and envs](./flavors-and-envs.md)
- [Build and release](./build-and-release.md)

## Gotchas

- `gradle-wrapper.properties` is pinned — do not let Android Studio
  auto-upgrade Gradle, it breaks the `floor_generator` build step.
- On Apple Silicon, run `arch -x86_64 pod install` if you see
  `ffi` linker errors.
- `firebase_crashlytics` requires `GoogleService-Info.plist` and
  `google-services.json` checked in — both are in
  `ios/Runner/` and `android/app/` and must not be deleted.
