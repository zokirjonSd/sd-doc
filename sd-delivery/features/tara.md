---
sidebar_position: 17
title: tara
---

# `tara` feature

**Tara** = returnable packaging (crates, pallets, kegs). Track
what's at each outlet, what's been returned, and reconcile at
end of route.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Tara manage | `TaraManageRoute` | Record tara taken / given back | Expeditor |
| Remaining tara | `RemainingTaraRoute` | Outstanding tara per outlet | Expeditor, Supervisor |
| Returned tara histories | `ReturnedTaraHistoriesRoute` | History of returns | Expeditor |

## Folder

```
lib/presentation/features/tara/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `TaraStarted(clientId)` | `TaraReady` | empty form |
| `TaraLineChanged(taraType, delta)` | re-emits | + = taken back, − = given out |
| `TaraSubmitted` | `TaraSubmitted / Failure` | local + push |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `SubmitTaraUseCase` | `TaraRepository` | `POST /tara` |
| `GetClientTaraUseCase` | `TaraRepository` | local |
| `PullTaraTypesUseCase` | `TaraRepository` | `GET /tara/types` (pulled by sync) |

## Key flow

```mermaid
sequenceDiagram
  participant U as Expeditor
  participant P as TaraManagePage
  participant B as TaraBloc
  participant DB as Floor
  participant API as api3
  U->>P: enter deltas per tara type
  P->>B: TaraSubmitted
  B->>DB: insert tara movement (pending=true)
  par async push
    B->>API: POST /tara
    API-->>B: ok → pending=false
  end
```

## Local persistence

Tables touched: `tara`, `tara_movement`. Aggregations:
`RemainingTara` view computed locally from movements + opening
balance per outlet.

## See also

- [Order feature](./order.md)
- [Revise feature](./revise.md)
- [Sync feature](./synchronize.md)

## Gotchas

- A negative remaining-tara balance means the outlet owes
  packaging — show this distinctly (debt-style) so it's not
  mistaken for an overage.
- End-of-day revise reconciliation depends on tara totals matching
  the route opening sheet; any drift here surfaces as a discrepancy.
