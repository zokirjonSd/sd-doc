---
sidebar_position: 1
title: Data model overview
---

# Data model overview

`sd-delivery` keeps its read-side state in a per-tenant SQLite
database managed by Floor. The same domain (e.g. `order`) is
expressed three ways across layers:

| Layer | Type | Lives at |
|---|---|---|
| Wire (over HTTP) | **DTO** — JSON-aware | `lib/data/data_source/service/<name>/...` returns |
| Local DB | **Entity** — `@Entity` Floor row | `lib/data/data_source/database/entity/<name>/` |
| Domain / UI | **Model** — plain Dart, `Equatable` | `lib/domain/model/local/<name>/` |

A **mapper** sits at each boundary (`lib/domain/mapper/<name>/`).

```mermaid
flowchart LR
  classDef wire fill:#e9ecef,stroke:#6c757d
  classDef db   fill:#d1e7dd,stroke:#198754
  classDef dom  fill:#fff3cd,stroke:#ffc107

  DTO[DTO]:::wire -- toEntity --> Entity[(Floor entity)]:::db
  Entity -- toDomain --> Model[Domain model]:::dom
  Model -- toDto --> DTO
```

## Why three shapes?

- DTOs absorb **wire churn** — server-renaming a field is a DTO
  edit, not a UI rewrite.
- Entities encode **storage concerns** — composite keys, indices,
  computed columns, `pending` flag, `@TypeConverter`.
- Models are what the **UI and tests** consume — no nullable noise,
  no `fromJson`.

## Conventions

- Never pass DTOs to DAOs or vice versa.
- Mappers live in `domain/mapper/<name>/`. They depend on **both
  ends** but are still pure data code.
- Domain models are `Equatable` so BLoC state diffing works without
  manual `==`.

## See also

- [Floor schema](./floor-schema.md)
- [DTO vs entity](./dto-vs-entity.md)
- [Data layer](../architecture/data-layer.md)
