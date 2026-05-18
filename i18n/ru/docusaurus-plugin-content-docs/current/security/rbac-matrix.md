---
sidebar_position: 7
title: Матрица RBAC
audience: [security-инженеры, devops, поддержка]
summary: Cross-reference таблица каждой числовой роли в sd-main против каждого operation namespace, включая filial scope, mobile/web surfaces и how-to-test grid.
topics: [rbac, roles, permissions, access-control, sd-main]
---

# Матрица RBAC (sd-main)

Эта страница — каноническая roles-times-operations cross-reference для
codebase sd-main (dealer CRM). Список ролей и inheritance-рёбра
приходят из `protected/config/auth.php`. Дефолтный грант per operation
приходит из засидженных строк `authitem` / `authitemchild` / `authassignment`,
поставляемых с rbac-фикстурой (`H::$bindRoles` short-circuit’ит
конкретные ID ролей на канонические RBAC-item-имена `role.operator`,
`role.kassir`, `role.svr`, `role.manager`).

Если вам нужно найти одну operation-строку (напр.
`operation.orders.update`), используйте компаньон
[каталог операций](./operations-catalog.md). Эта страница отвечает на
обратный вопрос — «что может роль X?» — и выводит на поверхность глобальные
allow/deny short-circuits внутри `H::access`.

## Как работает слой

sd-main работает на Yii 1.1 с `DbAuthManager` (см.
`protected/components/DbAuthManager.php`), backed тремя таблицами:
`authitem`, `authitemchild`, `authassignment`. Кэшируется per-tenant в
`redis_app` на 600 секунд.

Есть три логических слоя, через которые должен пройти запрос:

1. **Role short-circuits** в `H::access` (`protected/components/H.php`):
   - `H::$allowRoles = [3, 1]` — Super Admin и Diler всегда проходят любую
     проверку `H::access(...)` без обращения к БД.
   - `H::$denyRoles = [11, 10, 4]` — Merchandiser, Expeditor, Agent
     безусловно отклонены от любой web-операции (они живут только на
     mobile).
2. **`authassignment` lookup** — для оставшихся ролей (2, 5, 6, 7,
   8, 9, 20) `Yii::app()->user->checkAccess($operation)` обходит граф
   `authitemchild` от связанного role-item пользователя вверх и
   succeed’ит, если любой предок — запрошенная операция.
3. **Filial scope** — даже когда доступ выдан, query-scope
   `BaseFilial` ограничивает возвращаемые строки `FILIAL_ID`
   пользователя. Роль 1 (Super Admin) — единственная роль с
   неявной cross-filial видимостью; любая другая роль фактически
   per-filial.

Массив `H::$bindRoles` маппит числовые ID ролей в канонические
auth-item-имена, так что legacy integer-колонка `User.ROLE` управляет
RBAC seed’ом:

| ROLE | bindRoles name |
|------|----------------|
| 5 | `role.operator` |
| 6 | `role.kassir` |
| 8 | `role.svr` |
| 9 | `role.manager` |

Роли 2 (Administrator Filial) и 7 (Partner) не имеют записи `bindRoles`
и управляются вручную построенными строками `authassignment`.

## Инвентарь ролей

| ROLE | English label | Russian label | Inherits from | bindRoles | Filial scope | Web | Mobile (api3) |
|------|---------------|---------------|---------------|-----------|--------------|-----|---------------|
| 1 | Super Administrator | Супер-администратор | 2 | — (allowRoles) | global (все филиалы) | да | нет |
| 2 | Administrator Filial | Администратор филиала | 3 | — (custom assignment) | per-filial | да | нет |
| 3 | Diler | Дилер | 4 | — (allowRoles) | per-filial | да | нет |
| 4 | Agent | Агент | guest | — (denyRoles) | per-user (свои визиты/заказы) | нет | да |
| 5 | Operator | Оператор | guest | `role.operator` | per-filial | да | нет |
| 6 | Kassir | Кассир | guest | `role.kassir` | per-filial кассы | да | нет |
| 7 | Partner | Партнёр | guest | — (custom assignment) | per-partner scope | да (ограничен) | нет |
| 8 | Supervayzer | Супервайзер | guest | `role.svr` | per-team filial | да | да (supervisor app) |
| 9 | Manager | Менеджер | guest | `role.manager` | per-filial | да | нет |
| 10 | Expeditor | Экспедитор | guest | — (denyRoles) | per-trip | нет | да |
| 11 | Merchandiser | Мерчендайзер | guest | — (denyRoles) | per-route | нет | да |
| 20 | Stockman | Складчик | guest | — (custom assignment) | per-warehouse | да (только stock) | да |
| guest | Guest | Гость | — | — | none | только login | нет |

Заметки:

- Роль 1 наследует роль 2 через `children: ['2']`. Роль 2 наследует роль 3,
  роль 3 наследует роль 4. Так что Super Admin транзитивно держит каждое
  разрешение, когда-либо выданное ролям 2, 3, 4.
- Хотя роль 4 (Agent) — родитель роли 3 в `auth.php`,
  список `denyRoles` в `H::access` переопределяет inheritance для любого
  пользователя, залогиненного **как** роль 4 — они не могут попасть в web UI.
- Роль 20 (Stockman) **не** в `auth.php`. Это константа `User::ROLE`,
  определённая в `protected/models/User.php` строка 35, но работает
  чисто через hand-rolled `accessRules()` в stock-контроллерах и
  проверки `WebUser->ROLE == 20` в модуле warehouse.

## Выданные операции — per-role summary

Детальная cell-by-cell матрица следует ниже. Эта секция даёт
top-level summary для каждой роли: что они в общем могут делать.

### 1 — Super Administrator

- `H::$allowRoles` short-circuit: обходит **каждую** проверку
  `H::access(...)`.
- Видит данные по всем филиалам (cross-filial запросы без маски).
- Может управлять RBAC items и assignments
  (`operation.rbac.users`, `operation.rbac.roles` и т. д.).
- Может редактировать ServerSettings, продукты, цены, валюты.
- Может закрывать периоды (`operation.settings.closeDay`).

### 2 — Administrator Filial

- Имеет assignments для почти каждой operation-строки `operation.*`,
  кроме RBAC-management операций (`operation.rbac.users`,
  `operation.rbac.roles`, `operation.rbac.tasks`,
  `operation.rbac.operations`).
- Отфильтрован на один филиал через `FilialComponent::getId()`.
- Не может управлять продуктами/ценами на уровне тенанта — только на
  уровне филиала.
- Может закрыть день для своего филиала.

### 3 — Diler

- `H::$allowRoles` short-circuit: обходит каждую проверку
  `H::access(...)`.
- Та же видимость, что и Administrator Filial, но на данных
  дилера.
- На практике дефолтный «admin»-пользователь тенанта — роль 3.

### 4 — Agent

- `H::$denyRoles`: отклоняется от каждой web-проверки `H::access(...)`.
- Единственный путь внутрь: api3 mobile endpoints (`LoginController` выдаёт
  bearer-токен; agent-приложение вызывает `/api3/order`, `/api3/visit`,
  `/api3/client` и т. д.).
- Видит только свои визиты, заказы, route-клиентов (scoped по
  `User.AGENT_ID`).

### 5 — Operator

- Привязан к `role.operator`. Дефолтные гранты:
  `operation.orders.*` (list/view/create/update/print/import),
  `operation.clients.*` (list/view/update/create/transactions/
  finansReport), `operation.stock.list`,
  `operation.reports.*` (большинство), `operation.task.list`.
- Не может удалять заказы или stock-записи (нет `delete` granta).
- Не может управлять RBAC, продуктами, ценами, ServerSettings.

### 6 — Kassir

- Привязан к `role.kassir`. Дефолтные гранты:
  `operation.finans.cashbox`, `operation.finans.cashboxBalans`,
  `operation.finans.cashboxdisplacement`,
  `operation.finans.cashboxdisplacementAdd`,
  `operation.finans.cashboxdisplacementCancel`,
  `operation.finans.cashboxUpdate`,
  `operation.finans.paymentDisplacement`,
  `operation.clients.transactionsView`,
  `operation.clients.shipperFinans`,
  `operation.orders.list` (view-only заказов для применения платежа).
- Filial-scoped на одну кассу через `BaseFilial`.
- Не может создавать/редактировать заказы или stock.

### 7 — Partner

- Кастомные строки `authassignment` per tenant. Типичный грант: тонкий
  кусочек `operation.reports.*` и `operation.clients.list` только для
  клиентов, владельцем которых является партнёр.
- Hand-built `accessRules()` в `ClientController` строка 127:
  `array('allow', 'actions' => ['index', 'jasonData', 'ExportXls',
  'SmartExportXls'], 'roles' => ['7'])`.

### 8 — Supervayzer

- Привязан к `role.svr`. Дефолтные гранты:
  `operation.supervayzer.*` (create/list/update/delete подчинённых
  агентов), `operation.dashboard.supervayzer`,
  `operation.kpi.*` (read), `operation.adtAudit.*`,
  `operation.reports.agent`, `operation.reports.agentVisits`,
  `operation.adt.visit-report`.
- Видит только агентов своей команды
  (`User.SVR_ID = currentSupervisor.USER_ID`).
- Имеет выделенное supervisor mobile-приложение
  (api3 `Sv` контроллеры).

### 9 — Manager

- Привязан к `role.manager`. Дефолтные гранты:
  `operation.clients.list`, `operation.clients.view`,
  `operation.orders.list`, `operation.orders.view`,
  `operation.dashboard.sales`,
  `operation.reports.*` (большинство read’ов), `operation.kpi.list`,
  `operation.kpi.view`.
- Строго read-only по умолчанию; нет create/update/delete грантов.
- Filial-scoped.

### 10 — Expeditor

- `H::$denyRoles`: заблокирован от любой web-операции.
- Mobile-only роль. Использует контроллеры `/api3/expeditor*` для
  получения assigned trips, отметки deliveries, приёма возвратов, записи наличных.
- Видит только trips, где `Trip.EXPEDITOR_ID = self.USER_ID`.

### 11 — Merchandiser

- `H::$denyRoles`: заблокирован от web.
- Mobile-only. Использует `/api3/adt*` контроллеры для store-check, photo-
  reports, planogram audits.
- Видит только маршруты, назначенные ему (`Route.AGENT_ID =
  self.USER_ID`).

### 20 — Stockman

- Не в `auth.php` и не в `H::$bindRoles`. Разрешения
  enforce’атся raw `User->ROLE == 20` проверками плюс `accessRules()` на
  `stock/*` контроллерах.
- Дефолтные гранты (когда admin ставит `User.ROLE = 20`):
  `operation.stock.list`, `operation.stock.view`,
  `operation.stock.update`, `operation.stock.purchase`,
  `operation.stock.purchaseRefund`, `operation.stock.movement`,
  `operation.inventory.*`.
- Нет заказов, нет finans, нет клиентов.

## Master-матрица

Колонки — восемь ролей, которые фактически задействуют таблицу `authassignment`:
1 (admin bypass), 2 (filial admin), 3 (diler bypass), 5
(operator), 6 (kassir), 7 (partner), 8 (svr), 9 (manager). Роли 4, 10,
11 — always-deny и не показаны.

Shorthand:

- **all** — полный operation namespace (list + view + create + update +
  delete).
- **L** — только list/index.
- **V** — только view одной строки.
- **L+V** — list и view.
- **L+V+C** — list, view, create.
- **L+V+C+U** — list, view, create, update.
- **bypass** — short-circuit allowRoles.
- **deny** — short-circuit denyRoles.
- **—** — нет дефолтного гранта.

### orders.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.orders.list` | bypass | all | bypass | L | L | — | L | L |
| `operation.orders.view` | bypass | all | bypass | V | V | — | V | V |
| `operation.orders.create` | bypass | all | bypass | C | — | — | — | — |
| `operation.orders.update` | bypass | all | bypass | U | — | — | — | — |
| `operation.orders.edit` | bypass | all | bypass | U | — | — | — | — |
| `operation.orders.print` | bypass | all | bypass | P | P | — | P | P |
| `operation.orders.import` | bypass | all | bypass | — | — | — | — | — |
| `operation.orders.importDefect` | bypass | all | bypass | — | — | — | — | — |
| `operation.orders.expeditor` | bypass | all | bypass | U | — | — | — | — |
| `operation.orders.tara` | bypass | all | bypass | U | — | — | — | — |
| `operation.orders.rejects` | bypass | all | bypass | U | — | — | — | — |
| `operation.orders.status` | bypass | all | bypass | U | — | — | — | — |
| `operation.orders.onMap` | bypass | all | bypass | V | — | — | V | V |
| `operation.orders.createRecovery` | bypass | all | bypass | — | — | — | — | — |
| `operation.orders.updateRecovery` | bypass | all | bypass | — | — | — | — | — |
| `operation.orders.createReplace` | bypass | all | bypass | — | — | — | — | — |
| `operation.orders.supplier.receipt` | bypass | all | bypass | — | — | — | — | — |
| `operation.orders.denyEditAgent` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyEditOnSent` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyEditOnDeliver` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyEditOnCancelOrReturn` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyEditPriceType` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyEditQuantity` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyEditWarehouse` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyFastEditing` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyFullyUpateRecovery` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.orders.denyPartialReturn` | bypass | all | bypass | yes | yes | yes | yes | yes |

Разрешения `operation.orders.denyEdit*` — **негативные** флаги:
выдача их роли блокирует категорию order-edit даже для роли, которая
иначе имеет `operation.orders.update`. Yes означает, что deny применяется.

### finans.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.finans.cashbox` | bypass | all | bypass | V | V | — | — | V |
| `operation.finans.cashboxBalans` | bypass | all | bypass | — | V | — | — | — |
| `operation.finans.cashboxUpdate` | bypass | all | bypass | — | U | — | — | — |
| `operation.finans.cashboxdisplacement` | bypass | all | bypass | — | V | — | — | — |
| `operation.finans.cashboxdisplacementAdd` | bypass | all | bypass | — | C | — | — | — |
| `operation.finans.cashboxdisplacementCancel` | bypass | all | bypass | — | U | — | — | — |
| `operation.finans.consumption` | bypass | all | bypass | V | V | — | — | — |
| `operation.finans.addconsumption` | bypass | all | bypass | — | C | — | — | — |
| `operation.finans.editconsumption` | bypass | all | bypass | — | U | — | — | — |
| `operation.finans.deleteconsumption` | bypass | all | bypass | — | — | — | — | — |
| `operation.finans.consumptionCategory` | bypass | all | bypass | — | — | — | — | — |
| `operation.finans.consumptionReport` | bypass | all | bypass | V | V | — | — | V |
| `operation.finans.credit` | bypass | all | bypass | V | V | — | — | — |
| `operation.finans.editcredit` | bypass | all | bypass | — | U | — | — | — |
| `operation.finans.deletecredit` | bypass | all | bypass | — | — | — | — | — |
| `operation.finans.addDebt` | bypass | all | bypass | — | C | — | — | — |
| `operation.finans.paymentDisplacement` | bypass | all | bypass | — | C | — | — | — |
| `operation.finans.pnl` | bypass | all | bypass | — | — | — | — | V |

### clients.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.clients.list` | bypass | all | bypass | L | L | L | L | L |
| `operation.clients.view` | bypass | all | bypass | V | V | V | V | V |
| `operation.clients.create` | bypass | all | bypass | C | — | — | — | — |
| `operation.clients.update` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.duplicate` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.setActive` | bypass | all | bypass | U | — | — | U | — |
| `operation.clients.banMakingClientActive` | bypass | all | bypass | — | — | — | — | — |
| `operation.clients.banMakingClientInactive` | bypass | all | bypass | — | — | — | — | — |
| `operation.clients.shipper` | bypass | all | bypass | V | — | — | — | — |
| `operation.clients.shipperFinans` | bypass | all | bypass | V | V | — | — | — |
| `operation.clients.shipperFinans.initialBalans` | bypass | all | bypass | C | — | — | — | — |
| `operation.clients.shipperFinans.revise` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.shipperFinans.report` | bypass | all | bypass | V | V | — | — | V |
| `operation.clients.expeditorDolg` | bypass | all | bypass | V | V | — | — | — |
| `operation.clients.finans` | bypass | all | bypass | V | V | — | — | V |
| `operation.clients.finansCreate` | bypass | all | bypass | C | C | — | — | — |
| `operation.clients.finansDelete` | bypass | all | bypass | — | — | — | — | — |
| `operation.clients.finansInitialBalans` | bypass | all | bypass | C | — | — | — | — |
| `operation.clients.finansCreateInitialBalans` | bypass | all | bypass | C | — | — | — | — |
| `operation.clients.finansReport` | bypass | all | bypass | V | V | — | — | V |
| `operation.clients.finansRevise` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.transactions` | bypass | all | bypass | V | V | — | — | V |
| `operation.clients.transactionsView` | bypass | all | bypass | V | V | — | — | V |
| `operation.clients.transactionsUpdate` | bypass | all | bypass | — | U | — | — | — |
| `operation.clients.transactionWriteoff` | bypass | all | bypass | — | — | — | — | — |
| `operation.clients.transactionsConversion` | bypass | all | bypass | — | — | — | — | — |
| `operation.clients.transactionPivot` | bypass | all | bypass | V | V | — | — | V |
| `operation.clients.paymentApproval` | bypass | all | bypass | — | U | — | — | — |
| `operation.clients.approval` | bypass | all | bypass | U | — | — | U | — |
| `operation.clients.approval.view` | bypass | all | bypass | V | — | — | V | — |
| `operation.clients.approval.delete` | bypass | all | bypass | — | — | — | — | — |
| `operation.clients.allowBind` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.priceTypeBind` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.rlpBind` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.bonusBind` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.configBind` | bypass | all | bypass | U | — | — | — | — |
| `operation.clients.map` | bypass | all | bypass | V | — | — | V | V |
| `operation.clients.kassaIncome` | bypass | all | bypass | — | C | — | — | — |
| `operation.clients.agentVisits` | bypass | all | bypass | V | — | — | V | V |
| `operation.clients.generateQR` | bypass | all | bypass | V | — | — | — | — |

### stock.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.stock.list` | bypass | all | bypass | L | — | — | — | L |
| `operation.stock.detail` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.create` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.update` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.delete` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.movement` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.exchange` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.excretion` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.corrector` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.dailyRemainder` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.lotReport` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.materialReport` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.profit` | bypass | all | bypass | — | — | — | — | V |
| `operation.stock.purchase` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.purchaseUpdate` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.purchaseView` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.purchaseRefund` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.updatePurchaseRefund` | bypass | all | bypass | — | — | — | — | — |
| `operation.stock.purchaseReport` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.purchaseReportProfit` | bypass | all | bypass | — | — | — | — | V |
| `operation.stock.pivotDetail` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.recommend` | bypass | all | bypass | V | — | — | — | V |
| `operation.stock.vsExchange` | bypass | all | bypass | V | — | — | — | — |
| `operation.stock.vsExchangeAdd` | bypass | all | bypass | C | — | — | — | — |
| `operation.stock.vsExchangeEdit` | bypass | all | bypass | U | — | — | — | — |
| `operation.stock.vsReturn` | bypass | all | bypass | V | — | — | — | — |
| `operation.stock.vsReturnAdd` | bypass | all | bypass | C | — | — | — | — |
| `operation.stock.vsReturnEdit` | bypass | all | bypass | U | — | — | — | — |
| `operation.stock.vsReturnView` | bypass | all | bypass | V | — | — | — | — |

Роль 20 (Stockman) — не в этой таблице — получает эквиваленты колонки 5
плюс `purchase`/`update`/`movement`.

### settings.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.settings.user` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.product` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.productCategory` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.productCaseType` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.price` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.priceType` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.changePrice` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.currency` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.closeDay` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.partners` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.diler` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.tradingTeam` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.city` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.channel` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.clientCategory` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.akbCategory` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.bonus` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.rlpBonus` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.loyalty` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.reject` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.rejectDefect` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.inventoryType` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.photoReportCategory` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.tags` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.tara` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.taskType` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.knowledgeCategory` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.knowledgePost` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.unit` | bypass | all | bypass | — | — | — | — | — |
| `operation.settings.smartUp` | bypass | all | bypass | — | — | — | — | — |

`settings.*` — это по сути зона ролей 1/2/3. Оператор может видеть несколько
read-only фрагментов, проводных вручную (например, unit-листы, встроенные в
order-экраны), но канонические операции защищены на admin-уровне.

### reports.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.reports.agent` | bypass | all | bypass | V | — | — | V | V |
| `operation.reports.agentVisits` | bypass | all | bypass | V | — | — | V | V |
| `operation.reports.analyze` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.bonusReport` | bypass | all | bypass | V | — | — | V | V |
| `operation.reports.bonusReportDetail` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.bonusAccumulation` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.classification` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.classificationRFM` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.customer` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.customerDetail` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.discountDetail` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.expeditor` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.expeditorDebt` | bypass | all | bypass | V | V | — | — | V |
| `operation.reports.expeditorDefect` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.expeditorReport` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.export` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.inventorization` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.markupReport` | bypass | all | bypass | — | — | — | — | V |
| `operation.reports.minimum` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.photoReport` | bypass | all | bypass | V | — | — | V | V |
| `operation.reports.planExpeditor` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.price` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.report` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.reportBuilder` | bypass | all | bypass | — | — | — | — | V |
| `operation.reports.reportVisit` | bypass | all | bypass | V | — | — | V | V |
| `operation.reports.rlpReport` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.tara` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.telegram` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.tg.feedbackReport` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.volumeReport` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.volumeReportV2` | bypass | all | bypass | V | — | — | — | V |
| `operation.reports.workingTime` | bypass | all | bypass | V | — | — | V | V |

### rbac.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.rbac.users` | bypass | — | bypass | — | — | — | — | — |
| `operation.rbac.roles` | bypass | — | bypass | — | — | — | — | — |
| `operation.rbac.tasks` | bypass | — | bypass | — | — | — | — | — |
| `operation.rbac.operations` | bypass | — | bypass | — | — | — | — | — |

Роль 2 (filial admin) **не** получает RBAC-управление по умолчанию,
чтобы предотвратить privilege escalation, когда filial-level admin назначит
себе cross-filial операции.

### dashboard.\*, supervayzer.\*, kpi.\*

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.dashboard.finans` | bypass | all | bypass | V | — | — | — | V |
| `operation.dashboard.sales` | bypass | all | bypass | V | — | — | — | V |
| `operation.dashboard.supervayzer` | bypass | all | bypass | — | — | — | V | — |
| `operation.supervayzer.list` | bypass | all | bypass | — | — | — | L | — |
| `operation.supervayzer.create` | bypass | all | bypass | — | — | — | C | — |
| `operation.supervayzer.update` | bypass | all | bypass | — | — | — | U | — |
| `operation.supervayzer.delete` | bypass | all | bypass | — | — | — | — | — |
| `operation.kpi.list` | bypass | all | bypass | L | — | — | L | L |
| `operation.kpi.view` | bypass | all | bypass | V | — | — | V | V |
| `operation.kpi.create` | bypass | all | bypass | — | — | — | — | — |
| `operation.kpi.update` | bypass | all | bypass | — | — | — | — | — |
| `operation.kpi.result` | bypass | all | bypass | V | — | — | V | V |

### audit, adt, doctor, planning, task, inventory, expeditor, agents

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.audit.all` | bypass | all | bypass | V | — | — | V | V |
| `operation.adt.visit-report` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtAudit.list` | bypass | all | bypass | L | — | — | L | — |
| `operation.adtAudit.create` | bypass | all | bypass | — | — | — | C | — |
| `operation.adtAudit.update` | bypass | all | bypass | — | — | — | U | — |
| `operation.adtAudit.changeVisitDetail` | bypass | all | bypass | — | — | — | U | — |
| `operation.adtPoll.list` | bypass | all | bypass | L | — | — | L | — |
| `operation.adtPoll.create` | bypass | all | bypass | — | — | — | C | — |
| `operation.adtPoll.update` | bypass | all | bypass | — | — | — | U | — |
| `operation.adtMixReport.index` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtReports.available` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtReports.base` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtReports.daily` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtReports.monthly` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtReports.price` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtReports.retail` | bypass | all | bypass | V | — | — | V | V |
| `operation.adtReports.storeCheck` | bypass | all | bypass | V | — | — | V | V |
| `operation.doctor.akb` | bypass | all | bypass | V | — | — | V | V |
| `operation.doctor.akbPlan` | bypass | all | bypass | — | — | — | U | — |
| `operation.doctor.outlet` | bypass | all | bypass | V | — | — | V | V |
| `operation.doctor.outletPlan` | bypass | all | bypass | — | — | — | U | — |
| `operation.doctor.personal` | bypass | all | bypass | V | — | — | V | V |
| `operation.doctor.sku` | bypass | all | bypass | V | — | — | V | V |
| `operation.doctor.skuPlan` | bypass | all | bypass | — | — | — | U | — |
| `operation.doctor.strikePlan` | bypass | all | bypass | — | — | — | U | — |
| `operation.doctor.strikeRate` | bypass | all | bypass | V | — | — | V | V |
| `operation.doctor.total` | bypass | all | bypass | V | — | — | V | V |
| `operation.doctor.volumePlan` | bypass | all | bypass | — | — | — | U | — |
| `operation.planning.byproduct` | bypass | all | bypass | — | — | — | V | — |
| `operation.planning.byproductCreate` | bypass | all | bypass | — | — | — | C | — |
| `operation.planning.outlet` | bypass | all | bypass | — | — | — | V | — |
| `operation.planning.results` | bypass | all | bypass | V | — | — | V | V |
| `operation.planning.setup` | bypass | all | bypass | — | — | — | — | — |
| `operation.task.list` | bypass | all | bypass | L | — | — | L | L |
| `operation.task.create` | bypass | all | bypass | C | — | — | C | — |
| `operation.task.update` | bypass | all | bypass | U | — | — | U | — |
| `operation.task.photVote` | bypass | all | bypass | — | — | — | U | — |
| `operation.inventory.list` | bypass | all | bypass | L | — | — | — | L |
| `operation.inventory.create` | bypass | all | bypass | C | — | — | — | — |
| `operation.inventory.update` | bypass | all | bypass | U | — | — | — | — |
| `operation.inventory.history` | bypass | all | bypass | V | — | — | — | V |
| `operation.inventory.out` | bypass | all | bypass | — | — | — | — | — |
| `operation.expeditor.list` | bypass | all | bypass | L | — | — | L | L |
| `operation.expeditor.create` | bypass | all | bypass | C | — | — | — | — |
| `operation.expeditor.update` | bypass | all | bypass | U | — | — | — | — |
| `operation.agents.list` | bypass | all | bypass | L | — | — | L | — |
| `operation.agents.create` | bypass | all | bypass | — | — | — | C | — |
| `operation.agents.update` | bypass | all | bypass | — | — | — | U | — |
| `operation.agents.delete` | bypass | all | bypass | — | — | — | — | — |
| `operation.agents.limit` | bypass | all | bypass | — | — | — | U | — |
| `operation.agents.paket` | bypass | all | bypass | — | — | — | U | — |
| `operation.agents.reception` | bypass | all | bypass | — | — | — | U | — |
| `operation.agents.reestablish` | bypass | all | bypass | — | — | — | — | — |
| `operation.agents.visit.ordering` | bypass | all | bypass | — | — | — | U | — |

### sms, billing, marking, idokon, filial, vs, other

| Операция | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.sms.list` | bypass | all | bypass | V | — | — | — | V |
| `operation.sms.template` | bypass | all | bypass | — | — | — | — | — |
| `operation.sms.package.buying` | bypass | all | bypass | — | — | — | — | — |
| `operation.billing.index` | bypass | — | bypass | — | — | — | — | — |
| `operation.billing.distr` | bypass | — | bypass | — | — | — | — | — |
| `operation.billing.sms` | bypass | — | bypass | — | — | — | — | — |
| `operation.marking.incoming` | bypass | all | bypass | V | — | — | — | — |
| `operation.marking.outgoing` | bypass | all | bypass | V | — | — | — | — |
| `operation.idokon.incoming.request` | bypass | all | bypass | V | — | — | — | — |
| `operation.filial.movement.request.list` | bypass | all | bypass | L | — | — | — | L |
| `operation.filial.movement.request.create` | bypass | all | bypass | C | — | — | — | — |
| `operation.filial.movement.request.edit` | bypass | all | bypass | U | — | — | — | — |
| `operation.filial.movement.request.view` | bypass | all | bypass | V | — | — | — | V |
| `operation.vs.deny.status.to.lower` | bypass | all | bypass | yes | yes | yes | yes | yes |
| `operation.vs.downloads` | bypass | all | bypass | V | — | — | — | V |
| `operation.notification.list` | bypass | all | bypass | L | L | L | L | L |
| `operation.other.gps` | bypass | all | bypass | — | — | — | V | V |
| `operation.smartup5x.index` | bypass | all | bypass | V | — | — | — | — |

## Gotchas

### allowRoles обходит весь RBAC граф

Даже если tenant-admin очистит каждую строку `authassignment` для роли 3,
тот пользователь всё равно пройдёт `H::access(...)`, потому что short-circuit в
`H.php` строки 63–65 запускается до database lookup’а. Если хотите
фактически отказать role-3 пользователю, нужно перевести его на другую роль
(обычно 2 с явными assignments).

### denyRoles short-circuit’ит до checkAccess

Наоборот, роли 4, 10, 11 безусловно отклонены от `H::access`,
даже если выдать им каждую операцию системы. Их путь
доступа — только api3. Если web-view содержит `H::access('operation.X',
true)`, эти пользователи видят 403, даже когда тот же экран отрендерится
для гостя после их логина под другой ролью.

### actionGetData не перепроверяет доступ

Распространённый паттерн в legacy-контроллерах (напр.
`orders/controllers/OrdersController.php`):

```php
public function actionIndex() {
    H::access('operation.orders.list');
    // render shell
}

public function actionGetData() {
    // returns JSON for the grid, NO H::access call
}
```

Если action, возвращающий JSON, когда-нибудь экспонируется как прямой роут
(`/orders/orders/getData`), он обходит gate. Всегда перепроверяйте
внутри data-endpoint’а или полагайтесь на цепочку `accessRules` /
`filters` фреймворка.

### accessRules в контроллере может выдать более широкий доступ, чем H::access

Некоторые контроллеры (`clients/controllers/ClientController.php` строки
115–148) поставляют hand-rolled `accessRules()` массив, допускающий роль 7
к `index`, `jasonData` и т. д. — не консультируясь с `authitem`.
Этот список — фактический access gate; вызов `H::access` внутри
action — вторичный gate. Когда вы grep’аете на «кто может удариться по
/clients/client/index?», нужно прочитать **оба**.

### Роль 20 (Stockman) не в auth.php

Модуль stock использует `User::ROLE_STOCKMAN = 20` и переключает на
`Yii::app()->user->ROLE == 20` напрямую. Нет строк `authitem`
для роли 20. Когда тенант мигрирует с raw role-int проверок на
RBAC, пользователи роли 20 обычно теряют доступ, пока админ вручную
не привяжет `role.stockman` (предложенное item-имя) к соответствующим
операциям `operation.stock.*`.

### Cache TTL — 600 секунд

`DbAuthManager` кэширует resolved permission set per (tenant, user)
в `redis_app` на 600 с. После выдачи нового разрешения пользователю,
который сейчас залогинен, ожидайте до 10 минут до того, как изменение
вступит в силу — или явно вызовите `bumpUserVersion($userId)` из `Access.php`.

### bindRoles покрывает только четыре роли

`H::$bindRoles` маппит только {5,6,8,9} в канонические RBAC item-имена. Когда
tenant-админ меняет роль пользователя на 2 (Administrator Filial) или 7
(Partner), хелпер `setUserRole` попадает в ветку `not_found` и
возвращает ошибку. Эти две роли должны быть сконфигурированы прямыми
вставками `authassignment` в RBAC admin UI.

### denyEdit\* — позитивные флаги, означающие «block»

Семейство `operation.orders.denyEdit*` **инвертировано**: выдача их
роли блокирует специфичные категории edit. Если вы уберёте
`operation.orders.denyEditAgent` из роли 5, оператор получит
возможность переназначать заказы разным агентам. Это источник
частой footgun-путаницы при документировании per-role permissions.

## Как тестировать доступ

Для каждой роли — один URL, который должен пройти, и один, который должен
упасть. Замените `example.salesdoc.io` хостом вашего тенанта. Залогиньтесь как
роль (используйте seed `operator@example`, `kassir@example` и т. д.) и
ударьте по каждому URL.

| ROLE | should pass | should 403 |
|------|-------------|-----------|
| 1 | `/settings/user/index` | n/a — обходит всё |
| 2 | `/orders/orders/index` | `/access/backend/users` |
| 3 | `/finans/cashbox/index` | n/a — обходит всё |
| 4 | `/api3/login` (POST) | `/orders/orders/index` (web) |
| 5 | `/orders/orders/index` | `/finans/cashbox/index` |
| 6 | `/finans/cashbox/index` | `/orders/createOrder/index` |
| 7 | `/clients/client/index` | `/orders/orders/index` |
| 8 | `/dashboard/supervayzer/index` | `/settings/product/index` |
| 9 | `/dashboard/sales/index` | `/orders/createOrder/index` |
| 10 | `/api3/expeditor/trips` (GET) | `/orders/orders/index` (web) |
| 11 | `/api3/adt/storeCheck` (GET) | `/clients/client/index` (web) |
| 20 | `/stock/stock/index` | `/orders/orders/index` |

### Ручной audit-запрос

Перечислить каждую операцию, фактически выданную пользователю в данном филиале:

```sql
SELECT a.itemname AS operation
FROM authassignment a
WHERE a.userid = :user_id
  AND a.filial_id = :filial_id
ORDER BY a.itemname;
```

Перечислить полное транзитивное замыкание (включая унаследованных детей):

```sql
WITH RECURSIVE walk(parent, child) AS (
  SELECT parent, child FROM authitemchild
  WHERE parent IN (
    SELECT itemname FROM authassignment WHERE userid = :user_id
  )
  UNION
  SELECT c.parent, c.child FROM authitemchild c
  JOIN walk w ON c.parent = w.child
)
SELECT DISTINCT child FROM walk WHERE child LIKE 'operation.%'
ORDER BY child;
```

## См. также

- [Auth and roles](./auth-and-roles.md) — канонический список ролей и
  authentication paths.
- [RBAC primer](./rbac.md) — table layout, cache-wiring, как добавить
  новое разрешение.
- [Каталог операций](./operations-catalog.md) — каждая
  `operation.*` строка с file:line references.
- [sd-main landmines](./sd-main-landmines.md) — более широкий список
  RBAC-adjacent footguns.
