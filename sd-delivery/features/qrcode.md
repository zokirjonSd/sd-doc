---
sidebar_position: 13
title: qrcode
---

# `qrcode` feature

Generic QR / barcode scanner. Used by multiple flows: server-URL
config, CIS marking codes, scanner-for-refund (current branch),
quick outlet lookup.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| QR scanner | `QrCodeRoute` | Camera scan, returns the decoded string | all |
| Marking codes by camera | `MarkingCodesManageByCameraRoute` | CIS-specific scan | Agent, Expeditor |
| Marking codes by scanner | `MarkingCodesManageByScannerRoute` | Hardware scanner CIS | Agent, Expeditor |

## Folder

```
lib/presentation/features/qrcode/
├── bloc/
├── pages/
│   └── qr_code_page.dart
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `QrFrameDetected(code)` | `QrCodeReady → QrCodeAccepted` | one-shot per session |
| `QrTorchToggled` | re-emits | hardware torch |
| `QrManualEntry(code)` | `QrCodeAccepted` | fallback when camera fails |

## Domain dependencies

This is mostly a **platform** wrapper — the only "domain"
dependency is the consumer caller's intent. The page returns the
decoded string via the AutoRoute result API.

## Key flow — scan a code

```mermaid
sequenceDiagram
  participant U as User
  participant CallerPage as Caller
  participant QR as QrCodePage
  participant Scanner as mobile_scanner
  participant Audio as audioplayers

  CallerPage->>QR: push QrCodeRoute, await result
  U->>Scanner: aim at code
  Scanner-->>QR: BarcodeCapture
  QR->>Audio: beep
  QR-->>CallerPage: pop with String result
```

## Local persistence

None.

## See also

- [Scanner / CIS integration](../integrations/scanner-cis.md)
- [Marking feature](./marking.md) — if you split it out later
- [Return feature](#) — scanner-for-refund flow uses this

## Gotchas

- `mobile_scanner` requires the camera permission declared in
  Android manifest and iOS Info.plist — see
  [platform/permissions](../platform/permissions.md).
- A continuous scan loop drains battery in seconds — close the
  page or pause the controller in `dispose`.
- The audible beep depends on `audioplayers` which depends on
  silent-mode behaviour on iOS; do not rely on it as the only
  success cue.
