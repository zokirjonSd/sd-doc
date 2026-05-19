---
sidebar_position: 10
title: direction
---

# `direction` feature

A **direction** is the day's planned outlet route for one agent.
Assigned by a supervisor and pulled by `synchronize`.

## Key screens

Direction does not have its own top-level page route in
`app_router.dart`. It surfaces inside:

- `OutletsRoute` (tab) — filter outlets by today's direction
- `SettingsRoute` — switch which direction is "active" if multiple

## Folder

```
lib/presentation/features/direction/   # (note: also kept in domain repos)
lib/domain/usecase/agent/                # related usecases
```

(The "direction" concept is shared with the `agent` and `client`
features. See domain/usecase folders for the canonical usecases.)

## BLoC contract

Most direction logic is consumed by the `client` and `home`
BLoCs — there is no standalone `DirectionBloc`.

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `PullDirectionsUseCase` | `DirectionRepository` | `GET /directions` |
| `GetActiveDirectionUseCase` | `DirectionRepository` | local |
| `SetActiveDirectionUseCase` | `DirectionRepository` | local preference |

## Key flow — switch active direction

```mermaid
flowchart LR
  classDef act fill:#cfe2ff,stroke:#0d6efd
  S[Settings page]:::act --> SetActive
  SetActive[(preference: active_direction_id)]
  SetActive --> Outlets[Outlets tab re-queries clients]
  SetActive --> Home[Home tab re-counts plan]
```

## Local persistence

- Table: `direction` (pulled)
- Preference: `route.activeDirectionId`

## See also

- [Client feature](./client.md)
- [KPI feature](./kpi.md)
- [Sync feature](./synchronize.md)

## Gotchas

- Switching direction mid-day silently changes the "today's
  outlets" list. UI should flag this clearly so the agent doesn't
  miss visits from the previous direction.
- Multiple directions per day are supported in api3 but rare in
  practice — keep code paths simple and verify edge cases.
