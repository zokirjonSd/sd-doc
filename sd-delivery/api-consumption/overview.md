---
sidebar_position: 1
title: API consumption overview
---

# API consumption overview

`sd-delivery` consumes `sd-main / api3` over HTTPS via Dio. This
section is the **bridge** to the sd-main backend docs.

## Where the wire calls live

```
lib/data/data_source/
├── provider/dio/
│   ├── dio_module.dart                       # Dio singleton
│   └── interceptor/
│       ├── base_url_interceptor.dart
│       ├── auth_interceptor.dart
│       ├── log_interceptor.dart
│       └── chucker_interceptor.dart
└── service/<name>/
    └── <name>_service.dart                   # one per domain
```

`<name>` enumerates: `auth`, `catalog`, `client`, `debtor`,
`inventor`, `kpi`, `location`, `order`, `payment`, `photo`,
`printer`, `product`, `report`, `revise`, `route`, `routing`,
`server`, `tara`, `task`, `common`.

## How a request flows

```mermaid
sequenceDiagram
  participant R as Repository
  participant Svc as <Name>Service
  participant Dio as Dio
  participant Auth as AuthInterceptor
  participant Base as BaseUrlInterceptor
  participant API as api3
  R->>Svc: getOrder(id)
  Svc->>Dio: get('/orders/:id')
  Dio->>Base: rewrite host
  Dio->>Auth: add Authorization header
  Dio->>API: GET /orders/123
  API-->>Dio: 200 + DTO json
  Dio-->>Svc: Response<OrderDto>
  Svc-->>R: OrderDto
```

## Auth header

`AuthInterceptor` reads `FlavorConfig.token` on every request
(not cached). Re-login flips the value transparently.

## Base URL switching

`BaseUrlInterceptor` is hot-patched from
`FlavorConfig.updateApiBaseUrl(...)`. Existing in-flight requests
continue against the old host (no cancellation).

## DTOs

Each service returns DTOs from `lib/domain/model/remote/` or
inline `*_dto.dart` near the service. **Never** leak a DTO past
the repository — see [DTO vs entity](../data-model/dto-vs-entity.md).

## Error mapping

Repositories catch `DioException` and map to `AppNetworkException`
(see [error-handling](../architecture/error-handling.md)).
`Cancel`-type exceptions are filtered out before mapping.

## See also

- [api3 endpoint map](./api3-endpoint-map.md)
- [Data layer](../architecture/data-layer.md)
- [Flavors and envs](../getting-started/flavors-and-envs.md)
- [Security](../security.md)
- [Error handling](../architecture/error-handling.md)
