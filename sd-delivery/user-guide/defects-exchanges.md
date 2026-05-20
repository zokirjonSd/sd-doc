---
sidebar_position: 16
title: Defects & exchanges
---

# Defects & exchanges

Two related workflows for handling problem products: **defects**
(damaged or wrong product) and **exchanges** (swap one product
for another).

## Defects

A **defect** record marks a product as unsellable. The reason
can be:

- Damaged in transit
- Damaged at client
- Expired
- Wrong product shipped
- Manufacturing fault

Defects are tracked separately from returns because the
warehouse / accounting flow is different — defects often go to
write-off, not back to stock.

### Creating a defect record

From the client detail (or from an order):

1. Tap **Defect** (or **Add defect**)
2. The **Defect manage** screen opens
3. Add the affected products (search, category, or scanner)
4. For each line:
   - Quantity
   - **Defect type** — pick from list (damaged, expired, wrong,
     etc.)
   - **Action** — fix at depot / write off / return to supplier
   - Photo (mandatory for write-off in most setups)
   - Comment
5. **Save**

### Defect types

| Type | Meaning |
|---|---|
| **Defect (damaged)** | Physical damage — dent, leak, broken seal |
| **Expired** | Past use-by date |
| **Manufacturing defect** | Faulty product from the manufacturer |
| **Wrong delivery** | Shipped a different SKU than ordered |
| **Defect fix** | Marking that a previously reported defect has been resolved |
| **Defect replace** | Marking that a defect was swapped for a good unit |
| **Order defect** | Defect tied to a specific order line |

### Defect detail

Opens read-only view of a saved defect:

- Date, status, reporter
- All lines with reasons and photos
- Office response (accepted / rejected with comment)

## Exchanges

An **exchange** is a swap: client returns product A, takes
product B in its place. Used when:

- Product expired and client wants a fresh one
- Wrong SKU was delivered and you have the right one in truck
- Client changed mind about a flavour / variant

### Creating an exchange

1. From the client detail → **Exchange** → **New exchange**
2. The **Exchange detail** form opens
3. Fill in:
   - **Trade direction** — sales territory this exchange belongs
     to
   - **Price type** — pricing tier
   - **Comment** — reason for exchange
   - **Shipment date** — when the swap happens
   - **Old products** — what's coming back (with qty)
   - **New products** — what's going out (with qty)
4. Confirm balance:
   - If the new total > old total → client pays the difference
   - If old total > new total → you refund the difference
   - If equal → no money changes hands
5. **Save**

### Editing an exchange

Use **Edit exchange** to change quantities or reasons before
sync. After sync, edits may be locked.

### Viewing an exchange

**View exchange** opens the read-only detail.

### Restrictions

If your role doesn't allow exchanges, you'll see:
**"You cannot create an exchange because you don't have
permission."**

In that case, contact your supervisor to do it from the office.

## Defect & exchange reports

Two helpful summaries:

- **Defect report** (also called "Return report") — totals of
  what was reported as defective in a period
- **Sum of defects** — currency total
- **Total defects** — count

Find them under **More → Reports → Defects** (label varies).

## Common errors

| Error | What to do |
|---|---|
| **"You have no defect orders and exchanges"** | List is empty — no issues to report. Good news. |
| **"Cannot create exchange (no permission)"** | Ask supervisor or use a return instead |
| **"Old total ≠ new total + money"** | Adjust quantities or the cash difference until they balance |

## Tips

- 💡 Photo everything that's broken — defect claims without
  photos are usually rejected by accounting
- 💡 Use **defect** for unsellable; use **return** for sellable
  but unwanted; use **exchange** when there's a direct swap
- ⚠️ Don't dispose of defect goods at the client — bring them
  back so depot can verify and process

## Next step

[Direction & route](./direction-route.md)
