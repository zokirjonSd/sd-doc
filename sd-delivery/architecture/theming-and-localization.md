---
sidebar_position: 10
title: Theming and localization
---

# Theming and localization

Two cross-cutting concerns wired in `lib/presentation/app.dart`:
**adaptive theme** and **easy localization**.

## Theming

Package: [`adaptive_theme`](https://pub.dev/packages/adaptive_theme)
(3.7.1+2).

- `AdaptiveTheme.getThemeMode()` reads the previously-saved mode in
  `main.dart:36`.
- `App` wraps the router in `AdaptiveTheme` with light/dark theme
  data, swap from the settings page.

The theme tokens are defined in `lib/core/themes/`. Adding a new
colour or text style should go there, not inline in widgets.

Toggle pattern from anywhere:

```dart
AdaptiveTheme.of(context).toggleThemeMode();
```

## Localization

Package: [`easy_localization`](https://pub.dev/packages/easy_localization)
(3.0.7+1).

Configured in `main.dart:44-53`:

```dart
EasyLocalization(
  supportedLocales: const [Locale('ru', ''), Locale('uz', '')],
  path: 'assets/translations',
  fallbackLocale: const Locale('ru', ''),
  child: App(savedAThemeMode: savedThemeMode),
)
```

### Supported languages

| Code | Language | Default? |
|---|---|---|
| `ru` | Russian | yes (fallback) |
| `uz` | Uzbek | no |

(English is not currently shipped.)

### Translation files

`assets/translations/`:

```
ru.json
uz.json
```

### Using translations

```dart
Text('order.create.title'.tr())     // extension form
Text(context.tr('order.create.title'))   // helper form
```

Pluralization and arg interpolation are supported:

```json
"items": "{} items"
```

```dart
'items'.tr(args: ['5'])
```

### Adding keys

1. Add the key to **both** `ru.json` and `uz.json`.
2. Keep them in alphabetical / sectioned order — easy to spot a
   missing key in code review.
3. Don't leave a key in one file only — `easy_localization` will
   render the literal key on the missing-language device.

### Switching language at runtime

`context.setLocale(const Locale('uz'))` switches; the app
**re-renders the widget tree** but constant strings captured into
state via `final` are not re-translated until rebuild. Triggering a
`Phoenix.rebirth(context)` is the safe way to fully refresh after a
language change.

## See also

- [Presentation layer](./presentation-layer.md)
- [Settings feature](../features/settings.md)
- [Login feature](../features/login.md)

## Gotchas

- Saving a translated string into a BLoC's state at construction
  freezes it at the first locale used. Either re-translate on
  rebuild or pass the **key**, not the value.
- Missing keys render as the raw key (`order.create.title`) — easy
  to ship by accident. Run a key-coverage check before release.
- `adaptive_theme` persists the mode in `SharedPreferences`; if
  another part of code clears prefs (e.g. logout), the user gets
  reset to system default — usually fine, but verify on logout.
