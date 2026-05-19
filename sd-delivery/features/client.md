---
sidebar_position: 6
title: client
---

# `client` feature

Outlet (client) directory: list, map view, detail page, info edit
(name, phone, address), photos.

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Client list (Outlets tab) | inside `MainRoute → OutletsRoute` | Today's clients | Agent, Expeditor |
| Client detail | `ClientDetailRoute` | One outlet's profile + actions | Agent, Expeditor |
| Client info | `ClientInfoRoute` | Edit name/phone/address; photo upload | Agent |
| Client orders | `ClientOrdersRoute` | All orders for one client | Agent, Expeditor |
| Client list (map) | `ClientListMapRoute` | All today's outlets on a map | Agent, Expeditor |
| Client map (single) | `ClientMapRoute` | Map for one outlet | Agent, Expeditor |
| Client consignments | `ClientConsignmentsRoute` | Goods on consignment with this client | Expeditor |
| Search | `SearchRoute` | Cross-feature outlet/product search | all |

## Folder

```
lib/presentation/features/client/
├── bloc/
│   ├── list/
│   ├── detail/
│   ├── info/
│   ├── orders/
│   └── consignments/
├── detail/
│   ├── client_detail_page.dart
│   └── widgets/
├── info/
│   └── widgets/   # photo upload action sheet lives here
└── ...
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `ClientListRequested(date)` | `ClientListLoading → ClientListLoaded` | reads from Floor |
| `ClientDetailRequested(id)` | `ClientDetailLoaded` | joins orders/payments locally |
| `ClientPhotoPicked(file)` | `ClientPhotoUploading → ClientPhotoUploaded / Failure` | image_picker → resize → upload |
| `ClientPhotoSetAsMain(id)` | re-emits | toggles main photo |
| `ClientPhotoDeleted(id)` | re-emits | removes photo |
| `ClientInfoSaved(changes)` | `ClientInfoSaving → ClientInfoSaved / Failure` | local + push |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `GetTodayClientsUseCase` | `ClientRepository` | (local; pulled by sync) |
| `GetClientDetailUseCase` | `ClientRepository` | local |
| `UpdateClientInfoUseCase` | `ClientRepository` | `PUT /clients/:id` |
| `UploadClientPhotoUseCase` | `PhotoRepository` | `POST /clients/:id/photos` |
| `SetClientMainPhotoUseCase` | `PhotoRepository` | `POST /clients/:id/photos/:pid/set-main` |
| `DeleteClientPhotoUseCase` | `PhotoRepository` | `DELETE /clients/:id/photos/:pid` |
| `GetClientOrdersUseCase` | `OrderRepository` | local |
| `GetClientConsignmentsUseCase` | `ClientRepository` | `GET /clients/:id/consignments` |

## Key flow — upload client photo

```mermaid
sequenceDiagram
  participant U as Agent
  participant P as ClientDetailPage
  participant Sheet as ActionTile sheet
  participant B as ClientInfoBloc
  participant UC as UploadClientPhotoUseCase
  participant R as PhotoRepository
  participant API as api3
  participant DB as ClientDao

  U->>P: tap "+ photo"
  P->>Sheet: open ActionTile (camera / gallery)
  Sheet->>U: pick source
  U-->>Sheet: choose photo
  Sheet->>B: ClientPhotoPicked(file)
  B->>UC: call(clientId, file)
  UC->>R: upload(clientId, compressed)
  R->>API: POST /clients/:id/photos
  alt 200
    API-->>R: photo dto
    R->>DB: insert photo row (server-first persisted)
    R-->>UC: Right(photo)
    UC-->>B: emit ClientPhotoUploaded
  else error
    R-->>UC: Left(Failure)
    UC-->>B: emit Failure
  end
```

Note the **server-first save** behaviour: the local row is created
only after the server acknowledges the upload (see commit
`2f6a44fd6`). This avoids zombie photo rows that never made it
upstream.

## Local persistence

Tables touched: `client`, `photo`, `note`, `client_consignment`
(if separate).

## See also

- sd-main module: clients (in sd-doc)
- [Order feature](./order.md)
- [Payment feature](./payment.md)
- [Debtor feature](./debtor.md)
- [Photo upload widget](../ui/widgets-catalog.md#action-tile)

## Gotchas

- Photo upload is **server-first** (commit `2f6a44fd6`). If you
  shortcut to insert the row locally before the server ack, you
  will end up with photos that never appear server-side after a
  hard kill.
- Photo action sheet lives in `presentation/features/client/info/`
  (commit `e4d277631`), not in shared `lib/widgets/`. Keep it there
  to honour the [widget placement rule](../architecture/presentation-layer.md#widget-placement-rule).
- A client's `today` flag depends on the active direction / route
  for the day — switching directions in settings can change the
  list without obvious feedback.
