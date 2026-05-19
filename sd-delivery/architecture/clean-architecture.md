---
sidebar_position: 2
title: Clean Architecture
---

# Clean Architecture in `sd-delivery`

Three rings, one rule: **dependencies point inward**. Presentation
and Data both depend on Domain. Domain depends on nothing.

```mermaid
flowchart TD
  classDef p fill:#cfe2ff,stroke:#0d6efd,color:#000
  classDef d fill:#fff3cd,stroke:#ffc107,color:#000
  classDef da fill:#d1e7dd,stroke:#198754,color:#000

  P["Presentation\nBLoC + pages + widgets"]:::p
  DOM["Domain\nusecases + repo interfaces + models"]:::d
  DA["Data\nrepository impls + Dio + Floor"]:::da

  P -- depends on --> DOM
  DA -- implements --> DOM
```

## What goes in each ring

### Domain (`lib/domain/`)

| Folder | Holds |
|---|---|
| `usecase/<name>/` | Single-purpose callable. Takes inputs, calls a repo, returns a domain model or `Failure`. |
| `repositories/<name>/` | Abstract repository. No Dio, no Floor. |
| `model/local/` & `model/remote/` | Domain models (do not leak DTOs / entities). |
| `mapper/<name>/` | DTO ↔ entity ↔ domain mappers. |
| `common/stream/` | Cross-feature stream controllers (event bus). |
| `manager/location/` | Stateful coordinators that don't fit a usecase shape. |

**Allowed imports:** `dart:*`, `package:dartz` / `equatable`, other
`domain/*`. **Forbidden:** anything from `data/` or `presentation/`.

### Data (`lib/data/`)

| Folder | Holds |
|---|---|
| `data_source/database/dao/` | Floor DAOs, one per domain (`order`, `client`, `payment`, ...). |
| `data_source/database/entity/` | Floor `@Entity` classes. |
| `data_source/service/<name>/` | Dio service per domain — pure HTTP. |
| `data_source/provider/dio/` | Dio factory + interceptors. |
| `data_source/preference/` | SharedPreferences-backed key/value config. |
| `repository_impls/<name>/` | Implements `domain/repositories/<name>` by combining DAO + service. |
| `error/` | `AppException` hierarchy. |

**Allowed imports:** anything from `data/` or `domain/`.
**Forbidden:** anything from `presentation/`.

### Presentation (`lib/presentation/`)

| Folder | Holds |
|---|---|
| `app.dart` | `MaterialApp.router` + theming + l10n. |
| `application/di/` | GetIt modules. |
| `features/<f>/bloc/` | `*_event.dart`, `*_state.dart`, `*_bloc.dart`. |
| `features/<f>/pages/` | One page per route. |
| `features/<f>/widgets/` | Feature-local widgets only. |
| `base/`, `support/` | Shared base widgets. |

**Allowed imports:** anything from `presentation/`, `domain/usecase`,
`domain/model`, `domain/common`, `core/`. **Avoid:** importing
from `data/` (call the usecase instead).

## The dependency flow on a single tap

```mermaid
sequenceDiagram
  participant UI as Page
  participant B as Bloc
  participant UC as Usecase
  participant R as Repository (abstract)
  participant RI as RepositoryImpl
  participant DAO as Floor DAO
  participant API as Dio service
  UI->>B: add(Event)
  B->>UC: call(params)
  UC->>R: methodX()
  R-->>RI: (DI binding)
  RI->>DAO: read / write
  RI->>API: HTTP
  API-->>RI: DTO
  RI-->>UC: domain model | Failure
  UC-->>B: result
  B-->>UI: emit(State)
```

## See also

- [Architecture overview](./overview.md)
- [Data layer](./data-layer.md)
- [Domain layer](./domain-layer.md)
- [Presentation layer](./presentation-layer.md)

## Gotchas

- "Just one import" from `data/` into a BLoC is the entry point of
  rot — once one exists, the next dev assumes it's the pattern.
- A usecase that's a one-line passthrough still earns its keep: it
  keeps the BLoC reading from `domain/`, not `data/`.
- Mappers belong in `domain/mapper/`, not next to the DAO. They
  encode the **contract** Domain expects from Data.
