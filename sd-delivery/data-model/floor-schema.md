---
sidebar_position: 2
title: Floor schema
---

# Floor schema

The local SQLite database is opened lazily by `databaseModule` after
login. There is one DB file **per tenant** (name in
`FlavorConfig.databaseName`).

`@Database` class: `lib/data/data_source/database/app_database.dart`.

## Top-level structure

```
data/data_source/database/
├── app_database.dart      # @Database(version=N, entities=[...], daos=[...])
├── app_database.g.dart    # generated
├── converter/             # @TypeConverter classes
├── dao/<name>/            # @dao classes
├── entity/<name>/         # @Entity classes
├── migration/             # Migration(from,to,sql)
├── persistant/            # @Embedded helpers
└── relation/              # multi-entity query bundles
```

## Entities, grouped

```
agent · city · client · config · inventory · kpi · location ·
marking · note · order · payment · photo · pricetype · product ·
reason · report · return · tara · task · trade
```

Each group typically has a small set of entities (e.g. `order`
contains `OrderEntity`, `OrderLineEntity`, plus an
`OrderPaymentEntity` relation row).

## ER overview

```mermaid
erDiagram
  CLIENT ||--o{ ORDER : "places"
  ORDER  ||--|{ ORDER_LINE : "has"
  ORDER  ||--o{ PAYMENT : "received"
  CLIENT ||--o{ PAYMENT : "made"
  CLIENT ||--o{ VISIT : "logged"
  CLIENT ||--o{ DEBTOR : "owes"
  CLIENT ||--o{ TARA_MOVEMENT : "tara at outlet"
  PRODUCT ||--o{ ORDER_LINE : "ordered as"
  PRICETYPE ||--o{ ORDER_LINE : "priced via"
  DEFECT ||--|{ DEFECT_LINE : "lines"
  EXCHANGE ||--|{ EXCHANGE_LINE : "lines"
  TASK ||--o{ TASK_RESULT : "completed"
  INVENTORY ||--o{ EQUIPMENT : "items"
  REPORT ||--o{ REPORT_LINE : "rows"
  PHOTO }o--|| CLIENT : "attached"
  PHOTO }o--|| EQUIPMENT : "evidence"
```

## Conventions for new tables

- **Always nullable `Long? id` PK** (auto-increment) when there's no
  natural key.
- **`pending: bool` column** on any table whose rows are queued for
  push. Indexed.
- **`createdAt`/`updatedAt: int`** as Unix-millis for sortability.
- **`@TypeConverter`** for non-primitives — register on the entity
  or DB-level.

## Migrations

Migrations live in `database/migration/`. One file per step:

```dart
final migration2to3 = Migration(2, 3, (db) async {
  await db.execute('ALTER TABLE photo ADD COLUMN compressed INTEGER NOT NULL DEFAULT 0');
});
```

Register in the DB builder call (in DI's
`database_module.dart`). Increment `@Database(version: N)` in
`app_database.dart`. Regenerate with `build_runner`.

| version | change |
|---|---|
| 1 | initial |
| ... | (see `database/migration/` for the actual ladder) |

> A new entity does **not** automatically migrate. Add an explicit
> `ALTER` / `CREATE TABLE` migration; Floor will not auto-create
> tables on existing DBs.

## See also

- [Data layer](../architecture/data-layer.md)
- [DTO vs entity](./dto-vs-entity.md)
- [Offline and sync](../architecture/offline-and-sync.md)

## Gotchas

- Forgetting a migration causes
  `DatabaseException: no migration path from N to M` on first open
  after upgrade — users have to wipe app data.
- `@TypeConverter` must be in scope for **every** DAO that returns
  the affected column, not only on the DB-level. Floor silently
  returns `null` if it can't find the converter.
- Indices on `pending` and `clientId` columns are critical for
  large-tenant performance — verify with `EXPLAIN QUERY PLAN`.
