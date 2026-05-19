---
sidebar_position: 1
title: CI/CD
---

# CI/CD

CI / CD posture for `sd-delivery`. (Capture current truth as the
team confirms it — this page is the anchor.)

## Suggested baseline

| Stage | What | Gate |
|---|---|---|
| Lint | `flutter analyze` | zero warnings |
| Unit / widget tests | `flutter test` | green |
| Build | `flutter build apk/appbundle --release`, `flutter build ipa --release` | success |
| Static checks | `*.g.dart` sync check (rerun `build_runner`, diff) | clean diff |
| Symbols | Crashlytics dSYMs / R8 mapping upload | success |

## Branching

Captured naming patterns from recent branches:
- `master` — release-track
- `scanner_for_refund` — feature branch (current)

Feature branches → PR → review → squash-merge to `master`.

## Pre-release tagging

`git tag v1.0.6+8` after green build; push tag triggers store upload
(if integrated).

## Local CI parity

Before pushing, run:

```bash
flutter analyze
dart run build_runner build --delete-conflicting-outputs
flutter test
```

## See also

- [Release checklist](../quality/release-checklist.md)
- [Build and release](../getting-started/build-and-release.md)
- [Store publishing](./store-publishing.md)
- [Crashlytics monitoring](./crashlytics-monitoring.md)

## Gotchas

- CI machines need the right Xcode + provisioning profile for iOS
  release builds — a "works on my machine" iOS build is a CI risk.
- `dart run build_runner` produces large diffs in generated files;
  CI must verify they are committed, not regenerate-and-diff
  silently.
- Cache between CI runs (`~/.pub-cache`, `.dart_tool/`) speeds up
  builds dramatically; without it, every run takes 2–3× as long.
