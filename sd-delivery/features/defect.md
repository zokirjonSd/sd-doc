---
sidebar_position: 15
title: defect
---

# `defect` feature

Report and manage damaged-goods (defects) collected from outlets.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Defect manage | `DefectManageRoute` | Create / edit a defect record | Expeditor |
| Defect detail | `DefectDetailRoute` | View a defect | Expeditor, Supervisor |

## Folder

```
lib/presentation/features/defect/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `DefectStarted(clientId)` | `DefectReady` | empty form |
| `DefectLineAdded(product, qty, reason)` | re-emits | local edit |
| `DefectSubmitted` | `DefectSubmitting → DefectSubmitted / Failure` | save + push |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `CreateDefectUseCase` | `DefectRepository` | `POST /defects` |
| `GetDefectUseCase` | `DefectRepository` | `GET /defects/:id` |
| `GetReasonsUseCase` | `ReasonRepository` | local (pulled by sync) |

## Key flow

```mermaid
sequenceDiagram
  participant U as Expeditor
  participant P as DefectManagePage
  participant B as DefectBloc
  participant UC as CreateDefectUseCase
  participant R as DefectRepository
  participant DB as Floor
  participant API as api3

  U->>P: add lines (product + reason), tap Save
  P->>B: DefectSubmitted
  B->>UC: call(params)
  UC->>R: save
  R->>DB: insert(pending=true)
  par async push
    R->>API: POST /defects
    R->>DB: pending=false on 200
  end
```

## Local persistence

Tables touched: `defect`, `defect_line`, `reason` (read).

## See also

- [Exchange feature](./exchange.md)
- [Marking feature](./marking.md)
- [Sync feature](./synchronize.md)

## Gotchas

- A defect with no `reason` is rejected by the server — validate
  before submit to avoid silent pending rows.
- Photos can be attached to defect lines; uploads follow the
  **server-first** rule (see [client feature](./client.md#gotchas)).
