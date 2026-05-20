---
sidebar_position: 12
title: Tara — returnable containers
---

# Tara — returnable containers

**Tara** (Russian for "container", used across the app) is any
returnable packaging that moves with the product: crates, pallets,
gas cylinders, glass bottles, kegs. The system tracks where each
container is so nothing gets lost.

## Why tara matters

Containers have real cost. Without tracking, a few hundred lost
crates a year adds up to serious money. The app gives you:

- A view of containers **at each client**
- A workflow for **leaving containers** at a client
- A workflow for **picking up containers** from a client
- A history of every container movement

## Where to find tara screens

- **At a client**: Client detail → **Tara** tab (or **Containers**)
- **Today's remaining**: **More → Tara → Remaining** — what's
  still on your truck
- **Returned history**: **More → Tara → Returned history** —
  containers you've collected

## Workflow during a visit

### Leaving containers with goods

When you deliver an order that includes container-bearing
products (e.g. crates of bottles), the app **automatically**
records the containers as left at the client.

You don't have to do anything special at order time — just
deliver and confirm.

### Picking up returned containers

When the client gives back empty containers:

1. Open the client detail
2. Tap **Tara** → **Return tara** (or **Tara return manage**)
3. The list shows containers currently at this client
4. For each type, enter how many are being returned
5. Tap **Save**

The containers move from "at client" back to your truck inventory.

### Manual tara adjustment

Sometimes the recorded count doesn't match reality (containers
moved by other agents, lost, etc.). You can adjust:

1. Tara → **Edit** (if your role allows)
2. Change the count, add a reason
3. Save

⚠️ Manual adjustments are visible to your supervisor. Use them
for genuine corrections, not to hide losses.

## Remaining tara (your truck)

The **Remaining tara** screen shows what's currently on your
vehicle:

- Each container type with quantity
- Where it came from (last loaded date)
- Where it's headed (next planned drop-off)

End of day, this list should be **zero** (or matching the
warehouse expectation). Anything left over needs to go back to
the depot.

## Returned tara history

Lists every container pickup you did, with:

- Date
- Client
- Container type and quantity
- Linked return document (if any)

Tap an entry to see the **Returned tara detail**: photos,
condition note, who confirmed.

The **Returned tara history list** is a longer view, filterable
by date, client, container type.

## "On board" view

Some installations expose **More → Expeditor board** or **On
board**, which is the master view of everything currently loaded
in your vehicle:

- Products with quantities
- Containers with quantities
- Special items (equipment in transit)

See [Direction & route](./direction-route.md#expeditor-board)
for more on the expeditor board.

## Common errors

| Error | What to do |
|---|---|
| **"No containers at this store"** | Nothing to return — the client has none on record |
| **"Quantity exceeds at-client count"** | The system thinks the client has fewer than you're trying to return — talk to your supervisor; you may need a manual adjustment |
| **"Truck inventory mismatch"** | Your truck count and the warehouse count disagree — reconcile at depot |

## Tips

- 💡 Always look at the remaining-tara count **before** leaving a
  visit — easy to forget pickups
- 💡 Photograph damaged containers so depot accepts them
- ⚠️ Don't load returned containers onto another agent's truck
  without going through a transfer document — they'll appear as
  lost from yours

## Next step

[Equipment](./equipment.md)
