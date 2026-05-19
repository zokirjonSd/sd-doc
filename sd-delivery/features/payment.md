---
sidebar_position: 8
title: payment
---

# `payment` feature

Collect payments from outlets — cash, card, mixed, or consignment
clearing. Drives debtor reduction and order-payment linking.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Payment manage | `PaymentManageRoute` | Take a new payment | Expeditor |
| Payment histories | `PaymentHistoriesRoute` | All payments for a client | Expeditor |
| Saved payments | `SavedPaymentsRoute` | Local pending payments | Expeditor |
| Order payments | `OrderPaymentsRoute` | Payments linked to one order | Expeditor |

## Folder

```
lib/presentation/features/payment/
├── bloc/
├── pages/
└── widgets/
    └── method_picker.dart
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `PaymentManageStarted(clientId, orderId?)` | `PaymentManageReady` | scopes to client + optional order |
| `PaymentMethodChanged(method)` | re-emits | cash / card / consignment |
| `PaymentAmountChanged(value)` | re-emits | local edit |
| `PaymentSubmitted` | `PaymentSubmitting → PaymentSubmitted / Failure` | save local + push |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `SubmitPaymentUseCase` | `PaymentRepository` | `POST /payments` |
| `GetClientPaymentsUseCase` | `PaymentRepository` | local |
| `GetOrderPaymentsUseCase` | `PaymentRepository` | local |
| `ClearDebtUseCase` | `DebtorRepository` | `POST /debtors/:id/clear` |

## Key flow — collect a payment

```mermaid
sequenceDiagram
  participant U as Expeditor
  participant P as PaymentManagePage
  participant B as PaymentBloc
  participant UC as SubmitPaymentUseCase
  participant R as PaymentRepository
  participant DB as PaymentDao
  participant API as api3
  participant Stream as UpdateOrderStatusStreamController

  U->>P: enter amount, pick method, tap Save
  P->>B: PaymentSubmitted
  B->>UC: call(params)
  UC->>R: submit(payment)
  R->>DB: insert(pending=true)
  R-->>UC: Right(payment)
  UC-->>B: Right(payment)
  B-->>P: emit PaymentSubmitted
  par async push
    R->>API: POST /payments
    alt 200
      R->>DB: mark pending=false
      R->>Stream: emit (order status may flip to Paid)
    else error
      Note over R: stays pending; SyncBloc replays
    end
  end
```

## Local persistence

Tables touched: `payment`, optionally `debtor` (clearing).
`pending` column drives replay.

## See also

- [Order feature](./order.md)
- [Debtor feature](./debtor.md)
- [Sync feature](./synchronize.md)

## Gotchas

- `Decimal` for amounts — `double` rounding has caused 0.01-som
  mismatches in past incidents.
- A payment without a linked `orderId` is treated as a generic
  advance / debt clear. Validate UI affordances so the user can't
  accidentally enter both.
- After a successful payment, emit on `UpdateOrderStatusStreamController`
  so the order list refreshes its "paid" badge without a manual
  reload.
