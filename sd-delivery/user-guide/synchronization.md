---
sidebar_position: 20
title: Synchronization
---

# Synchronization

Synchronization (**sync**) is how the app exchanges data with the
company server. It's the single most important operation in the
app — if sync fails, you're working blind, and if it never runs
your data can be lost.

This page explains what sync does, when it happens, and how to
troubleshoot when it fails.

## Sync flow

```mermaid
flowchart LR
    subgraph Phone
        A[Local DB]
        B[Pending queue:<br/>orders, payments,<br/>returns, photos,<br/>GPS pings]
    end
    subgraph Server
        C[Master DB]
        D[Today's route<br/>+ updates]
    end
    B -- Upload --> C
    D -- Download --> A
    A -. used by app .-> E[App screens]
    style B fill:#ffd
    style D fill:#dfd
```

## Sync decision tree

```mermaid
flowchart TD
    A[Tap Sync] --> B{Internet?}
    B -- No --> C[Show error<br/>retry later]
    B -- Yes --> D[Upload pending]
    D --> E{Upload<br/>ok?}
    E -- No --> F[Show category error<br/>tap Retry]
    F --> D
    E -- Yes --> G[Download deltas]
    G --> H{Download<br/>ok?}
    H -- No --> I[Show partial sync<br/>warning]
    H -- Yes --> J[Green indicator]
    I --> K[Retry that category]
    K --> G
    style J fill:#dfd
    style C fill:#fdd
    style F fill:#fed
    style I fill:#fed
```

## What sync does

Sync is **two-way**:

| Direction | What flows |
|---|---|
| **Server → Phone** (download) | New clients, route changes, price updates, product additions, supervisor's notes, task assignments, balance updates |
| **Phone → Server** (upload) | Visits, orders, payments, returns, photos, GPS pings, equipment reports, new clients you added |

Both happen in one sync run. The app decides what's changed and
exchanges just the deltas — usually fast, even with thousands of
records.

## When sync runs

Three ways:

### 1. Manual sync

You tap the sync icon (top-right of Home, or **Home →
Synchronize**, or **Settings → Sync now**). Use this whenever
you want to be sure you're up to date.

### 2. Auto-sync (background)

If you enable **Settings → Auto-synchronize**, the app
synchronises **every N minutes** (you pick the interval) **or
after every recorded event** (every order, payment, etc.).

Trade-offs:
- ✅ More frequent = less data lost on failure
- ❌ More frequent = more mobile data used, more battery drain

A sensible default is **every 15 minutes** plus manual at start
and end of day.

### 3. Event-driven sync

Even with auto-sync off, the app **always** tries to sync when:

- You finish a large order (over a threshold)
- You take a payment
- You start the app after being closed

This is a safety net — small bursts of activity get uploaded
quickly so they're not lost.

## The sync screen

Open **Home → Synchronize** (or the dedicated **Synchronize
page**) to see:

- **Per-category status**: Clients, Products, Prices, Orders,
  Payments, Returns, Tasks…
- For each: **last sync time** and a **refresh icon** that
  re-syncs just that category
- A **Sync all** button at top or bottom

Useful when one category is misbehaving — you can re-sync just
that one without going through everything.

## Sync indicators across the app

The little circular icon you see in the top-right of most
screens shows the global sync status:

- 🟢 **Green** — last sync succeeded recently
- 🟡 **Yellow** — sync in progress
- 🔴 **Red** — last sync failed
- ⚪ **Grey** — sync has never run on this device (right after
  login)

Tap the icon to open the sync screen.

## How long does sync take?

| Situation | Typical time |
|---|---|
| Empty initial sync after login | 3–10 minutes |
| Routine mid-day sync (5–10 events queued) | 5–30 seconds |
| End-of-day sync (50+ events) | 30 s – 2 min |
| After 3+ days offline | 2–5 minutes |
| With major catalog update (new prices for thousands of SKUs) | 5–15 minutes |

If sync is much slower than these ranges, network is the usual
cause.

## Troubleshooting failed sync

### Symptom: "Sync failed" red banner

1. Check **internet** — open a web browser, load a site
2. Check the **sync screen** — which category failed?
3. Tap **Retry** on that category
4. If retry succeeds, you're done
5. If retry fails the same way, **switch networks** (mobile data
   ↔ Wi-Fi) and retry

### Symptom: Sync hangs forever

1. **Force-close** the app from the recent-apps tray
2. Reopen it
3. Try sync again
4. If it hangs again, **switch networks**
5. If still hanging, see "Last resort" below

### Symptom: Sync succeeds but data is missing

1. Pull-to-refresh on the relevant list (Clients, Orders, etc.)
2. Open the **Sync screen** and look at category-level status —
   one category may have failed silently
3. Re-sync that specific category
4. If still missing, the office may not have approved / pushed
   the data yet — wait an hour and retry

### Symptom: "Authorization expired" / 401 error

Your token expired (rare). Log out, log back in. Your local data
is preserved.

### Last resort

If nothing works:

1. ⚠️ Make sure all unsynced data is documented in some form
   (handwritten note, message to office) — this step protects
   you if the next steps lose data
2. Go to **Settings → Diagnostics → Send log files** (see
   [Support](./support-and-help.md))
3. Contact technical support with the timestamp and log file

Only after support's confirmation: reinstall the app. **Reinstall
wipes unsynced local data**.

## What gets lost if you don't sync

If your phone is destroyed, wiped, or the app uninstalled
**before** a successful sync, this data is lost:

- ❌ All visits not yet uploaded
- ❌ All orders not yet uploaded (drafts AND saved)
- ❌ All payments not yet uploaded
- ❌ All returns not yet uploaded
- ❌ All photos not yet uploaded
- ❌ All new clients not yet uploaded
- ❌ All equipment reports not yet uploaded

This is the **main reason** to sync at end of day, even on
slow networks — take the 5 minutes.

## What stays safe (server-side)

These live on the server and re-download after re-install + login:

- ✅ The product catalog
- ✅ Your client list
- ✅ Historical orders and payments
- ✅ Client balances

So a phone reset is annoying but recoverable for **historical**
data. What's not recoverable is **what you did since the last
sync**.

## Best practices

- Sync **first thing** in the morning, after login
- Sync **after** every cluster of activity (a heavy visit, an
  unusual return)
- Sync **last thing** before going home
- Don't change SIM cards or wipe the phone with unsynced data
- If working in a poor-network area, **sync when you pass
  through good signal** rather than waiting until day's end

## Next step

[Settings](./settings.md)
