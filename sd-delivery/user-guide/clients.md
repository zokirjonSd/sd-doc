---
sidebar_position: 5
title: Clients — browsing and detail
---

# Clients — browsing and detail

The **Clients** tab (bottom navigation) is where you find every
outlet you can work with — not just today's route, but the whole
client base assigned to you.

## Three ways to view clients

At the top of the Clients screen there are three view modes:

| Mode | Shows |
|---|---|
| **List** | Single-column scrolling list (default) |
| **Map** | Pins on a map, you tap to open |
| **Filter** | The list filtered by criteria you choose |

Tap the matching icon at the top to switch modes.

### List view

The list shows clients sorted by **distance from your current
location**, closest first. Each row has:

- 🏪 Client name
- 📍 Address
- ⏱ Last visit date
- 💰 Debt amount (red badge if overdue)
- 🚦 Status badge (planned today, completed today, skipped, etc.)

### Map view

Each client is a coloured pin:

- 🟢 Green — visited today
- 🟡 Yellow — planned for today, not yet visited
- 🔵 Blue — not on today's route but exists in your client base
- 🔴 Red — has overdue debt

Tap a pin to see the client name, then tap again to open the full
detail screen.

💡 Pinch to zoom, two-finger drag to pan. The blue dot is your
current position.

💡 Tap the **GPS icon** to centre the map on your location.

### Filter view

The **Filter** icon (sliders) opens a panel with filter options:

- **Direction** — show only clients in selected directions
- **Client type** — store, restaurant, warehouse, kiosk…
- **Has debt** — clients with money owing
- **Today's visits only** — narrow to the route
- **Visit status** — planned, in progress, done, skipped
- **Sales rank** — top by sales

Apply the filter and the list updates. Tap **Reset** to clear it.

## Searching for a client

At the top of the list there's a search field. Type any part of
the name or client code — the list filters in real time.

💡 You don't need the full name. Typing `Korz` will match
`Korzinka`, `Korzina Plus`, etc.

💡 You can also search by client code (the internal ID) if you
know it.

## Opening a client's detail screen

Tap any client row (or map pin) to open their **detail screen**.
The detail screen is organised into tabs:

### Info tab

- Client name and code
- Full address
- Contact name and phone
- Client type / category
- Working hours
- Map snippet of their location
- Photos taken at this outlet (if any)

You can edit some fields (depending on permissions): tap the
**Edit** icon, change the value, tap **Save**. 🔄 Sync afterwards
to push the change to the office.

### Balance tab

Shows the client's financial status:

- **Current debt** — what they owe right now
- **Consignment** — goods on consignment (delivered, not yet paid)
- **Credit limit** — maximum debt allowed
- **Available credit** — how much more they can take on credit
- **Period-beginning balance** — what they owed at the start of
  the current accounting period

There are sub-tabs:

- **All documents** — every invoice and payment, oldest first
- **Open documents** — only the unpaid invoices
- **Detail** — one document at a time with line-by-line history

See also [Payments](./payments.md) for how payments are applied
to debts.

### Orders tab

Shows every order ever placed by this client:

- Sortable by date, amount, status
- Filterable (top-right filter icon)
- Tap an order to open it

See [Order detail](./orders-pending-draft.md#order-detail)
for what's inside an order.

### Consignment tab

Goods sitting at the client on consignment — delivered but not
yet paid for. When the client sells through them, they pay you
back and the consignment is reduced.

For each consigned item:
- Product name and unit
- Quantity at client
- Date delivered
- Price

### Top products tab

The list of products this client buys most frequently, ranked by
quantity or revenue. Useful for upselling — see what they bought
last time and offer reorder.

### Directions

Some clients are tagged with one or more sales directions.
**Client directions** shows that tagging — useful when working
multiple routes through the same area.

## What you can do from the client screen

Action buttons (usually at the bottom or in the AppBar):

| Button | What it does |
|---|---|
| **Start visit** | Begin the visit (see next page) |
| **End visit** | End it with or without a transaction |
| **Add order** | Open the order builder |
| **Add payment** | Open the payment builder |
| **Add return** | Open the return builder |
| **Akt-sverka** | Generate a reconciliation document |

Which buttons appear depends on your role and the visit state.

## Adding a new client from the field

If you discover a new outlet not yet in the system, tap the
**➕** button on the Clients screen → **Add new client**. See
the dedicated page: [Adding a new client](./add-new-client.md).

## Next step

[Adding a new client](./add-new-client.md)
