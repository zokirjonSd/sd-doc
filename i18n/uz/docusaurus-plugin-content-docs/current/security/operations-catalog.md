---
sidebar_position: 8
title: Amaliyotlar katalogi
audience: [xavfsizlik muhandislari, devops, qoʻllab-quvvatlash]
summary: sd-main’dagi H::access yoki Yii::app()->user->checkAccess’ga uzatiladigan har bir operation.* satrining alifbo tartibidagi maʼlumotnomasi — kontroller/action, kanonik chaqiruv joyi va default berilgan rollar bilan.
topics: [rbac, operations, permissions, access-control, sd-main]
---

# Amaliyotlar katalogi (sd-main)

Bu sahifa sd-main runtime’da tekshiradigan har bir `operation.*`
ruxsat satrini sanaydi. Maʼlumotlar `protected/modules/`,
`protected/models/` va `protected/components/` boʻylab
`H::access('operation.*')` va `Yii::app()->user->checkAccess(...)`
greppi orqali olingan.

Bu yerga "operation.orders.update (H::access)" kabi xabar bilan 403
duch kelganda murojaat qiling, quyidagilarni bilish uchun:

- Qaysi kontroller/action 403 berdi.
- Tekshiruv qaysi metodni amalga oshiradi (sd-main’dagi har bir
  `H::access(...)` chaqirig'i bitta argumentli, shuning uchun
  SHOW/CREATE/UPDATE boʻlinishi yoʻq — **action nomi**ning oʻzi
  metodni kodlaydi).
- Ruxsatga ega default rollar qaysilar (rasmiy rollar jadvali uchun
  [RBAC matritsasi](./rbac-matrix.md)ga qarang).
- Gate uchun oʻqish kerak boʻlgan kanonik file:line.

## Katalog qanday qurilgan

sd-main yangiroq SalesDoctor xizmatlari ishlatadigan
`Access::check($operation, Access::SHOW | Access::CREATE | ...)` koʻp argumentli
patternni ishlatmaydi. Buning oʻrniga har bir amaliyot
oʻzining atomik booleani: `operation.orders.create` —
`authitem`’dagi `operation.orders.update`’dan farqli bitta qator.

Faqat bitta gate yordamchisi bor: `protected/components/H.php`’dagi
`H::access($operation, $isAjax = false)`. Ichkarida u
quyidagilarni bajaradi:

1. Agar guest → `/site/login`’ga redirect.
2. Agar `User.ROLE in H::$allowRoles = [3, 1]` → true qaytaradi.
3. `Yii::app()->user->checkAccess($operation)`’ni chaqiradi. Agar false YOKI
   `User.ROLE in H::$denyRoles = [11, 10, 4]` → 403 throw qiladi (yoki
   `$isAjax = true` boʻlsa false qaytaradi).
4. Aks holda true qaytaradi.

Shuning uchun quyidagi jadvaldagi "Method" ustuni chaqirilgan flagdan emas,
**amaliyot suffiksidan kelib chiqadi**. Konvensional suffikslar:

| Suffiks | Metod |
|---------|-------|
| `.list` / `.index` | SHOW (list) |
| `.view` / `.detail` / `.report` | SHOW (single) |
| `.create` / `.add*` | CREATE |
| `.update` / `.edit*` / `.bind` / `.setActive` | UPDATE |
| `.delete` / `.cancel` | DELETE |
| `.deny*` | NEGATIVE FLAG (berilishi tahrirni bloklaydi) |
| `.print` / `.export` | EXPORT |

Bir amaliyot bir ekrandagi koʻp metodni himoyalaganda
(masalan, `operation.finans.cashboxdisplacement` ham index ko‘rinishini,
ham cancel tugmasini himoyalaydi), jadvalda "SHOW + UPDATE" deb qayd etiladi.

## Katalog

### agents.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.agents.list` | `staff/agent/index` | SHOW | 1, 2, 3, 5, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.create` | `staff/agent/create` | CREATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.update` | `staff/agent/update` | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.delete` | `staff/agent/delete` | DELETE | 1, 2, 3 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.limit` | per-agent miqdor limitini tahrirlash | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.paket` | agentga sales paketini biriktirish | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.reception` | reception ekraniga kirish | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.reestablish` | soft-deleted agentni tiklash | UPDATE | 1, 2, 3 | `modules/staff/controllers/AgentController.php` |
| `operation.agents.visit.ordering` | agent marshrutidagi toʻxtashlarni qayta tartiblash | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/AgentController.php` |

### adt.\* / adtAudit.\* / adtPoll.\* / adtReports.\* / adtMixReport.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.adt.visit-report` | merchandayzing visit hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/VisitController.php` |
| `operation.adtAudit.list` | audit roʻyxati | SHOW | 1, 2, 3, 5, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtAudit.create` | yangi audit | CREATE | 1, 2, 3, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtAudit.update` | auditni tahrir | UPDATE | 1, 2, 3, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtAudit.changeVisitDetail` | visit maydonlarini post-hoc tahrir | UPDATE | 1, 2, 3, 8 | `modules/adt/controllers/AuditController.php` |
| `operation.adtPoll.list` | poll roʻyxati | SHOW | 1, 2, 3, 5, 8 | `modules/adt/controllers/PollController.php` |
| `operation.adtPoll.create` | yangi poll | CREATE | 1, 2, 3, 8 | `modules/adt/controllers/PollController.php` |
| `operation.adtPoll.update` | pollni tahrir | UPDATE | 1, 2, 3, 8 | `modules/adt/controllers/PollController.php` |
| `operation.adtMixReport.index` | mix hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/MixReportController.php` |
| `operation.adtReports.available` | available-products hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.base` | bazaviy store-check hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.daily` | kunlik merchandayzing hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.monthly` | oylik merchandayzing hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.price` | price-shelf hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.retail` | retail-share hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |
| `operation.adtReports.storeCheck` | toʻliq store-check tahlili | SHOW | 1, 2, 3, 5, 8, 9 | `modules/adt/controllers/ReportsController.php` |

### audit.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.audit.all` | audit log koʻruvchisi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/audit/controllers/DefaultController.php` |

### billing.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.billing.index` | tenant billing dashboardi | SHOW | faqat 1, 3 | `modules/billing/controllers/DefaultController.php` |
| `operation.billing.distr` | distribution hisoboti | SHOW | faqat 1, 3 | `modules/billing/controllers/DistrController.php` |
| `operation.billing.sms` | SMS xarajatlari hisoboti | SHOW | faqat 1, 3 | `modules/billing/controllers/SmsController.php` |

Hatto rol 2 (filial admin) ham billingni koʻra olmaydi — ular
filial adminlari tenant hisobini koʻrmasligi uchun `H::$allowRoles`
(1 va 3) uchun zahiralangan.

### clients.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.clients.list` | mijozlar roʻyxati gridi | SHOW | 1, 2, 3, 5, 6, 7, 8, 9 | `modules/clients/controllers/ClientController.php:156` |
| `operation.clients.view` | bitta mijoz koʻrinishi | SHOW | 1, 2, 3, 5, 6, 7, 8, 9 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.create` | yangi mijoz qoʻshish | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/AddClientController.php` |
| `operation.clients.update` | mijozni tahrir | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ViewController.php:9` |
| `operation.clients.duplicate` | mijozni klonlash | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.setActive` | ACTIVE bayrogʻini almashtirish | UPDATE | 1, 2, 3, 5, 8 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.banMakingClientActive` | mijozni faollashtirishni bloklash | NEGATIVE | 1, 2, 3 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.banMakingClientInactive` | mijozni nofaollashtirishni bloklash | NEGATIVE | 1, 2, 3 | `modules/clients/controllers/ClientController.php` |
| `operation.clients.shipper` | shipper ekrani | SHOW | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php` |
| `operation.clients.shipperFinans` | shipper finans tab | SHOW | 1, 2, 3, 5, 6 | `modules/clients/controllers/ShipperFinansController.php:50` |
| `operation.clients.shipperFinans.initialBalans` | shipper uchun boshlangʻich balans | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php:573` |
| `operation.clients.shipperFinans.revise` | shipper hisoblashuvi | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php:270` |
| `operation.clients.shipperFinans.report` | shipper hisoboti | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/ShipperFinansController.php:361` |
| `operation.clients.expeditorDolg` | expeditor qarzi | SHOW | 1, 2, 3, 5, 6 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.finans` | mijoz finans kartasi | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/FinansController.php` |
| `operation.clients.finansCreate` | finans tranzaksiyasini yaratish | CREATE | 1, 2, 3, 5, 6 | `modules/clients/controllers/ComputationController.php:1440` |
| `operation.clients.finansDelete` | finans tranzaksiyasini oʻchirish | DELETE | 1, 2, 3 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.finansInitialBalans` | boshlangʻich balans | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.finansCreateInitialBalans` | boshlangʻich balans qatorini yaratish | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/ShipperFinansController.php:585` |
| `operation.clients.finansReport` | finans hisoboti | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/FinansController.php` |
| `operation.clients.finansRevise` | mijoz hisoblashuvi | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/ReviseController.php` |
| `operation.clients.transactions` | tranzaksiyalar roʻyxati | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/TransactionsController.php` |
| `operation.clients.transactionsView` | bitta tranzaksiyani koʻrish | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/ComputationController.php:48` |
| `operation.clients.transactionsUpdate` | tranzaksiyani tahrir | UPDATE | 1, 2, 3, 6 | `modules/clients/controllers/ShipperFinansController.php:463` |
| `operation.clients.transactionWriteoff` | yomon qarzni hisobdan chiqarish | UPDATE | 1, 2, 3 | `modules/clients/controllers/TransactionController.php` |
| `operation.clients.transactionsConversion` | valyuta konvertatsiyasi | UPDATE | 1, 2, 3 | `modules/clients/controllers/TransactionController.php` |
| `operation.clients.transactionPivot` | tranzaksiyalar pivoti | SHOW | 1, 2, 3, 5, 6, 9 | `modules/clients/controllers/TransactionsController.php` |
| `operation.clients.paymentApproval` | kutilayotgan toʻlovlarni tasdiqlash | UPDATE | 1, 2, 3, 6 | `modules/clients/controllers/PaymentApprovalController.php` |
| `operation.clients.approval` | ommaviy tasdiqlash ekrani | UPDATE | 1, 2, 3, 5, 8 | `modules/clients/controllers/ApprovalController.php` |
| `operation.clients.approval.view` | tasdiqlash jurnali koʻrinishi | SHOW | 1, 2, 3, 5, 8 | `modules/clients/controllers/ApprovalController.php` |
| `operation.clients.approval.delete` | tasdiqlash yozuvini oʻchirish | DELETE | 1, 2, 3 | `modules/clients/controllers/ApprovalController.php` |
| `operation.clients.allowBind` | mijozga allow-list’ni biriktirish | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.priceTypeBind` | narx turini biriktirish | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.rlpBind` | RLP paketni biriktirish | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.bonusBind` | bonus dasturni biriktirish | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.configBind` | per-mijoz config bayroqlarini biriktirish | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/BindController.php` |
| `operation.clients.map` | mijozlar xaritasi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/clients/controllers/MapController.php` |
| `operation.clients.kassaIncome` | mijozdan kassa daromadini yozib olish | CREATE | 1, 2, 3, 6 | `modules/clients/controllers/ComputationController.php` |
| `operation.clients.agentVisits` | mijoz kartasidagi tashriflar tabi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/clients/controllers/ViewController.php:15` |
| `operation.clients.generateQR` | mijoz QR yaratish | SHOW | 1, 2, 3, 5 | `modules/clients/controllers/ClientController.php` |

### dashboard.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.dashboard.finans` | finans dashboardi | SHOW | 1, 2, 3, 5, 9 | `modules/dashboard/controllers/FinansController.php` |
| `operation.dashboard.sales` | savdo dashboardi | SHOW | 1, 2, 3, 5, 9 | `modules/dashboard/controllers/SalesController.php` |
| `operation.dashboard.supervayzer` | supervisor dashboardi | SHOW | 1, 2, 3, 8 | `modules/dashboard/controllers/SupervayzerController.php:66` |

### doctor.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.doctor.akb` | AKB analitikasi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/AkbController.php` |
| `operation.doctor.akbPlan` | AKB rejasini tahrir | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/AkbController.php` |
| `operation.doctor.outlet` | sotuv nuqtasi analitikasi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/OutletController.php` |
| `operation.doctor.outletPlan` | sotuv nuqtasi rejasini tahrir | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/OutletController.php` |
| `operation.doctor.personal` | shaxsiy skor | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/PersonalController.php` |
| `operation.doctor.sku` | SKU analitikasi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/SkuController.php` |
| `operation.doctor.skuPlan` | SKU rejasini tahrir | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/SkuController.php` |
| `operation.doctor.strikePlan` | strike rejasi | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/StrikeController.php` |
| `operation.doctor.strikeRate` | strike-rate analitikasi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/StrikeController.php` |
| `operation.doctor.total` | umumiy analitika | SHOW | 1, 2, 3, 5, 8, 9 | `modules/doctor/controllers/TotalController.php` |
| `operation.doctor.volumePlan` | hajm rejasi muharriri | UPDATE | 1, 2, 3, 8 | `modules/doctor/controllers/VolumeController.php` |

### expeditor.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.expeditor.list` | ekspeditorlar roʻyxati | SHOW | 1, 2, 3, 5, 8, 9 | `modules/staff/controllers/ExpeditorController.php` |
| `operation.expeditor.create` | ekspeditor qoʻshish | CREATE | 1, 2, 3, 5 | `modules/staff/controllers/ExpeditorController.php` |
| `operation.expeditor.update` | ekspeditorni tahrir | UPDATE | 1, 2, 3, 5 | `modules/staff/controllers/ExpeditorController.php` |

### filial.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.filial.movement.request.list` | filial-filial harakat soʻrovlari | SHOW | 1, 2, 3, 5, 9 | `modules/filial/controllers/MovementController.php` |
| `operation.filial.movement.request.create` | yangi soʻrov | CREATE | 1, 2, 3, 5 | `modules/filial/controllers/MovementController.php` |
| `operation.filial.movement.request.edit` | soʻrovni tahrir | UPDATE | 1, 2, 3, 5 | `modules/filial/controllers/MovementController.php` |
| `operation.filial.movement.request.view` | soʻrov detalini koʻrish | SHOW | 1, 2, 3, 5, 9 | `modules/filial/controllers/MovementController.php` |

### finans.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.finans.cashbox` | kassa gridi | SHOW | 1, 2, 3, 5, 6, 9 | `modules/finans/controllers/CashboxController.php` |
| `operation.finans.cashboxBalans` | kassa balans hisoboti | SHOW | 1, 2, 3, 6 | `modules/finans/controllers/CashboxController.php` |
| `operation.finans.cashboxUpdate` | kassa qatorini tahrir | UPDATE | 1, 2, 3, 6 | `modules/finans/controllers/CashboxController.php` |
| `operation.finans.cashboxdisplacement` | kassa siljish roʻyxati | SHOW | 1, 2, 3, 6 | `modules/finans/controllers/CashboxDisplacementController.php:22` |
| `operation.finans.cashboxdisplacementAdd` | yangi siljish | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/CashboxDisplacementController.php:139` |
| `operation.finans.cashboxdisplacementCancel` | siljishni bekor qilish | DELETE | 1, 2, 3, 6 | `modules/finans/controllers/CashboxDisplacementController.php:109` |
| `operation.finans.consumption` | consumption roʻyxati | SHOW | 1, 2, 3, 5, 6 | `modules/finans/controllers/ConsumptionController.php:39` |
| `operation.finans.addconsumption` | yangi consumption | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/ConsumptionController.php:100` |
| `operation.finans.editconsumption` | consumptionni tahrir | UPDATE | 1, 2, 3, 6 | `modules/finans/controllers/ConsumptionController.php:82` |
| `operation.finans.deleteconsumption` | consumptionni oʻchirish | DELETE | 1, 2, 3 | `modules/finans/controllers/ConsumptionController.php:46` |
| `operation.finans.consumptionCategory` | consumption kategoriyalarini boshqarish | SHOW + CRUD | 1, 2, 3 | `modules/finans/controllers/ConsumptionController.php:272` |
| `operation.finans.consumptionReport` | consumption hisoboti | SHOW | 1, 2, 3, 5, 6, 9 | `modules/finans/controllers/ConsumptionController.php:346` |
| `operation.finans.credit` | credit ekrani | SHOW | 1, 2, 3, 5, 6 | `modules/finans/controllers/ConsumptionController.php:175` |
| `operation.finans.editcredit` | credit qatorini tahrir | UPDATE | 1, 2, 3, 6 | `modules/finans/views/consumption/credit.php:7` |
| `operation.finans.deletecredit` | credit qatorini oʻchirish | DELETE | 1, 2, 3 | `modules/finans/controllers/ConsumptionController.php` |
| `operation.finans.addDebt` | mijoz qarzini yozib olish | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/DebtController.php` |
| `operation.finans.paymentDisplacement` | toʻlovni kassalar oʻrtasida koʻchirish | CREATE | 1, 2, 3, 6 | `modules/finans/controllers/PaymentController.php` |
| `operation.finans.pnl` | foyda-zarar hisoboti | SHOW | 1, 2, 3, 9 | `modules/finans/controllers/PnlController.php:35` |

### idokon.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.idokon.incoming.request` | iDokon kiruvchi-soʻrov inbox | SHOW | 1, 2, 3, 5 | `modules/idokon/controllers/IncomingController.php` |

### inventory.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.inventory.list` | inventarizatsiyalar roʻyxati | SHOW | 1, 2, 3, 5, 9 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.create` | yangi inventarizatsiya | CREATE | 1, 2, 3, 5 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.update` | inventarizatsiyani tahrir | UPDATE | 1, 2, 3, 5 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.history` | tarix koʻrinishi | SHOW | 1, 2, 3, 5, 9 | `modules/clients/controllers/InventorizationController.php` |
| `operation.inventory.out` | inventarizatsiyadan chiqarish | UPDATE | 1, 2, 3 | `modules/clients/controllers/InventorizationController.php` |

### kpi.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.kpi.list` | KPI roʻyxati | SHOW | 1, 2, 3, 5, 8, 9 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.view` | KPI detali | SHOW | 1, 2, 3, 5, 8, 9 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.create` | yangi KPI | CREATE | 1, 2, 3 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.update` | KPI’ni tahrir | UPDATE | 1, 2, 3 | `modules/kpi/controllers/KpiController.php` |
| `operation.kpi.result` | KPI natija koʻruvchisi | SHOW | 1, 2, 3, 5, 8, 9 | `modules/kpi/controllers/KpiController.php` |

### marking.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.marking.incoming` | belgi-kuzatish kiruvchi | SHOW | 1, 2, 3, 5 | `modules/marking/controllers/IncomingController.php` |
| `operation.marking.outgoing` | belgi-kuzatish chiquvchi | SHOW | 1, 2, 3, 5 | `modules/marking/controllers/OutgoingController.php` |

### notification.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.notification.list` | bildirishnoma inbox | SHOW | 1, 2, 3, 5, 6, 7, 8, 9 | `modules/notification/controllers/DefaultController.php` |

### orders.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.orders.list` | buyurtmalar roʻyxati gridi | SHOW | 1, 2, 3, 5, 6, 8, 9 | `modules/orders/controllers/OrdersController.php` |
| `operation.orders.view` | bitta buyurtmani koʻrish | SHOW | 1, 2, 3, 5, 6, 8, 9 | `modules/orders/controllers/ViewController.php:21` |
| `operation.orders.create` | yangi buyurtma | CREATE | 1, 2, 3, 5 | `modules/orders/controllers/CreateOrderController.php:327` |
| `operation.orders.update` | buyurtmani tahrir | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/AddOrderController.php:52` |
| `operation.orders.edit` | buyurtmani tez tahrir | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/EditOrderController.php` |
| `operation.orders.print` | PDF/invoyslarni chop etish | EXPORT | 1, 2, 3, 5, 6, 8, 9 | `modules/orders/controllers/OrdersController.php:240` |
| `operation.orders.import` | XLSX/1C dan buyurtmalarni import | CREATE | 1, 2, 3 | `modules/orders/controllers/ImportOrderController.php:60` |
| `operation.orders.importDefect` | defektlarni import | CREATE | 1, 2, 3 | `modules/orders/controllers/ImportOrderController.php:66` |
| `operation.orders.expeditor` | buyurtmaga ekspeditor biriktirish | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/OrdersController.php` |
| `operation.orders.tara` | tara (qadoqlash) qatorlari | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/TaraController.php` |
| `operation.orders.rejects` | buyurtma qatorlarini rad etilgan deb belgilash | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/RejectController.php` |
| `operation.orders.status` | buyurtma holatini oʻzgartirish | UPDATE | 1, 2, 3, 5 | `modules/orders/controllers/OrderStateController.php` |
| `operation.orders.onMap` | buyurtmani xaritada koʻrish | SHOW | 1, 2, 3, 5, 8, 9 | `modules/orders/controllers/ViewController.php:28` |
| `operation.orders.createRecovery` | recovery (return) buyurtma — yaratish | CREATE | 1, 2, 3 | `modules/orders/controllers/RecoveryController.php` |
| `operation.orders.updateRecovery` | recovery buyurtmani tahrir | UPDATE | 1, 2, 3 | `modules/orders/controllers/RecoveryController.php` |
| `operation.orders.createReplace` | almashtirish buyurtmasi | CREATE | 1, 2, 3 | `modules/orders/controllers/ReplaceController.php` |
| `operation.orders.supplier.receipt` | supplier-kvitansiya buyurtmasi | CREATE | 1, 2, 3 | `modules/orders/controllers/SupplierController.php` |
| `operation.orders.denyEditAgent` | agentni qayta belgilashni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditOnSent` | SENT statusidan keyin tahrirni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditOnDeliver` | DELIVERED statusidan keyin tahrirni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditOnCancelOrReturn` | CANCEL/RETURN’dan keyin tahrirni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditPriceType` | narx turini oʻzgartirishni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditQuantity` | qator miqdorini tahrir bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyEditWarehouse` | omborni oʻzgartirishni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/AddOrderController.php` |
| `operation.orders.denyFastEditing` | fast-edit modalni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/OrdersController.php` |
| `operation.orders.denyFullyUpateRecovery` | recovery toʻliq tahrirni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/RecoveryController.php` |
| `operation.orders.denyPartialReturn` | qisman qaytarishni bloklash | NEGATIVE | barchaga default berilgan | `modules/orders/controllers/ReturnController.php` |

### other.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.other.gps` | xodimlar uchun live GPS xarita | SHOW | 1, 2, 3, 8, 9 | `modules/other/controllers/GpsController.php` |

### planning.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.planning.byproduct` | by-product rejalash koʻrinishi | SHOW | 1, 2, 3, 8 | `modules/stock/controllers/PlanProductController.php:43` |
| `operation.planning.byproductCreate` | by-product rejasini yaratish | CREATE | 1, 2, 3, 8 | `modules/stock/controllers/PlanProductController.php` |
| `operation.planning.outlet` | sotuv nuqtasi rejasi | SHOW | 1, 2, 3, 8 | `modules/stock/controllers/PlanOutletController.php` |
| `operation.planning.results` | reja natijalari | SHOW | 1, 2, 3, 5, 8, 9 | `modules/stock/controllers/PlanController.php` |
| `operation.planning.setup` | reja sozlash | UPDATE | 1, 2, 3 | `modules/stock/controllers/PlanController.php` |

### rbac.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.rbac.users` | RBAC foydalanuvchi tayinlovlari | SHOW + CRUD | faqat 1, 3 | `modules/access/controllers/BackendController.php` |
| `operation.rbac.roles` | RBAC rollarni boshqarish | SHOW + CRUD | faqat 1, 3 | `modules/access/controllers/BackendController.php` |
| `operation.rbac.tasks` | RBAC vazifalari | SHOW + CRUD | faqat 1, 3 | `modules/access/controllers/BackendController.php` |
| `operation.rbac.operations` | RBAC amaliyotlarini boshqarish | SHOW + CRUD | faqat 1, 3 | `modules/access/controllers/BackendController.php` |

### reports.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.reports.agent` | per-agent hisobot | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/AgentController.php` |
| `operation.reports.agentVisits` | agent-tashriflar hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/AgentVisitsController.php` |
| `operation.reports.analyze` | analitika eksporti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/AnalyzeController.php` |
| `operation.reports.bonusReport` | bonus hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/BonusController.php` |
| `operation.reports.bonusReportDetail` | bonus hisoboti detali | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/BonusController.php` |
| `operation.reports.bonusAccumulation` | bonus jamlanmasi | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/BonusController.php` |
| `operation.reports.classification` | mijoz tasnifi | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ClassificationController.php` |
| `operation.reports.classificationRFM` | RFM tasnifi | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ClassificationController.php` |
| `operation.reports.customer` | mijoz hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/CustomerController.php` |
| `operation.reports.customerDetail` | mijoz hisoboti detali | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/CustomerController.php` |
| `operation.reports.discountDetail` | chegirma detali | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/DiscountController.php` |
| `operation.reports.expeditor` | ekspeditor hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.expeditorDebt` | ekspeditor qarzi | SHOW | 1, 2, 3, 5, 6, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.expeditorDefect` | ekspeditor defekti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.expeditorReport` | toʻliq ekspeditor hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExpeditorController.php` |
| `operation.reports.export` | export-everything tugmasi | EXPORT | 1, 2, 3, 5, 9 | `modules/reports/controllers/ExportController.php` |
| `operation.reports.inventorization` | inventarizatsiya hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/InventorizationController.php` |
| `operation.reports.markupReport` | markup hisoboti | SHOW | 1, 2, 3, 9 | `modules/reports/controllers/MarkupController.php` |
| `operation.reports.minimum` | minimum-stock hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/MinimumController.php` |
| `operation.reports.photoReport` | foto hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/PhotoController.php` |
| `operation.reports.planExpeditor` | ekspeditor rejasi | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/PlanController.php` |
| `operation.reports.price` | narx hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/PriceController.php` |
| `operation.reports.report` | generic hisobot ishga tushiruvchi | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/ReportController.php` |
| `operation.reports.reportBuilder` | hisobot quruvchi UI | SHOW | 1, 2, 3, 9 | `modules/reports/controllers/ReportBuilderController.php` |
| `operation.reports.reportVisit` | tashrif hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/VisitController.php` |
| `operation.reports.rlpReport` | RLP hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/RlpController.php` |
| `operation.reports.tara` | tara hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/clients/controllers/TaraController.php:49` |
| `operation.reports.telegram` | Telegram obunachi hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/TelegramController.php` |
| `operation.reports.tg.feedbackReport` | TG feedback | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/TelegramController.php` |
| `operation.reports.volumeReport` | hajm hisoboti v1 | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/VolumeController.php` |
| `operation.reports.volumeReportV2` | hajm hisoboti v2 | SHOW | 1, 2, 3, 5, 9 | `modules/reports/controllers/VolumeController.php` |
| `operation.reports.workingTime` | ish vaqti hisoboti | SHOW | 1, 2, 3, 5, 8, 9 | `modules/reports/controllers/WorkingTimeController.php` |

### settings.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.settings.user` | foydalanuvchi admin | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/UserController.php:610` |
| `operation.settings.product` | mahsulot katalogi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/ProductController.php` |
| `operation.settings.productCategory` | kategoriyalar daraxti | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CategoryController.php` |
| `operation.settings.productCaseType` | mahsulot quti turlari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CaseTypeController.php` |
| `operation.settings.price` | narxlar kitobi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PriceController.php` |
| `operation.settings.priceType` | narx turlari katalogi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PriceTypeController.php` |
| `operation.settings.changePrice` | ommaviy narx oʻzgarishi | UPDATE | 1, 2, 3 | `modules/settings/controllers/PriceController.php` |
| `operation.settings.currency` | valyuta kurslari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CurrencyController.php` |
| `operation.settings.closeDay` | hisob davrini yopish | UPDATE | 1, 2, 3 | `modules/settings/controllers/CloseDayController.php` |
| `operation.settings.partners` | hamkorlar katalogi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PartnersController.php` |
| `operation.settings.diler` | dilerlar katalogi | SHOW + CRUD | faqat 1, 3 | `modules/settings/controllers/DilerController.php` |
| `operation.settings.tradingTeam` | savdo guruhi konfigi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TradingTeamController.php` |
| `operation.settings.city` | shaharlar maʼlumotnomasi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/CityController.php` |
| `operation.settings.channel` | savdo kanallari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/ChannelController.php` |
| `operation.settings.clientCategory` | mijoz kategoriyalari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/ClientCategoryController.php` |
| `operation.settings.akbCategory` | AKB kategoriyalari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/AkbCategoryController.php` |
| `operation.settings.bonus` | bonus qoidalari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/BonusController.php` |
| `operation.settings.rlpBonus` | RLP bonus | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/RlpBonusController.php` |
| `operation.settings.loyalty` | loyalty dasturlari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/LoyaltyController.php` |
| `operation.settings.reject` | rad etish sabablari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/RejectController.php` |
| `operation.settings.rejectDefect` | defektlar katalogi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/RejectDefectController.php` |
| `operation.settings.inventoryType` | inventarizatsiya turlari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/InventoryTypeController.php` |
| `operation.settings.photoReportCategory` | foto-hisobot kategoriyalari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/PhotoReportCategoryController.php` |
| `operation.settings.tags` | teglar katalogi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TagsController.php` |
| `operation.settings.tara` | tara katalogi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TaraController.php` |
| `operation.settings.taskType` | vazifa turlari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/TaskTypeController.php` |
| `operation.settings.knowledgeCategory` | bilim bazasi kategoriyalari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/KnowledgeCategoryController.php` |
| `operation.settings.knowledgePost` | bilim bazasi postlari | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/KnowledgePostController.php` |
| `operation.settings.unit` | oʻlchov birliklari katalogi | SHOW + CRUD | 1, 2, 3 | `modules/settings/controllers/UnitController.php` |
| `operation.settings.smartUp` | SmartUp integratsiya sozlamalari | SHOW + CRUD | faqat 1, 3 | `modules/settings/controllers/SmartUpController.php` |

### smartup5x.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.smartup5x.index` | SmartUp 5.x sync konsoli | SHOW | 1, 2, 3, 5 | `modules/smartup5x/controllers/DefaultController.php` |

### sms.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.sms.list` | chiquvchi SMS roʻyxati | SHOW | 1, 2, 3, 5, 9 | `modules/sms/controllers/DefaultController.php` |
| `operation.sms.template` | SMS shablonlari | SHOW + CRUD | 1, 2, 3 | `modules/sms/controllers/TemplateController.php` |
| `operation.sms.package.buying` | SMS paketni sotib olish | UPDATE | faqat 1, 3 | `modules/sms/controllers/PackageController.php` |

### stock.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.stock.list` | stock gridi | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.detail` | ombor qatori detali | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.create` | yangi stock qatori | CREATE | 1, 2, 3, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.update` | stock qatorini tahrir | UPDATE | 1, 2, 3, 20 | `modules/stock/controllers/StockController.php` |
| `operation.stock.delete` | stock qatorini oʻchirish | DELETE | 1, 2, 3 | `modules/stock/controllers/StockController.php` |
| `operation.stock.movement` | ombor-omborlararo harakat | SHOW + CRUD | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/MovementController.php` |
| `operation.stock.exchange` | mashinalararo almashinish | CREATE | 1, 2, 3 | `modules/stock/controllers/ExchangeController.php` |
| `operation.stock.excretion` | mashinani hisobdan chiqarish | CREATE | 1, 2, 3 | `modules/stock/controllers/ExcretionController.php` |
| `operation.stock.corrector` | qoʻlda stock tuzatish | UPDATE | 1, 2, 3 | `modules/stock/controllers/CorrectorController.php` |
| `operation.stock.dailyRemainder` | kunlik qoldiq hisoboti | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/DailyController.php` |
| `operation.stock.lotReport` | per-lot hisobot | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/LotController.php` |
| `operation.stock.materialReport` | material hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/MaterialController.php` |
| `operation.stock.profit` | mahsulot boʻyicha foyda | SHOW | 1, 2, 3, 9 | `modules/stock/controllers/ProfitController.php` |
| `operation.stock.purchase` | yangi xarid hujjati | CREATE | 1, 2, 3, 20 | `modules/stock/controllers/PurchaseController.php` |
| `operation.stock.purchaseUpdate` | xaridni tahrir | UPDATE | 1, 2, 3, 20 | `modules/stock/controllers/PurchaseController.php` |
| `operation.stock.purchaseView` | xaridni koʻrish | SHOW | 1, 2, 3, 5, 9, 20 | `modules/stock/controllers/PurchaseController.php` |
| `operation.stock.purchaseRefund` | xarid qaytarish | CREATE | 1, 2, 3, 20 | `modules/stock/controllers/PurchaseRefundController.php` |
| `operation.stock.updatePurchaseRefund` | xarid qaytarishni tahrir | UPDATE | 1, 2, 3, 20 | `models/PurchaseRefund.php:111` |
| `operation.stock.purchaseReport` | xarid hisoboti | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/PurchaseReportController.php` |
| `operation.stock.purchaseReportProfit` | xarid foyda hisoboti | SHOW | 1, 2, 3, 9 | `modules/stock/controllers/PurchaseReportController.php` |
| `operation.stock.pivotDetail` | stock pivot detali | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/PivotController.php` |
| `operation.stock.recommend` | tavsiya etilgan buyurtma | SHOW | 1, 2, 3, 5, 9 | `modules/stock/controllers/RecommendController.php` |
| `operation.stock.vsExchange` | VS exchange roʻyxati | SHOW | 1, 2, 3, 5 | `modules/vs/controllers/EditOrderController.php` |
| `operation.stock.vsExchangeAdd` | yangi VS exchange | CREATE | 1, 2, 3, 5 | `modules/vs/controllers/CreateOrderController.php` |
| `operation.stock.vsExchangeEdit` | VS exchange tahrir | UPDATE | 1, 2, 3, 5 | `modules/vs/controllers/EditOrderController.php` |
| `operation.stock.vsReturn` | VS return roʻyxati | SHOW | 1, 2, 3, 5 | `modules/vs/controllers/OrderController.php` |
| `operation.stock.vsReturnAdd` | yangi VS return | CREATE | 1, 2, 3, 5 | `modules/vs/controllers/CreateOrderController.php` |
| `operation.stock.vsReturnEdit` | VS return tahrir | UPDATE | 1, 2, 3, 5 | `modules/vs/controllers/EditOrderController.php` |
| `operation.stock.vsReturnView` | VS return koʻrish | SHOW | 1, 2, 3, 5 | `modules/vs/controllers/ViewController.php` |

### supervayzer.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.supervayzer.list` | supervisor roʻyxati | SHOW | 1, 2, 3, 8 | `modules/staff/controllers/SupervayzerController.php` |
| `operation.supervayzer.create` | supervisor qoʻshish | CREATE | 1, 2, 3, 8 | `modules/staff/controllers/SupervayzerController.php` |
| `operation.supervayzer.update` | supervisor tahrir | UPDATE | 1, 2, 3, 8 | `modules/staff/controllers/SupervayzerController.php` |
| `operation.supervayzer.delete` | supervisor oʻchirish | DELETE | 1, 2, 3 | `modules/staff/controllers/SupervayzerController.php` |

### task.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.task.list` | vazifalar roʻyxati | SHOW | 1, 2, 3, 5, 8, 9 | `modules/task/controllers/TaskController.php` |
| `operation.task.create` | yangi vazifa | CREATE | 1, 2, 3, 5, 8 | `modules/task/controllers/TaskController.php` |
| `operation.task.update` | vazifani tahrir | UPDATE | 1, 2, 3, 5, 8 | `modules/task/controllers/TaskController.php` |
| `operation.task.photVote` | foto-ovoz tekshiruvi | UPDATE | 1, 2, 3, 8 | `modules/task/controllers/PhotoVoteController.php` |

### vs.\*

| Amaliyot | Himoyalaydi | Metod | Default rollar | Kanonik |
|----------|-------------|-------|----------------|---------|
| `operation.vs.deny.status.to.lower` | VS holatini pasaytirishni bloklash | NEGATIVE | barchaga default berilgan | `modules/vs/controllers/OrderController.php` |
| `operation.vs.downloads` | VS hujjat yuklab olishlari | EXPORT | 1, 2, 3, 5, 9 | `modules/vs/controllers/ViewController.php` |

## Gotcha’lar

### Amaliyot satrlari xato xabarlarda qisman boʻlishi mumkin

`H::access` xato loglarida amaliyot satrini 16 belgigacha qisqartiradi:

```text
H::access('operation.dashb...')
H::access('operation.setti...')
```

Shunaqa 403 stack trace’ni koʻrganda javobgar kontrollerni
(stack trace’ning uchinchi qatorini) `H::access(` boʻyicha grep qiling
va amaliyot satrini toʻgʻridan-toʻgʻri manbadan oʻqing.

### NEGATIVE bayroqlar teskari

`operation.orders.denyEdit*` va
`operation.vs.deny.status.to.lower` ostidagi amaliyotlar **teskari**:
ularni rolga berish amalni bloklaydi. Yuqoridagi "Default rollar" ustuni
deny’ga ega kishilarni roʻyxatlaydi — yaʼni kim **cheklangan**,
kimga ruxsat berilgan emas.

### Bitta tekshirish chaqirig'i bir nechta metodlar oʻrniga turishi mumkin

Koʻp kontrollerlar butun CRUD yuzasini bitta amaliyot satri ostida
himoyalaydi. Masalan,
`operation.finans.consumptionCategory` list, add, edit va
delete’ni qoplaydi — alohida `.deleteConsumptionCategory` yoʻq.
"Method" ustuni bu holatda "SHOW + CRUD"’ni koʻrsatadi.

### ServerSettings amaliyotni chetlab oʻtishi mumkin

Bir nechta code path `ServerSettings::*()` bayrogʻi asosida
`H::access`’ni qisqa tutashtiradi. Misol
(`modules/finans/views/consumption/index.php:159`):

```php
if (ServerSettings::enableDeleteConsumptionOfShipperPayment() ||
    H::access('operation.finans.deleteconsumption', true) ...)
```

Server-sozlama tenant uchun yoqilganda, oʻchirish tugmasi
roldan qatʼi nazar **har kim** uchun koʻrinadi. "Nega bu rol X qila oladi?"
deb tekshirayotganda `ServerSettings` jadvalini audit qiling.

### Baʼzi amaliyotlarda kanonik tekshiruv yoʻq

Bir qancha legacy amaliyotlar `authitem` jadvalida mavjud, lekin
joriy kodda hech qachon biror `H::access` chaqirig'i bilan murojaat qilinmagan.
Misollar: `operation.rbac.` (trailing nuqta bilan, RBAC admin UI’da prefix-skan
sifatida ishlatiladi). Bunday qatorlarni olib tashlash xavfsiz.

### file:line havolalar siljishi mumkin

"Canonical" ustuni amaliyot tekshiriladigan fayl va (mavjud boʻlsa) qatorni
koʻrsatadi. Qator raqamlari yozish vaqtidagi sd-main kommitidan olingan;
keyingi qayta tahrirlar ularni siljitadi. Agar qator mos kelmasa,
faylni amaliyot satri boʻyicha qidiring — odatda faqat bitta uchrashuv boʻladi.

### View-qatlam gateleri kontroller-qatlam gatelaridan farq qiladi

Bir xil amaliyot koʻpincha ikki marta tekshiriladi:

1. Kontroller action’ining yuqorisida (asosiy gate).
2. View ichida, tugma yoki menyu yozuvi atrofida, UI’da yashirish yoki koʻrsatish uchun.

Amaliyotni berish tugma koʻrinishi VA kontroller soʻrovni xizmat qilishini taʼminlaydi.
Bekor qilish tugmani yashiradi, lekin kontroller ham himoyalamasa kontrollerni
**bloklamaydi**. "Men X’ni bekor qildim, lekin ular hali ham bu yerga POST qila oladi"
ni tuzatayotganda kontroller action yuqorisida `H::access(...)`’ga ega ekanligini tekshiring.

## Yana qarang

- [RBAC matritsasi](./rbac-matrix.md) — roles-times-operations grid.
- [RBAC primer](./rbac.md) — `authitem` jadval tartibi va kesh ulanishi.
- [Auth va rollar](./auth-and-roles.md) — kanonik rollar roʻyxati.
- [sd-main landmines](./sd-main-landmines.md) — RBAC bilan bogʻliq footgun’lar.
