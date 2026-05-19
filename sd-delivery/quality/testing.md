---
sidebar_position: 1
title: Testing
---

# Testing

`sd-delivery` tests are organised under `test/` with the same shape
as `lib/`. The three flavors:

| Test type | What it covers | Tool |
|---|---|---|
| Unit | Pure Dart — usecases, mappers, value objects | `flutter test` |
| Widget | One page or widget in isolation | `flutter test` |
| Integration | Full flow against a real (or in-memory) DB | `flutter test integration_test/` |

## Folder layout

```
test/
├── data/              # repo impl tests, DAO tests (with in-memory Floor)
├── domain/            # usecase + mapper tests
└── presentation/
    └── features/<f>/  # BLoC tests, widget tests
integration_test/      # end-to-end flows
```

## BLoC tests

`bloc_test` (if added) or vanilla `flutter_test` with
`whenListen` / `Stream` assertions. Either way, the assertion shape
is: given an initial state, when an event is added, then emitted
states match an expected sequence.

## DAO / Floor tests

Use Floor's in-memory factory (`databaseBuilder('test.db')` with
`addMigrations`) or a temp-file path. Reset before each test.

## Mocking

Use `mockito` or hand-rolled fakes. For repositories, prefer
hand-rolled fakes that return realistic `Either<Failure, T>`.

## What `showErrorSnackBar` means in tests

A call to `showErrorSnackBar` is an **error indicator**. If your
test sees it and you weren't expecting an error, fail loudly. This
convention is critical for keeping UI tests honest.

## Coverage targets

| Layer | Target |
|---|---|
| Domain (usecases + mappers) | 80%+ |
| Data (repo impls) | 60%+ |
| Presentation (BLoCs) | 60%+ |
| Widgets | smoke only — manual QA covers depth |

## Running

```bash
flutter test                          # all
flutter test test/domain/             # one folder
flutter test --coverage               # with coverage
```

## See also

- [Test specs workflow](./test-specs.md)
- [Coding standards](./coding-standards.md)
- [Release checklist](./release-checklist.md)
- [Error handling](../architecture/error-handling.md)

## Gotchas

- A widget test that pumps a `BlocProvider` over the entire
  `MaterialApp` is slow and brittle. Provide the BLoC right at the
  page being tested.
- Floor's in-memory DB requires explicit migrations even in tests
  — easy to forget after adding a migration.
- `easy_localization`'s `tr()` outside `EasyLocalization.ensureInitialized`
  returns the raw key — wrap the widget under test.
