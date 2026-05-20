---
sidebar_position: 11
title: Returns
---

# Returns

When a client gives back goods — because they're damaged, expired,
or simply unwanted — you record a **return document**. There are
several entry points depending on whether you're returning during
an order, after delivery, or by scanning the products.

## Return flow

```mermaid
flowchart TD
    A[Open client<br/>visit started] --> B[Tap Add return]
    B --> C{Which flow?}
    C -- Scanner --> D[Return by scanner]
    C -- Manual --> E[Return manually]
    D --> F[Pick price type]
    E --> F
    F --> G[Return manage opens]
    G --> H{Scanner mode?}
    H -- Yes --> I[Scan barcode]
    H -- No --> J[Tap + Add product]
    I --> K{Product<br/>found?}
    K -- No --> L[Error: not in<br/>client history]
    L --> I
    K -- Yes --> M[Enter qty + reason]
    J --> M
    M --> N[Add photo<br/>recommended]
    N --> O{More products?}
    O -- Yes --> H
    O -- No --> P[Pick refund type]
    P --> Q[Cash / Card /<br/>Replace / Credit]
    Q --> R[Confirm]
    R --> S[Sync queued]
    S --> T[Office reviews]
    T --> U{Approved?}
    U -- Yes --> V[Confirmed]
    U -- No --> W[Rejected with reason]
    style R fill:#dfd
    style V fill:#dfd
    style W fill:#fdd
```

## Two main return flows

| Flow | When to use |
|---|---|
| **Return order** | Standalone return tied to a client (most common) |
| **Product return scanner** | Quick return by scanning barcodes (new flow, supports refund) |

The Product return scanner is the fastest if the client has the
goods physically in front of you with readable barcodes.

## Flow A — Return order

### Step 1 — Open the return builder

From the client detail screen (with a visit started), tap **Add
return** (or **Return order**, label varies).

The **Return order manage** screen opens with an empty product
list.

### Step 2 — Add products

Tap **➕ Add product**. The catalog opens, scoped to **products
this client has bought before** (so you can only return what they
were sold).

Find the product to return:
- Search
- Categories
- Scanner

For each product:

1. Tap to open the quantity dialog
2. Enter the **quantity being returned**
3. Pick the **reason**:
   - **Defect / damaged** — broken, dented
   - **Expired** — past use-by date
   - **Client doesn't want** — change of mind
   - **Manufacturing defect** — production issue
   - **Other** — custom comment
4. (Optional) **Add a photo** — see "Photo evidence" below
5. Tap **Add**

The product appears in the return list.

### Step 3 — Photo evidence (recommended)

For damaged or expired products, attach a photo so the office
can verify the claim:

1. Tap the **camera icon** on the line
2. Take the photo
3. Save

Multiple photos per line are allowed.

💡 Photos massively reduce dispute time with the warehouse. Take
them when in doubt.

### Step 4 — Confirm and pick a return type

When all products are added, tap **Save** (or **Confirm**) at
the bottom. The summary shows:

- Total quantity returned
- Total amount

Pick how the refund is handled:

| Type | Effect |
|---|---|
| **Cash refund** | You give the client money back, on the spot |
| **Card refund** | Refund to client's card |
| **Replace** | Swap for another product (continue with a normal order) |
| **Credit** | Reduce the client's balance / debt by the return amount |

Confirm. The return is saved locally and queued for sync.

## Flow B — Product return scanner

This is a streamlined flow added recently for the refund workflow.

### When to use

- The client physically hands you the items
- Each item has a readable barcode
- You want a fast, scan-driven flow

### Walkthrough

1. From the order or client menu, tap **Product return scanner**
2. The camera opens (you can also use a physical scanner if the
   phone is in a scanner cradle)
3. Point at each barcode in turn — the product is added to the
   return list with quantity = 1
4. Scanning the same barcode again increments the quantity
5. Tap a line in the list to adjust quantity, reason, or photo

When done:
- Tap **Save** to keep as a draft return
- Tap **Confirm** to finalise

### What if a barcode isn't recognised?

The screen shows **"Product not found"** with two options:

- **Add manually** — opens the product picker
- **Skip** — ignore this scan

This usually means:
- The product was sold by another agent (not in this client's
  history)
- The barcode is for a product you don't carry
- The catalog is out of date — sync and try again

## Saved returns (drafts)

If you back out of a half-built return, it's saved to **Orders →
Returns → Saved** (or **More → Returns → Drafts**).

Resume by tapping. Same as order drafts — local only, sync on
confirm.

## Return history (per client)

Open a client → **Returns** tab (or **Balance → Returns**). Lists
every return for this client:

- Date and amount
- Type (cash, card, replace, credit)
- Status:
  - 🟡 **New** — not yet synced
  - 🟢 **Confirmed** — office accepted
  - 🔴 **Rejected** — office rejected (reason shown)

Tap a return to open the read-only **Return order detail**
screen.

## Saved return detail

If you want to see the contents of a draft return before
resuming, **More → Saved returns → tap** opens a read-only view.
From there you can resume editing or delete.

## Return document detail (post-sync)

After sync, a fully processed return becomes a **Return
document** with an office-assigned number. The detail screen
shows:

- Document number
- Office approver and approval date
- Final refund method and amount
- Linked original order (if any)

## Common errors

| Error | What to do |
|---|---|
| **"Client never bought this product"** | You can't return what wasn't sold to them — confirm with the client and pick a different product |
| **"Quantity exceeds sold quantity"** | They're trying to return more than they bought — check the original invoice |
| **"Reason is required"** | Pick a reason for each returned line |
| **"Refund method not allowed"** | Your role can't issue this refund type — try Credit instead |

## Defect orders vs returns

A **defect order** is a related but separate workflow — used
when a damaged item is found in your truck, not at the client.
See [Defects & exchanges](./defects-exchanges.md).

## Next step

[Tara / containers](./tara.md)
