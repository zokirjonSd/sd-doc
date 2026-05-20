---
sidebar_position: 17
title: Direction, route, expeditor board
---

# Direction, route, expeditor board

This page covers the **planning layer**: how you choose what
direction you're working, how the route gets built, and what's
actually loaded on your vehicle.

## Direction (territory)

A **direction** is a sales territory — a group of clients in a
geographic area, or a logical group like "supermarkets" or "horeca".

Your account can be assigned to one or many directions. At start
of day you pick which to work (see [Daily
workflow](./daily-workflow.md)).

### Why directions exist

- Splits workload between agents
- Keeps related clients (geographic neighbours, similar type)
  together
- Routes optimisation works inside a direction

## Creating a route

For most teams, the route is pre-planned by the office and you
just follow it. But for ad-hoc days (special promo runs, new
agent, replacement coverage), you can build your own.

### Create route screen

**More → Create route** (or **Home → Route → Create**)

The **Create route** (Marshrut yarating) screen lets you:

1. Pick a direction
2. Pick a date
3. Pick clients from the available list
4. Re-order them by dragging (the order is your visit order)
5. Save

The saved route becomes today's plan and shows up under **Home →
Route**.

### Editing the suggested order

Even with a pre-planned route, you can re-order on the fly:

1. Open **Home → Route**
2. Long-press a client to lift it
3. Drag up or down
4. Release to drop in the new position

💡 Re-ordering does **not** delete clients from the route — it
just changes the suggested visit sequence.

## Expeditor board {#expeditor-board}

The **Expeditor board** (Yetkazuvchi yukxonasi — "Carrier's
cargo area") is the master inventory of what's currently on your
vehicle.

Find it: **More → Expeditor board**.

### What it shows

| Section | Contents |
|---|---|
| **Products** | Every product loaded, by quantity and pack size |
| **Tara** | Containers in the vehicle (empty and full) |
| **Equipment in transit** | Any equipment being moved between clients or to depot |
| **Pending orders** | Orders you're carrying that haven't been delivered yet |

### Reconciling at depot

End of day, the expeditor board count should match what physically
remains in your vehicle. If it doesn't:

- Re-count carefully
- Check for missed entries (a return you forgot to record, a
  delivery you didn't mark)
- Speak to your supervisor — there may be a real loss or a
  recording error

⚠️ Expeditor board mismatches eventually become **shrinkage**
(unaccounted-for product) which depots take seriously.

## Board filter

The expeditor board can get long. Use the **filter icon** to
narrow by:

- Category (drinks, snacks, etc.)
- Pack size
- Pending vs. free stock
- Tara only / products only

## Board detail

Tap an item in the board to see:

- Loaded date and quantity
- Pending allocations (how much is reserved for which client)
- Available quantity (loaded − pending)

Useful when a client wants more than you have — check available
before promising.

## Multi-direction days

If you picked multiple directions at start of day, your route
shows all clients from all picked directions merged together.

💡 The map view often makes more sense than the list view when
you have a wide multi-direction day — you can see clusters and
choose a smart order.

## End-of-route cleanup

When the route is complete:

1. ✅ Every client either visited or explicitly skipped
2. ✅ Expeditor board down to zero (or matches depot
   expectation)
3. ✅ Tara on truck matches pickup record
4. ✅ Sync done

Only then is the day truly "closed".

## Common questions

**Q: I picked the wrong direction this morning. Can I change?**
Yes — go to **Home → Synchronize → Re-select direction** (label
varies). Note: any visits already started carry over.

**Q: A client on my route isn't showing.**
They may be unassigned from your direction today, or marked
inactive. Pull-to-refresh the route. If still missing, sync. If
still missing, ask your supervisor.

**Q: Expeditor board shows products I don't have on the truck.**
Sync first. If after sync they still show, contact depot — there
was probably a goods-receipt that wasn't reversed.

## Next step

[Reports & KPI](./reports-kpi.md)
