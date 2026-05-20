---
sidebar_position: 2
title: App overview — menus and navigation
---

# App overview — menus and navigation

This page maps out the SD Delivery app so you know **where
everything lives** before you start working.

## The four bottom tabs

The bar at the bottom of the screen is the main way you move
around the app. There are four tabs:

| Tab | What you do here |
|---|---|
| **Home** | Daily dashboard, route, sync status |
| **Clients** | Browse and search outlets, view client details |
| **Outlets** | Today's planned visits (a focused subset of Clients) |
| **More** | Everything else — reports, settings, tools |

Some installations show **Total** instead of (or alongside)
**Outlets** — a screen with summary statistics across all your
clients. Your supervisor decides which tabs are enabled.

## Inside the Home tab

The Home tab has its own sections:

- **Daily** — what's planned for today (visits, sales targets)
- **Route** — the order of clients on the map
- **Synchronize** — quick sync status panel
- **Completed** — visits you've already finished today

See [Home screen](./home-screen.md) for a full walkthrough.

## Inside the More menu

The **More** tab is a long list of features that don't fit on the
bottom bar. The exact items depend on your role and the company's
configuration, but you'll usually see:

| Item | Purpose |
|---|---|
| **Settings** | App preferences, language, log out |
| **KPI** | Your performance numbers |
| **Reports** | Sales, products, payment reports |
| **Debtors** | Clients who owe money |
| **Revise (Akt-sverka)** | Reconciliation document with a client |
| **Equipment** | Fridges, displays, other assigned equipment |
| **Tara (Containers)** | Returnable packaging in circulation |
| **Tasks** | Assignments from your supervisor |
| **Expeditor board** | What's currently loaded in your vehicle |
| **Support** | Contact info, log files |
| **QR Code** | Your own QR for ID purposes |

If something on the list above is missing, your role probably
doesn't have it enabled.

## The top bar (AppBar)

Most screens have a small bar at the top with:

- **Back arrow** on the left — return to the previous screen
- **Screen title** in the middle
- **Action icons** on the right — search, filter, sync, scanner,
  add, depending on the screen

Some action icons you'll see often:

| Icon | What it does |
|---|---|
| 🔍 magnifying glass | Open the search field |
| 🎚️ filter sliders | Open the filter panel |
| 🔄 circular arrows | Force synchronization |
| 📷 camera | Scan a barcode or take a photo |
| ➕ plus | Add a new item (client, order, payment…) |
| ⋮ three dots | Extra options menu |

## How to go back

The app's back navigation is consistent:

- The **back arrow** in the top-left takes you one screen back
- The Android system **back gesture** does the same
- On iOS, swipe right from the left edge

⚠️ Never use the **Home** button to "back out" of a half-finished
order or payment — that **doesn't save** what you typed. Use the
back arrow and answer the "Save draft?" prompt if it appears.

## Floating action button (FAB)

On screens where you can create something new, a round **➕
button** floats in the bottom-right corner.

- On **Clients**, it adds a new client
- On **Drafts**, it starts a new order
- On **Payment history**, it adds a payment

If you don't see the FAB, that screen doesn't allow creating new
items directly — you have to start from a different place.

## Pull to refresh

On most list screens (clients, orders, payments, debtors, etc.)
you can **pull down** with your finger to reload the list from
the server. A spinning circle confirms the reload is in progress.

## Loading and empty states

- **Spinning circle** centred on the screen → the app is loading
- **"No data" message with an icon** → the list is empty (for
  example, no debtors today)
- **Red banner with a warning icon** → something went wrong; the
  message describes what to do

## Snackbars and error messages

Short coloured bars appear at the bottom of the screen to confirm
actions or report errors:

- **Green** — success ("Order saved", "Payment recorded")
- **Red** — error ("No internet", "Validation failed")
- **Yellow / orange** — warning ("Outside client radius", "Stock
  is low")

Snackbars disappear after a few seconds. If you missed one, try
the action again or check the screen's main content for details.

## Terminology cheat sheet

| Term in this guide | What it actually is |
|---|---|
| Client / outlet | A shop, restaurant, or other sales point |
| Visit | Your physical or remote stop at a client |
| Order | A list of products the client wants to buy |
| Draft | An order you started but didn't finish |
| Pending | An order that's been saved but not yet delivered |
| Payment | Money received from the client |
| Return | Goods the client gives back to you |
| Tara | Returnable packaging (crates, pallets, bottles) |
| Defect | Damaged or wrong product |
| Exchange | Swap of one product for another |
| Revise (Akt-sverka) | Reconciliation statement |
| KPI | Your performance metrics |
| Sync | Exchanging data between the phone and the server |
| Direction | A geographic / sales territory |
| Route | The list of clients you'll visit in order |
| Marking code | A regulated unique-per-item code (CIS) |

## Next step

[Daily workflow — sync and route](./daily-workflow.md)
