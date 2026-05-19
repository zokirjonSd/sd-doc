---
sidebar_position: 7
title: product
---

# `product` feature

Product catalog browsing, price-type-aware pricing, top-products,
report-products. Pulled wholesale at day-start by `synchronize`.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Product picker | (inline in `OrderManageRoute`) | Pick lines for an order | Agent |
| Client top products | `ClientTopProductsRoute` | Frequently ordered items | Agent |
| Report products | `ReportProductsRoute` | Aggregated product report | Supervisor |

## Folder

```
lib/presentation/features/product/
├── bloc/
├── pages/
└── widgets/
    ├── product_search_bar.dart
    └── product_line_tile.dart
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `ProductSearchChanged(query)` | `ProductSearchResults` | local fulltext over Floor |
| `ProductPriceTypeChanged(id)` | re-emits | recomputes line prices |
| `TopProductsRequested(clientId)` | `TopProductsLoaded` | local + occasional pull |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `SearchProductsUseCase` | `ProductRepository` | local |
| `GetTopProductsUseCase` | `ProductRepository` | `GET /clients/:id/top-products` |
| `GetPriceTypesUseCase` | `PriceTypeRepository` | local (pulled by sync) |
| `GetStockUseCase` | `StockRepository` | `POST /stock/check` |

## Key flow — pick a product line during order

```mermaid
sequenceDiagram
  participant U as Agent
  participant OrderUI as OrderManagePage
  participant ProdUI as ProductSearchBar
  participant B as OrderManageBloc
  participant DB as ProductDao
  U->>ProdUI: type "moloko"
  ProdUI->>DB: query products WHERE name LIKE ?
  DB-->>ProdUI: list
  U-->>ProdUI: tap product
  ProdUI->>B: OrderLineAdded(product, qty=1)
  B->>B: recompute totals using price_type
  B-->>OrderUI: emit OrderManageReady
```

## Local persistence

Tables touched: `product`, `pricetype`, `stock_snapshot` (read).

## See also

- [Order feature](./order.md)
- [Sync feature](./synchronize.md)
- [Floor schema](../data-model/floor-schema.md)

## Gotchas

- Searches over `product` rely on local fulltext. If the catalog
  grew but sync didn't run today, the user gets stale results
  without any warning.
- Price-type selection is per-order, not per-app. Switching it
  mid-order recomputes every line — easy to surprise the user.
  Show the price-type chip prominently.
- `Decimal` arithmetic on quantity × price avoids drift; using
  `double` in display strings is fine, but never in totals.
