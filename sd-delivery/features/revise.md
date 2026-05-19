---
sidebar_position: 14
title: revise
---

# `revise` feature

End-of-day or end-of-route revise / re-confirmation. The user
reviews aggregated totals and confirms before close-out.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Revise report | `ReviseReportRoute` | Aggregated totals + confirm | Agent, Expeditor |

## Folder

```
lib/presentation/features/revise/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `ReviseRequested(scope)` | `ReviseLoading → ReviseLoaded(totals)` | local aggregate |
| `ReviseConfirmed` | `ReviseSubmitting → ReviseSubmitted / Failure` | locks the day |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `ComputeReviseUseCase` | (domain) | n/a — pure local |
| `ConfirmReviseUseCase` | `ReviseRepository` | `POST /revise/confirm` |

## Key flow — confirm revise

```mermaid
sequenceDiagram
  participant U as User
  participant P as ReviseReportPage
  participant B as ReviseBloc
  participant UC as ConfirmReviseUseCase
  participant API as api3
  U->>P: tap Confirm
  P->>B: ReviseConfirmed
  B->>UC: call(scope)
  UC->>API: POST /revise/confirm
  alt 200
    UC-->>B: Right
    B-->>P: emit ReviseSubmitted
  else error
    B-->>P: emit ReviseFailure → showErrorSnackBar
  end
```

## Local persistence

No new tables — reads `order`, `payment`, `defect`, `exchange`,
`tara` for the day to compute totals.

## See also

- [Sync feature](./synchronize.md)
- [KPI feature](./kpi.md)
- [Total tab (main)](./main.md)

## Gotchas

- A failed confirm must not flip any local "closed" flag — the
  user must be able to retry without re-entering data.
- Aggregations should mirror server expectations exactly; mismatches
  here surface as a discrepancy in the supervisor's report later.
