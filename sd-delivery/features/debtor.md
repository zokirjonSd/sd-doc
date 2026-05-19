---
sidebar_position: 9
title: debtor
---

# `debtor` feature

Outstanding-debt management: list debtors, view aged invoices,
partially clear via the payment feature.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Debtors list | `DebtorsRoute` | All clients with outstanding debt | Expeditor, Supervisor |

## Folder

```
lib/presentation/features/debtor/
├── bloc/
├── pages/
│   └── debtors_page.dart
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `DebtorsRequested(filters)` | `DebtorsLoading → DebtorsLoaded` | local query |
| `DebtorClearTapped(clientId)` | navigates to `PaymentManageRoute` | hands off to payment feature |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `ListDebtorsUseCase` | `DebtorRepository` | local (pulled by sync) |
| `RefreshDebtorsUseCase` | `DebtorRepository` | `GET /debtors` |

## Key flow — pay down debt

```mermaid
sequenceDiagram
  participant U as Expeditor
  participant DPage as DebtorsPage
  participant PPage as PaymentManagePage
  participant Stream as UpdateOrderStatusStreamController
  U->>DPage: pick client
  DPage->>PPage: navigate, preset clientId
  U->>PPage: enter amount
  PPage->>Stream: payment success → emit
  Stream-->>DPage: re-query on resume → debt amount drops
```

## Local persistence

Tables touched: `debtor` (pulled), `payment` (write, via payment
feature).

## See also

- [Payment feature](./payment.md)
- [Client feature](./client.md)
- [Sync feature](./synchronize.md)

## Gotchas

- Debtor amounts are computed server-side and pulled. Local
  decrement on payment is an **optimistic** display — on next sync
  the actual debt may differ if the server applied an unexpected
  fee.
- Filtering by aged buckets (30/60/90) needs locale-aware date math
  — verify against the server's `as_of` boundary.
