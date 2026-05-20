---
sidebar_position: 7
title: Visit lifecycle
---

# Visit lifecycle

## Visit state machine

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> InProgress: Start visit<br/>(GPS check)
    NotStarted --> InProgress: Start anyway<br/>(out of radius)
    InProgress --> InProgress: Add order /<br/>payment / return
    InProgress --> Completed: End visit<br/>(transaction done)
    InProgress --> Skipped: End visit<br/>(with reason)
    InProgress --> NotStarted: Cancel visit<br/>(no transactions)
    Completed --> [*]
    Skipped --> [*]
    note right of InProgress
      Only ONE visit
      can be in progress
      at a time
    end note
```

## What a visit is

A **visit** is the record of you being at (or working with) a
specific client. Every order, payment, return, or note happens
**inside** a visit. This page explains how to start, work in, and
end a visit cleanly.

## Why visits matter

The supervisor uses visits to know:

- Where you actually went today
- How long you stayed
- What you accomplished at each stop
- Which clients you skipped and why

The phone uses visits to:

- Lock the next order/payment/return to the right client
- Capture GPS to prove you were on site
- Generate accurate daily statistics

❌ Creating orders or payments **without** an open visit is not
allowed (or is heavily restricted) — start a visit first.

## Starting a visit

1. Open the client (from Home → Route, Clients tab, or map)
2. Scroll to the bottom of the client detail screen
3. Tap **Start visit**
4. The app reads your GPS and starts a visit timer

That's it. You'll now see action buttons enabled — **Add order**,
**Add payment**, **Add return**, **Akt-sverka**, etc.

### Visit radius check

When you tap Start visit, the app checks how far you are from the
client's saved GPS location.

- **Inside the allowed radius** (usually 100–300 m, set by
  supervisor) → visit starts silently
- **Outside the radius** → a warning dialog appears

The warning dialog typically gives you three choices:

- **Cancel** — abort the visit
- **Retry** — wait for GPS to settle, try again
- **Start anyway** — proceed with a reason (e.g. "client moved
  shop two doors down", "GPS unreliable inside mall")

⚠️ "Start anyway" is logged in the supervisor dashboard. Use it
for genuine reasons, not as a habit.

⚠️ If GPS is **completely unavailable** (no signal indoors), the
visit can still start — the missing coordinate will be filled in
later from the next available reading.

## During the visit

While a visit is open, all the standard actions are available:

| Action | Page |
|---|---|
| Create an order | [Creating orders](./orders-create.md) |
| Take payment | [Payments](./payments.md) |
| Accept a return | [Returns](./returns.md) |
| Mark a defect | [Defects](./defects-exchanges.md) |
| Hand over / pick up tara | [Tara](./tara.md) |
| Check / report equipment | [Equipment](./equipment.md) |
| Generate an akt-sverka | [Reports](./reports-kpi.md#revise) |
| Add a comment / photo | Tap the comment / camera icon |

You can have **only one visit open at a time**. If you try to
start a visit at a second client while another is still open,
the app will warn you and offer to **End the previous visit
first**.

## Adding photos and comments during a visit

The client detail screen has a **camera** icon and a **comment**
icon. Use them whenever something is worth recording — display
gone wrong, competitor activity, broken equipment, anything.

Photos and comments are linked to this specific visit and visible
to the supervisor after sync.

## Ending a visit

When the work is done:

1. Return to the client detail screen
2. Tap **End visit**

What happens next depends on what you did during the visit:

### Productive visit (order, payment, return, etc.)

The visit ends with status **Completed**. The order/payment/return
you created is attached.

You'll be returned to the route list, with this client now shown
as 🟢 visited.

### Unproductive visit (no transaction)

The app asks you to pick a **reason for visiting without an
order**:

- **Client not available** — manager wasn't there
- **Closed** — outlet was shut
- **No interest today** — manager didn't want to order
- **No time** — asked you to come back later
- **Out of stock at depot** — couldn't sell anything you had
- **Custom reason** — type your own

Then tap **Confirm**. The visit ends with the reason recorded.

## Cancelling a visit

If you started a visit by mistake (wrong client, etc.) and
haven't done any transactions, tap **Cancel visit** on the client
screen. The visit record is removed.

❌ You **cannot** cancel a visit that has an order, payment, or
return attached. You can only **End** it.

## Continuing a visit

If you leave a visit open and switch screens (e.g. to look
something up on Home), it stays open. Return to the client and
keep working.

If you **kill the app** with an open visit, the visit is still
recorded as in-progress next time you open the app. You'll see a
banner offering to **Continue visit** or **End visit**.

## End-of-day cleanup

At end of day, check:

- ✅ No visits stuck in "in progress"
- ✅ Every planned client is either **completed** or **explicitly
  skipped with a reason**

Visits left as "in progress" overnight are bad data — supervisors
will ask about them.

## Next step

[Creating orders](./orders-create.md)
