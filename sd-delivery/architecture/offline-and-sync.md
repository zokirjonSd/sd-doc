---
sidebar_position: 8
title: Offline and sync
---

# Offline and sync

The app is **offline-first**: almost every screen reads from the
local Floor database first and only hits the server when forced
(initial sync, write, or explicit refresh).

## Concept

```
Network ── server is the system of record
   ↓                                     ↑
Sync ── writes are queued, pulled in bulk, pushed on reconnect
   ↓                                     ↑
Floor (SQLite) ── the read source for the UI
   ↓
Pages / BLoC
```

## The `synchronize` feature

Path: `lib/presentation/features/synchronize/`.

Responsibilities:

1. **Initial day-start sync.** On a new day (`FlavorConfig.isNewDay`),
   pull catalogs: products, clients, price types, directions,
   tasks, KPI plan.
2. **Push pending writes.** Orders, payments, defects, exchanges,
   tara movements, visits — anything saved locally but not yet
   acknowledged by the server.
3. **Pull updates.** Status flips, new tasks pushed by supervisor.
4. **Surface progress.** A page with a step list and per-step
   spinner.

## Day-start sync (pull)

```mermaid
sequenceDiagram
  participant App as App start
  participant FC as FlavorConfig
  participant S as SyncBloc
  participant UC as Pull*UseCase
  participant API as api3
  participant DB as Floor DAOs

  App->>FC: isNewDay?
  FC-->>App: true
  App->>S: SyncRequested
  loop catalogs
    S->>UC: pullCatalog()
    UC->>API: GET /catalog/<name>
    API-->>UC: DTOs
    UC->>DB: replace table
  end
  S-->>App: SyncCompleted
```

## Writes & replay (push)

User writes (e.g. new order) are inserted into Floor immediately,
then attempted against the API. If the write fails (network down),
the row stays marked `pending: true`. On reconnect, the `synchronize`
feature replays them.

```mermaid
sequenceDiagram
  participant UI as Page
  participant B as Feature BLoC
  participant UC as Save*UseCase
  participant R as Repo
  participant DB as Floor
  participant API as api3
  participant SYN as SyncBloc

  UI->>B: SubmitOrder
  B->>UC: call(...)
  UC->>R: save(order)
  R->>DB: insert(pending=true)
  R-->>UC: ok (saved locally)
  par async push
    R->>API: POST /orders
    alt success
      API-->>R: 200
      R->>DB: mark pending=false
    else failure
      Note over R: stays pending
    end
  end
  Note over SYN: on reconnect or manual trigger
  SYN->>DB: list pending=true
  SYN->>API: POST each
  SYN->>DB: mark pending=false
```

## Conflict policy

- **Server wins** for catalog data. Local catalog rows are replaced
  wholesale during pull.
- **Client wins** for outbox writes the client hasn't yet acked.
  The server is expected to be idempotent on the order/payment
  natural keys.
- **Last-write-wins** at field level inside a row — no merge.

## Connectivity

`connectivity_plus` and `internet_connection_checker` provide the
live signal. The sync feature listens, and BLoCs that need to gate
writes can read it directly.

## Background sync

`flutter_background_service` + `flutter_foreground_task` keep the
location tracker alive between visits and can opportunistically
trigger a sync. The foreground notification text mentions ongoing
GPS tracking.

## See also

- [Sync feature](../features/synchronize.md)
- [Floor schema](../data-model/floor-schema.md)
- [Data layer](./data-layer.md)
- [Error handling](./error-handling.md)

## Gotchas

- "Pending" rows that fail repeatedly need a backoff or an upper
  retry count, otherwise the outbox can churn forever (battery and
  data costs in the field).
- A new column on a `pending` row added mid-day means the migration
  must default to a value that the server will accept — otherwise
  old pending rows replay and 400 after upgrade.
- `isNewDay` is derived from `lastSyncTime`; if the device clock is
  off, a "new day" sync can fire mid-shift. See
  [error-handling#incorrect-time](./error-handling.md).
