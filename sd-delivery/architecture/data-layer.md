---
sidebar_position: 3
title: Data layer
---

# Data layer

Everything under `lib/data/`. Three concerns: **local cache**
(Floor), **network** (Dio), and **error mapping**.

## Folder layout

```
lib/data/
├── constants/
├── data_source/
│   ├── database/
│   │   ├── app_database.dart      # @Database, migrations, callbacks
│   │   ├── app_database.g.dart    # generated
│   │   ├── converter/             # @TypeConverter for non-primitive cols
│   │   ├── dao/<name>/            # @dao classes per domain
│   │   ├── entity/<name>/         # @Entity classes
│   │   ├── migration/             # one file per Migration(from,to)
│   │   ├── persistant/            # @Embedded helpers
│   │   └── relation/              # multi-entity query bundles
│   ├── service/<name>/            # Dio API per domain
│   ├── provider/dio/              # Dio factory + interceptors
│   └── preference/                # SharedPreferences wrappers
├── error/                         # AppException tree
├── repository_impls/<name>/       # repository implementations
└── utils/                         # FlavorConfig, helpers
```

## Floor (local cache)

### Entities

One folder per domain under `entity/`, mirroring DAOs:

```
agent · city · client · config · inventory · kpi · location ·
marking · note · order · payment · photo · pricetype · product ·
reason · report · return · tara · task · trade
```

### DAOs

Same set under `dao/`. Each DAO is `@dao` and declares queries
(`@Query`), inserts (`@insert`), and `@delete` operations. They
return `Future<T>` / `Future<List<T>>` / `Stream<T>` so BLoCs can
subscribe.

### Migrations

Schema version is bumped in `app_database.dart` whenever a new
`@Entity` or column is added. **You must:**

1. Bump `version: N` on `@Database(version: N, ...)`.
2. Add a `Migration(N-1, N, (db) { ... })` in
   `data_source/database/migration/`.
3. Register that migration in the DB builder call (in DI:
   `presentation/application/di/data/database/database_module.dart`).
4. Run `dart run build_runner build --delete-conflicting-outputs`.

Missing a migration causes a runtime `DatabaseException: no
migration path` at first open after upgrade.

### Type converters

Non-primitive columns (e.g. `DateTime`, custom enums, `Decimal`)
need a `@TypeConverter`. Drop it in `database/converter/` and add it
to the DAO or DB-level converters list.

## Dio (network)

```
data/data_source/provider/dio/
├── dio_module.dart                # builds the Dio singleton
└── interceptor/
    ├── base_url_interceptor.dart  # hot-patches host (used by FlavorConfig)
    ├── auth_interceptor.dart      # injects Bearer token
    ├── log_interceptor.dart       # pretty_dio_logger wiring
    └── chucker_interceptor.dart   # in-app HTTP inspector
```

The token comes from `FlavorConfig.token` (read on each request,
not cached at boot — so a logout / re-login flips it cleanly).

### Per-domain services

`data_source/service/<name>/` — one Dart class per domain, returning
**DTOs**, never domain models. Examples:
`order_service.dart`, `client_service.dart`, `payment_service.dart`.

## Repository implementations

`lib/data/repository_impls/<name>/` — combine a DAO and a service:

```dart
class OrderRepositoryImpl implements OrderRepository {
  final OrderDao _dao;
  final OrderService _api;
  // ...

  @override
  Future<Either<Failure, Order>> getById(int id) async {
    try {
      final local = await _dao.findById(id);
      if (local != null) return Right(local.toDomain());
      final remote = await _api.getOrder(id);
      await _dao.insert(remote.toEntity());
      return Right(remote.toDomain());
    } on DioException catch (e) {
      return Left(AppNetworkException.fromDio(e).toFailure());
    } on DatabaseException catch (e) {
      return Left(UnknownException(e.toString()).toFailure());
    }
  }
}
```

Pattern: **local first**, fall through to remote, write-back on
success, map every thrown exception to a `Failure`.

## Error mapping

Hierarchy in `lib/data/error/`:

```
AppException                            # abstract
├── AppNetworkException                 # DioException → here
├── NotFoundException
├── IncorrectTimeException              # device clock skew
├── SynchronizeException
├── UnknownException
├── client/*                            # client-domain specific
├── location/*                          # GPS-domain specific
├── marking/*                           # CIS-domain specific
└── stock/*                             # stock-domain specific
```

Repositories catch raw exceptions and produce either a
`Right(Model)` or a `Left(Failure)` (via `dartz` or a custom
`Either`). BLoCs pattern-match on `Failure` subtype to drive the UI.
See [error-handling](./error-handling.md).

## See also

- [Floor schema](../data-model/floor-schema.md)
- [DTO vs entity](../data-model/dto-vs-entity.md)
- [api3 endpoint map](../api-consumption/api3-endpoint-map.md)
- [Error handling](./error-handling.md)

## Gotchas

- Forgetting the `*.g.dart` re-generation after a DAO change makes
  the analyzer happy but throws `No generated dao class` at boot.
- A `@TypeConverter` registered only on the DB but not on a DAO
  returning the relevant column will silently return `null` for that
  field — Floor doesn't fail loudly.
- DTOs and entities are often near-identical but **not** the same
  type. Do not pass DTOs to DAOs or entities to Dio. The mapper
  exists for a reason — see [dto-vs-entity](../data-model/dto-vs-entity.md).
- Repositories should be **idempotent** for write-backs — sync
  replay can call the same insert twice if the user re-enters a
  flaky network area.
