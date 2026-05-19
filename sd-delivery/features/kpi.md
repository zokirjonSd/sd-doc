---
sidebar_position: 11
title: kpi
---

# `kpi` feature

Daily KPI dashboard — plan vs. fact across orders, payments,
visits. Shown on the Home tab hero and as a dedicated page.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| KPI page | `KpiRoute` | Full KPI breakdown for the day | Agent, Supervisor |
| KPI hero (in Home) | inside `HomeRoute` | Top-of-screen plan/fact summary | Agent |

## Folder

```
lib/presentation/features/kpi/
├── bloc/
├── pages/
│   └── kpi_page.dart
└── widgets/
    └── progress_card.dart
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `KpiRequested(date)` | `KpiLoading → KpiLoaded(plan, fact)` | local read; reactive to streams |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `GetKpiPlanUseCase` | `KpiRepository` | local (pulled by sync) |
| `ComputeKpiFactUseCase` | `KpiRepository` | local aggregate over orders / payments / visits |
| `PullKpiPlanUseCase` | `KpiRepository` | `GET /kpi/plan?date=...` |

## Key flow — KPI update after order

```mermaid
sequenceDiagram
  participant OB as OrderBloc
  participant Stream as UpdateOrderStatusStreamController
  participant KB as KpiBloc
  participant UC as ComputeKpiFactUseCase
  participant DB as Floor

  OB->>Stream: emit OrderCreated
  Stream-->>KB: listen
  KB->>UC: recompute
  UC->>DB: aggregate orders / payments / visits
  UC-->>KB: KpiFact
  KB-->>KpiPage: emit KpiLoaded
```

## Local persistence

Tables read: `order`, `payment`, `client` (visits), `kpi_plan`.
No KPI writes from this feature — pure read + aggregate.

## See also

- [Home / main feature](./main.md)
- [Order feature](./order.md)
- [Payment feature](./payment.md)
- [Sync feature](./synchronize.md)

## Gotchas

- KPI is computed locally — if a sync gap means some orders aren't
  on the device yet, the hero number will be lower than the
  supervisor's view.
- The `UpdateOrderStatusStreamController` is the trigger for live
  recomputes; if a feature forgets to emit on it after a state
  change, KPI lags until the page is reopened.
- `percent_indicator` rounds visible percentages — never compare
  the displayed % string with the underlying number for QA.
