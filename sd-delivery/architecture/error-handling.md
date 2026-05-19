---
sidebar_position: 9
title: Error handling
---

# Error handling

`sd-delivery` has a strict convention: **any `showErrorSnackBar`
call IS an error indicator** — surfacing a red snackbar means
the user-visible flow failed. Treat it accordingly in tests and
log analysis.

## The exception hierarchy

`lib/data/error/`:

```
AppException                            # abstract base
├── AppNetworkException                 # all Dio-mapped errors
├── NotFoundException
├── IncorrectTimeException              # device clock skew vs. server
├── SynchronizeException
├── UnknownException
├── client/  *Exception                 # client-domain failures
├── location/*Exception                 # GPS / geofence failures
├── marking/*Exception                  # CIS code parse / mismatch
└── stock/  *Exception                  # stock checks (insufficient, ...)
```

## How a thrown error reaches the UI

```mermaid
sequenceDiagram
  participant API as Dio
  participant RI as RepositoryImpl
  participant UC as Usecase
  participant B as BLoC
  participant UI as Page
  API-->>RI: DioException
  RI->>RI: catch + map to AppException
  RI-->>UC: Left(Failure)
  UC-->>B: Left(Failure)
  B->>B: state = OrderFailure(failure)
  B-->>UI: emit
  UI->>UI: showErrorSnackBar(failure.message)
```

The mapping at the repository edge (paraphrased):

```dart
try {
  return Right(await _api.createOrder(p));
} on DioException catch (e) {
  return Left(AppNetworkException.fromDio(e).toFailure());
} on FormatException {
  return Left(UnknownException('parse').toFailure());
}
```

## `showErrorSnackBar` convention

Used app-wide as the **single** error display mechanism. The signal
is intentionally consistent so QA scripts and Crashlytics
breadcrumbs can rely on it as a marker.

> Where you see `showErrorSnackBar(...)` in code, you can read it
> as: "a user-visible error occurred here". Do **not** repurpose it
> for warnings.

For non-error notices (success, info), use the top-snackbar
variants from `lib/widgets/`.

## Crashlytics integration

`main.dart:59-63`:

```dart
if (!kDebugMode) {
  await Firebase.initializeApp();
  FlutterError.onError = FirebaseCrashlytics.instance.recordFlutterFatalError;
}
```

- **Crashlytics is OFF in debug builds.** Force a release build to
  verify reports.
- Uncaught zone errors are also recorded if you wrap `runApp` in a
  guarded zone (see if you want to extend this in
  [crashlytics-monitoring](../devops/crashlytics-monitoring.md)).

## Common error types and their UI

| Failure | UI behavior |
|---|---|
| `AppNetworkException` (no internet) | red snackbar, retry button |
| `AppNetworkException` (server 5xx) | red snackbar, "try again later" |
| `IncorrectTimeException` | full-screen blocker (TimeZoneHelperRoute) |
| `NotFoundException` | empty-state in list, no snackbar |
| `SynchronizeException` | sync page shows failed step inline |
| `marking/*Exception` | scanner sheet shows reason; user can rescan |
| `stock/*Exception` | inline on the order line that triggered it |

## See also

- [Data layer](./data-layer.md)
- [Sync feature](../features/synchronize.md)
- [Crashlytics monitoring](../devops/crashlytics-monitoring.md)

## Gotchas

- `showErrorSnackBar` = error. UI tests and code review treat any
  call to it as a failure indicator — do not call it for warnings
  or to attract the user's attention to a successful action.
- A `DioException` with `type == cancel` is **not** a real error —
  it usually means the user navigated away. Filter it out before
  mapping.
- `kDebugMode` gates Firebase init; setting `kReleaseMode` env vars
  locally does not help — only an actual `flutter build` release
  binary will report to Crashlytics.
