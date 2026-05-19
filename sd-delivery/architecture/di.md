---
sidebar_position: 7
title: Dependency Injection
---

# Dependency Injection

`get_it` (service locator) + `injectable` (codegen) drive DI in
`sd-delivery`. The DI graph is **conditional on login state** —
not all modules are registered before a user logs in.

## Where it lives

```
lib/presentation/application/di/
├── data/
│   ├── database/database_module.dart
│   ├── preference/prefernce_module.dart
│   ├── repository/repository_module.dart
│   └── service/service_module.dart
├── domain/usecase/use_case_module.dart
└── presentation/
    ├── location_module.dart
    └── stream_controller_module.dart
```

The single `GetIt` instance is exported from `main.dart:21`:

```dart
final appGetIt = GetIt.instance;
```

## Bootstrap

`main.dart:69-86` (paraphrased):

```dart
Future<void> _initializeGetIt(bool isLoggedIn) async {
  await appGetIt.preferenceModule();
  await appGetIt.streamControllerModule();
  if (isLoggedIn) {
    await appGetIt.databaseModule();
    appGetIt
      ..serviceModule()
      ..repositoryModule()
      ..useCaseModule()
      ..locationModule();
  } else {
    appGetIt
      ..serviceModule()
      ..repositoryModule()
      ..useCaseModule();
  }
}
```

```mermaid
flowchart TD
  classDef early fill:#cfe2ff,stroke:#0d6efd,color:#000
  classDef login fill:#d1e7dd,stroke:#198754,color:#000
  classDef anon fill:#fff3cd,stroke:#ffc107,color:#000

  Start([app start]) --> Pref[preferenceModule]:::early
  Pref --> Stream[streamControllerModule]:::early
  Stream --> Check{isLogin?}
  Check -- yes --> DB[databaseModule]:::login
  DB --> SvcL[serviceModule]:::login
  SvcL --> RepL[repositoryModule]:::login
  RepL --> UCL[useCaseModule]:::login
  UCL --> Loc[locationModule]:::login
  Check -- no --> SvcA[serviceModule]:::anon
  SvcA --> RepA[repositoryModule]:::anon
  RepA --> UCA[useCaseModule]:::anon
```

## Module responsibilities

| Module | Registers |
|---|---|
| `preferenceModule` | `SharedPreferences` instance + thin wrappers under `data/data_source/preference/` (auth, sync, language, theme, route, settings, version, printer, user) |
| `streamControllerModule` | Global stream controllers from `domain/common/stream/` (event bus) |
| `databaseModule` | `AppDatabase` (Floor) + every DAO singleton (per-tenant DB file from `FlavorConfig.databaseName`) |
| `serviceModule` | Dio instance, interceptors, and each per-domain API service from `data_source/service/<name>/` |
| `repositoryModule` | Each `*RepositoryImpl` registered as its `*Repository` interface |
| `useCaseModule` | One usecase per `domain/usecase/<name>/` folder |
| `locationModule` | `LocationManager`, GPS service, background notification |

## Pattern: registering a new repository

1. Add the abstract repo in `domain/repositories/<name>/`.
2. Add `<name>_repository_impl.dart` in `data/repository_impls/<name>/`.
3. Add `appGetIt.registerLazySingleton<XRepository>(() => XRepositoryImpl(...))`
   in `repository_module.dart`.
4. If your repo needs the DB or the location manager, register it
   in the **logged-in** branch only (otherwise it'll crash trying
   to resolve `AppDatabase`).

## Why split modules?

- **Login gating.** Anonymous users (server-pick screen) do not get
  a DB. Trying to open Floor before the tenant is known would
  create an empty DB file.
- **Restart-on-login.** After login completes, the app restarts via
  `Phoenix` (`main.dart:43`), which re-runs `_initializeGetIt(true)`
  and brings up the full graph.

## See also

- [Architecture overview](./overview.md)
- [Offline and sync](./offline-and-sync.md)
- [Flavors and envs](../getting-started/flavors-and-envs.md)

## Gotchas

- Registering twice throws `Object is already registered`. Wrap
  `registerLazySingleton` in `if (!appGetIt.isRegistered<X>())` if
  you genuinely need to re-register.
- A new repository that depends on the DB **must** be registered in
  the logged-in branch only, or boot crashes for anonymous users.
- `Phoenix.rebirth(context)` resets DI in the sense that constructors
  re-run, but **module functions still call `registerLazySingleton`** —
  use `appGetIt.reset()` before re-running, or move to one-time
  registration guarded by `isRegistered`.
