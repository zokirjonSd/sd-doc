---
sidebar_position: 8
title: Каталог операций
audience: [security-инженеры, devops, поддержка]
summary: Алфавитный справочник каждой строки operation.*, передаваемой в H::access или Yii::app()->user->checkAccess в sd-main, с контроллером/экшеном, который она защищает, каноническим call-site и дефолтно выданными ролями.
topics: [rbac, operations, permissions, access-control, sd-main]
---

# Каталог операций (sd-main)

Эта страница перечисляет каждую permission-строку `operation.*`,
которую sd-main проверяет в runtime. Данные извлечены grep’ом
`H::access('operation.*')` и `Yii::app()->user->checkAccess(...)`
по `protected/modules/`, `protected/models/` и
`protected/components/`.

Используйте её как lookup, когда сталкиваетесь с 403 с сообщением вроде
"operation.orders.update (H::access)" и нужно узнать:

- Какой контроллер/экшен бросил 403.
- Какой метод эта проверка enforce’ит (каждый вызов `H::access(...)` в
  sd-main — single-arg, поэтому нет разделения SHOW/CREATE/UPDATE —
  **имя экшена** само кодирует метод).
- Какие дефолтные роли держат разрешение (сверьтесь с
  [матрицей RBAC](./rbac-matrix.md) для авторитетной таблицы ролей).
- Канонический file:line, чтобы прочитать gate.

## Как построен каталог

sd-main не использует multi-arg pattern `Access::check($operation,
Access::SHOW | Access::CREATE | Access::UPDATE | Access::DELETE)`,
который используют более новые сервисы SalesDoctor. Вместо этого каждая операция —
свой атомарный boolean: `operation.orders.create` — одна строка в
`authitem`, отличная от `operation.orders.update`.

Есть ровно один gate-helper: `H::access($operation,
$isAjax = false)` в `protected/components/H.php`. Внутри он
выполняет:

1. Если guest → редирект на `/site/login`.
2. Если `User.ROLE in H::$allowRoles = [3, 1]` → return true.
3. Вызвать `Yii::app()->user->checkAccess($operation)`. Если false ИЛИ
   `User.ROLE in H::$denyRoles = [11, 10, 4]` → throw 403 (или
   return false, когда `$isAjax = true`).
4. Иначе return true.

Поэтому колонка "Method" в таблице ниже **производна от суффикса операции**,
не от флага, переданного в вызов. Конвенциональные суффиксы:

| Суффикс | Метод |
|---------|-------|
| `.list` / `.index` | SHOW (list) |
| `.view` / `.detail` / `.report` | SHOW (single) |
| `.create` / `.add*` | CREATE |
| `.update` / `.edit*` / `.bind` / `.setActive` | UPDATE |
| `.delete` / `.cancel` | DELETE |
| `.deny*` | NEGATIVE FLAG (выдача блокирует редактирование) |
| `.print` / `.export` | EXPORT |

Где одна операция защищает несколько методов на одном экране
(напр. `operation.finans.cashboxdisplacement` защищает и index-view,
и кнопку cancel), таблица отмечает "SHOW + UPDATE".

## Каталог

### agents.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.agents.list` | `staff/agent/index` | SHOW | 1, 2, 3, 5, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.create` | `staff/agent/create` | CREATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.update` | `staff/agent/update` | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.delete` | `staff/agent/delete` | DELETE | 1, 2, 3 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.limit` | редактирование per-agent quantity-лимита | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.paket` | назначить sales-пакет агенту | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.reception` | доступ к reception-экрану | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.reestablish` | восстановить soft-deleted агента | UPDATE | 1, 2, 3 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.visit.ordering` | переупорядочить остановки маршрута агента | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |

### adt.\* / adtAudit.\* / adtPoll.\* / adtReports.\* / adtMixReport.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.adt.visit-report` | мерчандайзинг visit-отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/VisitController.php` |
| `operation.adtAudit.list` | audit list view | SHOW | 1, 2, 3, 5, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtAudit.create` | новый audit | CREATE | 1, 2, 3, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtAudit.update` | редактировать audit | UPDATE | 1, 2, 3, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtAudit.changeVisitDetail` | post-hoc редактирование visit-полей | UPDATE | 1, 2, 3, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtPoll.list` | список poll’ов | SHOW | 1, 2, 3, 5, 8 | `modules/adt/controllers/PollController.php` |
| `operation.adtPoll.create` | новый poll | CREATE | 1, 2, 3, 8 | `modules/adt/controllers/PollController.php` |
| `operation.adtPoll.update` | редактировать poll | UPDATE | 1, 2, 3, 8 | `modules/adt/controllers/PollController.php` |
| `operation.adtMixReport.index` | mix-отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/MixReportController.php` |
| `operation.adtReports.available` | отчёт available-products | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.base` | базовый store-check отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.daily` | ежедневный мерчандайзинг отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.monthly` | ежемесячный мерчандайзинг отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.price` | отчёт price-shelf | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.retail` | отчёт retail-share | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.storeCheck` | полная store-check разбивка | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |

### audit.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.audit.all` | audit log viewer | SHOW | 1, 2, 3, 5, 8, 9 | `modules/audit/controllers/DefaultController.php` |

### billing.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.billing.index` | tenant billing dashboard | SHOW | только 1, 3 | `modules/billing/controllers/DefaultController.php` |
| `operation.billing.distr` | distribution отчёт | SHOW | только 1, 3 | `modules/billing/controllers/DistrController.php` |
| `operation.billing.sms` | SMS-cost отчёт | SHOW | только 1, 3 | `modules/billing/controllers/SmsController.php` |

Даже роль 2 (filial admin) не может видеть billing — они зарезервированы
для `H::$allowRoles` (1 и 3), чтобы filial-админы не видели
счёт тенанта.

### clients.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.clients.list` | grid списка клиентов | SHOW | 1, 2, 3, 5, 6, 7, 8, 9 | `modules/clients/controllers/ClientController.php:156` |
| `operation.clients.view` | single-client view | SHOW | 1, 2, 3, 5, 6, 7, 8, 9 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.create` | добавить нового клиента | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/AddClientController.php` |
| `operation.clients.update` | редактировать клиента | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ViewController.php:9` |
| `operation.clients.duplicate` | клонировать клиента | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.setActive` | переключить флаг ACTIVE | UPDATE | 1, 2, 3, 5, 8 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.banMakingClientActive` | блокировать активацию клиента | NEGATIVE | 1, 2, 3 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.banMakingClientInactive` | блокировать деактивацию клиента | NEGATIVE | 1, 2, 3 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.shipper` | shipper экран | SHOW | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php` |
| `operation.clients.shipperFinans` | shipper finans tab | SHOW | 1, 2, 3, 5, 6 | `modules/clients/controllers/ShipperFinansController.php:50` |
| `operation.clients.shipperFinans.initialBalans` | начальный баланс для shipper | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php:573` |
| `operation.clients.shipperFinans.revise` | shipper-сверка | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php:270` |
| `operation.clients.shipperFinans.report` | shipper-отчёт | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/ShipperFinansController.php:361` |
| `operation.clients.expeditorDolg` | expeditor долг | SHOW | 1, 2, 3, 5, 6 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.finans` | finans-карта клиента | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/FinansController.php` |
| `operation.clients.finansCreate` | создать finans-транзакцию | CREATE | 1, 2, 3, 5, 6 | `modules/clients/controllers/ComputationController.php:1440` |
| `operation.clients.finansDelete` | удалить finans-транзакцию | DELETE | 1, 2, 3 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.finansInitialBalans` | начальный баланс | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.finansCreateInitialBalans` | создать строку начального баланса | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php:585` |
| `operation.clients.finansReport` | finans-отчёт | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/FinansController.php` |
| `operation.clients.finansRevise` | сверка клиента | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ReviseController.php` |
| `operation.clients.transactions` | список транзакций | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/TransactionsController.php` |
| `operation.clients.transactionsView` | просмотр одной транзакции | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/ComputationController.php:48` |
| `operation.clients.transactionsUpdate` | редактировать транзакцию | UPDATE | 1, 2, 3, 6 | `modules/clients/controllers/ShipperFinansController.php:463` |
| `operation.clients.transactionWriteoff` | списать безнадёжный долг | UPDATE | 1, 2, 3 | `modules/clients/controllers/TransactionController.php` |
| `operation.clients.transactionsConversion` | конвертация валюты | UPDATE | 1, 2, 3 | `modules/clients/controllers/TransactionController.php` |
| `operation.clients.transactionPivot` | transactions pivot | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/TransactionsController.php` |
| `operation.clients.paymentApproval` | одобрить pending-платежи | UPDATE | 1, 2, 3, 6 | `modules/clients/controllers/PaymentApprovalController.php` |
| `operation.clients.approval` | mass-approval экран | UPDATE | 1, 2, 3, 5, 8 | `modules/clients/controllers/ApprovalController.php` |
| `operation.clients.approval.view` | approval log view | SHOW | 1, 2, 3, 5, 8 | `modules/clients/controllers/ApprovalController.php` |
| `operation.clients.approval.delete` | удалить approval-запись | DELETE | 1, 2, 3 | `modules/clients/controllers/ApprovalController.php` |
| `operation.clients.allowBind` | привязать allow-list к клиенту | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.priceTypeBind` | привязать price-type | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.rlpBind` | привязать RLP-пакет | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.bonusBind` | привязать bonus-программу | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.configBind` | привязать per-client config-флаги | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.map` | карта клиентов | SHOW | 1, 2, 3, 5, 8, 9 | `modules/clients/controllers/MapController.php` |
| `operation.clients.kassaIncome` | записать кассовый приход от клиента | CREATE | 1, 2, 3, 6 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.agentVisits` | tab visits на client-карте | SHOW | 1, 2, 3, 5, 8, 9 | `modules/clients/controllers/ViewController.php:15` |
| `operation.clients.generateQR` | сгенерировать client QR | SHOW | 1, 2, 3, 5 | `modules/clients/controllers/ClientController.php` |

### dashboard.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.dashboard.finans` | finans dashboard | SHOW | 1, 2, 3, 5, 9 | `modules/dashboard/controllers/FinansController.php` |
| `operation.dashboard.sales` | sales dashboard | SHOW | 1, 2, 3, 5, 9 | `modules/dashboard/controllers/SalesController.php` |
| `operation.dashboard.supervayzer` | supervisor dashboard | SHOW | 1, 2, 3, 8 | `modules/dashboard/controllers/SupervayzerController.php:66` |

### doctor.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.doctor.akb` | AKB-аналитика | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/AkbController.php` |
| `operation.doctor.akbPlan` | редактировать AKB-план | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/AkbController.php` |
| `operation.doctor.outlet` | outlet-аналитика | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/OutletController.php` |
| `operation.doctor.outletPlan` | редактировать outlet-план | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/OutletController.php` |
| `operation.doctor.personal` | personal score | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/PersonalController.php` |
| `operation.doctor.sku` | SKU-аналитика | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/SkuController.php` |
| `operation.doctor.skuPlan` | редактировать SKU-план | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/SkuController.php` |
| `operation.doctor.strikePlan` | strike-план | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/StrikeController.php` |
| `operation.doctor.strikeRate` | аналитика strike-rate | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/StrikeController.php` |
| `operation.doctor.total` | total-аналитика | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/TotalController.php` |
| `operation.doctor.volumePlan` | volume-план редактор | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/VolumeController.php` |

### expeditor.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.expeditor.list` | список экспедиторов | SHOW | 1, 2, 3, 5, 8, 9 | `modules/staff/controllers/ExpeditorController.php` |
| `operation.expeditor.create` | добавить экспедитора | CREATE | 1, 2, 3, 5 | `modules/staff/controllers/ExpeditorController.php` |
| `operation.expeditor.update` | редактировать экспедитора | UPDATE | 1, 2, 3, 5 | `modules/staff/controllers/ExpeditorController.php` |

### filial.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.filial.movement.request.list` | filial-to-filial movement-запросы | SHOW | 1, 2, 3, 5, 9 | `modules/filial/controllers/MovementController.php` |
| `operation.filial.movement.request.create` | новый запрос | CREATE | 1, 2, 3, 5 | `modules/filial/controllers/MovementController.php` |
| `operation.filial.movement.request.edit` | редактировать запрос | UPDATE | 1, 2, 3, 5 | `modules/filial/controllers/MovementController.php` |
| `operation.filial.movement.request.view` | view деталей запроса | SHOW | 1, 2, 3, 5, 9 | `modules/filial/controllers/MovementController.php` |

### finans.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.finans.cashbox` | cashbox grid | SHOW | 1, 2, 3, 5, 6, 9 | `modules/finans/controllers/CashboxController.php` |
| `operation.finans.cashboxBalans` | отчёт cashbox-баланса | SHOW | 1, 2, 3, 6 | `modules/finans/controllers/CashboxController.php` |
| `operation.finans.cashboxUpdate` | редактировать cashbox-строку | UPDATE | 1, 2, 3, 6 | `modules/finans/controllers/CashboxController.php` |
| `operation.finans.cashboxdisplacement` | список cashbox displacement | SHOW | 1, 2, 3, 6 | `modules/finans/controllers/CashboxDisplacementController.php:22` |
| `operation.finans.cashboxdisplacementAdd` | новый displacement | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/CashboxDisplacementController.php:139` |
| `operation.finans.cashboxdisplacementCancel` | отменить displacement | DELETE | 1, 2, 3, 6 | `modules/finans/controllers/CashboxDisplacementController.php:109` |
| `operation.finans.consumption` | список consumption | SHOW | 1, 2, 3, 5, 6 | `modules/finans/controllers/ConsumptionController.php:39` |
| `operation.finans.addconsumption` | новый consumption | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/ConsumptionController.php:100` |
| `operation.finans.editconsumption` | редактировать consumption | UPDATE | 1, 2, 3, 6 | `modules/finans/controllers/ConsumptionController.php:82` |
| `operation.finans.deleteconsumption` | удалить consumption | DELETE | 1, 2, 3 | `modules/finans/controllers/ConsumptionController.php:46` |
| `operation.finans.consumptionCategory` | управлять consumption-категориями | SHOW + CRUD | 1, 2, 3 | `modules/finans/controllers/ConsumptionController.php:272` |
| `operation.finans.consumptionReport` | consumption-отчёт | SHOW | 1, 2, 3, 5, 6, 9 | `modules/finans/controllers/ConsumptionController.php:346` |
| `operation.finans.credit` | credit-экран | SHOW | 1, 2, 3, 5, 6 | `modules/finans/controllers/ConsumptionController.php:175` |
| `operation.finans.editcredit` | редактировать credit-строку | UPDATE | 1, 2, 3, 6 | `modules/finans/views/consumption/credit.php:7` |
| `operation.finans.deletecredit` | удалить credit-строку | DELETE | 1, 2, 3 | `modules/finans/controllers/ConsumptionController.php` |
| `operation.finans.addDebt` | записать клиентский долг | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/DebtController.php` |
| `operation.finans.paymentDisplacement` | переместить платёж между cashbox’ами | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/PaymentController.php` |
| `operation.finans.pnl` | profit-and-loss отчёт | SHOW | 1, 2, 3, 9 | `modules/finans/controllers/PnlController.php:35` |

### idokon.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.idokon.incoming.request` | iDokon входящий-запрос inbox | SHOW | 1, 2, 3, 5 | `modules/idokon/controllers/IncomingController.php` |

### inventory.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.inventory.list` | список инвентаризаций | SHOW | 1, 2, 3, 5, 9 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.create` | новая инвентаризация | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.update` | редактировать инвентаризацию | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.history` | history view | SHOW | 1, 2, 3, 5, 9 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.out` | check-out инвентаризации | UPDATE | 1, 2, 3 | `modules/clients/controllers/InventorizationController.php` |

### kpi.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.kpi.list` | список KPI | SHOW | 1, 2, 3, 5, 8, 9 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.view` | KPI деталь | SHOW | 1, 2, 3, 5, 8, 9 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.create` | новый KPI | CREATE | 1, 2, 3 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.update` | редактировать KPI | UPDATE | 1, 2, 3 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.result` | viewer KPI-результатов | SHOW | 1, 2, 3, 5, 8, 9 | `modules/kpi/controllers/KpiController.php` |

### marking.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.marking.incoming` | mark-tracking incoming | SHOW | 1, 2, 3, 5 | `modules/marking/controllers/IncomingController.php` |
| `operation.marking.outgoing` | mark-tracking outgoing | SHOW | 1, 2, 3, 5 | `modules/marking/controllers/OutgoingController.php` |

### notification.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.notification.list` | inbox уведомлений | SHOW | 1, 2, 3, 5, 6, 7, 8, 9 | `modules/notification/controllers/DefaultController.php` |

### orders.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.orders.list` | grid списка заказов | SHOW | 1, 2, 3, 5, 6, 8, 9 | `modules/orders/controllers/OrdersController.php` |
| `operation.orders.view` | просмотр одного заказа | SHOW | 1, 2, 3, 5, 6, 8, 9 | `modules/orders/controllers/ViewController.php:21` |
| `operation.orders.create` | новый заказ | CREATE | 1, 2, 3, 5 | `modules/orders/controllers/CreateOrderController.php:327` |
| `operation.orders.update` | редактировать заказ | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/AddOrderController.php:52` |
| `operation.orders.edit` | order quick-edit | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/EditOrderController.php` |
| `operation.orders.print` | печать PDF/инвойсов | EXPORT | 1, 2, 3, 5, 6, 8, 9 | `modules/orders/controllers/OrdersController.php:240` |
| `operation.orders.import` | импорт заказов из XLSX/1C | CREATE | 1, 2, 3 | `modules/orders/controllers/ImportOrderController.php:60` |
| `operation.orders.importDefect` | импорт defects | CREATE | 1, 2, 3 | `modules/orders/controllers/ImportOrderController.php:66` |
| `operation.orders.expeditor` | назначить экспедитора заказу | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/OrdersController.php` |
| `operation.orders.tara` | строки tara (упаковки) | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/TaraController.php` |
| `operation.orders.rejects` | пометить строки заказа отклонёнными | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/RejectController.php` |
| `operation.orders.status` | сменить статус заказа | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/OrderStateController.php` |
| `operation.orders.onMap` | order on map view | SHOW | 1, 2, 3, 5, 8, 9 | `modules/orders/controllers/ViewController.php:28` |
| `operation.orders.createRecovery` | recovery (return) заказ — создать | CREATE | 1, 2, 3 | `modules/orders/controllers/RecoveryController.php` |
| `operation.orders.updateRecovery` | редактировать recovery-заказ | UPDATE | 1, 2, 3 | `modules/orders/controllers/RecoveryController.php` |
| `operation.orders.createReplace` | заказ замены | CREATE | 1, 2, 3 | `modules/orders/controllers/ReplaceController.php` |
| `operation.orders.supplier.receipt` | supplier-receipt заказ | CREATE | 1, 2, 3 | `modules/orders/controllers/SupplierController.php` |
| `operation.orders.denyEditAgent` | блокировать переназначение агента | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditOnSent` | блокировать редактирование после статуса SENT | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditOnDeliver` | блокировать редактирование после статуса DELIVERED | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditOnCancelOrReturn` | блокировать редактирование после CANCEL/RETURN | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditPriceType` | блокировать смену price-type | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditQuantity` | блокировать редактирование количества строки | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditWarehouse` | блокировать смену warehouse | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyFastEditing` | блокировать fast-edit modal | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/OrdersController.php` |
| `operation.orders.denyFullyUpateRecovery` | блокировать полное recovery-редактирование | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/RecoveryController.php` |
| `operation.orders.denyPartialReturn` | блокировать partial-return | NEGATIVE | по умолчанию выдано всем | `modules/orders/controllers/ReturnController.php` |

### other.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.other.gps` | live GPS map для staff | SHOW | 1, 2, 3, 8, 9 | `modules/other/controllers/GpsController.php` |

### planning.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.planning.byproduct` | by-product planning view | SHOW | 1, 2, 3, 8 | `modules/stock/controllers/PlanProductController.php:43` |
| `operation.planning.byproductCreate` | создать by-product план | CREATE | 1, 2, 3, 8 | `modules/stock/controllers/PlanProductController.php` |
| `operation.planning.outlet` | outlet-план | SHOW | 1, 2, 3, 8 | `modules/stock/controllers/PlanOutletController.php` |
| `operation.planning.results` | результаты плана | SHOW | 1, 2, 3, 5, 8, 9 | `modules/stock/controllers/PlanController.php` |
| `operation.planning.setup` | plan setup | UPDATE | 1, 2, 3 | `modules/stock/controllers/PlanController.php` |

### rbac.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.rbac.users` | RBAC user-назначения | SHOW + CRUD | только 1, 3 | `modules/access/controllers/BackendController.php` |
| `operation.rbac.roles` | управление RBAC-ролями | SHOW + CRUD | только 1, 3 | `modules/access/controllers/BackendController.php` |
| `operation.rbac.tasks` | RBAC tasks | SHOW + CRUD | только 1, 3 | `modules/access/controllers/BackendController.php` |
| `operation.rbac.operations` | управление RBAC-операциями | SHOW + CRUD | только 1, 3 | `modules/access/controllers/BackendController.php` |

### reports.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.reports.agent` | per-agent отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/AgentController.php` |
| `operation.reports.agentVisits` | agent-visits отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/AgentVisitsController.php` |
| `operation.reports.analyze` | analytics-экспорт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/AnalyzeController.php` |
| `operation.reports.bonusReport` | bonus-отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/BonusController.php` |
| `operation.reports.bonusReportDetail` | bonus-отчёт деталь | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/BonusController.php` |
| `operation.reports.bonusAccumulation` | накопление бонусов | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/BonusController.php` |
| `operation.reports.classification` | классификация клиентов | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ClassificationController.php` |
| `operation.reports.classificationRFM` | RFM-классификация | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ClassificationController.php` |
| `operation.reports.customer` | customer-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/CustomerController.php` |
| `operation.reports.customerDetail` | customer-отчёт деталь | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/CustomerController.php` |
| `operation.reports.discountDetail` | discount-деталь | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/DiscountController.php` |
| `operation.reports.expeditor` | expeditor-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.expeditorDebt` | expeditor-долг | SHOW | 1, 2, 3, 5, 6, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.expeditorDefect` | expeditor-defect | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.expeditorReport` | полный expeditor-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.export` | кнопка export-everything | EXPORT | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExportController.php` |
| `operation.reports.inventorization` | inventarization-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/InventorizationController.php` |
| `operation.reports.markupReport` | markup-отчёт | SHOW | 1, 2, 3, 9 | `modules/reports/controllers/MarkupController.php` |
| `operation.reports.minimum` | minimum-stock отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/MinimumController.php` |
| `operation.reports.photoReport` | photo-отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/PhotoController.php` |
| `operation.reports.planExpeditor` | expeditor-план | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/PlanController.php` |
| `operation.reports.price` | price-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/PriceController.php` |
| `operation.reports.report` | generic report runner | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ReportController.php` |
| `operation.reports.reportBuilder` | report builder UI | SHOW | 1, 2, 3, 9 | `modules/reports/controllers/ReportBuilderController.php` |
| `operation.reports.reportVisit` | visit-отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/VisitController.php` |
| `operation.reports.rlpReport` | RLP-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/RlpController.php` |
| `operation.reports.tara` | tara-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/clients/controllers/TaraController.php:49` |
| `operation.reports.telegram` | Telegram subscriber-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/TelegramController.php` |
| `operation.reports.tg.feedbackReport` | TG feedback | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/TelegramController.php` |
| `operation.reports.volumeReport` | volume-отчёт v1 | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/VolumeController.php` |
| `operation.reports.volumeReportV2` | volume-отчёт v2 | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/VolumeController.php` |
| `operation.reports.workingTime` | working-time отчёт | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/WorkingTimeController.php` |

### settings.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.settings.user` | user-админ | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/UserController.php:610` |
| `operation.settings.product` | каталог продуктов | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/ProductController.php` |
| `operation.settings.productCategory` | дерево категорий | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CategoryController.php` |
| `operation.settings.productCaseType` | product case-типы | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CaseTypeController.php` |
| `operation.settings.price` | price-book | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PriceController.php` |
| `operation.settings.priceType` | каталог price-типов | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PriceTypeController.php` |
| `operation.settings.changePrice` | bulk-смена цен | UPDATE | 1, 2, 3 | `modules/settings/controllers/PriceController.php` |
| `operation.settings.currency` | курсы валют | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CurrencyController.php` |
| `operation.settings.closeDay` | закрытие учётного периода | UPDATE | 1, 2, 3 | `modules/settings/controllers/CloseDayController.php` |
| `operation.settings.partners` | каталог партнёров | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PartnersController.php` |
| `operation.settings.diler` | каталог дилеров | SHOW + CRUD | только 1, 3 | `modules/settings/controllers/DilerController.php` |
| `operation.settings.tradingTeam` | конфиг trading-команды | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TradingTeamController.php` |
| `operation.settings.city` | справочник городов | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CityController.php` |
| `operation.settings.channel` | каналы продаж | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/ChannelController.php` |
| `operation.settings.clientCategory` | client-категории | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/ClientCategoryController.php` |
| `operation.settings.akbCategory` | AKB-категории | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/AkbCategoryController.php` |
| `operation.settings.bonus` | bonus-правила | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/BonusController.php` |
| `operation.settings.rlpBonus` | RLP bonus | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/RlpBonusController.php` |
| `operation.settings.loyalty` | loyalty-программы | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/LoyaltyController.php` |
| `operation.settings.reject` | reject-причины | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/RejectController.php` |
| `operation.settings.rejectDefect` | каталог defects | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/RejectDefectController.php` |
| `operation.settings.inventoryType` | inventarization-типы | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/InventoryTypeController.php` |
| `operation.settings.photoReportCategory` | photo-report категории | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PhotoReportCategoryController.php` |
| `operation.settings.tags` | каталог тегов | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TagsController.php` |
| `operation.settings.tara` | каталог tara | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TaraController.php` |
| `operation.settings.taskType` | типы задач | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TaskTypeController.php` |
| `operation.settings.knowledgeCategory` | категории knowledge-base | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/KnowledgeCategoryController.php` |
| `operation.settings.knowledgePost` | посты knowledge-base | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/KnowledgePostController.php` |
| `operation.settings.unit` | каталог единиц измерения | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/UnitController.php` |
| `operation.settings.smartUp` | настройки SmartUp-интеграции | SHOW + CRUD | только 1, 3 | `modules/settings/controllers/SmartUpController.php` |

### smartup5x.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.smartup5x.index` | консоль SmartUp 5.x sync | SHOW | 1, 2, 3, 5 | `modules/smartup5x/controllers/DefaultController.php` |

### sms.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.sms.list` | исходящие SMS-список | SHOW | 1, 2, 3, 5, 9 | `modules/sms/controllers/DefaultController.php` |
| `operation.sms.template` | SMS-шаблоны | SHOW + CRUD | 1, 2, 3 | `modules/sms/controllers/TemplateController.php` |
| `operation.sms.package.buying` | покупка SMS-пакета | UPDATE | только 1, 3 | `modules/sms/controllers/PackageController.php` |

### stock.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.stock.list` | stock grid | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.detail` | деталь складской строки | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.create` | новая stock-строка | CREATE | 1, 2, 3, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.update` | редактировать stock-строку | UPDATE | 1, 2, 3, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.delete` | удалить stock-строку | DELETE | 1, 2, 3 | `modules/stock/controllers/StockController.php` |
| `operation.stock.movement` | warehouse-to-warehouse movement | SHOW + CRUD | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/MovementController.php` |
| `operation.stock.exchange` | обмен между машинами | CREATE | 1, 2, 3 | `modules/stock/controllers/ExchangeController.php` |
| `operation.stock.excretion` | списание машины | CREATE | 1, 2, 3 | `modules/stock/controllers/ExcretionController.php` |
| `operation.stock.corrector` | ручная stock-коррекция | UPDATE | 1, 2, 3 | `modules/stock/controllers/CorrectorController.php` |
| `operation.stock.dailyRemainder` | daily-remainder отчёт | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/DailyController.php` |
| `operation.stock.lotReport` | per-lot отчёт | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/LotController.php` |
| `operation.stock.materialReport` | material-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/MaterialController.php` |
| `operation.stock.profit` | profit by product | SHOW | 1, 2, 3, 9 | `modules/stock/controllers/ProfitController.php` |
| `operation.stock.purchase` | новый purchase-документ | CREATE | 1, 2, 3, 20 | `modules/stock/controllers/PurchaseController.php` |
| `operation.stock.purchaseUpdate` | редактировать purchase | UPDATE | 1, 2, 3, 20 | `modules/stock/controllers/PurchaseController.php` |
| `operation.stock.purchaseView` | view purchase | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/PurchaseController.php` |
| `operation.stock.purchaseRefund` | purchase-возврат | CREATE | 1, 2, 3, 20 | `modules/stock/controllers/PurchaseRefundController.php` |
| `operation.stock.updatePurchaseRefund` | редактировать purchase-возврат | UPDATE | 1, 2, 3, 20 | `models/PurchaseRefund.php:111` |
| `operation.stock.purchaseReport` | purchase-отчёт | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/PurchaseReportController.php` |
| `operation.stock.purchaseReportProfit` | purchase-profit отчёт | SHOW | 1, 2, 3, 9 | `modules/stock/controllers/PurchaseReportController.php` |
| `operation.stock.pivotDetail` | stock pivot-деталь | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/PivotController.php` |
| `operation.stock.recommend` | рекомендованный заказ | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/RecommendController.php` |
| `operation.stock.vsExchange` | VS exchange список | SHOW | 1, 2, 3, 5 | `modules/vs/controllers/EditOrderController.php` |
| `operation.stock.vsExchangeAdd` | новый VS exchange | CREATE | 1, 2, 3, 5 | `modules/vs/controllers/CreateOrderController.php` |
| `operation.stock.vsExchangeEdit` | редактировать VS exchange | UPDATE | 1, 2, 3, 5 | `modules/vs/controllers/EditOrderController.php` |
| `operation.stock.vsReturn` | VS return список | SHOW | 1, 2, 3, 5 | `modules/vs/controllers/OrderController.php` |
| `operation.stock.vsReturnAdd` | новый VS return | CREATE | 1, 2, 3, 5 | `modules/vs/controllers/CreateOrderController.php` |
| `operation.stock.vsReturnEdit` | редактировать VS return | UPDATE | 1, 2, 3, 5 | `modules/vs/controllers/EditOrderController.php` |
| `operation.stock.vsReturnView` | view VS return | SHOW | 1, 2, 3, 5 | `modules/vs/controllers/ViewController.php` |

### supervayzer.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.supervayzer.list` | список супервайзеров | SHOW | 1, 2, 3, 8 | `modules/staff/controllers/SupervayzerController.php` |
| `operation.supervayzer.create` | добавить супервайзера | CREATE | 1, 2, 3, 8 | `modules/staff/controllers/SupervayzerController.php` |
| `operation.supervayzer.update` | редактировать супервайзера | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/SupervayzerController.php` |
| `operation.supervayzer.delete` | удалить супервайзера | DELETE | 1, 2, 3 | `modules/staff/controllers/SupervayzerController.php` |

### task.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.task.list` | список задач | SHOW | 1, 2, 3, 5, 8, 9 | `modules/task/controllers/TaskController.php` |
| `operation.task.create` | новая задача | CREATE | 1, 2, 3, 5, 8 | `modules/task/controllers/TaskController.php` |
| `operation.task.update` | редактировать задачу | UPDATE | 1, 2, 3, 5, 8 | `modules/task/controllers/TaskController.php` |
| `operation.task.photVote` | photo-vote review | UPDATE | 1, 2, 3, 8 | `modules/task/controllers/PhotoVoteController.php` |

### vs.\*

| Операция | Защищает | Метод | Дефолтные роли | Каноническое |
|----------|----------|-------|----------------|--------------|
| `operation.vs.deny.status.to.lower` | блокировать понижение VS-статуса | NEGATIVE | по умолчанию выдано всем | `modules/vs/controllers/OrderController.php` |
| `operation.vs.downloads` | VS document downloads | EXPORT | 1, 2, 3, 5, 9 | `modules/vs/controllers/ViewController.php` |

## Gotchas

### Operation-строки могут быть частичными в error-сообщениях

`H::access` усекает operation-строку до 16 chars, когда
она появляется в error-логах:

```text
H::access('operation.dashb...')
H::access('operation.setti...')
```

Когда вы видите 403 stack-trace вроде такого, grep’ните ответственный
контроллер (третья строка stack-trace) на `H::access(`
и прочитайте operation-строку напрямую из source.

### NEGATIVE-флаги инвертированы

Операции под `operation.orders.denyEdit*` и
`operation.vs.deny.status.to.lower` **инвертированы**: выдача их
роли блокирует действие. Колонка "Default roles" выше перечисляет,
у кого есть deny — то есть кто **ограничен**, а не кому
разрешено.

### Один check-вызов может стоять за несколько методов

Многие контроллеры защищают всю CRUD-поверхность одной
operation-строкой. Например,
`operation.finans.consumptionCategory` покрывает list, add, edit и
delete — нет отдельного `.deleteConsumptionCategory`. Колонка
"Method" показывает "SHOW + CRUD", когда это так.

### ServerSettings может обойти операцию

Несколько code-path’ей коротко замыкают `H::access` на основе
флага `ServerSettings::*()`. Пример
(`modules/finans/views/consumption/index.php:159`):

```php
if (ServerSettings::enableDeleteConsumptionOfShipperPayment() ||
    H::access('operation.finans.deleteconsumption', true) ...)
```

Когда server-setting on для тенанта, кнопка удаления
появляется для **любого**, независимо от роли. Аудитируйте
таблицу `ServerSettings`, расследуя «почему эта роль может делать X?»

### У некоторых операций нет канонической проверки

Горстка legacy-операций существует в таблице `authitem`, но
никогда не упоминается в текущем коде `H::access`. Примеры:
`operation.rbac.` (с trailing-точкой, используется как prefix-scan в
RBAC admin UI). Удаление таких строк безопасно.

### file:line ссылки могут устаревать

Колонка "Canonical" указывает на файл и (где доступно) строку,
где операция проверяется. Номера строк извлекались из
sd-main commit’а на момент написания; последующие рефакторы
их сдвинут. Если строка не совпадает, ищите файл по operation-
строке — обычно будет только одно вхождение.

### View-layer gates отличаются от controller-layer gates

Одна и та же операция часто проверяется дважды:

1. Наверху controller-action’а (primary gate).
2. Внутри view, вокруг кнопки или menu-item, чтобы скрыть или показать
   в UI.

Выдача операции делает кнопку видимой И позволяет
контроллеру обслужить запрос. Отзыв скрывает кнопку, но
**не блокирует** контроллер — если контроллер также не
защищает её. Когда дебажите «я отозвал X, но они всё ещё могут POST к
этому», проверьте, есть ли у контроллера `H::access(...)` наверху
action’а.

## См. также

- [Матрица RBAC](./rbac-matrix.md) — roles-times-operations grid.
- [RBAC primer](./rbac.md) — layout таблицы `authitem` и cache-
  wiring.
- [Auth and roles](./auth-and-roles.md) — канонический список ролей.
- [sd-main landmines](./sd-main-landmines.md) — RBAC-adjacent
  footguns.
