---
sidebar_position: 16
title: exchange
---

# `exchange` feature

Goods exchange with an outlet — swap one product for another
(e.g. expired item replaced with fresh stock).

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Exchange detail | `ExchangeDetailRoute` | Lines in and lines out, totals | Expeditor |

## Folder

```
lib/presentation/features/exchange/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `ExchangeStarted(clientId)` | `ExchangeReady` | empty form |
| `ExchangeOutgoingAdded(product, qty)` | re-emits | what's given to outlet |
| `ExchangeIncomingAdded(product, qty)` | re-emits | what's taken back |
| `ExchangeSubmitted` | `ExchangeSubmitted / Failure` | local + push |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `CreateExchangeUseCase` | `ExchangeRepository` | `POST /exchanges` |

## Key flow

```mermaid
sequenceDiagram
  participant U as Expeditor
  participant P as ExchangeDetailPage
  participant B as ExchangeBloc
  participant UC as CreateExchangeUseCase
  participant DB as Floor
  participant API as api3
  U->>P: add outgoing + incoming lines, tap Save
  P->>B: ExchangeSubmitted
  B->>UC: call
  UC->>DB: insert(pending=true)
  par async push
    UC->>API: POST /exchanges
    UC->>DB: pending=false on 200
  end
```

## Local persistence

Tables touched: `exchange`, `exchange_line`.

## See also

- [Defect feature](./defect.md)
- [Order feature](./order.md)
- [Sync feature](./synchronize.md)

## Gotchas

- Outgoing and incoming totals do not have to match — the
  difference is the cost adjustment. Display both subtotals so the
  expeditor doesn't accidentally swap zero-value items.
- Same `Decimal` discipline applies for price-times-qty math.
