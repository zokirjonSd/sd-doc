---
sidebar_position: 3
title: модуль directory
audience: [engineering, integrations, partner-api]
summary: Read-only JSON lookup эндпоинты для справочных данных sd-billing. Открывает таблицы дилеров, дистрибьюторов, валют, стран, городов, пакетов, пользователей и страновых продаж через один ApiController с маршрутизацией на основе действий.
topics: [sd-billing, directory, api, lookups, reference-data]
---

# Модуль `directory` в sd-billing

Модуль `directory` — публичная read-сторона sd-billing для справочных данных. Восемь lookup-эндпоинтов сидят за одним `ApiController`, использующим карту `actions()` Yii для делегирования каждого маршрута выделенному классу действия. Каждое действие аутентифицирует вызывающего, валидирует запрошенные поля против allow-list, строит `SELECT` по underlying-таблице и возвращает JSON.

Этот модуль — контрактная поверхность, которую партнёрские системы используют для зеркалирования мастер-данных sd-billing в свои собственные хранилища — списки валют, списки стран, тарифные пакеты, реестры дилеров. Форма единообразна на всех эндпоинтах: вызывающий передаёт массив `fields`, действие фильтрует этот список против allow-list `getFields()`, и только разрешённые колонки попадают в ответ.

## Ключевые возможности

| Возможность | Что делает | Роль(и) владельца |
|---|---|---|
| Lookup дилеров | Возвращает реестр `d0_diler` — id, name, domain, balance, country, city, currency, status, ответственный пользователь | api (ROLE 6), admin |
| Lookup дистрибьюторов | Возвращает строки `d0_distributor` для партнёрской отчётности | api, admin |
| Lookups валют / стран / городов | Мастер-географические и денежные справочные данные | api, admin |
| Lookup пакетов | Каталог тарифных пакетов (`d0_package`), используемый SD-app для рендеринга экрана покупки лицензии | api, admin |
| Lookup пользователей | Справочник операторов/менеджеров sd-billing (без учётных записей API и партнёров) | api, admin |
| Lookup страновых продаж | Агрегация продаж по стране для партнёрских дашбордов | api, admin |
| Field allow-list | Каждый эндпоинт объявляет свой `getFields()` allow-list; неизвестные поля удаляются до построения SQL | n/a |

## Каталог

```
protected/modules/directory/
  DirectoryModule.php
  controllers/
    ApiController.php           (1 тонкий контроллер; actions() мапит на 8 классов действий)
  actions/
    CityAction.php
    CountryAction.php
    CountrysaleAction.php
    CurrencyAction.php
    DealerAction.php
    DistributorAction.php
    PackageAction.php
    UserAction.php
```

## Контроллеры

| Контроллер | Назначение | Действия | Авторизация |
|---|---|---|---|
| `ApiController` | Единый диспетчер для восьми lookup-эндпоинтов | `get-dealers`, `get-distributors`, `get-currencies`, `get-countries`, `get-cities`, `get-packages`, `get-users`, `get-countrysales` | Каждое действие вызывает `$this->authenticate()` в собственном `run()` — базовый класс `ApiAction` реализует проверку авторизации (token-based, partner-key или сессия оператора) |

### Карта `actions()`

У `ApiController` нет inline action-методов. `actions()` Yii возвращает карту:

| Маршрут | Класс действия | Путь |
|---|---|---|
| `directory/api/get-dealers` | `DealerAction` | `actions/DealerAction.php` |
| `directory/api/get-distributors` | `DistributorAction` | `actions/DistributorAction.php` |
| `directory/api/get-currencies` | `CurrencyAction` | `actions/CurrencyAction.php` |
| `directory/api/get-countries` | `CountryAction` | `actions/CountryAction.php` |
| `directory/api/get-cities` | `CityAction` | `actions/CityAction.php` |
| `directory/api/get-packages` | `PackageAction` | `actions/PackageAction.php` |
| `directory/api/get-users` | `UserAction` | `actions/UserAction.php` |
| `directory/api/get-countrysales` | `CountrysaleAction` | `actions/CountrysaleAction.php` |

## Контракт действия

Каждое действие наследуется от `ApiAction` и следует одному пятишаговому рецепту (см. `DealerAction.php` как канонический пример):

```mermaid
flowchart LR
  Req[POST /directory/api/get-X] --> Auth[authenticate]
  Auth --> Method{POST?}
  Method -- no --> M405[405 Method Not Allowed]
  Method -- yes --> Parse[getPostData]
  Parse --> Val[Validator.validateFields<br/>против allow-list getFields]
  Val --> ValOk{ok?}
  ValOk -- no --> Err[sendError]
  ValOk -- yes --> SQL[SELECT поля FROM таблица]
  SQL --> Resp[sendResult строки]

  classDef action  fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success fill:#dcfce7,stroke:#166534,color:#000
  classDef reject  fill:#fee2e2,stroke:#991b1b,color:#000
  class Auth,Parse,Val,SQL action
  class Resp success
  class M405,Err reject
```

### Запрос

```
POST /directory/api/get-dealers
Headers: Authorization: Bearer :token:
Content-Type: application/json
Body: { "fields": ["id", "name", "domain"] }
```

### Ответ

```json
{
  "success": true,
  "data": [
    { "id": 12, "name": "Dealer Inc", "domain": "dealer.example.com" }
  ]
}
```

### Field allow-list (пример DealerAction)

| Ключ поля | SQL-выражение |
|---|---|
| `id` | `dil.ID AS id` |
| `name` | `dil.NAME AS name` |
| `domain` | `dil.DOMAIN AS domain` |
| `balance` | `dil.BALANS AS balance` |
| `country_id` | `dil.COUNTRY_ID AS country_id` |
| `city_id` | `dil.CITY_ID AS city_id` |
| `currency_id` | `dil.CURRENCY_ID AS currency_id` |
| `group_id` | `dil.GROUP_ID AS group_id` |
| `active_to` | `dil.ACTIVE_TO AS active_to` |
| `status` | `CASE dil.STATUS WHEN 10 THEN "active" WHEN 20 THEN "deleted" WHEN 30 THEN "archive" ELSE "unknown" END AS status` |
| `responsible_id` | `dil.USER_ID AS responsible_id` |
| `created_at` | `dil.CREATED_AT AS created_at` |
| `updated_at` | `dil.UPDATED_AT AS updated_at` |

Каждое другое действие объявляет свой `getFields()`, соответствующий его исходной таблице. Запрос с ключом не из allow-list либо тихо проваливается, либо возвращает ошибку с `details`, перечисляющими неизвестные ключи — в зависимости от политики `Validator::validateFields`.

## Точки взаимодействия с другими модулями

- **Модуль `api`** имеет собственные License/Click/Payme эндпоинты с другой авторизацией (константа TOKEN, проверка подписи шлюза). `directory` — единственный модуль, спроектированный для партнёрского опроса со стандартной цепочкой авторизации `ApiAction`.
- **Модуль `partner`** потребляет эти эндпоинты внутренне — портал самообслуживания партнёра рендерит списки дилеров/дистрибьюторов, вызывая действия `directory`, а не обращаясь к underlying-моделям напрямую.
- **Значения `d0_diler.STATUS`** в ответе дилера CASE-мапятся на строки (`active`/`deleted`/`archive`). Потребители должны рассматривать статус как строковое перечисление, не целое.
- **Определения пакетов `d0_package`**, возвращаемые здесь, — канонический источник имён тарифов и цен, показываемых в потоке покупки лицензии SD-app.

## Подводные камни

- **Только `POST`.** Каждое действие проверяет `$this->method !== 'POST'` и возвращает `405 Method Not Allowed` для GET. Вызывающие, привыкшие к REST-соглашениям, могут удивиться — это JSON-RPC-стиль "get-X" эндпоинты.
- **Нет пагинации.** Действия выпускают `SELECT * FROM ...` без `LIMIT`. `d0_diler` с 10 000 строк возвращает 10 000 строк. Добавьте фильтр `LIMIT` на стороне вызывающего или примите полное сканирование таблицы.
- **Нет фильтра удалённых строк в большинстве действий.** `DealerAction` не исключает дилеров со `STATUS = 20` (удалённых) — возвращает их со `status: "deleted"`. Потребители должны фильтровать явно.
- **Field allow-list — единственная безопасность на уровне колонки.** Новая колонка, добавленная в `d0_diler`, не утечёт в ответы, пока кто-то не добавит её в `getFields()`. Это особенность, не баг — но это значит, что новые колонки требуют изменений в коде, чтобы их экспонировать.
- **Семантика `authenticate()` живёт в базовом `ApiAction`.** Добавление нового действия directory означает наследование этой авторизации автоматически, но переименование или перенос базового класса тихо сломает каждый эндпоинт, если наследование сломается.
- **Маппинг строки статуса дублируется в CASE-выражениях.** Редактирование целых значений `d0_diler.STATUS` требует обновления `CASE` в `DealerAction::getFields()` тоже.
- **`getPostData()` возвращает то, что прислал клиент.** Нет валидации схемы помимо field allow-list — некорректный массив `fields` может вызвать `validateFields` возвращать `{message: ..., details: ...}`, что действие пересылает, но другие некорректные тела проходят.

## См. также

- [модуль api](./api.md) — эндпоинты Click/Payme/Paynet с шлюз-специфичной авторизацией
- [модуль partner](./partner.md) — внутренний потребитель directory-эндпоинтов
- [Domain model](../domain-model.md) — схемы `d0_diler`, `d0_package`, `d0_currency`, `d0_country`
- Источник: `protected/modules/directory/controllers/ApiController.php` и `protected/modules/directory/actions/`
