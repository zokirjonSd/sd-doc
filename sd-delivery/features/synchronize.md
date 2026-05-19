---
sidebar_position: 4
title: synchronize
---

# `synchronize` feature

Day-start catalog pull and outbox replay. Everything offline-first
depends on this feature succeeding at least once at the start of
each shift.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Sync page | `SynchronizeRoute` | Step list with per-step progress | all |

## Folder

```
lib/presentation/features/synchronize/
├── bloc/
│   ├── synchronize_bloc.dart
│   ├── synchronize_event.dart
│   └── synchronize_state.dart
├── pages/
│   └── synchronize_page.dart
└── widgets/
    └── step_row.dart   # one row per sync step
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `SyncStarted` | `SyncRunning(currentStep, stepStatus)` | iterates through ordered list of catalogs |
| `SyncStepRetried(stepId)` | `SyncRunning` | retry a single failed step |
| `SyncCompleted` | `SyncSuccess` | `lastSyncTime` written |
| `SyncFailed(reason)` | `SyncFailure` | exposes which step failed |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `PullProductsUseCase` | `ProductRepository` | `GET /products` |
| `PullClientsUseCase` | `ClientRepository` | `GET /clients` |
| `PullPriceTypesUseCase` | `PriceTypeRepository` | `GET /price-types` |
| `PullDirectionsUseCase` | `DirectionRepository` | `GET /directions` |
| `PullTasksUseCase` | `TaskRepository` | `GET /tasks?day=...` |
| `PullKpiPlanUseCase` | `KpiRepository` | `GET /kpi/plan` |
| `PushPendingOrdersUseCase` | `OrderRepository` | `POST /orders` (per pending) |
| `PushPendingPaymentsUseCase` | `PaymentRepository` | `POST /payments` (per pending) |
| `PushPendingDefectsUseCase` | `DefectRepository` | `POST /defects` (per pending) |
| `PushVisitsUseCase` | `ClientRepository` | `POST /visits` (per pending) |

## Key flow — day-start sync

```mermaid
sequenceDiagram
  participant App as App start
  participant Sync as SyncBloc
  participant UC as PullUseCases
  participant API as api3
  participant DB as Floor DAOs
  participant FC as FlavorConfig

  App->>Sync: SyncStarted (because isNewDay)
  loop each catalog step
    Sync->>UC: pull()
    UC->>API: GET /catalog/x
    API-->>UC: list of DTOs
    UC->>DB: replace table
  end
  loop push outbox
    Sync->>UC: pushPending()
    UC->>DB: read pending=true
    loop each row
      UC->>API: POST /resource
      alt 200
        UC->>DB: mark pending=false
      else error
        Note over Sync: row stays pending, step marked partial
      end
    end
  end
  Sync->>FC: updateLastSyncTime(now)
  Sync-->>App: SyncSuccess
```

## Local persistence

- Touches **every** catalog table on pull (replace).
- Reads `*.pending` columns on push.
- Writes `sync.lastSyncTime` preference; this drives
  `FlavorConfig.isNewDay`.

## See also

- [Offline and sync](../architecture/offline-and-sync.md)
- [Order feature](./order.md)
- [Payment feature](./payment.md)
- [Main feature](./main.md)

## Gotchas

- A failed step **does not** stop the next step. The user sees a
  red step row and can retry it individually. Skipping retries
  means stale catalog data — KPI / order pricing can drift.
- "Pending" rows that fail repeatedly need a max-retry policy
  (cap or backoff) — current code retries on every sync trigger,
  which can hammer the API after a long network outage.
- `lastSyncTime` is written **at the end** of the sync run. A
  partial sync (some steps failed) still flips `isNewDay` to
  `false`. Verify completeness via the step list, not the flag.
