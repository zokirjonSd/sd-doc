---
sidebar_position: 2
title: Local setup
---

# Local setup

Bring the app up locally in under ten minutes.

## 1. Clone & install

```bash
git clone <repo-url> sddelivery2
cd sddelivery2
flutter pub get
```

## 2. Run code generation

The project has three code generators wired through `build_runner`:
`floor_generator` (DB), `auto_route_generator` (routes), and
`injectable_generator` (DI graph).

```bash
dart run build_runner build --delete-conflicting-outputs
```

Watch mode during development:

```bash
dart run build_runner watch --delete-conflicting-outputs
```

The generated files (do **not** edit) are:

- `lib/core/router/app_router.gr.dart`
- `lib/data/data_source/database/app_database.g.dart` and per-DAO
  `*.g.dart` files
- `lib/presentation/application/di/injection.config.dart`

## 3. iOS pods

```bash
cd ios && pod install && cd ..
```

## 4. Run

```bash
flutter run                 # whichever device is connected
flutter run -d <device-id>  # specific device
```

## 5. Verify the bootstrap

After login, you should see in logs:

```
FlavorConfig initialised: apiBaseUrl=https://<tenant>.api3...
GetIt: preferenceModule → streamControllerModule → databaseModule
                       → serviceModule → repositoryModule
                       → useCaseModule → locationModule
```

This sequence is driven from `lib/main.dart:69-86`.

## Common analyzer & lint check

```bash
flutter analyze
```

## See also

- [Prerequisites](./prerequisites.md)
- [Flavors and envs](./flavors-and-envs.md)
- [Build and release](./build-and-release.md)
- [Tech stack](../architecture/tech-stack.md)

## Gotchas

- After **every schema change**, regenerate (`build_runner build`)
  and add a migration in `lib/data/data_source/database/app_database.dart`.
  See [data-layer](../architecture/data-layer.md#migrations).
- After **every `@RoutePage` addition**, regenerate to register it in
  `app_router.gr.dart`. Forgetting causes "no route found" at
  runtime, not at compile time.
- `Phoenix` (in `main.dart:43`) is what powers the "restart app"
  flow — if you swallow it accidentally, language change won't
  refresh translations until a manual kill.
