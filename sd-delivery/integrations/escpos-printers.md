---
sidebar_position: 2
title: ESC/POS printers
---

# ESC/POS thermal printers

Bills and receipts are printed on Bluetooth ESC/POS printers
(typically 58mm or 80mm).

## Packages

| Package | Version | Role |
|---|---|---|
| `esc_pos_utils_plus` | 2.0.4 | Build ESC/POS byte commands |
| `printing` | 5.13.1 | PDF preview/print (laser/inkjet fallback) |
| `pdf` | 3.11.1 | PDF generation |
| `widgets_to_image` | 1.0.0 | Render widgets to image for print |

Plus an in-house BT printing service under
`lib/data/data_source/service/printer/` and ESC/POS templates in
`lib/printer/`.

## Templates

`lib/printer/` holds one Dart file per bill template. Each
template is a function returning a `List<int>` of ESC/POS bytes
(prepared via `Generator` from `esc_pos_utils_plus`).

## Key flow — print a bill

```mermaid
sequenceDiagram
  participant U as Expeditor
  participant P as BillDetailPage
  participant Pr as PrinterService
  participant BT as Paired BT printer
  U->>P: tap Print
  P->>Pr: print(orderEscPos)
  Pr->>BT: bytes
  alt connected
    BT-->>Pr: ack
    Pr-->>P: ok
  else error
    Pr-->>P: error → showErrorSnackBar
  end
```

## Picking a printer

The user selects a paired BT printer via `BluetoothListRoute`. The
last selected MAC is stored in preferences (`printer.lastDevice`).

## Charset / code page

ESC/POS templates pin the code page (typically PC866 / Cyrillic).
Changing this without testing on real hardware causes garbled
output.

## PDF fallback

`printing` and `pdf` provide a PDF preview / print fallback when the
user wants A4 output instead of thermal — used for some reports.

## See also

- [Bill feature](../features/bill.md)
- [Settings feature](../features/settings.md)
- [Platform permissions](../platform/permissions.md)

## Gotchas

- BT pairing must happen in OS settings; the app can only discover
  already-paired devices.
- Long ESC/POS sends can block the platform channel — wrap in an
  isolate where the plugin allows.
- A printer that returns OK at the BT layer but no paper is in the
  tray still looks "success" to the app — surface a "Did it print?"
  confirm dialog after success for tricky workflows.
