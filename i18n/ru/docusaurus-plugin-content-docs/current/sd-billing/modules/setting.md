---
sidebar_position: 13
title: "setting · справочные данные и системный лог"
audience: Backend-инженеры, QA, HQ-админы, sales-admin
summary: 7 контроллеров, 19 действий. Справочные данные на уровне приложения — города, страны, валюты, классификации, пользователи + роли + токены, плюс viewer системного лога действий. Маленький, но load-bearing модуль, из которого читают все.
topics: [sd-billing, setting, reference-data, currency, country, city, classification, user, system-log]
---

# Модуль `setting`

`sd-billing/protected/modules/setting/` — это **модуль справочных
данных**. Почти каждая страница в sd-billing читает из него — страна,
город, валюта, роли пользователей. Он также размещает viewer системного
лога действий и админку пользователей/ролей/API-токенов.

Лёгкий (7 контроллеров, 19 действий), но load-bearing — сломайте seed-таблицу здесь, и большинство модулей operation и report покажут сломанные dropdowns.

## Каталог контроллеров

| Контроллер | Назначение | Действия | Хранилище |
|---|---|---:|---|
| `CityController` | CRUD каталога городов, scoped к стране. | 4 | `d0_city` |
| `CountryController` | CRUD каталога стран. | 4 | `d0_country` |
| `CurrencyController` | CRUD каталога валют + перезагрузка FX-курса из CBU/CBR/NBKR. | 4 | `d0_currency` |
| `ClassificationController` | Универсальная lookup "классификация" (теги сегментации дилеров). | 4 | `d0_classification` |
| `UserController` | HQ-пользователь, роль и админка API-токенов. Делегирует классам действий. | 5 суб-действий | `d0_user`, `d0_user_role`, `d0_api_token` |
| `SystemLogController` | Read-only viewer системного лога действий. | 1 | `d0_system_log` |
| `ViewController` | Рендерер лендинга для `UserController`. | 1 | нет |

Всего: 19 записей, считая методы `actionFoo` и классы действий, отображённые через `actions()`. Источник: `protected/modules/setting/controllers/*Controller.php` и `protected/modules/setting/actions/user/*`.

## Общие механики

Каждый контроллер справочных данных — это 4-действие CRUD: `Index`, `GetData`, `CreateOrUpdate`, `Delete`. Форма CRUD достаточно идентична, чтобы эта секция была спецификацией для всех четырёх (City, Country, Currency, Classification).

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ-пользователь
  participant C as контроллер справочных данных
  participant DB as d0_ (HQ DB)

  U->>C: GET /setting/<ctrl>/index
  C->>DB: SELECT для dropdowns
  C-->>U: Vue-список + форма-модаль
  U->>C: POST /setting/<ctrl>/getData
  C->>DB: постраничный SELECT
  C-->>U: JSON-строки
  U->>C: POST /setting/<ctrl>/createOrUpdate
  C->>DB: INSERT или UPDATE
  C-->>U: {success, message}
  U->>C: POST /setting/<ctrl>/delete
  C->>DB: DELETE (с проверкой ссылок)
  C-->>U: {success}
```

Ключи доступа все живут под `operation.setting.*`:

| Контроллер | Ключ доступа |
|---|---|
| `CityController` | `operation.setting.city` |
| `CountryController` | `operation.setting.country` |
| `CurrencyController` | `operation.setting.currency` |
| `ClassificationController` | `operation.setting.classification` |
| `UserController` | `operation.setting.user` |
| `SystemLogController` | `operation.setting.systemlog` |
| `ViewController::actionUser` | `operation.setting.user` |

## Контроллеры в деталях

### `CountryController` (4 действия)

База иерархии адресов. На строки страны ссылается City, каждый Diler, Tariff и HQ-пользовательский `COUNTRY_IDS` (scope RBAC уровня страны). Удаление страны с зависимыми отклоняется.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит страницу списка стран. |
| `actionGetData` | Постраничные строки стран. |
| `actionCreateOrUpdate` | Upsert `(name, short_code, currency_id, default_city_id?)`. |
| `actionDelete` | Удалить страну. Отклоняется, если на неё ссылается строка `City`, `Diler` или `Tariff`. |

### `CityController` (4 действия)

Строки городов scoped к паре `(country, region?)`. Используется каждой строкой дилера, отчётами уровня региона, фильтром blacklist дилеров.

| Действие | Назначение |
|---|---|
| `actionIndex` | Страница списка — фильтр по стране. |
| `actionGetData` | Постраничные строки городов, соединённые с именем страны. |
| `actionCreateOrUpdate` | Upsert `(name, country_id, region?, lat?, lng?)`. |
| `actionDelete` | Удалить город. Отклоняется, если на него ссылается строка `Diler`. |

### `CurrencyController` (4 действия)

Каталог валют + обновление FX-курса. `actionReload` — единственное не-CRUD действие в этом контроллере — оно скрейпит сегодняшний курс из API центрального банка для страны, прикреплённой к каждой валюте (UZS → CBU, RUB → CBR, KGS → NBKR, KZT → NBK).

| Действие | Назначение |
|---|---|
| `actionIndex` | Страница списка валют. |
| `actionGetData` | Постраничные строки валют с сегодняшним FX-курсом. |
| `actionCreateOrUpdate` | Upsert `(name, short, country_id, decimals?)`. |
| `actionReload` | Получить сегодняшний FX-курс из API центрального банка и обновить `d0_currency.RATE`. Cron-friendly — не принимает авторизацию при вызове из in-process планировщика. |

См. [balance-and-money-math](/docs/sd-billing/balance-and-money-math) о том, как применяется FX-курс к мульти-валютным платежам дилеров.

### `ClassificationController` (4 действия)

Универсальная таблица классификации — словарь тегов, используемый sales-admin для сегментирования дилеров (например, "VIP", "At-risk", "Strategic", "Pilot"). Free-form: строка Classification — это просто `(id, name, code, type?, color?)`. Связь "применено-к-дилеру" в `d0_diler_classification`.

| Действие | Назначение |
|---|---|
| `actionIndex` | Страница списка. |
| `actionGetData` | Постраничные строки классификации. |
| `actionCreateOrUpdate` | Upsert тега классификации. |
| `actionDelete` | Удалить тег. Отклоняется, если каким-либо дилером тегирован. |

### `UserController` (5 суб-действий)

HQ-пользователь, роль и админка API-токенов. Простой `Controller`, который мапит на пять классов действий в `actions/user/`. Нет `actionIndex` — оболочка рендера живёт в `ViewController::actionUser`.

| Ключ действия | Класс | Назначение |
|---|---|---|
| `get-users` | `GetUsersAction` | Постраничный список пользователей с ролью + флагом active. |
| `create-user` | `CreateUserAction` | Добавить HQ-пользователя. Хеширует пароль, опционально scope по `COUNTRY_IDS`. |
| `update-user` | `UpdateUserAction` | Редактировать пользователя, роль, scopes. |
| `get-roles` | `GetRolesAction` | Возвращает словарь ролей (`d0_role`). |
| `create-token` | `CreateTokenAction` | Выпустить API-токен для пользователя. Используется [модулем API](/docs/sd-billing/modules/api) (пуш лицензий). |

URL-форма использует дефисы (`/setting/user/create-user`), потому что ключи действий в карте `actions()` используют дефисы.

### `SystemLogController` (1 действие)

Read-only viewer системного лога действий. Логи пишутся другими контроллерами через `SystemLog::log(...)` в чувствительных точках записи (удаление платежа, добавление в blacklist, редактирование пакета на активной подписке и т. д.).

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит таблицу логов. Фильтры: `(from_date, to_date, users[])`. Диапазон по умолчанию = только сегодня. Упорядочено по `id DESC`. |

Нет write-действий — лог только дописывается внутренне. Нет delete-эндпоинта; старые строки очищаются отдельным кроном retention (не в этом модуле).

### `ViewController` (1 действие)

Чистая оболочка рендера.

| Действие | Назначение |
|---|---|
| `actionUser` | Рендерит Vue-оболочку админки пользователей. Не грузит данных — фронт-энд вызывает `UserController::get-users` на mount. |

## Точки взаимодействия с другими модулями

Чтения из `setting/*` приходят почти из каждого модуля:

| Читатель | Что читает |
|---|---|
| `operation/PaymentController`, `operation/PackageController`, `operation/RelationController` и т. д. | Dropdowns `Country`, `City`, `Currency`. |
| `operation/ViewController::actionBlacklist` | `Country`, `City`, `Currency`, продавцы (из `User`). |
| `report/*` | Dropdowns фильтров стран/городов; `User` для списка KA-менеджеров. |
| `directory/Diler` | FK к `Country`, `City`, `Currency`. |
| модуль `api` | `CreateTokenAction` выпускает bearer, используемый api/v1 license push. |
| `dashboard` | Селекторы фильтров стран/валют. |

Записи из этого модуля ограничены `d0_country`, `d0_city`, `d0_currency`, `d0_classification`, `d0_user`, `d0_user_role`, `d0_api_token` — никаких кросс-модульных записей.

## Подводные камни

- **`CurrencyController::actionReload` cron-callable.** При вызове из in-process планировщика не принимает авторизацию — не экспонируйте на публичном маршруте. Он также блокируется на длительность HTTP-вызова центробанка; троттлите крон, не батчите.
- **Удаление отклоняется, не soft.** Country / City / Currency / Classification все hard-удаляют с проверкой ссылок. Попытка удалить страну с прикреплёнными дилерами возвращает `{success: false}` с сообщением — флага `IS_DELETED` на этих таблицах нет.
- **У `SystemLogController` нет cap'a пагинации.** Широкий диапазон дат без фильтра пользователя тянет все совпадающие строки в PHP-память. Для занятого HQ scope'те по пользователю или используйте окно в 1 день — нет back-end лимита.
- **`UserController::create-token` возвращает токен в открытом виде один раз.** После ответа токен хешируется в `d0_api_token` и больше не извлекается. Если потерян, выпустите новый.
- **`get-roles` читается из `d0_role`, не из константы.** Добавление новой роли значит вставку строки в `d0_role` + написание ключей доступа для этой роли в матрице RBAC. Нет enum для обновления.
- **Country `short_code` — ключ источника FX.** Когда `CurrencyReload` выбирает, какой центробанк скрейпить, он маршрутизирует по `short_code` страны (UZ→CBU, RU→CBR, KG→NBKR, KZ→NBK). Опечатанный short code тихо выбирает неправильный банк — или никакой.
- **Широта/долгота города nullable.** Некоторые отчёты группируют по карте-пину города; строки с NULL координатами выпадают из этих отчётов, а не падают. Фронт-энд должен защищать.
- **`Classification` — free-form словарь тегов.** Нет иерархии — суб-классификации должны быть реализованы клиент-сайд. Не добавляйте колонку `parent_id` без аудита каждого читателя.
- **У `ViewController::actionUser` нет загрузки данных.** Все админ-чтения идут через `UserController::get-users`. Ищите пустые страницы в network-панели фронт-энда, не в View-оболочке.

## См. также

- [модуль operation](/docs/sd-billing/modules/operation) — самый тяжёлый читатель dropdowns страны/валюты
- [модуль report](/docs/sd-billing/modules/report) — использует Country/City/User как источники фильтров
- [balance-and-money-math](/docs/sd-billing/balance-and-money-math) — как применяются курсы валют
- [auth-and-access](/docs/sd-billing/auth-and-access) — как `d0_user`, `d0_role` и `d0_api_token` взаимодействуют с RBAC
- [api-reference](/docs/sd-billing/api-reference) — эндпоинты, аутентифицирующиеся через `d0_api_token`
- [subscription-flow](/docs/sd-billing/subscription-flow) — полагается на Currency для тарифной математики
