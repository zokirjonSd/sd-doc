---
sidebar_position: 3
title: DTO vs entity vs model
---

# DTO vs entity vs model

Three shapes, three reasons.

| Type | Role | Examples |
|---|---|---|
| **DTO** | Wire shape; what Dio returns or sends | `OrderDto`, `ClientDto` |
| **Entity** | Floor row; storage concerns | `OrderEntity`, `ClientEntity` |
| **Model** | Domain / UI; what BLoCs and pages consume | `Order`, `Client` |

## Mapping

`lib/domain/mapper/<name>/` typically has three methods:

```dart
extension OrderMapping on OrderDto {
  OrderEntity toEntity() { ... }
  Order toDomain() { ... }
}

extension OrderEntityMapping on OrderEntity {
  Order toDomain() { ... }
}

extension OrderDomainMapping on Order {
  OrderDto toDto() { ... }       // for create / update
}
```

## When the three shapes diverge

- **Server-only fields** (e.g. `serverGeneratedNumber`) — present
  on DTO, omitted on entity if not displayed.
- **Local-only fields** (`pending`, `localCreatedAt`) — entity-only.
- **Computed display fields** (e.g. line totals, formatted dates) —
  domain model only; computed in the mapper.

## Anti-patterns

- BLoC importing `lib/data/data_source/service/.../<x>_dto.dart`.
  → Use the domain model. The DTO is a wire detail.
- DAO returning a DTO. → DAOs return entities; mapper turns them
  into domain models.
- Domain model with `fromJson`. → That's a DTO. Move it.

## Worked example — `Order`

```dart
// DTO (wire)
class OrderDto {
  final int id;
  final int clientId;
  final List<OrderLineDto> lines;
  final String status;
  // factory OrderDto.fromJson(...)
}

// Entity (Floor)
@Entity(tableName: 'order', primaryKeys: ['id'])
class OrderEntity {
  final int id;
  final int clientId;
  final String status;
  final bool pending;     // local-only
  final int updatedAt;
}

// Domain (UI)
class Order extends Equatable {
  final int id;
  final int clientId;
  final List<OrderLine> lines;   // joined from OrderLineEntity
  final OrderStatus status;      // enum, not string
  final Decimal total;           // computed
  @override List<Object?> get props => [id, clientId, lines, status];
}
```

## See also

- [Data layer](../architecture/data-layer.md)
- [Floor schema](./floor-schema.md)
- [Domain layer](../architecture/domain-layer.md)

## Gotchas

- A naive mapper can drop the `pending` flag, making outbox replay
  forget a row exists. Always preserve infrastructure fields
  end-to-end when re-mapping.
- Mapping the same `OrderLineDto` to two different `OrderLine`
  variants per call site creates drift; centralise mapping in the
  mapper file.
