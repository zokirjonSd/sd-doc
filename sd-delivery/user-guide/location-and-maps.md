---
sidebar_position: 24
title: Location and maps
---

# Location and maps

The app uses GPS and maps in many places: picking a client's
location, attaching coordinates to a visit, reviewing where you
went today, and showing the route on a map. This page gathers
all of those map / location flows in one place.

## When the app asks for your location

| Where | What it's used for |
|---|---|
| Starting a visit | Confirm you're at the client |
| Creating a new client | Save the outlet's coordinates |
| Saving an order (if "Always attach locations" is on) | Prove the order was taken on site |
| Background GPS pings (if enabled) | Continuous tracking for supervisor |
| End-of-day location summary | Show every visit on a map |

The first time the app needs GPS, you'll see a system permission
dialog. **Tap Allow** (or **While using the app**). Without
location permission the app's main flows are broken.

⚠️ If you see **"Location permission required"** snackbars, your
phone has denied or revoked permission. Open phone Settings →
Apps → SD Delivery → Permissions → Location → enable.

## Picking a location on the map

When you need to set a coordinate manually (new client, edit
client, attach to an order), the **Selected location** screen
opens:

1. The map opens centred on your current position
2. A pin in the middle of the screen marks the chosen spot
3. **Drag the map** — the pin stays centred; the coordinate
   underneath it changes
4. Use **pinch / spread** to zoom
5. Tap the **GPS icon** to recentre on your real position
6. Optional: type into the **address field** at the bottom
   to add a human-readable label
7. Tap **Save** (or **Continue**)

💡 Zoom in close before tapping Save — the closer you zoom, the
more accurate your tap. At full zoom 1 cm on screen ≈ 5 m on
the ground.

## "Select all" vs "Select manual"

Some screens that ask for locations offer two modes:

- **Select all** — automatically captures multiple locations
  (e.g. all visits in a range)
- **Select manual** — you pick specific points one by one

Use **Select all** for batch operations, **Select manual** when
you only want certain entries.

## Manual location list

The **Selected manual locations** screen shows points you've
hand-picked, with options to:

- Add another point (re-opens the map)
- Remove a point (swipe left)
- Confirm and save the full list

Used in flows like "attach photo locations to a report" or
"mark multiple problem spots in a single visit".

## Reviewing your visits on a map

The **Selected visits** location screen renders today's (or a
selected period's) visits as pins on a map:

- 🟢 Green pin — completed visit
- 🟡 Yellow — in progress
- 🔴 Red — skipped with reason
- ⚪ Grey — planned but not yet started

Tap any pin to see:
- Client name
- Visit time and duration
- Outcome (order, payment, skipped reason)

Useful to:
- Confirm your route was followed
- Show supervisor what was covered
- Spot gaps (clients you forgot)

## End-point locations

The **End point locations** screen marks the **last GPS reading**
of the day for each visit — the spot where you tapped "End
visit". Helpful when reviewing whether you actually left the
client or just tapped end remotely.

## GPS quality indicators

Some screens show a small GPS quality badge:

- 🟢 **High accuracy** — < 10 m, good open-sky reading
- 🟡 **Medium accuracy** — 10–50 m, typical urban
- 🔴 **Low accuracy** — > 50 m, indoors / urban canyon
- ⚫ **No fix** — GPS hardware can't get a position

If accuracy is bad, **wait 30 seconds** — fresh GPS chips take
time to lock onto satellites. Going outdoors helps.

## Background location tracking

If your company enabled **always-on** location:

- The phone sends a GPS ping every few minutes
- The office sees your live position on a dashboard
- Battery consumption is higher than normal

To check whether always-on is enabled: **Settings → Location
settings → Always on**.

⚠️ Background location requires extra permissions on Android
("Allow all the time" instead of "Only while using"). The first
time the app needs it, the OS shows a special dialog.

## Map data and offline

The map uses **Yandex Maps**. It works best with internet:

- Map tiles load on demand — driving through new areas without
  internet, the map shows blank squares
- Returning to internet, tiles fill in automatically
- Your **own position** still works offline (GPS is independent
  of network)
- **Saved client pins** still appear offline (they're stored
  locally)

💡 Before going to a poor-signal area, open the map and **scroll
across the region** while online — tiles cache for later offline
use.

## Common errors

| Error | What to do |
|---|---|
| **"Location not available"** | GPS off or denied; check phone settings |
| **"Cannot determine location"** | Try outdoors, wait for GPS lock |
| **"Outside client radius"** | Move closer, wait for GPS, or start anyway with reason |
| **"Map could not load"** | Internet missing; map will refresh when back online |
| **"Mock location detected"** | A GPS-spoofing app is installed — uninstall it; many companies treat this as fraud |

## Tips

- 💡 Always **start a visit before** taking the photo or order —
  the photo's GPS attaches to the open visit, not to nothing
- 💡 Standing in the same spot for 10–15 seconds before tapping
  "Save location" gets a more accurate fix
- ⚠️ Don't install GPS-spoof / fake-location apps. They show up
  in supervisor reports and are usually grounds for dismissal
- ⚠️ Some old phones have weak GPS antennas. If your readings
  are consistently bad, request a replacement

## Related pages

- [Visit lifecycle](./client-visit.md)
- [Adding a new client](./add-new-client.md)
- [Settings — location](./settings.md)
