---
sidebar_position: 2
title: iOS platform
---

# iOS platform

iOS-specific setup and quirks.

## Info.plist keys

`ios/Runner/Info.plist` declares the rationales for each
permission:

- `NSCameraUsageDescription` (scanner)
- `NSLocationWhenInUseUsageDescription` / `NSLocationAlwaysAndWhenInUseUsageDescription`
- `NSBluetoothPeripheralUsageDescription` / `NSBluetoothAlwaysUsageDescription`
- `NSPhotoLibraryUsageDescription` (image picker)
- `LSApplicationQueriesSchemes` — for `map_launcher` URL schemes

## Background modes

Enabled in `Info.plist > UIBackgroundModes`:

- `location` — background route logging
- `fetch` — periodic background fetch
- `remote-notification` — silent push

## Push notifications

Requires the **APNs auth key** uploaded to Firebase. Without it,
FCM messages won't reach iOS devices in production.

## Build configuration

- Deployment target ≥ iOS 13
- Bitcode disabled (Apple deprecated it)
- Universal binary (arm64)
- Capabilities: Background modes, Push notifications

## See also

- [Platform permissions](./permissions.md)
- [Android platform](./android.md)
- [FCM push](../integrations/fcm-push.md)

## Gotchas

- Apple's app review can reject apps using background location
  without a clear user benefit explained on screen — the "Why we
  need this" screen during onboarding is not optional.
- Local notifications scheduled while the app is foregrounded show
  silently on iOS by default. Use `presentBanner: true` in
  `flutter_local_notifications` options.
- iOS 17 dimmed-display mode can pause `mobile_scanner` camera
  preview — verify the resume behaviour on real devices.
