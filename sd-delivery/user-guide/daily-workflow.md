---
sidebar_position: 3
title: Daily workflow — sync and route
---

# Daily workflow — sync and route

Every day starts the same way: **synchronize, pick your route,
visit your clients, end the day with another sync.** This page
walks through that loop.

## The day at a glance

```mermaid
flowchart TD
    A[Open app] --> B{Logged in?}
    B -- No --> C[Login + pick server]
    B -- Yes --> D[Morning sync]
    C --> D
    D --> E[Pick direction / route]
    E --> F[Review route on Home]
    F --> G[Drive to next client]
    G --> H[Start visit]
    H --> I{What's needed?}
    I -- Order --> J[Create order]
    I -- Payment only --> K[Collect payment]
    I -- Return only --> L[Accept return]
    I -- Nothing --> M[Skip with reason]
    J --> N[End visit]
    K --> N
    L --> N
    M --> N
    N --> O{More clients?}
    O -- Yes --> G
    O -- No --> P[End-of-day sync]
    P --> Q[Done]
    style D fill:#dfd
    style P fill:#dfd
    style H fill:#ffd
    style N fill:#ffd
```

## Morning checklist

Before leaving the office (or before starting the first visit):

- ✅ Phone has at least **50% battery** or a power bank is in the
  vehicle
- ✅ Phone has **mobile data** (or a hotspot) for the day
- ✅ App is **logged in** to the right server
- ✅ **Date and time** on the phone are correct (wrong time
  breaks visit timing)
- ✅ **Bluetooth printer** (if you use one) is charged and paired
- ✅ **Vehicle inventory** matches what the system says you have

## Step 1 — Synchronize

Open the app. On the Home tab, look at the **sync indicator** in
the top-right corner:

- 🟢 Green — data is up to date
- 🟡 Yellow — sync in progress
- 🔴 Red — last sync failed

If it's green and the time stamp is from today, you're already
synced. Otherwise, tap the indicator (or **Home → Synchronize**)
and wait.

What synchronization does:

- **Downloads** today's route, client updates, new products,
  current prices, current stock, current balances
- **Uploads** anything you created since the last sync (orders,
  payments, returns, photos, GPS pings)

⏱ The first sync of the day typically takes **30 seconds to 2
minutes**. After major catalog updates it can take **5–10
minutes**.

⚠️ While sync is running:
- Don't kill the app
- Don't switch off the internet
- Don't let the screen lock for long periods (some phones throttle
  background apps aggressively)

If sync fails: tap **Retry**. If it fails three times in a row,
move to a stronger network and try again. See
[Synchronization troubleshooting](./synchronization.md) if it
keeps failing.

## Step 2 — Pick your route (direction)

After sync, you'll typically be prompted to **choose a direction**
(also called route or zone). The list shows every direction your
account is assigned to.

1. Tap the direction(s) you'll work today
2. Tap **Confirm**

💡 You can pick **multiple directions** by tapping more than one.
The app merges their clients into a single visit list.

💡 If you have a fixed direction every day, your supervisor can
configure the app to skip this prompt and auto-select it.

⚠️ Pick the **wrong direction** and the client list will be wrong.
Double-check before tapping Confirm.

## Step 3 — Review the route

After confirming the direction, the **Home → Route** view shows
today's clients in suggested visit order — usually shortest-path
through the territory.

For each client you'll see:
- 📍 Approximate distance from your current location
- 🏪 Client name and address
- ⏱ Last visit date
- 💰 Outstanding balance (if any)
- 🚦 Status — not started / in progress / completed / skipped

Tap a client to jump to their detail screen and begin a visit.
See [Visit lifecycle](./client-visit.md).

💡 You don't have to follow the suggested order. Visit clients in
whatever order makes sense given traffic, opening hours, and
priority.

## Step 4 — Work through the day

For each client you visit, the pattern is the same:

1. **Start the visit** (mijoz sahifasi → "Start visit"). The app
   records GPS, time, and locks the visit to this client.
2. **Do the work** — create an order, take payment, accept
   returns, drop off equipment, whatever is needed.
3. **End the visit** (or cancel with a reason if there was no
   business to do).

Detailed walkthroughs:
- [Orders](./orders-create.md)
- [Payments](./payments.md)
- [Returns](./returns.md)
- [Equipment](./equipment.md)
- [Tara](./tara.md)

## Step 5 — Optional mid-day sync

If you're online during the day, the app may sync automatically
every few minutes (controlled by **Settings → Auto-sync**). If
auto-sync is off, sync manually at key moments:

- After a large order
- When you finish a difficult visit
- Before lunch break (in case the phone runs out of battery)
- Whenever you re-enter strong network coverage after being offline

💡 More frequent syncs = less data lost if something breaks. The
trade-off is mobile-data usage.

## Step 6 — End-of-day sync

When the last visit is done:

1. Make sure every visit on the route is either **completed** or
   **explicitly skipped with a reason**
2. Open **Home → Synchronize**
3. Wait for the green "all up to date" indicator
4. Check **Total** or **Daily** stats to confirm your day's
   numbers match what you remember

⚠️ **Don't go home (or turn off the phone) without a successful
end-of-day sync.** If your phone is lost, broken, or wiped before
the next sync, the day's work is gone.

## When you're truly offline

You can work for the entire day without internet. Everything is
saved locally. But:

- ❌ You can't see today's *new* changes from the office (price
  updates, new clients added today, route reassignments)
- ❌ Stock levels don't update — what you see is yesterday's
  snapshot
- ✅ Orders, payments, returns, visits — all of this is captured
  and uploaded next time you sync

## Next step

[Home screen — daily dashboard](./home-screen.md)
