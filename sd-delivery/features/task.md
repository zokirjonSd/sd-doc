---
sidebar_position: 12
title: task
---

# `task` feature

Supervisor-pushed tasks for the field user. A task is a typed
action with optional outlet binding (e.g. "merchandising check at
client X by 14:00").

## Key screens

| Screen | Route | Purpose | Roles |
|---|---|---|---|
| Task dashboard | `TaskDashboardRoute` | List + filter today's tasks | Agent, Expeditor |

## Folder

```
lib/presentation/features/task/
├── bloc/
├── pages/
│   └── task_dashboard_page.dart
└── widgets/
```

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `TasksRequested(filter)` | `TasksLoading → TasksLoaded` | local query |
| `TaskCompleted(id, payload)` | re-emits | local + push |
| `TaskRejected(id, reason)` | re-emits | local + push |

## Domain dependencies

| Usecase | Repository | api3 endpoint |
|---|---|---|
| `PullTasksUseCase` | `TaskRepository` | `GET /tasks?day=...` |
| `CompleteTaskUseCase` | `TaskRepository` | `POST /tasks/:id/complete` |
| `RejectTaskUseCase` | `TaskRepository` | `POST /tasks/:id/reject` |
| `GetTasksUseCase` | `TaskRepository` | local |

## Key flow — complete a task

```mermaid
sequenceDiagram
  participant U as Agent
  participant P as TaskDashboardPage
  participant B as TaskBloc
  participant UC as CompleteTaskUseCase
  participant R as TaskRepository
  participant DB as TaskDao
  participant API as api3

  U->>P: tap "complete" on a task
  P->>B: TaskCompleted(id, payload)
  B->>UC: call(...)
  UC->>R: complete(id, payload)
  R->>DB: mark status=completed, pending=true
  R-->>UC: Right
  par async push
    R->>API: POST /tasks/:id/complete
    R->>DB: pending=false on 200
  end
```

## Local persistence

Tables touched: `task`. `pending` flag for replay.

## See also

- [Sync feature](./synchronize.md)
- [Equipment feature](./equipment.md) — equipment audit is often a task type
- [Client feature](./client.md)

## Gotchas

- Task payload schemas are task-type-specific; do not coerce a
  generic JSON map into a strongly-typed object until you know the
  task type.
- A rejected task with a free-text reason still needs the reason
  pushed — losing the reason on retry creates audit gaps.
