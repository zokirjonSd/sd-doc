---
sidebar_position: 5
title: order
---

# `order` feature

The highest-traffic feature in the app: take, edit, list, and
inspect orders. Spans creation by Agents and delivery confirmation
by Expeditors.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Order manage | `OrderManageRoute` | Create / edit an order | Agent |
| Order detail | `OrderDetailRoute` | View an order, lines, status | Agent, Expeditor |
| Order history | `OrderHistoryListRoute` | Past orders for a client | Agent, Expeditor |
| Pending orders | `PendingOrdersRoute` | Orders not yet pushed | all |
| Client top products | `ClientTopProductsRoute` | Frequently-ordered items for an outlet | Agent |
| Order payments | `OrderPaymentsRoute` | Payments linked to one order | Expeditor |
| Return order detail | `ReturnOrderDetailRoute` | Return-order specifics | Expeditor |
| Return products manage | `ReturnOrderProductsManageRoute` | Pick lines to return | Expeditor |

## Folder

```
lib/presentation/features/order/
├── bloc/
│   ├── order_manage_bloc.dart
│   ├── order_detail_bloc.dart
│   └── ...
├── pages/
│   ├── order_manage_page.dart
│   ├── order_detail_page.dart
│   ├── order_history_list_page.dart
│   └── pending_orders_page.dart
└── widgets/
    ├── order_line_card.dart
    ├── price_type_picker.dart
    └── ...
```

## BLoC contract (order_manage)

| Event | State | Notes |
|---|---|---|
| `OrderManageStarted(clientId)` | `OrderManageLoading → OrderManageReady` | loads catalog scoped to client |
| `OrderLineAdded(product, qty)` | re-emits `OrderManageReady` | local edit |
| `OrderLineRemoved(productId)` | re-emits | local edit |
| `OrderDiscountChanged(value)` | re-emits | local edit |
| `OrderSubmitted` | `OrderSubmitting → OrderSubmitted / OrderFailure` | saves to Floor pending=true, pushes async |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `CreateOrderUseCase` | `OrderRepository` | `POST /orders` |
| `UpdateOrderUseCase` | `OrderRepository` | `PUT /orders/:id` |
| `GetOrderUseCase` | `OrderRepository` | `GET /orders/:id` |
| `ListOrdersUseCase` | `OrderRepository` | `GET /orders?client_id=...` |
| `CheckStockUseCase` | `StockRepository` | `POST /stock/check` |
| `GetClientTopProductsUseCase` | `ProductRepository` | `GET /clients/:id/top-products` |
| `CalculateOrderUseCase` | (domain only) | n/a — pure local pricing |

## Key flow — create order

```mermaid
sequenceDiagram
  participant U as Agent
  participant P as OrderManagePage
  participant B as OrderManageBloc
  participant UC as CreateOrderUseCase
  participant R as OrderRepository
  participant DB as OrderDao
  participant API as api3
  participant Stream as UpdateOrderStatusStreamController

  U->>P: tap Submit
  P->>B: OrderSubmitted
  B->>UC: call(params)
  UC->>R: create(order)
  R->>DB: insert(order, pending=true)
  R-->>UC: Right(order)
  UC-->>B: Right(order)
  B-->>P: emit OrderSubmitted
  par async push
    R->>API: POST /orders
    alt 200
      API-->>R: { id, status }
      R->>DB: mark pending=false, update id/status
      R->>Stream: emit UpdateOrderStatus(id, status)
    else error
      Note over R: pending stays true; SyncBloc replays later
    end
  end
```

## Local persistence

Tables touched: `order`, `order_line`, `order_payment`,
optionally `stock_snapshot` (for the check-stock pre-flight).

`pending: bool` column on `order` distinguishes pushed vs. queued
rows. The `synchronize` feature reads `pending=true` rows and
replays them.

## See also

- sd-main module: orders (in sd-doc)
- [Client feature](./client.md)
- [Payment feature](./payment.md)
- [Product feature](./product.md)
- [Sync feature](./synchronize.md)
- [api3 endpoint map](../api-consumption/api3-endpoint-map.md)

## Gotchas

- `OrderSubmitted` returns success **as soon as Floor accepts**.
  The user sees "success" snackbar — but the server may still
  fail. The pending indicator on the order list shows the actual
  push state.
- Editing an order that is still `pending=true` must update the
  local row **and** preserve the pending flag — otherwise sync
  loses the change.
- `CheckStockUseCase` is a soft check — even if stock is low, the
  order can be saved; the server is authoritative and may reject
  at push time.
- Price recalculation must use `Decimal` (not `double`) — see
  `calculate/` usecases in `domain/usecase/`. A `double` introduces
  rounding errors after a few discount applications.
