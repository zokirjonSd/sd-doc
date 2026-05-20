---
sidebar_position: 9
title: Drafts, pending orders, history
---

# Drafts, pending orders, history

Once you've created orders, the app gives you several lists to
review and act on them.

## Orders tab structure

The **Orders** section (reached from the More menu or as a sub-
section of the client screen) groups orders by state:

| List | Contains |
|---|---|
| **Drafts** | Half-built orders you saved to finish later |
| **Pending** | Saved orders waiting for delivery / payment |
| **Completed / History** | Fully delivered and paid orders |
| **Returns** | Return documents — see [Returns](./returns.md) |
| **Saved returns** | Half-built returns |

## Drafts

A draft is an order you started but didn't finish. The app
auto-saves drafts whenever you back out of a half-built order
and answer **"Save as draft?"**.

### Working with drafts

The Drafts screen lists every draft with:

- Client name
- Number of products in the draft
- Subtotal so far
- Time saved

Tap a draft to **resume editing**. The order builder reopens
exactly where you left it.

To **delete** a draft, swipe it left and confirm. Drafts are
local-only and never sync until completed.

⚠️ Drafts are **stored on this phone only**. If you uninstall
the app or wipe the device, drafts are lost.

## Pending orders

A pending order has been saved (not draft) but is not yet
delivered or fully paid. Typical workflow:

1. Agent creates the order and **Saves** it → status **Pending**
2. Expeditor receives the route with this pending order
3. Expeditor delivers → marks **Delivered** → optionally takes
   payment
4. Order moves to **Completed**

### Pending orders screen

Lists every pending order assigned to you, with:

- Client name and address
- Order number and date
- Total amount
- Promised delivery date
- Status flags (paid / unpaid, partial, full)

The **filter icon** (top-right) opens a panel where you can
narrow by:

- Date range
- Client
- Status (paid, unpaid, partial)
- Amount range
- Direction

### Acting on a pending order

Tap a pending order to open its **Order detail** screen. From
there you can:

| Action | What happens |
|---|---|
| **Mark as delivered** | Records the delivery, prompts for delivery photo / signature |
| **Take payment** | Opens the payment screen tied to this order |
| **Add return** | If the client refuses part of the delivery |
| **Cancel** | Cancels the order (with reason) |
| **Print receipt** | Prints via Bluetooth printer |

After **Delivered + Paid**, the order moves to the Completed
list.

## Order history (completed orders)

Lists all of this client's (or your) completed orders. Use it to:

- Look up an old order to reference
- Verify how much a client bought last month
- Compare order frequency or product mix

The history screen has its own **filter** with:

- Date range
- Product (find every order containing X)
- Min/max amount
- Status

Tap an order to open the read-only **Order history detail** view.

## Order detail

Whether you opened it from Pending, History, or Drafts, the order
detail view shows:

### Header
- Order number, date, status
- Client name and address
- Created by / created at
- Direction / sales channel

### Lines
- Each product on its own row: name, quantity, unit, price,
  discount, line total
- Tap a line for full info (promotions applied, comments, etc.)

### Totals
- Subtotal, discounts, VAT, **Total**
- Paid amount and outstanding amount (for partially paid orders)
- Payment method(s) used

### Actions (depending on state)
- **Delivered / Not delivered** toggle
- **Take payment** / **Add return** / **Print**
- **Photos** attached to the order
- **Cancel order** (with reason and supervisor approval)

## Order photos {#photos}

Some workflows require a photo at order time (proof of delivery,
shelf state, signature). The **Order photo manage** screen lets
you:

- Take new photos with the camera
- Pick from gallery
- Attach photos to specific products (not just the order overall)
- Delete photos before saving

After save, photos sync to the office and are attached to the
order record.

💡 Photos are compressed before upload to save data. Originals
are not preserved — capture good ones the first time.

## Pending orders for a specific client

Inside a client's detail screen, the **Orders** tab includes
their pending orders separately. Useful for end-of-month
collections — see at a glance what's still owed.

## Returning a delivered order

If the client refuses an item after delivery, use the **Return**
workflow on the order — see [Returns](./returns.md).

## Common questions

**Q: Can I edit a saved (pending) order?**
Usually no — only specific fields (delivery date, comment) are
editable. Quantities and prices are locked once the order is
saved. Ask your supervisor if you need a change.

**Q: My order isn't showing on the office system.**
You haven't synced yet. Sync first, then check.

**Q: Order says "delivered" but no payment.**
Some workflows split delivery and payment. If the client is on
consignment or pays by transfer later, that's normal. Otherwise
take the payment now via **Add payment** on the order detail.

## Next step

[Payments](./payments.md)
