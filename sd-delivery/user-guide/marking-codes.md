---
sidebar_position: 15
title: Marking codes (CIS)
---

# Marking codes (CIS)

Some product categories — tobacco, dairy, water, certain medical
items — must be tracked with **unique identifier codes** under
the CIS (Chestnyy Znak / Honest Mark) regulation in Russia /
Uzbekistan / Kazakhstan.

Every individual pack has its own **data matrix code** (a small
2D barcode). When you deliver a regulated product, you must scan
each pack's code so the regulator can trace the chain of custody.

## Marking flow

```mermaid
flowchart TD
    A[Order contains<br/>regulated product] --> B[Tap Delivered]
    B --> C{All marks<br/>scanned?}
    C -- No --> D[Blocked: marks<br/>required]
    D --> E[Open Scan markings]
    E --> F{Camera or<br/>hardware?}
    F -- Camera --> G[Phone camera scan]
    F -- Hardware --> H[Pull scanner trigger]
    G --> I{Code valid?}
    H --> I
    I -- Duplicate --> J[Reject this scan]
    I -- Wrong SKU --> J
    I -- Already used --> K[Flag counterfeit]
    I -- OK --> L[Increment counter]
    J --> M{Count =<br/>required?}
    L --> M
    M -- No --> F
    M -- Yes --> N[Tap Save]
    N --> O[Order line:<br/>Marked ✓]
    O --> P[Confirm Delivered]
    P --> Q[Sync to regulator]
    K --> R[Stop, contact<br/>supervisor]
    style N fill:#dfd
    style Q fill:#dfd
    style D fill:#fed
    style K fill:#fdd
```

## When you need to scan marking codes

The app prompts you for marking codes when:

- You're **delivering** an order containing a regulated product
- The order has been **set to "Delivered"** status
- The product hasn't been marked yet

If you try to deliver without scanning, the app blocks the change
of status until codes are captured.

You'll see a message like:
**"Change the order status to 'Delivered'. After that, marking
codes will become available to scan."**

## Two ways to scan

| Mode | When |
|---|---|
| **Camera** | Phone-only, slower, free |
| **Scanner** | Hardware scanner attached, fastest, professional |

Both modes lead to the same result.

### Camera mode

1. From the order, tap **Scan markings**
2. The phone camera opens
3. Centre each data matrix in the frame — it captures
   automatically
4. The screen shows a running count of scanned codes vs.
   required quantity
5. When the count matches, tap **Save**

Good camera conditions:
- Bright, even light
- Pack held steady
- Lens clean and focused
- 10–20 cm distance from the code

### Scanner mode (hardware)

If the phone is in a cradle with a 1D/2D scanner:

1. Tap **Scan markings** → **Scanner mode**
2. Pull the scanner trigger over each pack
3. Each beep = a successful scan
4. The on-screen count increments
5. When done, tap **Save**

## The marking-codes screen

Both modes share the **Scanned markings** screen:

- Top: order line being marked (product name, required qty)
- Middle: live count (`scanned / required`)
- List below: every code you've captured, newest at top
- Buttons:
  - **Delete a code** — swipe a line left
  - **Save** — accept all scanned codes
  - **Cancel** — discard scans and return

⚠️ Deleted codes are **gone permanently** — they're not undoable
from the trash.

## Errors during scanning

| Error | Meaning |
|---|---|
| **"Duplicate code"** | You already scanned this code on this order |
| **"Code not recognised"** | Damaged code or wrong type — retry, then use a different pack if needed |
| **"Code belongs to another product"** | You're scanning a pack of a different SKU — check the pack and the order line |
| **"Code already used elsewhere"** | The regulator records show this pack was delivered before — it's a duplicate or counterfeit; flag to supervisor |

## After saving

Once all required codes are scanned and saved:

- The order line shows a green ✅ "Marked"
- You can now confirm **Delivered**

🔄 On sync, the codes are sent to the office and forwarded to
the regulator's system.

## Removing marking codes

If you scanned by mistake (wrong order, etc.):

1. Open the order
2. Tap **Marking codes**
3. Tap **Remove** (or swipe codes to delete)
4. Confirm

⚠️ **"Removed marks cannot be restored."** The codes go back to
"unassigned" — you must re-scan if needed.

## Tips

- 💡 Pre-organise packs before scanning — sorted by SKU is much
  faster
- 💡 Use scanner mode whenever you have hardware available; it's
  4–10× faster than camera
- 💡 Scan in a stable, well-lit area; the truck floor in
  sunlight is great, the back of a dim shop is bad
- ⚠️ Don't leave the marking-codes screen without **Save** —
  scans are not auto-saved on screen exit
- ⚠️ Don't deliver regulated product without scanning — the
  client will refuse it (they can't legally re-sell without the
  chain-of-custody record)

## Next step

[Defects & exchanges](./defects-exchanges.md)
