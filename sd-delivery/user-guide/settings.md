---
sidebar_position: 21
title: Settings
---

# Settings

The Settings screen (**More → Settings**) controls how the app
behaves and looks.

## Language

**Application language** — pick Uzbek or Russian. The app
restarts immediately so all labels switch.

💡 The translation files cover the same set of labels for both
languages, so functionality doesn't change — just text.

## Auto-synchronization

Two related toggles:

- **Auto-synchronize** — on / off
- **Interval** — 5, 10, 15, 30 minutes

See [Synchronization](./synchronization.md) for the
trade-offs.

## Location settings

### Always attach locations when adding an order

When **ON**, the app captures your GPS coordinate with every
order. The supervisor uses this to confirm you were at the
client.

Tavsiya: leave **ON**. The few cases where you'd want it off
(working remotely, GPS hardware broken) are rare and
supervisor-approved.

### Always on (location tracking)

Some installations have a **continuous location tracking** mode —
the phone sends a GPS ping every few minutes so the office can
see where you are.

⚠️ This uses battery. If your supervisor doesn't require it,
leave it off.

## Bluetooth printer

Pair, test, and manage your printer. See [Bluetooth
printing](./printing-bluetooth.md).

## Available fields for editing

For some entities (clients, orders), your role may have
**limited editing rights**. The **Available fields for editing**
section tells you which fields you can change and which are
locked.

This is informational — actual permissions are set by the office.

## Time settings

Some companies allow you to adjust:

- **Beginning of day** — what time counts as "today" for visits
  and reports (e.g. 06:00 means a sale at 03:00 still counts as
  yesterday)
- **Change time** — for testing only; should not be used in
  normal operation

⚠️ Don't change time settings without supervisor instruction —
it affects how the office sees your day.

## Administration

**Settings → Administration** is a deeper area for admin / IT
users. Typical contents:

- **Server URL override** — change the API endpoint (almost
  never needed; only after a server migration)
- **Database management** — view local DB info, force recreate
  (destroys local data!)
- **Cache management** — clear image cache, log cache
- **Feature flags** — toggle specific behaviours per device

⚠️ The Administration screen can break the app if used wrong.
Only enter it if specifically guided by IT.

## App version

At the bottom of Settings you'll see:

- **App version** — e.g. `2.7.13`
- **Build number** — internal identifier
- **API version** — server interface version

Quote these to support when reporting issues.

## Log out

Bottom of the Settings screen. **Tap Log out → confirm Yes**.

⚠️ Always sync before logging out — see
[Synchronization](./synchronization.md).

## Settings for the printer setup

A common shortcut: **Settings → Printer settings** — wraps the
Bluetooth printer pairing and test-print into one place.

## Common questions

**Q: I changed language but some labels are still in the old
language.**
Some labels need an app restart. Fully close (recent apps tray →
swipe away) and reopen.

**Q: Auto-sync was on but didn't sync overnight.**
Android may have killed the app for battery savings. Open the
app each morning manually.

**Q: I can't find the print settings.**
On some builds the printer setup lives directly under **Print
receipt** prompts (the first time you try to print). After that
it's reachable from Settings.

## Next step

[Support & help](./support-and-help.md)
