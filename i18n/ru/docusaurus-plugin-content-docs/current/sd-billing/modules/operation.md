---
sidebar_position: 11
title: "operation · HQ-админ модуль"
audience: Backend-инженеры, QA, HQ ops, sales-admin
summary: 10 контроллеров, 41 действие/суб-действие. Поверхность повседневной HQ-админки — пакеты, тарифы, подписки, платежи, blacklist дилеров и планировщик клиентских уведомлений. Где каталог лицензий встречается с журналом дилеров.
topics: [sd-billing, operation, hq-admin, subscription, payment, package, tariff, blacklist, notification]
---

# Модуль `operation`

`sd-billing/protected/modules/operation/` — это **поверхность HQ-админа**
sd-billing. Почти каждое горячее сочетание клавиш, которое нажимает
ops-пользователь SalesDoctor, живёт здесь — определение того, за что
платит дилер (Package, Tariff), фиксация того, что он заплатил
(Payment, Subscription), снятие с поддержки (Blacklist) и
планирование напоминаний, которые предупреждают его перед тем, как он
попадёт в чёрный список (Notification).

Эта страница — **обзор** — для форм фильтров, SQL, скриншотов и
крайних случаев см. workflow-страницы по конкретным контроллерам.

## Каталог контроллеров

10 контроллеров. У шести из них уже есть выделенная workflow-страница;
оставшиеся четыре — `PackageSMPro`, `SubscriptionSMPro`, `Relation` и
`View` — задокументированы inline ниже.

| Контроллер | Назначение | Действия | Страница workflow |
|---|---|---:|---|
| `PaymentController` | Журнал платежей, обращённый к дилерам (сторона прихода). | 4 | [operation-payment](/docs/sd-billing/workflows/operation-payment) |
| `SubscriptionController` | Активные подписки на дилера — создание, обмен, расчёт бонуса, удаление. | 7 | [operation-subscription](/docs/sd-billing/workflows/operation-subscription) |
| `PackageController` | Каталог пакетов (бандлы лицензий, длительности, аддоны). | 4 | [operation-package](/docs/sd-billing/workflows/operation-package) |
| `TariffController` | Матрица тарифов — сколько стоит каждый пакет на страну/валюту. | 4 | [operation-tariff](/docs/sd-billing/workflows/operation-tariff) |
| `BlacklistController` | Добавление/удаление/список в blacklist дилеров — гейтит продление лицензии. | 3 | [operation-blacklist](/docs/sd-billing/workflows/operation-blacklist) |
| `NotificationController` | Правила и отправитель уведомлений дилерам (напоминания, предупреждения об истечении). | 10 | [operation-notification-rules](/docs/sd-billing/workflows/operation-notification-rules) |
| `PackageSMProController` | Каталог SMPro / чатбот-пакетов (выделен из Package). | 4 | — (см. ниже) |
| `SubscriptionSMProController` | Журнал подписок SMPro / чатбота. | 4 | — (см. ниже) |
| `RelationController` | Назначение дилер-пакет ("какие пакеты предложены дилеру"). | 5 | — (см. ниже) |
| `ViewController` | Тонкие лендинги — индекс тарифов, индекс blacklist. | 2 | — (см. ниже) |

Всего: 47 записей, считая методы `actionFoo` и классы действий, отображённые через `actions()`. Источник: `protected/modules/operation/controllers/*Controller.php` и `protected/modules/operation/actions/*/`.

## Общие механики

Модуль operation читает/пишет в **HQ-журнал БД** — таблицы
`d0_payment`, `d0_subscription`, `d0_package`, `d0_diler`,
`d0_dealer_blacklist`, `d0_notification`. Здесь нет fan-out по
тенантам — sd-billing САМ является тенантом для этих таблиц.

Каждый контроллер следует одной и той же форме Yii-1:

1. `actionIndex` рендерит страницу фильтра/списка. Данные выпадающих
   списков собираются `QueryBuilder::selectAll()` по `Country`, `City`,
   `Currency`, `Diler`, `Distributor`, `Package`, `User`.
2. Vue-таблица бьёт `actionGetData` через POST с JSON фильтра.
3. Мутации идут через `actionCreateOrUpdate` (upsert) и
   `actionDelete` / `actionDeleteOne`.
4. Доступ проверяется в начале каждого действия через
   `Access::check('operation.<area>.<key>', Access::SHOW|CREATE|UPDATE|DELETE)`.
5. `VController` (Vue-base) обрабатывает JSON-конверт; легаси-контроллеры
   наследуют простой `Controller` и рендерят twig/PHP представления
   напрямую.

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ-пользователь
  participant W as operation-контроллер
  participant DB as журнал d0_ БД
  participant N as cron уведомлений

  U->>W: GET /operation/<ctrl>/index
  W->>DB: данные выпадающих (Country, Currency, Diler, ...)
  W-->>U: HTML + Vue-оболочка
  U->>W: POST /operation/<ctrl>/getData (фильтры)
  W->>DB: SQL через QueryBuilder
  W-->>U: JSON-строки
  U->>W: POST /operation/<ctrl>/createOrUpdate
  W->>DB: BEGIN; INSERT/UPDATE; COMMIT
  W-->>U: {success, message}
  N->>DB: SELECT d0_notification WHERE due
  N->>DB: send + mark COMPLETED
```

## Каскад Package → Tariff → Subscription → Payment

Четыре основные таблицы образуют строгий каскад слева направо:

```mermaid
flowchart LR
  A[d0_package<br/>SKU бандла лицензий] --> B[d0_tariff<br/>цена на страну / валюту]
  B --> C[d0_subscription<br/>дилер активирует пакет на N месяцев]
  C --> D[d0_payment<br/>событие наличных, привязанное к подписке]
  D -.просрочено и не оплачено.-> E[d0_dealer_blacklist<br/>поддержка приостановлена]
  E -.предупреждение перед блокировкой.-> F[d0_notification<br/>запланированное уведомление дилера]
```

- **Package**-строки — это неизменяемые каталог-SKU, создаваемые в
  `PackageController::actionCreateOrUpdate`. Пакет, залоченный в
  активной Subscription, не может быть отредактирован — флаг
  `changeable` в SQL списка — `NOT EXISTS (SELECT 1 FROM d0_subscription ...)`.
- **Tariff**-строки оценивают Package для пары `(country, currency)`.
  Хранятся как отдельные строки в `d0_tariff`; управляются через
  классы действий `TariffController` (`TariffCreateAction`,
  `TariffUpdateAction`).
- **Subscription**-строки выпускаются, когда дилер платит за Package.
  `SubscriptionCreateAction` пишет `d0_subscription`, затем
  `PaymentController::actionCreateOrUpdate` (или поток cashbox) пишет
  совпадающую строку `d0_payment`.
- **Payment** с `TYPE = 10` — это платёж за лицензию, который "питает"
  дату `ACTIVE_TO` подписки. Другие типы (приход, безналичный,
  расчёт с дистрибьютором) проходят через ту же таблицу.
- **Blacklist** добавляется вручную из `BlacklistController`, но также
  автоматически предлагается отчётом `operation/report/Catchers`.
- **Notification** планирует будущее сообщение дилеру. Отправитель
  живёт в `NotificationController::actionSend` (cron) и помечает строки
  `COMPLETED` после доставки.

## Топ контроллеры (детально)

### `PaymentController` (4 действия)

Журнал прихода. Перечисляет каждую строку `d0_payment` с фильтрами по
типу (лицензия, услуга, ручной расчёт, расчёт с дистрибьютором) и по
диапазону дат. Workflow-детали: [operation-payment](/docs/sd-billing/workflows/operation-payment).

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит страницу списка платежей. Загружает дистрибьюторов, дилеров, кассы, валюты, типы платежей и собственные кассы дилера (отфильтрованные по `ACCESS_CASHBOX` или владению). |
| `actionGetData` | Постраничные строки для Vue-таблицы. Фильтры по типу, дилеру, дате, кассе. |
| `actionCreateOrUpdate` | Upsert строки платежа. Также пишет соответствующее движение кассы. |
| `actionDelete` | Soft-удаление (`IS_DELETED = 1`); строка кассы реверсируется в той же транзакции. |

Доступ: `operation.dealer.payment` (SHOW / CREATE / UPDATE / DELETE).

### `SubscriptionController` (7 суб-действий)

Простой `Controller`, который делегирует всё классам действий в
`actions/subscription/`. Workflow-детали: [operation-subscription](/docs/sd-billing/workflows/operation-subscription).

| Ключ действия | Класс действия | Назначение |
|---|---|---|
| `list` | `SubscriptionListAction` | Постраничный список подписок на дилера. |
| `info` | `SubscriptionInfoAction` | Деталь-панель (даты, количество, пакет, оплаченная сумма). |
| `create` | `SubscriptionCreateAction` | Выпускает новую строку подписки. Вычисляет `ACTIVE_TO` из `COUNT` (месяцы) × тариф. |
| `update` | `SubscriptionUpdateAction` | Редактирует существующую подписку (count, dates, package). |
| `delete` | `SubscriptionDeleteAction` | Soft-удалить подписку. |
| `calculate-bonus` | `SubscriptionCalculateBonusAction` | Вычислить бонус за продление для дилера. |
| `exchange` | `SubscriptionExchangeAction` | Поменять текущий пакет дилера в середине цикла (пропорционально). |

### `PackageController` (4 действия)

Каталог бандлов лицензий. "Не-SMPro" пакеты — лицензии SalesDoctor app, тарифные планы чатботов, сервисные бандлы. Доступ:
`operation.package.index`. Оболочка страницы `actionIndex` загружает
валюты, типы package/client/subscription и поддерживает `?view=old`.
`actionGetData` экспонирует флаг `changeable` = `NOT EXISTS (SELECT 1
FROM d0_subscription WHERE PACKAGE_ID = p.ID)`. `actionCreateOrUpdate`
валидирует против `Package::model()->getTypes()` и т. д.
`actionDeleteOne` hard-удаляет только когда ни одна Subscription не
указывает на него. SMPro-пакеты в `PackageSMProController`.

### `TariffController` (4 суб-действия)

Простой `Controller`. Мапит на `actions/tariff/*` — `TariffListAction`
(матрица на пакет/страну), `TariffCreateAction` (добавить кортеж
`(package, country, currency, amount)`), `TariffUpdateAction`,
`TariffDeleteAction`. Оболочка рендера — `ViewController::actionTariff`.
Workflow-детали: [operation-tariff](/docs/sd-billing/workflows/operation-tariff).

### `BlacklistController` (3 суб-действия)

Простой `Controller`, мапящий на `actions/blacklist/*` —
`BlacklistListAction` (постраничный с причиной/продавцом/датой),
`BlacklistAddAction` (код причины + комментарий + опциональная
приостановка поддержки), `BlacklistRemoveAction`. Оболочка рендера —
`ViewController::actionBlacklist`, который предзагружает причины,
дистрибьюторов, страны, города, валюты и продавцов. Workflow-детали:
[operation-blacklist](/docs/sd-billing/workflows/operation-blacklist).

### `NotificationController` (10 действий)

Планировщик напоминаний/предупреждений об истечении. Workflow-детали:
[operation-notification-rules](/docs/sd-billing/workflows/operation-notification-rules).

| Действие | Назначение |
|---|---|
| `actionIndex` | Легаси одностраничное представление списка (`IndexOld`). |
| `actionIndexNew` | Vue-табличный список с флагом режима form-page. |
| `actionForm` | Standalone-страница формы (`formPage`) для создания/редактирования. Загружает `editItem`, когда задан `?id=`. |
| `actionGetData` | Постраничный список уведомлений. |
| `actionCreateOrUpdate` | Upsert правила запланированного уведомления. |
| `actionSend` | Диспетчеризовать строку через настроенный канал (TG / SMS / Email). Используется оператором и cron'ом. |
| `actionPost` | Пометить черновик уведомления как "готов к отправке". |
| `actionDelete` | Массово удалить черновики. |
| `actionDeleteOne` | Удалить одно уведомление (отклоняется, если уже отправлено). |
| `actionCompleted` | Список исторических/отправленных уведомлений. |

## Контроллеры без страницы workflow (задокументированы здесь)

### `PackageSMProController` (4 действия)

Та же форма, что и `PackageController`, но scoped к SMPro-пакетам —
`SUBSCRIP_SMPRO_USER` и `SUBSCRIP_SMPRO_BOT`. Выделен так, чтобы
SMPro-команда тарифов могла курировать свой каталог, не трогая
основной каталог лицензий.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит список SMPro-пакетов. Загружает валюты, SMPro-типы, SMPro-типы подписок. |
| `actionGetData` | Перечисляет только пакеты с `SUBSCRIP_TYPE IN (SMPRO_USER, SMPRO_BOT)`. |
| `actionCreateOrUpdate` | Upsert. Валидирует против SMPro-only энумов. По умолчанию `PACKAGE_TYPE = PAID`, `CLIENT_TYPE = PRIVATE`. |
| `actionDeleteOne` | Hard-удаление с проверкой отсутствия подписки. |

Ключ доступа: `operation.package.smpro`.

### `SubscriptionSMProController` (4 действия)

Представление прихода для подписок SMPro. В отличие от
`SubscriptionController`, этот контроллер — прямые методы `actionX`
(не делегированные классам действий) и только читает — соединяет
`d0_subscription` с `d0_payment` (TYPE = 10), отфильтровано по
SMPro-пакетам.

| Действие | Назначение |
|---|---|
| `actionIndex` | Страница списка. Загружает пакеты, дилеров, типы подписок SMPro. |
| `actionGetData` | Постраничные строки подписок SMPro для окна дат. |
| `actionCreate` | Выпустить подписку SMPro. |
| `actionDelete` | Soft-удалить. |

Ключ доступа: `operation.subscription.smpro`.

### `RelationController` (5 действий)

Управляет **назначением дилер-пакет** — какие пакеты предложены
каждому дилеру в их кабинете. Без строки в `d0_diler_package`
дилер не может выбрать этот пакет при продлении.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит менеджер связей. Загружает пакеты, дилеров, дистрибьюторов, типы пакетов, типы подписок. |
| `actionGetData` | Список строк из `d0_diler_package`, соединённый с `d0_diler` и `d0_package`. |
| `actionCreateOrUpdate` | Массово назначить пакет нескольким дилерам в одной транзакции. Пропускает дилеров, у которых уже есть связь. |
| `actionDeleteOne` | Удалить связь `(dealer, package)`. |
| `actionShare` | Поделиться сохранённым набором связей с другим HQ-пользователем (используется для копирования предложений пакетов между странами). |

Ключ доступа: `operation.dealer.package.index`.

### `ViewController` (2 действия)

Тонкий рендерер лендингов для двух областей, чьи данные живут в классах
действий (Tariff, Blacklist). Существует так, чтобы Yii URL-правилам
не приходилось round-trip'ить через `TariffController::list`, чтобы
просто рендерить HTML-оболочку.

| Действие | Назначение |
|---|---|
| `actionTariff` | Рендерит Vue-оболочку матрицы тарифов. Доступ: `operation.tariff.index`. |
| `actionBlacklist` | Рендерит Vue-оболочку blacklist. Предзагружает причины, дистрибьюторов, страны, города, валюты, продавцов. Доступ: `operation.dealer.blacklist`. |

## Точки взаимодействия с другими модулями

| Читает из | Используется |
|---|---|
| модуль `cashbox` (`Cashbox`, `CashboxMovement`) | `PaymentController::actionIndex` фильтрует на собственные кассы пользователя; `actionCreateOrUpdate` пишет соответствующее движение кассы. |
| модуль `setting` (`Country`, `City`, `Currency`) | Все контроллеры — данные выпадающих списков. См. [модуль setting](/docs/sd-billing/modules/setting). |
| модуль `directory` (`Diler`, `Distributor`, `DealerBlacklist`) | Каталоги дилеров/дистрибьюторов и хранилище blacklist. |
| модуль `notification` (адаптеры каналов) | `NotificationController::actionSend` делегирует отправителю TG/SMS/Email. См. [notifications](/docs/sd-billing/notifications). |
| `report.Catchers` | Отчёт "потенциальный blacklist" предлагает дилеров для добавления через `BlacklistAddAction`. |
| `report.ActiveCustomers` | Считает активные подписки, выпущенные через этот модуль. |

## Подводные камни

- **`PackageController` vs `PackageSMProController` — отдельные
  каталоги.** Они разделяют `d0_package`, но партиционируют по
  `SUBSCRIP_TYPE`. Редактирование неправильного контроллера всплывёт
  ошибку валидации "subscription type is not found" из
  `Package::model()->getSubscripTypes()`.
- **Edit-lock через флаг `changeable`.** Package или Tariff с хотя бы
  одной подпиской, указывающей на него, не может быть отредактирован.
  SQL списка экспонирует `changeable = NOT EXISTS (SELECT 1 FROM
  d0_subscription WHERE PACKAGE_ID = p.ID)`. Фронт-энд серит кнопку
  редактирования — бэкенд проверяет повторно перед записью.
- **Soft-удаление платежа — не только `IS_DELETED = 1`.** Движение
  кассы, созданное вместе с платежом, должно быть реверсировано в
  той же транзакции, иначе баланс наличных дилера дрейфует. См.
  [balance-and-money-math](/docs/sd-billing/balance-and-money-math).
- **`actionSend` уведомления — cron-callable.** Он не принимает
  авторизацию, когда вызывается из in-process планировщика. Не
  экспонируйте его на публичном маршруте — он отправит всем строкам,
  которые due, независимо от вызывающего.
- **`SubscriptionExchangeAction` делает pro-ration.** Он не просто
  свопает `PACKAGE_ID`; он закрывает старую подписку на дату обмена,
  вычисляет неиспользованную долю как кредит и выпускает новую
  подписку на оставшиеся месяцы. Сторона платежа остаётся той же —
  никакой новой строки `d0_payment`.
- **`RelationController::actionShare` — односторонний.** Sharing
  копирует набор связей в представление целевого пользователя; более
  поздние правки на стороне источника не распространяются. Поделитесь
  снова, чтобы пересинхронизировать.
- **Действия `ViewController` — чистый рендер — нет записей данных.**
  Любая мутация состояния должна идти через соответствующий доменный
  контроллер. Не добавляйте SQL в ViewController.
- **`actionForm` vs `actionIndexNew` в Notification.** Они делят одну
  модель, но рендерят разные раскладки. Флаг `formPage` говорит
  Vue-оболочке, монтировать ли сетку списка или редактор.
  Несоответствующий флаг = пустая страница.

## См. также

Глубокие workflow: [operation-payment](/docs/sd-billing/workflows/operation-payment), [operation-subscription](/docs/sd-billing/workflows/operation-subscription), [operation-package](/docs/sd-billing/workflows/operation-package), [operation-tariff](/docs/sd-billing/workflows/operation-tariff), [operation-blacklist](/docs/sd-billing/workflows/operation-blacklist), [operation-notification-rules](/docs/sd-billing/workflows/operation-notification-rules).

Соседние reference-страницы:

- [модуль report](/docs/sd-billing/modules/report) — внутренние отчёты
- [модуль setting](/docs/sd-billing/modules/setting) — справочные данные
- [subscription-flow](/docs/sd-billing/subscription-flow) — жизненный цикл
- [payment-gateways](/docs/sd-billing/payment-gateways) — сторона подключения
- [balance-and-money-math](/docs/sd-billing/balance-and-money-math) — деньги
- [notifications](/docs/sd-billing/notifications) — сантехника отправителя
