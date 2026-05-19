---
sidebar_position: 18
title: equipment
---

# `equipment` feature

Fridge / cooler / display-rack audit at outlets — record equipment
present, condition, photos, and submit a report.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Equipment list | `EquipmentListRoute` | Equipment at the current outlet | Agent |
| Equipment manage | `EquipmentManageRoute` | Add / edit one piece of equipment | Agent |
| Equipment report manage | `EquipmentReportManageRoute` | Compose an audit report | Agent, Supervisor |

## Folder

```
lib/presentation/features/equipment/
├── bloc/
├── pages/
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `EquipmentListRequested(clientId)` | `EquipmentListLoaded` | local |
| `EquipmentSaved(item)` | `EquipmentSaved / Failure` | local + push |
| `EquipmentReportSubmitted(payload)` | `EquipmentReportSubmitted / Failure` | photo-heavy push |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `GetClientEquipmentUseCase` | `InventoryRepository` | `GET /clients/:id/equipment` |
| `SaveEquipmentUseCase` | `InventoryRepository` | `POST /equipment` |
| `SubmitEquipmentReportUseCase` | `ReportRepository` | `POST /reports/equipment` |

## Key flow — equipment audit

```mermaid
sequenceDiagram
  participant U as Agent
  participant P as EquipmentReportManagePage
  participant Cam as Camera
  participant B as EquipmentBloc
  participant API as api3
  U->>P: open audit
  loop each equipment item
    U->>Cam: take photo
    Cam-->>P: file
    P->>B: add line with photo
  end
  U->>P: submit
  B->>API: POST /reports/equipment (multipart)
```

## Local persistence

Tables touched: `inventory` (equipment list), `report`,
`photo` (audit photos).

## See also

- [Photo upload (client feature)](./client.md)
- [Task feature](./task.md) — equipment audit is often a task
- [Sync feature](./synchronize.md)

## Gotchas

- Photo-heavy reports must compress before upload — `flutter_image_compress`
  is wired; verify quality settings (default ~70 is a good balance).
- A submitted report should be locally read-only after success;
  re-editing risks a duplicate report on the server.
