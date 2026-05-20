---
sidebar_position: 0
title: User Guide
---

# SD Delivery — User Guide

This section is written for **end users** — expeditors, sales agents,
drivers, and warehouse staff — who use the SD Delivery mobile app
every day. There is no code, no architecture, no developer jargon
here. Just step-by-step instructions for everything the app can do.

## How the whole app fits together

```mermaid
flowchart LR
    subgraph Login
        L1[Server code] --> L2[Username + password]
    end
    subgraph Daily
        D1[Morning sync] --> D2[Pick direction]
        D2 --> D3[Route on Home]
    end
    subgraph Visit
        V1[Start visit] --> V2{Action}
        V2 --> V3[Order]
        V2 --> V4[Payment]
        V2 --> V5[Return]
        V2 --> V6[Tara / equipment]
        V3 --> V7[End visit]
        V4 --> V7
        V5 --> V7
        V6 --> V7
    end
    subgraph Wrap
        W1[End-of-day sync]
        W2[Reports / KPI]
    end
    Login --> Daily
    Daily --> Visit
    Visit -. next client .-> Visit
    Visit --> Wrap
    style Login fill:#eef
    style Daily fill:#efe
    style Visit fill:#ffe
    style Wrap fill:#fee
```

## Who this is for

- **Expeditors** delivering goods to outlets
- **Sales agents** taking orders from clients
- **Drivers** following routes and managing pallets
- **Warehouse staff** reviewing returns and equipment
- **New employees** running the app for the first time
- **Supervisors** who want to understand what their team sees

## Where to start

If this is your **first time** opening the app, read these in order:

1. [Getting started — first login](./getting-started.md)
2. [App overview — menus and navigation](./app-overview.md)
3. [Daily workflow — sync and route](./daily-workflow.md)

For day-to-day work:

| Topic | Use when |
|---|---|
| [Home screen](./home-screen.md) | Understanding the dashboard |
| [Clients](./clients.md) | Finding and reviewing outlets |
| [Adding a new client](./add-new-client.md) | Registering a new outlet on the route |
| [Visit lifecycle](./client-visit.md) | Starting and ending a visit |
| [Creating orders](./orders-create.md) | Taking an order from a client |
| [Drafts, pending, history](./orders-pending-draft.md) | Resuming or reviewing orders |
| [Payments](./payments.md) | Collecting cash, card, transfer |
| [Returns](./returns.md) | Refunds and product returns |

Less-frequent operations:

| Topic | Use when |
|---|---|
| [Containers / tara](./tara.md) | Tracking returnable packaging |
| [Equipment](./equipment.md) | Managing fridges, displays, etc. |
| [Tasks](./tasks.md) | Assigned tasks from supervisor |
| [Marking codes (CIS)](./marking-codes.md) | Scanning regulated product marks |
| [Defects & exchanges](./defects-exchanges.md) | Damaged or wrong product workflows |
| [Routes & directions](./direction-route.md) | Building your own route, expeditor board |
| [Reports & KPI](./reports-kpi.md) | Daily / period reports |
| [Bluetooth printing](./printing-bluetooth.md) | Setting up and using a printer |

Reference & troubleshooting:

| Topic | Use when |
|---|---|
| [Synchronization](./synchronization.md) | Understanding sync, why it matters |
| [Settings](./settings.md) | Language, preferences, administration |
| [Support & help](./support-and-help.md) | Logs, QR code, weblinks, contact |
| [FAQ](./faq.md) | Common problems and fixes |

## Conventions used in this guide

| Symbol | Meaning |
|---|---|
| **Bold** | A button, menu item, or screen name |
| `Field` | An input field where you type |
| ⚠️ | A warning — get this wrong and something breaks |
| 💡 | A tip — speeds you up or makes life easier |
| ❌ | Don't do this |
| 🔄 | Requires synchronization to take effect |

## A note about offline mode

The app is **offline-first**. You can work without internet for
hours — everything you create is stored on the phone and uploaded
the next time you sync. But **sync is required at least once at
the start and once at the end of each day**, otherwise data can
be lost if the app is uninstalled or the phone breaks.

See [Synchronization](./synchronization.md) for the full
explanation.

## A note about languages

The app ships with **Uzbek** and **Russian** translations. You can
switch in **Settings → Application language**. This guide is in
**English**, but the in-app button labels referenced here
correspond to the Uzbek/Russian labels you'll actually see on the
screen.
