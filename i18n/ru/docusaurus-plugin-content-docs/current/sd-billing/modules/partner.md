---
sidebar_position: 7
title: модуль partner
audience: [engineering, partners, hq-admin]
summary: Портал самообслуживания партнёра. Пять контроллеров и восемь действий позволяют пользователям с ROLE_PARTNER видеть и слегка управлять назначенными им дилерами, плюс читать данные подписок, платежей и отчётов, scoped к дилерам, которыми они владеют (через Diler.SALE_ID).
topics: [sd-billing, partner, self-service, rbac, dealer]
---

# Модуль `partner` в sd-billing

Модуль `partner` — портал самообслуживания для торговых партнёров. Партнёр — это пользователь биллинга с `ROLE = ROLE_PARTNER`. Когда такой пользователь логинится, глобальный фильтр `PartnerAccessService::checkAccess` ограничивает его этим модулем плюс модулем `directory`, страницей лендинга `dashboard/dashboard/index` и `site/*` для логина и логаута. Всё за пределами этого whitelist выбрасывает `CHttpException(403)`.

Портал показывает партнёру только дилеров, которыми он владеет. Владение отслеживается через `Diler.SALE_ID` — внешний ключ в строке дилера, указывающий на `User.USER_ID` партнёра. Каждый list-запрос в этом модуле фильтрует на эту колонку, когда `Yii::app()->user->isPartner()` истинно; admin-просмотрщики видят всех дилеров, чей `SALE_ID` принадлежит любому пользователю с ролью партнёра.

Пять контроллеров, восемь действий. Тот же паттерн кебаб-кейс класса действий, используемый в другом месте sd-billing: контроллеры объявляют маршруты в `actions()` и делегируют standalone классам под `application.modules.partner.actions.*`.

## Ключевые возможности

| Возможность | Что делает | Scoping |
|---|---|---|
| Самоуправление дилерами | Список, get, создание, обновление дилера, назначенного партнёру | `Diler.SALE_ID = current_user.USER_ID` для партнёров; все дилеры с SALE_ID для админов |
| Представление подписок дилера | Список подписок на дилера, рендерящийся в UI партнёра | дилер должен принадлежать вызывающему партнёру |
| Представление платежей дилера | История платежей на дилера | дилер должен принадлежать вызывающему партнёру |
| Отчёт по подпискам | Ролл-ап подписок по всем дилерам партнёра | отфильтровано по SALE_ID соединённых дилеров |
| Жёстко прописанный allowlist маршрутов | Пользователи с ролью партнёра не могут навигировать вне этого модуля + малый whitelist | принудительно глобально через `PartnerAccessService` |

## Каталог

```
protected/modules/partner/
  controllers/
    DealerController.php          (4 маршрута, наследует VController)
    SubscriptionController.php    (1 маршрут + 1 inline view-действие)
    PaymentController.php         (1 маршрут + 1 inline view-действие)
    ReportController.php          (1 маршрут)
    ViewController.php            (2 inline view-действия)
  actions/
    dealer/
      DealerListAction.php
      DealerGetAction.php
      DealerCreateAction.php
      DealerUpdateAction.php
    subscription/
      DealerSubscriptionListAction.php
    payment/
      DealerPaymentListAction.php
    report/
      SubscriptionListAction.php
  views/
    payment/dealer.php
    subscription/dealer.php
    view/dealer.php
    view/subscription.php

# За пределами модуля, но load-bearing
protected/components/PartnerAccessService.php       # глобальный фильтр
protected/components/VController.php                # перенаправляет гостей на /site/login
```

`VController::init()` делает одну вещь: если пользователь — гость, перенаправляет на `/site/login`. `DealerController` наследует его; остальные наследуют простой `Controller`. Цепочка фильтров `Controller` всё ещё запускает `PartnerAccessService::checkAccess`, поэтому практическая разница — только редирект для гостя.

## Контроллеры

| Контроллер | Назначение | Действия | Авторизация |
|---|---|---|---|
| `DealerController` | Дилер CRUD, scoped к партнёру | `list`, `get`, `create`, `update` (всё через карту `actions()`) | `authorize([], ['operation.partner.dealer', Access::SHOW or CREATE or UPDATE])` на действие; ветка только для партнёра по `Yii::app()->user->isPartner()` |
| `SubscriptionController` | Данные подписок дилера | `dealer-subscription-list` (AJAX) + `actionDealer` (рендер представления) | `operation.partner.dealer` SHOW |
| `PaymentController` | Данные платежей дилера | `dealer-payment-list` (AJAX) + `actionDealer` (рендер представления) | `operation.partner.dealer` SHOW |
| `ReportController` | Кросс-дилер отчёт | `subscription-list` (AJAX) | `operation.partner.report.subscription` SHOW |
| `ViewController` | Рендер входных страниц | `actionSubscription`, `actionDealer` | `Access::check('operation.partner.report.subscription' / 'operation.partner.dealer', Access::SHOW)` |

### Маршруты `DealerController`

Все четыре маршрута — POST-by-default-XHR эндпоинты, зарегистрированные в `actions()`. Каждый класс действия наследует `ApiAction` и начинается с `$this->authenticate()` затем `$this->authorize(...)`.

| Маршрут | Класс действия | Метод | Что делает |
|---|---|---|---|
| `list` | `DealerListAction` | GET | Возвращает список дилеров. Ветка партнёра фильтрует по `dil.SALE_ID = current_user.USER_ID`. Ветка админа возвращает дилеров, чей `SALE_ID` принадлежит любому пользователю с `ROLE = ROLE_PARTNER`. Результат включает `user_role`, чтобы UI мог скрывать действия только для партнёров для админов |
| `get` | `DealerGetAction` | GET | Деталь одного дилера. Отказывает, если только вызывающий — не партнёр (или админ в другом месте) — `if (!$this->user->isPartner()) { ... }` — первый гейт внутри действия |
| `create` | `DealerCreateAction` | POST | Вставляет строку `Diler` с `SALE_ID = current_user.USER_ID`. Тот же гейт только для партнёра |
| `update` | `DealerUpdateAction` | POST | Обновляет поля существующего дилера. Гейт только для партнёра. Вызывающий должен владеть дилером через `SALE_ID` |

Возвращаемая строка дилера несёт `id, name, host, domain, partner_name, balance, city_id, currency_id, active_to, status, credit_amount, credit_date, min_license, created_at, updated_at`. `partner_name` — это соединённый `User.NAME` для `SALE_ID` — полезно только в ветке админа.

### Действия `SubscriptionController`

| Маршрут или действие | Метод | Что делает |
|---|---|---|
| `dealer-subscription-list` | XHR | `DealerSubscriptionListAction`. Возвращает строки подписок для одного дилера. Вызывающий должен владеть дилером (ветка партнёра) или быть админом |
| `actionDealer` | GET | Рендерит `subscription/dealer.php` — оболочку представления подписок на дилера |

### Действия `PaymentController`

| Маршрут или действие | Метод | Что делает |
|---|---|---|
| `dealer-payment-list` | XHR | `DealerPaymentListAction`. Возвращает строки платежей для одного дилера. Тот же гейт владения |
| `actionDealer` | GET | Рендерит `payment/dealer.php` |

### Действия `ReportController`

| Маршрут | Метод | Что делает |
|---|---|---|
| `subscription-list` | XHR | `SubscriptionListAction`. Кросс-дилер отчёт по подпискам. Ветка партнёра соединяет с `Diler` и фильтрует на `SALE_ID = current_user`. Гейтится `operation.partner.report.subscription` SHOW |

### Действия `ViewController`

| Действие | Что делает |
|---|---|
| `actionSubscription` | Рендерит оболочку страницы отчёта о подписках партнёра. `Access::check('operation.partner.report.subscription', Access::SHOW)` |
| `actionDealer` | Рендерит оболочку страницы списка дилеров партнёра. `Access::check('operation.partner.dealer', Access::SHOW)` |

## Поток запроса партнёра

```mermaid
sequenceDiagram
  participant U as Браузер партнёра
  participant Site as site/login
  participant Filt as PartnerAccessService.checkAccess
  participant V as ViewController.dealer
  participant Api as DealerController.list
  participant DB as биллинг DB

  U->>Site: POST учётные данные
  Site-->>U: cookie-сессия
  U->>V: GET /partner/view/dealer
  V->>Filt: цепочка фильтров
  Filt-->>V: разрешить (module = partner)
  V-->>U: рендерит dealer.php

  U->>Api: GET /partner/dealer/list
  Api->>Filt: цепочка фильтров
  Filt-->>Api: разрешить
  Api->>Api: authenticate + authorize(operation.partner.dealer, SHOW)
  Api->>DB: SELECT FROM d0_diler WHERE SALE_ID = :user_id
  DB-->>Api: строки
  Api-->>U: JSON { dealers, user_role }

  U->>Api: POST /partner/dashboard/dashboard/index (попытка убежать)
  Api->>Filt: цепочка фильтров
  Filt-->>U: HTTP 403 (только dashboard/dashboard/index в whitelist; другие dashboard sub-paths отклонены)
```

Фильтр `PartnerAccessService::checkAccess` — load-bearing деталь. Он проверяет `Yii::app()->user->getUser()->isPartner()` и затем сравнивает текущий `module/controller/action` с allowlist:

- `module === 'partner'` — разрешить
- `module === 'directory'` — разрешить
- `controllerId === 'site'` — разрешить
- `module === 'dashboard' && controllerId === 'dashboard' && actionId === 'index'` — разрешить
- всё остальное — выбросить `CHttpException(403)`

## Точки взаимодействия с другими модулями

- **Модуль `access`** владеет ключами прав, проверяемыми здесь: `operation.partner.dealer`, `operation.partner.report.subscription`. Ролевое значение по умолчанию для `ROLE_PARTNER` должно предоставлять SHOW на эти ключи, иначе партнёры не могут использовать свой собственный портал. См. [модуль access](./access.md).
- **Модуль `directory`** в allowlist'е `PartnerAccessService`, потому что UI партнёра нуждается в поиске городов, валют, дистрибьюторов. Без этого allowlist'а dropdowns получают 403.
- **Модуль `dashboard`** — достижим только маршрут `dashboard/dashboard/index`. Партнёр, нажимающий на любую другую ссылку dashboard, получает HTTP 403.
- **Модуль `operation`** владеет таблицами `Subscription`, `Payment`, `Diler`, из которых читает этот модуль. Мутации со стороны партнёра `DealerCreateAction` и `DealerUpdateAction` пишут прямо в `d0_diler`. Никакой operation-валидации между двумя нет.
- **Модуль `api`** не используется порталом партнёра напрямую, но дилеры, видимые партнёру, — это те же строки `Diler`, синхронизируемые через `api/LicenseController`.

## Подводные камни

- **`SALE_ID` — единственный ключ владения.** Если `SALE_ID` null или указывает на не-партнёра, дилер никогда не появляется в списке партнёра — и никогда не появляется в ветке админа (которая фильтрует по `SALE_ID IN (...partner users)`). Новые дилеры, добавленные вне этого модуля, должны иметь `SALE_ID`, установленный явно.
- **Глобальный фильтр исторически был закомментирован.** См. [обзор модулей](../modules.md) — `PartnerAccessService::checkAccess` ранее обходился в базовом контроллере, оставляя пользователей с ролью партнёра свободно навигировать всю админ-аппу. Проверьте, что место вызова живо, перед тем как зависеть от него.
- **`DealerCreateAction` пишет `SALE_ID = current_user.USER_ID`.** Админ, вызывающий `create` от имени партнёра, всё равно получает USER_ID админа, проштампованным. Чтобы назначить дилера конкретному партнёру, передайте `sale_id` явно или обновите после создания.
- **Списки подписок и платежей доверяют ID дилера из запроса.** Проверка владения — "является ли вызывающий партнёром", но не всегда "владеет ли вызывающий дилером X". Подтвердите в `DealerSubscriptionListAction` и `DealerPaymentListAction`, что параметр `dealer_id` сверяется с `SALE_ID`, перед тем как зависеть от scoping'а.
- **`ViewController::actionSubscription` и `actionDealer` используют `Access::check`.** AJAX-контроллеры используют `authorize` (из `ApiAction`). Два пути читают одни и те же ключи прав, но режимы отказа различаются — `Access::check` выбрасывает `CHttpException(403)`, `authorize` возвращает JSON `{success: false, ...}`.
- **`DealerController` наследует `VController`, остальные наследуют `Controller`.** `VController::init` перенаправляет гостей на `/site/login`; остальные полагаются на цепочку фильтров. Несоответствующее наследование значит, что поведение для гостя различается по URL-пути.
- **Allowlist `directory` широкий.** Партнёр может читать каждый directory, который модуль `directory` экспонирует — города, валюты, дистрибьюторы, типы пакетов. Если какой-либо directory экспонирует чувствительные данные через свои API-эндпоинты, партнёры могут их прочитать.

## См. также

- [Обзор модулей](../modules.md) — раздел `partner` объясняет роль и историческое состояние фильтра
- [модуль access](./access.md) — ключи прав, гейтящиеся здесь
- [Auth and access](../auth-and-access.md) — как назначаются `ROLE_PARTNER` и `User.SALE_ID`
- [Security landmines](../security-landmines.md) — историческая проблема обхода фильтра
- [Operation subscription workflow](../workflows/operation-subscription.md) — источник истины для строк подписок, показываемых здесь
- [Operation payment workflow](../workflows/operation-payment.md) — то же для платежей
