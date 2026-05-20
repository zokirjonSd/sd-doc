---
sidebar_position: 10
title: Payments
---

# Payments

There are two situations where you record a payment:

1. **At order time** — the client pays for the order you just
   built (common for expeditors).
2. **Outside an order** — the client pays down an existing debt
   from previous deliveries.

Both flow through the same **Payment manage** screen.

## Payment flow

```mermaid
flowchart TD
    A[Open client] --> B{Why paying?}
    B -- Order just built --> C[From order:<br/>tap Pay]
    B -- Existing debt --> D[Balance tab:<br/>Add payment]
    C --> E[Payment manage opens]
    D --> E
    E --> F[Pick method:<br/>cash / card / transfer]
    F --> G{Single or<br/>mixed?}
    G -- Single --> H[Enter amount]
    G -- Mixed --> I[Add first method<br/>+ amount]
    I --> J[Tap Add another]
    J --> K[Add next method<br/>+ amount]
    K --> L{Total<br/>matches?}
    L -- No --> K
    L -- Yes --> H
    H --> M{Apply to<br/>specific docs?}
    M -- No FIFO --> N[Confirm]
    M -- Yes --> O[Distribute<br/>per document]
    O --> P{Sum matches<br/>total?}
    P -- No --> O
    P -- Yes --> N
    N --> Q[Print receipt?]
    Q -- Yes --> R[Bluetooth print]
    Q -- No --> S[Done]
    R --> S
    style N fill:#dfd
    style S fill:#dfd
    style L fill:#fed
    style P fill:#fed
```

## Payment methods

Most companies enable several methods, configurable per role:

| Method | Use for |
|---|---|
| **Cash** | Physical money at the door |
| **Card (POS terminal)** | Plastic card via a card reader |
| **Bank transfer** | Wire transfer to company account |
| **QR / mobile payment** | Click, Payme, Apelsin, etc. |
| **Consignment** | Goods given, payment later |
| **Mixed** | Combination of two or more of the above |

The list of methods you see depends on what's enabled for your
company.

## Recording a payment for an existing debt

1. Open the client's detail screen
2. Tap the **Balance** tab to see outstanding documents
3. Tap **Add payment** (or the **➕** floating button)
4. The **Payment manage** screen opens

### Step-by-step in Payment manage

#### a) Pick a method

Tap one of the method buttons at the top. The form below adapts:

- Cash → just amount and optional comment
- Card → amount + transaction reference
- Transfer → amount + bank reference / date

#### b) Enter the amount

Type the **amount the client is paying**. You can pay more than
the oldest debt — the excess auto-applies to the next debt.

#### c) Apply to specific documents (optional)

By default, the payment is applied **first-in-first-out** —
oldest debt gets paid first.

To override, tap **Apply to documents** (or **Distribute
manually**). A list of open documents appears with input boxes;
type how much of the payment goes to each one.

⚠️ The sum across documents **must equal the payment amount**,
otherwise the **Confirm** button stays disabled.

#### d) Add a comment

Optional — useful for "paid via cashier office" or "client only
had small bills".

#### e) Confirm

Tap **Confirm**. The payment is recorded locally and shown in
the client's balance immediately.

🔄 The payment uploads on the next sync.

## Recording a payment with the order (at order time)

When building an order, tap **Pay** instead of **Save** at the
bottom. The same **Payment manage** screen opens, pre-filled with
the order amount.

You can:

- Accept the full amount in one method
- Split across methods (see "Mixed payment" below)
- Reduce the payment amount and leave the rest as debt — the
  order saves as **partially paid**

## Mixed payment (multiple methods)

When a client pays part in cash and part by card (or any
combination):

1. Pick the first method
2. Enter the amount for that method
3. Tap **Add another payment**
4. Pick the second method, enter its amount
5. Repeat until the total equals the order/debt amount
6. Tap **Confirm**

Each method is recorded as a separate payment line, all linked
to the same order/debt.

## Payment history

To review past payments:

- **Per client**: Client detail → **Balance** → **Payments
  history** tab
- **For yourself**: **More → Payments → History**

The history screen lists payments with:

- Client name
- Method icon
- Amount
- Date and time
- Status (synced / pending sync / cancelled)

### Filtering history

The **filter icon** opens a panel:
- Date range
- Client
- Method
- Amount range
- Status

### Tapping a payment

Opens the **Payment history detail** screen, which shows:

- Full payment info
- Which documents it was applied to
- Cancellation option (if it's not yet synced or supervisor
  allows)

## Cancelling a payment

If you entered a payment incorrectly:

### If not yet synced

1. Open the payment from history (or saved list)
2. Tap **Cancel** → enter reason → confirm

The payment disappears from history (or is marked cancelled).

### If already synced

The cancel button asks for a reason and supervisor approval. The
cancellation request syncs to the office, and they finalise the
cancellation.

⚠️ Cancellation **does not** automatically refund cash. That's
handled in person between you, the client, and the cashier.

## Saved payments (drafts)

If you back out of a half-built payment, the app may save it as
a **Saved payment** (similar to order drafts).

Find them in **More → Payments → Saved**. Resume by tapping; the
Payment manage screen reopens.

⚠️ Saved payments are local. They sync only when you confirm.

## Debtors

A separate screen lists clients with outstanding debt: **More →
Debtors** (or **More → Debtors list**).

For each debtor:
- Total debt
- Number of overdue documents
- Days since oldest debt
- Phone number (tap to call)

### Sorting and filtering

- Sort by debt amount, age, or client name
- Filter by direction, age bucket (0–30 days, 30–60, 60+, etc.)

💡 Debt older than 30 days is usually colour-coded **red** — it's
your priority to collect.

### Collecting from the debtor list

Tap a debtor → opens their client detail → tap **Add payment**.
Same workflow as above.

## Consignment

Consignment is goods you've delivered but not been paid for. The
client takes them, sells through, then pays you back.

Tracking:
- **Per client**: Client detail → **Consignment** tab
- For yourself: there's no global "consignment list" — drill in
  per client

When the client pays for consigned goods, record it as a normal
payment. The debt automatically clears from the consignment list.

## Receipts

After every payment you can print a receipt:

- Via Bluetooth printer — see [Printing](./printing-bluetooth.md)
- As a PDF you can share (some setups)

If you don't want a receipt, tap **Skip**.

## Common errors

| Error | What to do |
|---|---|
| **"Amount must equal debt sum"** | Adjust the per-document amounts to match the total |
| **"No open documents"** | Client has no debt — create an order first |
| **"Method not allowed"** | Your role can't accept this method — pick another |
| **"Payment exceeds debt"** | You're paying more than what's owed — confirm prepayment is intended |

## Next step

[Returns](./returns.md)
