---
sidebar_position: 1
title: Features overview
audience: [mobile-engineers, qa, product]
summary: Index of the 25 feature folders under lib/presentation/features and their primary roles.
topics: [features, inventory]
---

# Features overview

`sd-delivery` is organised around **feature folders** under
`lib/presentation/features/`. Each folder owns its BLoC, its pages,
its feature-local widgets, and is independently testable.

```
lib/presentation/features/
├── auth          (login flow, includes user/server selection)
├── bill          (delivery bill / invoice viewer)
├── board         (planning / agenda board)
├── client        (outlet directory: list, map, detail, info)
├── debtor        (outstanding invoices, debt clearing)
├── defect        (damaged-goods reports)
├── equipment     (cooler / fridge audit at outlet)
├── exchange      (swap goods with a customer)
├── home          (main bottom-bar landing tab)
├── kpi           (daily plan vs. fact)
├── location      (GPS picker / manual location)
├── log           (internal log viewer)
├── main          (bottom-bar shell)
├── marking       (CIS / honest-sign codes)
├── more          (more-menu tab)
├── order         (create, edit, list, history of orders)
├── payment       (collect payment, payment history)
├── product       (catalog browse / top-products)
├── qrcode        (generic QR scanner)
├── report        (report exports)
├── return        (return order management)
├── revise        (revise / re-confirm report)
├── selection     (generic search-and-pick screens)
├── settings      (settings tab content)
├── support       (help / contact)
├── synchronize   (day-start sync + outbox replay)
├── tara          (returnable packaging)
├── task          (supervisor-pushed tasks / dashboard)
├── total         (totals / totals tab content)
├── user          (user list / switching)
└── weblink       (deep-link / external URL launcher)
```

## Grouped inventory

| Group | Features | Pages |
|---|---|---|
| Foundational | `login` (`auth/`), `main`, `synchronize` | [login](./login.md), [main](./main.md), [synchronize](./synchronize.md) |
| Sales | `order`, `client`, `product`, `payment`, `debtor`, `tara` | [order](./order.md), [client](./client.md), [product](./product.md), [payment](./payment.md), [debtor](./debtor.md), [tara](./tara.md) |
| Field ops | `revise`, `defect`, `exchange`, `return`, `equipment`, `marking`, `qrcode` | [revise](./revise.md), [defect](./defect.md), [exchange](./exchange.md), [equipment](./equipment.md), [qrcode](./qrcode.md) |
| Planning | `direction`, `task`, `kpi`, `board`, `total` | [direction](./direction.md), [task](./task.md), [kpi](./kpi.md) |
| Cross-cutting | `location`, `check`, `bill`, `user`, `settings`, `support`, `weblink`, `log` | [location](./location.md), [check](./check.md), [bill](./bill.md), [user](./user.md), [settings](./settings.md), [support](./support.md), [weblink](./weblink.md), [log](./log.md) |

## Standard page shape

Every feature page in this section follows the same template:

1. One-paragraph intro
2. **Key screens** table
3. **Folder** tree under `lib/presentation/features/<f>/`
4. **BLoC contract** table
5. **Domain dependencies** table (usecase → repo → api3 endpoint)
6. **Key flow** Mermaid sequence diagram
7. **Local persistence** notes
8. **See also** cross-links
9. **Gotchas**

## See also

- [Architecture overview](../architecture/overview.md)
- [Presentation layer](../architecture/presentation-layer.md)
- [api3 endpoint map](../api-consumption/api3-endpoint-map.md)
