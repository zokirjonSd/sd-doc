---
sidebar_position: 5
title: Scanner / CIS (marking codes)
---

# Scanner / CIS (marking codes)

CIS = "Code Identification System" (UZ honest-sign-style tracking).
Each unit of certain goods carries a marking code that must be
scanned and validated when delivered or returned.

## Packages

| Package | Version | Role |
|---|---|---|
| `mobile_scanner` | 7.0.1 | Camera scan (QR / DataMatrix / barcode) |
| `audioplayers` | 6.5.1 | Beep on success |

External hardware scanners (BT or USB) feed keystrokes into a
text-field-backed page; see the `MarkingCodesManageByScannerRoute`.

## Where used

- `MarkingCodesManageByCameraRoute` — phone camera CIS scan
- `MarkingCodesManageByScannerRoute` — external scanner CIS
- Return / refund flow (current `scanner_for_refund` branch)

## Key flow — validate a CIS code

```mermaid
sequenceDiagram
  participant U as Agent
  participant Scan as Scanner page
  participant B as MarkingBloc
  participant UC as ValidateMarkingUseCase
  participant API as api3
  U->>Scan: scan code
  Scan->>B: MarkingCodeScanned(raw)
  B->>UC: validate(raw)
  UC->>API: POST /marking/validate
  alt valid
    API-->>UC: { product, qty }
    B-->>Scan: success → beep
  else invalid
    B-->>Scan: reason → red banner, allow retry
  end
```

## Local persistence

Scanned codes are buffered in memory until accepted; on accept they
are bound to an order line or return line.

## See also

- [QR code feature](../features/qrcode.md)
- [Order feature](../features/order.md)
- [Return / refund flow](../features/order.md#key-screens) — see
  `ReturnOrderProductsManageRoute`
- [Platform permissions](../platform/permissions.md)

## Gotchas

- Camera permission must be granted; some Android OEMs prompt only
  once and silently deny thereafter. Provide a "Why?" rationale.
- A long scan session burns the battery — pause the controller
  when the page is backgrounded.
- Hardware scanners that input via emulated keyboard need an
  always-focused text field; tapping away from it eats subsequent
  scans.
