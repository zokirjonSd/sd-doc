---
sidebar_position: 4
title: Domain layer
---

# Domain layer

`lib/domain/` is the stable centre of the app. Pure Dart — no
Flutter widgets, no Dio, no Floor, no plugins.

## Folder layout

```
lib/domain/
├── usecase/<name>/                   # callables consumed by BLoCs
├── repositories/<name>/              # abstract repositories
├── model/
│   ├── local/                        # domain models used by UI
│   └── remote/                       # response shapes (still domain)
├── mapper/<name>/                    # DTO ↔ entity ↔ domain
├── common/
│   ├── exception/                    # domain-level Failure types
│   └── stream/                       # cross-feature stream controllers
└── manager/
    └── location/                     # stateful coordinators
```

`<name>` enumerates: `agent`, `board`, `calculate`, `city`,
`client`, `config`, `debtor`, `defect`, `exchange`, `inventory`,
`kpi`, `language`, `location`, `login`, `marking`, `note`, `order`,
`payment`, `photo`, `pricetype`, `printer`, `product`, `reason`,
`report`, `return`, `revise`, `selection`, `stock`, `tara`, `task`.

## Usecases

A usecase is a class with a single `call(...)` method (or a similarly
named one). It:

- Takes a typed parameter object (or no params).
- Calls **one or more** repositories.
- Performs domain logic (validation, composition).
- Returns `Either<Failure, T>` or a `Stream<...>` for live data.

Example shape:

```dart
class CreateOrderUseCase {
  final OrderRepository _orderRepo;
  final StockRepository _stockRepo;
  CreateOrderUseCase(this._orderRepo, this._stockRepo);

  Future<Either<Failure, Order>> call(CreateOrderParams p) async {
    if (p.lines.isEmpty) return Left(EmptyOrderFailure());
    final stock = await _stockRepo.checkAvailable(p.lines);
    if (stock.isLeft()) return stock.map((_) => throw '');
    return _orderRepo.create(p);
  }
}
```

## Repositories (interfaces)

`lib/domain/repositories/<name>/` declares the abstract contract.
Methods return `Either<Failure, T>`, `Stream<T>`, or raw `Future<T>`
when failure is impossible.

The **implementation** lives in `lib/data/repository_impls/<name>/`
and is bound in DI; see [di](./di.md).

## Models

| Place | Used for |
|---|---|
| `model/local/` | What pages and BLoCs consume. Plain data classes (`Equatable`). |
| `model/remote/` | Shapes returned from `remote-only` flows where nothing is cached locally. |

## Mappers

Three roles for the same domain (e.g. `order`):

- `dto → entity` — to persist a server response.
- `entity → domain` — to expose a row from Floor to the BLoC.
- `domain → dto` — for write requests.

All three live in `domain/mapper/<name>/` and are imported by both
`data/` (to convert) and `presentation/` (only when a BLoC needs to
build a DTO directly — rare).

## Stream controllers (event bus)

Some events cross feature boundaries:

| Stream controller | Emitted by | Consumed by |
|---|---|---|
| `UpdateOrderStatusStreamController` | order BLoC after a status flip | client list (re-counts), KPI (recomputes) |
| `LocationServiceStreamController` | `LocationManager` | visits / route features |
| `SyncStateStreamController` | `synchronize` BLoC | top-bar indicator, KPI |

They live in `lib/domain/common/stream/` and are singletons
registered in `presentation/application/di/presentation/stream_controller_module.dart`.

## Managers

A **manager** is a class with state that doesn't fit a usecase
(start / stop, listen, push). The current one is
`LocationManager` (`lib/domain/manager/location/`) — wraps the
`location` and `geolocator` plugins, exposes a single stream of
`LocationUpdate`s used by visit tracking and route logging.

## See also

- [Data layer](./data-layer.md)
- [Presentation layer](./presentation-layer.md)
- [DI](./di.md)
- [Offline and sync](./offline-and-sync.md)

## Gotchas

- A usecase that just forwards to a repository may still be worth
  having — it keeps the BLoC out of `data/` and gives you a clean
  insertion point for future validation.
- Never import `package:flutter/*` from `domain/`. The unit-test
  rule is: a domain test must run on `flutter test` without a
  bound `BuildContext`.
- Stream controllers are singletons — closing them in a feature
  dispose call breaks every other listener. Only close them in
  app teardown.
