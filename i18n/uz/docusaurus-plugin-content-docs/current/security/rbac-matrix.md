---
sidebar_position: 7
title: RBAC matritsasi
audience: [xavfsizlik muhandislari, devops, qoʻllab-quvvatlash]
summary: sd-main’dagi har bir raqamli rolning har bir amaliyot nomlar fazosiga nisbatan cross-reference jadvali, filial doirasi, mobile/web yuzalari va how-to-test gridi bilan.
topics: [rbac, roles, permissions, access-control, sd-main]
---

# RBAC matritsasi (sd-main)

Bu sahifa sd-main (diler CRM) codebase uchun kanonik
roles-times-operations cross-reference. Rollar roʻyxati va meros qirralari
`protected/config/auth.php`’dan keladi. Har amaliyotning default granti
rbac fixture bilan yetkazib beriladigan urugʻlangan `authitem` /
`authitemchild` / `authassignment` qatorlaridan keladi (`H::$bindRoles`
maxsus rol ID’larini kanonik RBAC item nomlariga — `role.operator`,
`role.kassir`, `role.svr`, `role.manager` — qisqa tutashtiradi).

Agar bitta amaliyot satrini izlash kerak boʻlsa (masalan,
`operation.orders.update`), hamroh [amaliyotlar katalogi](./operations-catalog.md)’ni
ishlating. Bu sahifa teskari savolga javob beradi —
"X roli nima qila oladi?" — va `H::access` ichidagi global
allow/deny qisqa tutashuvlarini yuzaga chiqaradi.

## Qatlam qanday ishlaydi

sd-main `DbAuthManager` bilan Yii 1.1’da ishlaydi (qarang
`protected/components/DbAuthManager.php`), uchta jadval bilan: `authitem`,
`authitemchild`, `authassignment`. Har tenant uchun `redis_app`’da
600 soniyaga keshlangan.

Soʻrov oʻtishi kerak boʻlgan uchta mantiqiy qatlam bor:

1. **Rol qisqa tutashuvlari** `H::access` ichida (`protected/components/H.php`):
   - `H::$allowRoles = [3, 1]` — Super Admin va Diler har qanday
     `H::access(...)` tekshiruvidan DB’ga tegmasdan oʻtadi.
   - `H::$denyRoles = [11, 10, 4]` — Merchandiser, Expeditor, Agent har qanday
     web amaliyotdan shartsiz rad etiladi (ular faqat mobile’da yashaydi).
2. **`authassignment` lookup** — qolgan rollar (2, 5, 6, 7,
   8, 9, 20) uchun `Yii::app()->user->checkAccess($operation)` foydalanuvchi
   rol-itemidan yuqoriga `authitemchild` grafigini yuradi va biror ajdod
   soʻralgan amaliyot boʻlsa muvaffaqiyat qaytaradi.
3. **Filial scope** — kirish berilgan boʻlsa ham, `BaseFilial` so‘rov scopi
   qaytarilgan qatorlarni foydalanuvchining `FILIAL_ID`’sigacha cheklaydi.
   Rol 1 (Super Admin) — yopiq cross-filial koʻrinishga ega yagona rol;
   boshqa har qanday rol amalda per-filial.

`H::$bindRoles` massivi raqamli rol ID’larni kanonik
auth-item nomlariga xaritalaydi, shuning uchun legacy `User.ROLE`
butun son ustuni RBAC urugʻini boshqaradi:

| ROLE | bindRoles nomi |
|------|----------------|
| 5 | `role.operator` |
| 6 | `role.kassir` |
| 8 | `role.svr` |
| 9 | `role.manager` |

Rol 2 (Administrator Filial) va 7 (Partner) `bindRoles` yozuviga ega
emas va qoʻlda qurilgan `authassignment` qatorlari bilan boshqariladi.

## Rollar inventarizatsiyasi

| ROLE | English label | Russian label | Kimdan meros | bindRoles | Filial scope | Web | Mobile (api3) |
|------|---------------|---------------|---------------|-----------|--------------|-----|---------------|
| 1 | Super Administrator | Супер-администратор | 2 | — (allowRoles) | global (barcha filiallar) | ha | yoʻq |
| 2 | Administrator Filial | Администратор филиала | 3 | — (custom assignment) | per-filial | ha | yoʻq |
| 3 | Diler | Дилер | 4 | — (allowRoles) | per-filial | ha | yoʻq |
| 4 | Agent | Агент | guest | — (denyRoles) | per-user (oʻz tashriflari/buyurtmalari) | yoʻq | ha |
| 5 | Operator | Оператор | guest | `role.operator` | per-filial | ha | yoʻq |
| 6 | Kassir | Кассир | guest | `role.kassir` | per-filial kassasi | ha | yoʻq |
| 7 | Partner | Партнёр | guest | — (custom assignment) | per-partner doirasi | ha (cheklangan) | yoʻq |
| 8 | Supervayzer | Супервайзер | guest | `role.svr` | per-team filial | ha | ha (supervisor app) |
| 9 | Manager | Менеджер | guest | `role.manager` | per-filial | ha | yoʻq |
| 10 | Expeditor | Экспедитор | guest | — (denyRoles) | per-trip | yoʻq | ha |
| 11 | Merchandiser | Мерчендайзер | guest | — (denyRoles) | per-route | yoʻq | ha |
| 20 | Stockman | Складчик | guest | — (custom assignment) | per-warehouse | ha (faqat stock) | ha |
| guest | Guest | Гость | — | — | none | faqat login | yoʻq |

Eslatmalar:

- Rol 1 `children: ['2']` orqali rol 2’ni meros qilib oladi. Rol 2 rol 3’ni
  meros qiladi, rol 3 rol 4’ni meros qiladi. Shunday qilib, Super Admin tranzitiv
  ravishda rollarga 2, 3, 4 ga berilgan har bir ruxsatni ushlab turadi.
- Rol 4 (Agent) `auth.php`’da rol 3 ota boʻlsa ham, `H::access`’dagi
  `denyRoles` roʻyxati rol 4 **sifatida** kirgan har qanday foydalanuvchi
  uchun merosni bekor qiladi — ular web UI’ga yeta olmaydi.
- Rol 20 (Stockman) `auth.php`’da **emas**. Bu `protected/models/User.php`
  35-qatorda belgilangan `User::ROLE` konstantasi, lekin stock kontrollerlaridagi
  qoʻlda yozilgan `accessRules()` va warehouse modulidagi
  `WebUser->ROLE == 20` tekshiruvlari orqali ishlaydi.

## Berilgan amaliyotlar — har rol uchun qisqacha

Hujayra-hujayra batafsil matritsa quyida boradi. Bu boʻlim har rol uchun
yuqori darajadagi qisqacha beradi: ular umuman nima qila oladi.

### 1 — Super Administrator

- `H::$allowRoles` qisqa tutashuvi: **har bir** `H::access(...)`
  tekshiruvini chetlab oʻtadi.
- Barcha filiallar boʻylab maʼlumotlarni koʻradi (cross-filial soʻrovlar niqobsiz).
- RBAC itemlari va assignmentslarini boshqara oladi
  (`operation.rbac.users`, `operation.rbac.roles` va h.k.).
- ServerSettings, mahsulotlar, narxlar, valyutalarni tahrir qila oladi.
- Davrlarni yopa oladi (`operation.settings.closeDay`).

### 2 — Administrator Filial

- RBAC-management amaliyotlari (`operation.rbac.users`,
  `operation.rbac.roles`, `operation.rbac.tasks`,
  `operation.rbac.operations`)’dan tashqari deyarli har bir
  `operation.*` satri uchun assignmentslarga ega.
- `FilialComponent::getId()` orqali bir filialga filtrlangan.
- Mahsulot/narxlarni tenant darajasida emas, faqat filial darajasida
  boshqarishi mumkin.
- Oʻz filiali uchun kunni yopa oladi.

### 3 — Diler

- `H::$allowRoles` qisqa tutashuvi: har bir `H::access(...)`
  tekshiruvini chetlab oʻtadi.
- Administrator Filial bilan bir xil koʻrinish, lekin diler
  maʼlumotlarida.
- Amalda default tenant "admin" foydalanuvchi — rol 3.

### 4 — Agent

- `H::$denyRoles`: har bir web `H::access(...)` tekshiruvidan rad etilgan.
- Yagona kirish yoʻli: api3 mobil endpointlari (`LoginController` bearer-token
  beradi; agent ilovasi `/api3/order`, `/api3/visit`, `/api3/client` va h.k. ni chaqiradi).
- Faqat oʻz tashriflarini, buyurtmalarini, marshrut mijozlarini koʻradi
  (`User.AGENT_ID` boʻyicha doiraga olingan).

### 5 — Operator

- `role.operator`’ga bog'langan. Default grantlar:
  `operation.orders.*` (list/view/create/update/print/import),
  `operation.clients.*` (list/view/update/create/transactions/
  finansReport), `operation.stock.list`,
  `operation.reports.*` (koʻpchilik), `operation.task.list`.
- Buyurtma yoki stock yozuvlarini oʻchira olmaydi (`delete` granti yoʻq).
- RBAC, mahsulotlar, narxlar, ServerSettings’ni boshqara olmaydi.

### 6 — Kassir

- `role.kassir`’ga bog'langan. Default grantlar:
  `operation.finans.cashbox`, `operation.finans.cashboxBalans`,
  `operation.finans.cashboxdisplacement`,
  `operation.finans.cashboxdisplacementAdd`,
  `operation.finans.cashboxdisplacementCancel`,
  `operation.finans.cashboxUpdate`,
  `operation.finans.paymentDisplacement`,
  `operation.clients.transactionsView`,
  `operation.clients.shipperFinans`,
  `operation.orders.list` (toʻlovni qoʻllash uchun buyurtmalarni faqat koʻrish).
- `BaseFilial` orqali bitta kassaga filial doirasiga olingan.
- Buyurtma yoki stockni yarata/tahrirlay olmaydi.

### 7 — Partner

- Har tenant uchun maxsus `authassignment` qatorlari. Tipik grant:
  `operation.reports.*`’dan nozik tilim va faqat partnyor egalik qiladigan
  mijozlar uchun `operation.clients.list`.
- `ClientController` 127-qatordagi qoʻlda qurilgan `accessRules()`:
  `array('allow', 'actions' => ['index', 'jasonData', 'ExportXls',
  'SmartExportXls'], 'roles' => ['7'])`.

### 8 — Supervayzer

- `role.svr`’ga bog'langan. Default grantlar:
  `operation.supervayzer.*` (boʻysunuvchi agentlarni create/list/update/delete),
  `operation.dashboard.supervayzer`,
  `operation.kpi.*` (read), `operation.adtAudit.*`,
  `operation.reports.agent`, `operation.reports.agentVisits`,
  `operation.adt.visit-report`.
- Faqat oʻz jamoasidagi agentlarni koʻradi
  (`User.SVR_ID = currentSupervisor.USER_ID`).
- Maxsus supervisor mobil ilovasiga ega
  (api3 `Sv` kontrollerlari).

### 9 — Manager

- `role.manager`’ga bog'langan. Default grantlar:
  `operation.clients.list`, `operation.clients.view`,
  `operation.orders.list`, `operation.orders.view`,
  `operation.dashboard.sales`,
  `operation.reports.*` (koʻpchilik read), `operation.kpi.list`,
  `operation.kpi.view`.
- Default boʻyicha qatʼiy read-only; create/update/delete grantlari yoʻq.
- Filial doirasiga olingan.

### 10 — Expeditor

- `H::$denyRoles`: har qanday web amaliyotdan bloklangan.
- Faqat mobil rol. Tayinlangan trip’larni olish, yetkazib berishlarni belgilash,
  qaytishlarni qabul qilish, naqd pul yozib olish uchun `/api3/expeditor*`
  kontrollerlarini ishlatadi.
- Faqat `Trip.EXPEDITOR_ID = self.USER_ID` boʻlgan trip’larni koʻradi.

### 11 — Merchandiser

- `H::$denyRoles`: webdan bloklangan.
- Faqat mobil. Store-check, foto hisobotlari, planogram auditlari uchun
  `/api3/adt*` kontrollerlarini ishlatadi.
- Faqat oʻziga belgilangan marshrutlarni koʻradi (`Route.AGENT_ID =
  self.USER_ID`).

### 20 — Stockman

- `auth.php`’da emas va `H::$bindRoles`’da emas. Ruxsatlar
  xom `User->ROLE == 20` tekshiruvlari va `stock/*` kontrollerlaridagi
  `accessRules()` orqali amalga oshiriladi.
- Default grantlar (admin `User.ROLE = 20` qoʻyganda):
  `operation.stock.list`, `operation.stock.view`,
  `operation.stock.update`, `operation.stock.purchase`,
  `operation.stock.purchaseRefund`, `operation.stock.movement`,
  `operation.inventory.*`.
- Buyurtmalar yoʻq, finans yoʻq, mijozlar yoʻq.

## Asosiy matritsa

Ustunlar — `authassignment` jadvalini haqiqatan ishlatadigan sakkiz rol:
1 (admin bypass), 2 (filial admin), 3 (diler bypass), 5
(operator), 6 (kassir), 7 (partner), 8 (svr), 9 (manager). Rollar 4, 10,
11 — har doim deny va koʻrsatilmagan.

Qisqartmalar:

- **all** — toʻliq amaliyot nomlar fazosi (list + view + create + update +
  delete).
- **L** — faqat list/index.
- **V** — faqat bitta qatorni koʻrish.
- **L+V** — list va view.
- **L+V+C** — list, view, create.
- **L+V+C+U** — list, view, create, update.
- **bypass** — allowRoles qisqa tutashuvi.
- **deny** — denyRoles qisqa tutashuvi.
- **—** — default grant yoʻq.

### orders.\*

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

`operation.orders.denyEdit*` ruxsatlari — **manfiy** bayroqlar:
ularni rolga berish buyurtma tahrirlash toifasini bloklaydi, hattoki
boshqacha `operation.orders.update`’ga ega rol uchun ham. Yes deny qoʻllanilishini bildiradi.

### finans.\*

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

Rol 20 (Stockman) — bu jadvalda emas — 5-ustun ekvivalentlarini hamda
`purchase`/`update`/`movement`ni oladi.

### settings.\*

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

`settings.*` aslida 1/2/3-rollar mintaqasi. Operator buyurtma ekranlariga
oʻrnatilgan birlik roʻyxatlari kabi qoʻlda ulangan bir nechta read-only
fragmentlarni koʻrishi mumkin, lekin kanonik amaliyotlar admin darajasida himoyalangan.

### reports.\*

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
|----------|---|---|---|---|---|---|---|---|
| `operation.rbac.users` | bypass | — | bypass | — | — | — | — | — |
| `operation.rbac.roles` | bypass | — | bypass | — | — | — | — | — |
| `operation.rbac.tasks` | bypass | — | bypass | — | — | — | — | — |
| `operation.rbac.operations` | bypass | — | bypass | — | — | — | — | — |

Rol 2 (filial admin) filial darajasidagi admin oʻziga cross-filial amaliyotlarni
belgilash orqali imtiyozlarni oshirishni oldini olish uchun
default boʻyicha RBAC boshqaruvini **olmaydi**.

### dashboard.\*, supervayzer.\*, kpi.\*

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

| Amaliyot | 1 | 2 | 3 | 5 | 6 | 7 | 8 | 9 |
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

## Gotcha’lar

### allowRoles butun RBAC grafini chetlab oʻtadi

Hatto tenant admin rol 3 uchun har bir `authassignment` qatorini tozalasa ham,
shu foydalanuvchi `H::access(...)`’dan oʻtadi, chunki `H.php` 63–65-qatorlardagi
qisqa tutashuv DB lookup’dan oldin ishlaydi. Agar siz rol 3 foydalanuvchini
haqiqatda rad etmoqchi boʻlsangiz, ularni boshqa rolga koʻchirishingiz kerak
(odatda aniq assignmentlar bilan 2).

### denyRoles checkAccess’dan oldin qisqa tutashtiradi

Aksincha, rollar 4, 10, 11 `H::access`’dan shartsiz rad etilgan, hatto
tizimdagi har bir amaliyotni ularga bersangiz ham. Ularning kirish
yoʻli faqat api3. Agar web view `H::access('operation.X', true)`’ni
oʻz ichiga olsa, bu foydalanuvchilar boshqa rol bilan kirgandan keyin xuddi
shu ekran mehmon uchun render qilingan boʻlsa ham 403 koʻradi.

### actionGetData kirishni qayta tekshirmaydi

Legacy kontrollerlarda keng tarqalgan pattern (masalan,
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

Agar JSON qaytaradigan action toʻgʻridan-toʻgʻri marshrut sifatida ochilsa
(`/orders/orders/getData`), u gate’ni chetlab oʻtadi. Maʼlumot endpoint
ichida har doim qayta tekshiring yoki framework’ning `accessRules` /
`filters` zanjiriga tayaning.

### Kontrollerdagi accessRules H::access’dan keng kirishni berishi mumkin

Baʼzi kontrollerlar (`clients/controllers/ClientController.php` 115–148-qator)
qoʻlda yozilgan `accessRules()` massivini yetkazadi, u rol 7’ni `index`,
`jasonData` va h.k.larga `authitem`’ga murojaat qilmasdan qabul qiladi.
Bu roʻyxat haqiqiy kirish gate; action ichidagi `H::access`
chaqirig'i ikkinchi darajali gate. "Kim /clients/client/index’ga ura oladi?"
ni greplaganingizda **ikkalasini** ham oʻqishingiz kerak.

### Rol 20 (Stockman) auth.php’da emas

Stock moduli `User::ROLE_STOCKMAN = 20`’ni ishlatadi va toʻgʻridan-toʻgʻri
`Yii::app()->user->ROLE == 20`’ni almashtiradi. Rol 20 uchun
`authitem` qatorlari yoʻq. Tenant xom rol-int tekshiruvlardan RBAC’ga
migratsiya qilganda, rol 20 foydalanuvchilari odatda admin qoʻlda
`role.stockman` (taklif qilingan item nomi) ni tegishli `operation.stock.*`
yozuvlariga bog'lamaguncha kirishni yoʻqotadi.

### Kesh TTL — 600 soniya

`DbAuthManager` har (tenant, foydalanuvchi) uchun hal qilingan ruxsat toʻplamini
`redis_app`’da 600 s ga keshlaydi. Hozir kirgan foydalanuvchiga yangi ruxsat
berilgandan keyin oʻzgarish kuchga kirishi uchun 10 daqiqagacha kuting
yoki `Access.php`’dan `bumpUserVersion($userId)`’ni aniq chaqiring.

### bindRoles faqat toʻrt rolni qamrab oladi

`H::$bindRoles` faqat {5,6,8,9}’ni kanonik RBAC item nomlariga xaritalaydi. Tenant
admin foydalanuvchi rolini 2 (Administrator Filial) yoki 7 (Partner)’ga
oʻzgartirganida, `setUserRole` yordamchisi `not_found` filialga uradi va
xato qaytaradi. Bu ikki rol RBAC admin UI’dagi toʻgʻridan-toʻgʻri
`authassignment` insertlari orqali sozlanishi kerak.

### denyEdit\* — "block"ni anglatuvchi musbat bayroqlar

`operation.orders.denyEdit*` oilasi **teskari**: ularni rolga berish
maxsus tahrir toifalarini bloklaydi. Agar siz rol 5’dan
`operation.orders.denyEditAgent`’ni olib tashlasangiz, operator buyurtmalarni
boshqa agentlarga qayta belgilash imkonini oladi. Bu per-role ruxsatlarni
hujjatlashtirishda tez-tez uchraydigan footgun chalkashlik manbai.

## Kirishni qanday testlash

Har bir rol uchun bir URL oʻtishi kerak va bittasi muvaffaqiyatsiz boʻlishi kerak.
`example.salesdoc.io`’ni tenant hostingiz bilan almashtiring. Rol sifatida
kiring (urugʻ `operator@example`, `kassir@example` va h.k. ishlating) va
har bir URL’ga uring.

| ROLE | should pass | should 403 |
|------|-------------|-----------|
| 1 | `/settings/user/index` | n/a — hammasini chetlab oʻtadi |
| 2 | `/orders/orders/index` | `/access/backend/users` |
| 3 | `/finans/cashbox/index` | n/a — hammasini chetlab oʻtadi |
| 4 | `/api3/login` (POST) | `/orders/orders/index` (web) |
| 5 | `/orders/orders/index` | `/finans/cashbox/index` |
| 6 | `/finans/cashbox/index` | `/orders/createOrder/index` |
| 7 | `/clients/client/index` | `/orders/orders/index` |
| 8 | `/dashboard/supervayzer/index` | `/settings/product/index` |
| 9 | `/dashboard/sales/index` | `/orders/createOrder/index` |
| 10 | `/api3/expeditor/trips` (GET) | `/orders/orders/index` (web) |
| 11 | `/api3/adt/storeCheck` (GET) | `/clients/client/index` (web) |
| 20 | `/stock/stock/index` | `/orders/orders/index` |

### Qoʻlda audit soʻrovi

Berilgan filialda foydalanuvchiga haqiqatda berilgan har bir amaliyotni roʻyxatga olish:

```sql
SELECT a.itemname AS operation
FROM authassignment a
WHERE a.userid = :user_id
  AND a.filial_id = :filial_id
ORDER BY a.itemname;
```

Toʻliq tranzitiv yopilishni roʻyxatga olish (meros qilib olingan bolalar bilan):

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

## Yana qarang

- [Auth va rollar](./auth-and-roles.md) — kanonik rollar roʻyxati va
  autentifikatsiya yoʻllari.
- [RBAC primer](./rbac.md) — jadval tartibi, kesh ulanishi, yangi ruxsat qoʻshish.
- [Amaliyotlar katalogi](./operations-catalog.md) — har bir
  `operation.*` satr file:line bilan.
- [sd-main landmines](./sd-main-landmines.md) — RBAC bilan bog'liq footgun’lar.
