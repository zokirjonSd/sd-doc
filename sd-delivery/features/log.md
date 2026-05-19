---
sidebar_position: 26
title: log
---

# `log` feature

Internal log viewer for field debugging. Surfaces in-app a tail of
the structured log emitted by the `logger` package.

## Folder

```
lib/presentation/features/log/
├── bloc/
├── pages/
└── widgets/
```

## Where it surfaces

Hidden under the More menu → Diagnostics. Useful in the field when
a tester can't pull a logcat / device log.

## BLoC contract

| Event | State | Notes |
|---|---|---|
| `LogsRequested` | `LogsLoaded(lines)` | reads ring buffer |
| `LogsShared` | `LogsShared` | exports via `share_plus` |
| `LogsCleared` | re-emits | empties buffer |

## Domain dependencies

| Usecase | Repository |
|---|---|
| `ReadLogsUseCase` | `LogRepository` (file ring buffer) |
| `ShareLogsUseCase` | `LogRepository` |

## Key flow

```mermaid
flowchart LR
  L[App code] -- logger.d/i/w/e --> RingBuf[(ring file)]
  LogsPage --> RingBuf
  LogsPage -- share --> SharePlus[share_plus]
```

## See also

- [Crashlytics monitoring](../devops/crashlytics-monitoring.md)
- [Troubleshooting](../troubleshooting.md)

## Gotchas

- Logs may contain tokens or PII (phone numbers, prices). Strip or
  mask sensitive fields before sharing externally.
- The ring buffer file lives in app-private storage — wiping app
  data (Android settings) clears it; warn QA before requesting a
  log dump.
