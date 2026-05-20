---
sidebar_position: 8
title: Creating orders
---

# Creating orders

This is the core flow of the app: building an order with the
client, choosing a payment method, and (optionally) printing a
receipt.

## Order creation flow

```mermaid
flowchart TD
    A[Open client detail] --> B{Visit<br/>started?}
    B -- No --> C[Start visit first]
    C --> A
    B -- Yes --> D[Tap Add order]
    D --> E[Order manage opens]
    E --> F[Tap + Add product]
    F --> G{How to<br/>find?}
    G -- Search --> H[Type product name]
    G -- Category --> I[Browse categories]
    G -- Barcode --> J[Open scanner]
    H --> K[Pick product]
    I --> K
    J --> K
    K --> L[Enter qty,<br/>price, discount]
    L --> M{More<br/>products?}
    M -- Yes --> F
    M -- No --> N[Review totals]
    N --> O{Pay now or<br/>save later?}
    O -- Save --> P[Pending order]
    O -- Pay --> Q[Payment manage]
    Q --> R[Pick method,<br/>enter amount]
    R --> S[Confirm]
    S --> T[Print receipt?]
    T -- Yes --> U[Bluetooth print]
    T -- No --> V[Done]
    U --> V
    P --> V
    style A fill:#eef
    style V fill:#dfd
    style Q fill:#ffd
```

## Prerequisites

To create an order you need:

- ✅ An open **visit** at the client (see [Visit
  lifecycle](./client-visit.md))
- ✅ The client is **not blocked** (no overdue debt past limit,
  no admin block)
- ✅ The client is **approved** (new clients are pending until
  supervisor approves)

If any are missing, the **Add order** button is hidden or
disabled, usually with a tooltip explaining why.

## Step 1 — Open the order builder

From the client's detail screen, tap **Add order** (or **Create
order**). This opens the **Order manage** screen — your working
order with an empty product list.

The top of the screen shows the order header:
- Client name
- Order number (assigned by the server after sync)
- Date and time
- Currency / price type (some clients have special pricing)

## Step 2 — Add products

Tap **➕ Add product** (or the basket icon). The **Product
catalog** opens.

Three ways to find products:

### a) Search

Tap the search field at the top and start typing the product name
or code. The list filters in real time.

### b) Categories

Tap **Categories** (or the category icon) to drill down by
product group (drinks, snacks, dairy, …).

### c) Barcode scanner

Tap the **scanner icon** in the top-right. The camera opens.
Centre the barcode in the box — the product is recognised
automatically.

💡 The scanner reads both retail barcodes (single bottle) and
case barcodes (pack of 12), with different default units.

💡 If the camera is slow or the barcode is damaged, you can also
type the code manually.

### Stock indicators

Each product row shows current stock:

- 🟢 Green badge — plenty in stock
- 🟡 Yellow — low (under a threshold)
- 🔴 Red — out of stock (you can usually still order, but it
  will only deliver when restocked)

The number shown is **what's in the warehouse**, not what's
already loaded on your truck.

## Step 3 — Enter quantity and price

When you tap a product, the **quantity / price dialog** opens.

Fields:

| Field | Notes |
|---|---|
| **Quantity** | How many units (pieces, packs, kg) |
| **Unit** | Toggle pieces ↔ pack if the product has both |
| **Price** | Editable only if your role allows |
| **Discount %** | Percentage off (if allowed) |
| **Discount amount** | Fixed currency discount (if allowed) |
| **Bonus** | Free units beyond paid quantity (promotion) |
| **Comment** | Per-line note |

Tap **Add** — the product appears in your order. The cart total
updates at the bottom.

To add another, tap **➕** again. To return to the order, tap
the back arrow.

💡 To **edit** a line you already added, tap it in the order.
To **delete** a line, swipe it to the left.

### Promotions

If a product is part of a current promotion (3-for-2, buy-X-get-Y,
percentage discount), the app applies it automatically and shows
the resulting bonus or discount in the line.

You'll see a small **% badge** on products with active promos in
the catalog.

## Step 4 — Order-level adjustments

At the bottom of the order screen you'll see:

- **Subtotal** — sum of lines before discounts
- **Discount** — total discount across the order
- **VAT** — tax amount (if applicable)
- **Total** — final amount to pay

Some companies allow an **order-level discount** (a % off the
whole order). Tap the discount field at the bottom to set it.

## Step 5 — Photos (optional)

Some workflows require you to attach a photo to the order — e.g.
a photo of the products on the shelf, or the manager's
signature. Tap the **camera icon** in the top-right.

You can attach multiple photos per order, and per individual
product line.

See [Order photos](./orders-pending-draft.md#photos) for the
full workflow.

## Step 6 — Save or pay

When the order is built, the bottom of the screen shows two
options:

- **Save** — saves the order without taking payment. The order
  becomes **Pending** until delivery/payment.
- **Pay** — opens the payment screen so you can collect money
  now.

### Save (pending order)

Use Save when:

- You're an agent taking the order; delivery happens later
- The client wants the goods on consignment
- Payment will happen on delivery, not at order time

The order moves to **Pending orders** until the next workflow step.

### Pay now

Use Pay when you're an expeditor delivering goods immediately and
the client pays at the door.

The **Payment manage** screen opens — see
[Payments → during order creation](./payments.md).

## Step 7 — Print a receipt (optional)

After save or payment, the app may offer **Print receipt**. If
you have a paired Bluetooth printer, tap it — the receipt prints.

If no printer, tap **Skip**.

See [Bluetooth printing](./printing-bluetooth.md) for printer
setup.

## Saving as draft

If you have to **leave the order half-built** (manager called
away, etc.):

1. Tap the back arrow
2. The app asks **"Save as draft?"**
3. Tap **Yes**

The order moves to **Orders → Drafts**. You can resume from
there later. See [Drafts and pending orders](./orders-pending-draft.md).

## Cancelling an order

Before saving, tap the back arrow → **Discard**. The order is
deleted.

After saving (pending or completed), only your supervisor can
delete it from the office system. Ask them.

## Common errors

| Error | Meaning |
|---|---|
| **"Client has a debt"** | Client is over credit limit — collect payment first |
| **"Visit not started"** | Open a visit before adding products |
| **"No products in this category"** | Filter or category has no matches |
| **"Price is required"** | You cleared the price field; type a value |
| **"Quantity must be greater than 0"** | Enter at least 1 |
| **"Marking codes required"** | Regulated product — scan CIS marks (see [Marking codes](./marking-codes.md)) |

## Next step

[Drafts, pending orders, history](./orders-pending-draft.md)
