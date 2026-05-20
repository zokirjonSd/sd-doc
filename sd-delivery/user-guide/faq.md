---
sidebar_position: 23
title: FAQ
---

# Frequently asked questions

## Login & account

### I forgot my password.

Contact your supervisor or the office. The app does not have a
self-service password reset.

### "Server not found" — what now?

1. Check internet (open a web page in your browser)
2. Re-enter the server code, carefully
3. Try a Wi-Fi network if you're on mobile data (or vice versa)
4. Ask the office to confirm the code

### "Invalid username or password"

- Check the username for typos (and accidental spaces)
- Caps Lock?
- After too many failed attempts the account locks — wait or
  contact supervisor

### The app shows a blank screen after login.

1. Force-close the app (recent apps tray, swipe away)
2. Reopen
3. If still blank, clear cache (phone Settings → Apps → SD
   Delivery → Storage → Clear cache — **don't** clear data)

### I want to log in as a different user.

Either:
- Log out fully (Settings → Log out) and log back in with the
  new credentials, or
- On a multi-user device, log out and pick a different saved
  user

## Synchronization

### Sync won't finish.

- Check internet
- Switch networks (mobile ↔ Wi-Fi)
- Force-close the app, reopen, sync again
- Re-sync one category at a time from the Sync screen
- As last resort, log out (after a successful sync!), log in

### Sync is very slow.

- First sync after login can take 5–10 minutes — that's normal
- Major catalog updates also take time
- On slow networks, mid-day sync may take a few minutes too
- If consistently slow, run a network-speed test in the same
  conditions — likely the problem is the carrier

### "Server error" while syncing.

Server-side issue. Wait 5–10 minutes and retry. If it persists
across the day, alert your supervisor.

### My data disappeared after reinstalling.

Unsynced data is lost on reinstall. Synced data re-downloads on
login. This is why **sync before reinstalling** is critical.

## Clients & visits

### A client isn't in my list.

- They might be in another direction — check **Filter →
  Direction**
- They might be **pending approval** (new client) — wait
- They might be **blocked** (debt over limit, admin action)
- Sync and re-check

### "Add order" button is missing for a client.

- Visit not started — tap **Start visit** first
- Client has a debt over the credit limit — collect payment
- Client is blocked — contact supervisor

### "Visit outside client radius"

Your GPS coordinate is too far from the recorded client
coordinate. Either:
- Move closer (you may not actually be at the door)
- Wait for GPS to settle (indoors GPS drifts)
- Start anyway with a reason (logged for supervisor)

### Can I delete a visit I started by mistake?

- If no transactions were created — yes, **Cancel visit**
- If anything was created — no, you can only **End visit** and
  add a reason

## Orders

### "Product not available in stock."

The catalog shows zero stock. You can usually still order — it
will be flagged for back-order. If you need real-time stock,
sync first.

### Quantity won't accept decimals.

Some product units are integer-only (pieces). Switch the unit
toggle if the product supports both pieces and kg.

### I lost a half-built order when the app closed.

It should be in **Drafts**. If not, the order was discarded
before save — this rarely happens unless the OS killed the app
during a quantity prompt.

### How do I cancel a sent order?

- If not yet synced — open from Drafts/Pending, **Cancel**
- If synced — only your supervisor can cancel from the office

### "Marking codes required" — what's that?

Regulated product. You must scan CIS data matrix codes for each
unit. See [Marking codes](./marking-codes.md).

## Payments

### I entered the wrong amount.

- Not synced — **Cancel** the payment, re-enter
- Synced — request cancellation; supervisor approves

### Client's debt looks wrong after payment.

Sync. The local view may be stale.

### Mixed payment doesn't balance.

The sum of methods must equal the total. Adjust line by line —
the **Confirm** button stays disabled until they match.

### Can I take a payment without an order?

Yes — open the client → **Add payment**. The payment applies to
existing debt.

## Returns

### "Client never bought this product."

You can only return what's been sold. Check the original order
history (Client → Orders tab) to find the actual product.

### Scanner says "Product not found" on return.

- Sync (catalog may be stale)
- The product isn't in this client's purchase history
- Manually search and add

### Return type "Credit" vs "Cash"?

- **Cash** — physically refund money now
- **Card** — refund to the client's card
- **Credit** — apply to next invoice (reduces future debt)
- **Replace** — swap for another product

Pick what the client agrees to.

## Scanner

### Barcode won't recognise.

- Good light (avoid shadows directly on the code)
- Hold the phone steady
- Clean code (not torn, smudged)
- 10–20 cm distance
- Try a different barcode (carton vs. piece)
- Try the manual code-entry option

### "Product not found" after a clean scan.

Catalog doesn't have this barcode. Sync. If still missing, ask
supervisor to add the SKU.

### The scanner is slow on my phone.

Older phones have slow cameras. Light helps a lot — direct
sunlight or LED flash if available.

## Printer

### Printer won't pair.

- Printer in pairing mode (hold power button)
- Bluetooth on (phone)
- Phone within 1–2 m
- No other phone already paired
- Restart printer

### Receipt prints blank.

- Out of paper (load a new roll)
- Wrong-orientation paper (the thermal-sensitive side must face
  the print head — usually the shiny side)
- Battery low — charge

### Print shows garbled characters.

Wrong character set or font setting — restart the printer and
retry. If persistent, request support.

## Location (GPS)

### "Location not available"

- Phone GPS off → Settings → Location → on
- Indoor — go to a window or outdoors
- Permission denied → phone Settings → Apps → SD Delivery →
  Permissions → Location → enable

### GPS keeps drifting.

Normal in cities (urban canyon effect). Wait 30 seconds for it
to settle, or step outside.

### Manager says my GPS shows me at a different place.

- Could be a real drift (urban canyon, indoor)
- Could be **mock-location** apps (don't install GPS-spoofing
  apps — most companies treat these as fraud)
- Could be supervisor-side issue — ask them to recheck

## Equipment

### "Equipment number already exists"

Another piece of equipment in the system has this inventory
number. Either:
- Wrong tag reading — recheck
- Genuine duplicate from old data — ask supervisor

### Can I transfer equipment between clients?

Yes — open equipment → **Transfer** → pick new client → photo.
Some setups require supervisor approval.

## Tasks

### My tasks aren't appearing.

Sync. Tasks come from the server.

### A task is impossible to complete.

Open it → **Reject** → state reason. Supervisor sees and
reassigns or removes.

## Tara (containers)

### Tara count says zero but I see crates.

Either the system never recorded delivering them (sync issue) or
the count is correct and the crates belong to another supplier.
Investigate; if needed, do a manual adjustment with a reason.

## Reports

### KPI shows zeroes.

Sync. KPIs come from the server.

### Akt-sverka doesn't match client's records.

Pending sync, unrecorded transactions, or a real discrepancy.
Investigate line by line; if needed, raise to office.

## App & phone

### The app froze.

Force-close (recent apps), reopen. If it freezes again, restart
the phone. If it still freezes, send logs to support.

### App is slow / laggy.

- Sync the data (large unsynced queue slows the app)
- Free up phone storage (under 1 GB free hurts performance)
- Restart the phone
- Send logs if persistent

### Phone is full.

Clear cache (phone Settings → Apps → SD Delivery → Storage →
Clear cache).

⚠️ **Do not** clear data — that wipes login and unsynced data.

### Battery drains fast.

- Background sync interval too short — increase it
- Always-on location enabled — turn off if not required
- Bluetooth scanning constantly running — pair, then it stops

## Contacting support

If none of the above helps:

- **More → Support** for contact info
- Include: app version (Settings → bottom), phone model, what
  you were doing, the exact error message, ideally a screenshot
- Attach **log files** from Settings → Diagnostics → Send logs

See [Support & help](./support-and-help.md) for the full
support process.
