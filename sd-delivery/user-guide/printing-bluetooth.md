---
sidebar_position: 19
title: Bluetooth printing
---

# Bluetooth printing

The app can print receipts, invoices, and reports to a portable
Bluetooth thermal printer. This page covers setup and
troubleshooting.

## Supported printers

The app speaks the **ESC/POS** protocol — the most common
language for thermal receipt printers.

Tested / common models:

- Xprinter XP-P200 / P210 / P310
- Bixolon SPP-R200 / R300
- Generic 58 mm and 80 mm ESC/POS printers
- Mobile mini printers branded by various Chinese OEMs

If your printer accepts standard ESC/POS, it should work. Models
that need a special vendor app usually don't.

## First-time setup

### 1. Charge and turn on the printer

Make sure the printer is fully charged. Turn it on and put it
into **pairing / discoverable mode** (usually press and hold the
power button or a dedicated Bluetooth button).

### 2. Open Bluetooth printer settings in the app

**More → Settings → Bluetooth printer**

(Or from any "Print receipt" prompt → **Choose printer**.)

### 3. Search and pair

Tap **Search devices**. After a few seconds, available Bluetooth
devices appear in a list:

- Identify yours by name (often printed on a sticker on the
  printer body)
- Tap to select
- Tap **Pair** or **Connect**

The first connection may require a PIN — usually `0000` or
`1234`.

### 4. Test print

After pairing, tap **Test print**. A small "Hello world" receipt
should print.

If it doesn't:
- Check paper is loaded correctly (often there's a chamber-door
  alignment requirement)
- Check the printer has paper at all
- Restart the printer
- Re-pair from scratch

## Printing receipts

After every payment and every order completion, the app offers
**Print receipt**:

1. The receipt preview appears
2. Tap **Print** to send to the paired printer
3. The printer outputs the receipt

If you want to skip printing, tap **Skip** or **Done**.

### Re-printing later

Open the order detail (from history) → **Print** in the AppBar
menu. Same for payments and revise reports.

## Bill / invoice details

Some setups generate **bill details** (formal invoice for the
client). Open the bill from **Bill detail** screen → **Print**.

The bill includes:
- Company header
- Client info
- Itemised lines
- Subtotal, tax, total
- Signature line

## Bluetooth permission

On Android 12+ the app needs **Bluetooth Connect** and
**Bluetooth Scan** permissions. If you see
**"Check your phone's Bluetooth resolution as Bluetooth
connection is not possible"**:

1. Phone Settings → Apps → SD Delivery → Permissions
2. Enable Bluetooth permissions
3. Restart the app

## Common errors

| Error | What to do |
|---|---|
| **"No device found"** | Printer not in pairing mode, or out of range. Re-enter pairing mode, move closer. |
| **"Could not find MAC address"** | The printer didn't advertise its MAC. Power-cycle the printer, retry. |
| **"Print failed"** | Out of paper, low battery, paired but disconnected. Check paper and battery, re-pair if needed. |
| **"Bluetooth disabled"** | Turn on Bluetooth in your phone's quick settings. |
| **"Pairing failed"** | Wrong PIN, or another phone already paired. Unpair from other phones first. |

## Tips

- 💡 One printer per phone — Bluetooth devices generally can't
  be actively connected to two hosts at once
- 💡 Keep spare paper rolls in the vehicle — running out at a
  client is a regular cause of complaints
- 💡 Charge the printer overnight at depot; in-vehicle 12 V USB
  chargers often charge slowly
- ⚠️ Never pull a partial receipt out by hand — use the
  printer's tear bar, otherwise you can jam the head

## Next step

[Synchronization](./synchronization.md)
