---
sidebar_position: 6
title: Adding a new client
---

# Adding a new client

If you find a new outlet on your route that isn't in the system,
you can register it directly from the field. The supervisor will
review it and confirm — until then it appears in your list as
"pending approval".

## When to add a new client

Use this flow when:

- A new shop opened on your territory
- An existing shop wasn't yet onboarded
- A client moved to a new address (some setups treat this as a
  new client; ask your supervisor)

❌ Don't use this flow to:
- Change the address of an already-registered client (use Edit
  instead)
- Add a temporary stop — make it a visit comment, not a permanent
  client

## Step-by-step

### 1. Open the new-client form

From the **Clients** tab, tap the **➕** floating button in the
bottom-right. Select **Add new client** (or **Add point of sale**,
depending on translation).

### 2. Capture the basic info

Required fields:

- **Client name** — what to call the outlet (e.g. "Magazin
  Korzinka, Yunusabad")
- **Address** — street, building, additional landmark
- **Client type** — pick from the dropdown (shop, supermarket,
  restaurant, kiosk, warehouse, etc.)
- **Direction** — which sales territory this client belongs to

Optional but recommended:
- **Contact person** — manager's name
- **Phone** — manager's mobile
- **Working hours** — opening and closing times
- **TIN / tax ID** — for invoicing
- **Notes** — anything unusual (e.g. "ask for back entrance")

### 3. Set the location

This is the **most important** part — the GPS coordinate is what
ties future visits to this outlet.

Two ways:

#### a) Auto from GPS

Stand at the outlet's front door. Tap **Use current location**.
The app reads your phone's GPS and saves the coordinate.

⚠️ Make sure you're **inside or right at the door** before
tapping. A coordinate captured from across the street can make
future visit-radius checks fail.

#### b) Manual pin on map

Tap **Choose on map**. The map opens centred on your current
position. Drag the pin to the exact spot, then **Confirm**.

Use this when you can't physically reach the door (e.g. inside a
mall food court).

### 4. Add a photo (optional but useful)

Tap the **camera icon** to snap a photo of the storefront. This
helps your colleagues recognise the place on future routes.

### 5. Save

Tap **Save**. The app stores the new client locally and queues it
for the next sync.

## What happens after saving

🔄 After sync, the office sees the new client request. A
supervisor reviews:

- ✅ If approved — the client becomes a normal active client and
  you can start placing orders for them
- ❌ If rejected — the client is removed from your list (usually
  with a reason)
- ⏳ While pending — the client appears in your list with a
  "pending approval" badge. You **can** start visits and capture
  orders, but they remain in draft state until approval

💡 Approval usually happens within an hour during office hours.

## Editing your new client

While the client is still pending, you can edit any field — open
the client → tap the **Edit** icon → change → **Save** → sync.

Once approved, edits may be restricted to specific fields (e.g.
contact info yes, address no). Permissions vary by company.

## Common errors

| Error | What to do |
|---|---|
| **"Address is required"** | Fill the address field |
| **"Location not set"** | Use GPS or pick on map before saving |
| **"Direction is required"** | Pick a direction from the dropdown |
| **"GPS accuracy too low"** | Go outdoors, wait for better signal, retry |
| **"Duplicate client"** | A client at this address already exists — search and use the existing one |

## Next step

[Visit lifecycle — starting and ending visits](./client-visit.md)
