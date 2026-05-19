---
sidebar_position: 21
title: bill
---

# `bill` feature

Delivery bill / invoice viewer and print. Renders the standardised
slip for handover at the outlet.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Bill detail | `BillDetailRoute` | View + print the bill | Expeditor |
| Bluetooth list | `BluetoothListRoute` | Pick a paired BT printer | Expeditor |

## Folder

```
lib/presentation/features/bill/
├── bloc/
├── pages/
└── widgets/
lib/printer/                  # ESC/POS templates
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `BillRequested(orderId)` | `BillLoading → BillLoaded` | local read |
| `BillPrintRequested` | `BillPrinting → BillPrinted / Failure` | uses chosen printer |
| `BillPdfRequested` | shares a generated PDF | optional flow |

## Domain dependencies

| Usecase | Repository | Purpose |
|---|---|---|
| `GetOrderForBillUseCase` | `OrderRepository` | local |
| `BuildBillEscPosUseCase` | (domain) | pure render |
| `PrintBillUseCase` | `PrinterRepository` | ESC/POS over BT |

## Key flow — print a bill

```mermaid
sequenceDiagram
  participant U as Expeditor
  participant P as BillDetailPage
  participant B as BillBloc
  participant Pr as PrinterRepository
  participant BT as ESC/POS printer
  U->>P: tap Print
  P->>B: BillPrintRequested
  B->>Pr: print(orderEscPos)
  Pr->>BT: send bytes
  alt connected
    BT-->>Pr: ack
    Pr-->>B: Right
    B-->>P: emit BillPrinted
  else error
    Pr-->>B: Left(Failure)
    B-->>P: emit Failure → showErrorSnackBar
  end
```

## Local persistence

No new writes. Optionally caches the last picked printer MAC in
preferences (`printer.lastDevice`).

## See also

- [ESC/POS integration](../integrations/escpos-printers.md)
- [Order feature](./order.md)
- [Settings feature](./settings.md)

## Gotchas

- BT pairing is OS-level. The app can list paired devices but not
  pair on the user's behalf — if the user hasn't paired in OS
  settings, the list is empty.
- ESC/POS code-page mismatches cause garbled Cyrillic. The
  templates pin a code page; do not change without testing on real
  hardware.
- A long-running BT send can hang the UI thread — wrap the print
  call in an isolate or use the plugin's async API.
