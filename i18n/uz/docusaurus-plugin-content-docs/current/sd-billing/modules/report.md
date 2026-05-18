---
sidebar_position: 12
title: "report · ichki HQ hisobotlari"
audience: Backend muhandislari, QA, HQ tahlilchilari, sales-admin, moliya
summary: 19 kontroller. SalesDoctor ichki hisobotlari — diler obuna sog'lig'i, churn, daromad, KA samaradorligi, P&L, qayta aloqa, savdolar uchun plan-vs-fakt.
topics: [sd-billing, report, hq, churn, revenue, key-account, p-and-l, internal]
---

# `report` moduli

`sd-billing/protected/modules/report/` — SalesDoctor xodimlari uchun **ichki hisobot sirti**. U HQ savollariga javob beradi:

- *bu oy bizga qaysi dilerlar to'lagan va qaysilari ketdi?*
- *davlat / paket bo'yicha daromad va P&L qancha?*
- *kim muddati tugashiga yaqin — ularni catchers hisobotiga torting?*
- *har bir key-account menejer o'z diler kitobida qanday ishlamoqda?*

Bu yerda hech narsa dilerga qaratilgan emas. Diler o'z ma'lumotlari haqida ko'radigan hisobotlar [sd-main `report` modulida](/docs/modules/report) yashaydi; dilerlar aro ops hisobotlari [sd-cs `report` modulida](/docs/sd-cs/modules/report) yashaydi.

## Kontrollerlar katalogi

19 kontroller. Top 5 (Report, Pivot, ActiveCustomers, KeyAccount, Churn) quyida batafsil ko'rib chiqiladi.

| Kontroller | Maqsadi | Amallar | Eslatmalar |
|---|---|---:|---|
| `ReportController` | Xulosa paneli — oylik to'langan miqdor, qarz tafsilotlari, naqd bo'lmagan ajratish, diler bo'yicha qarz, xizmat tafsilotlari. Legacy "uy" hisoboti. | 11 | Quyida batafsil |
| `PivotController` | To'lovlarning kross-o'lchovli pivot — tartiblarni saqlash/yuklash. | 6 | Quyida batafsil |
| `ActiveCustomersController` | Davlat / tarif bo'yicha faol obunalar soni. | 7 | Quyida batafsil |
| `KeyAccountController` | KA samaradorligi — har bir KA ostidagi dilerlar, distribyutor bo'yicha taqsimot. | 5 | Quyida batafsil |
| `ChurnController` | Izoh bilan oy-o'tib-oy churn. | 5 | Quyida batafsil |
| `PlanSalesController` | Savdo jamoasi uchun plan-vs-fakt (dilerlar uchun emas). | 4 | Filtr forma + drill-down. |
| `CatchersController` | "Muddati tugashga yaqin dilerlar" — Blacklist qo'shish oqimini ta'minlaydi. | 3 | Ketgan diler qaytib kelganda birinchi obuna sanasini o'rnatadi. |
| `KeyAccountReriodController` | `(from, to)` oy oynasi bo'yicha KA samaradorligi. | 2 | `KeyAccount` ning birodari, davrga ko'lamlangan. |
| `RegionController` | Shahar darajasidagi daromad yig'masi. | 3 | Savdo rahbariyati tomonidan ishlatiladi. |
| `RevenueController` | Davlat bo'yicha kunlik daromad paneli. | 2 | Chart + ma'lumot feedini render qiladi. |
| `DilerReportController` | Diler bo'yicha oylik xulosa (distribyutor → diler → oy → to'langan SKUlar). | 3 | `actionRun` fon ishini o'z ichiga oladi. |
| `ClientReportController` | Mijoz bo'yicha obuna yig'masi. | 2 | Sales-admin ko'rinishi. |
| `PollReportController` | NPS uslubidagi ichki so'rovnoma natijalari. | 3 | Faqat 3/4/5/7/9 rollari. |
| `FeedbackController` | Diler qayta aloqa jurnali (Yii AJAX-CRUD xatti-harakati). | 4 | AJAX forma qaytaradi. |
| `TgBotController` | Diler bo'yicha, oy bo'yicha Telegram-bot daromadi. | 2 | `actionRun` oylik statistikani qayta hisoblaydi. |
| `PLController` | P&L sahifa qobig'i (legacy accessRules, faqat role 3). | 1 | Sof render. |
| `QuestController` | KA menejerlari uchun taktik up-sell taklif. | 1 sub-amal | `actions()` orqali — `TacticalUpSellAction`. |
| `StatisticController` | Potensial churn statistika feedi. | 1 sub-amal | `actions()` orqali — `PotentialChurnAction`. |
| `ViewController` | `QuestController` / `StatisticController` uchun lendinglar. | 2 | Sof render. |

Manba: `protected/modules/report/controllers/*Controller.php` va `protected/modules/report/actions/*/`. Amallar yig'indisi `grep -c "public function action"` plyus `actions()` xaritalaridagi kalitlardan olingan.

## Umumiy mexanikalar

sd-cs dan farqli, bu modul **diler filiallariga fan-out qilmaydi** — har bir so'rov HQ defter DB ga to'g'ridan-to'g'ri SELECT (`d0_payment`, `d0_subscription`, `d0_diler` va h.k.).

Retsept:

1. `actionIndex` Vue/Twig filtr qobig'ini render qiladi. Dropdownlar `Country`, `City`, `Currency`, `Diler`, `Distributor`, `User`, `Package` ga qarshi `QueryBuilder::selectAll()` bilan yig'iladi.
2. Filtrlar `actionGetData` (yoki `actionDebtDetails`, `actionCashless` kabi nomlangan amal) ga POST qiladi.
3. Har bir kontroller o'z SQL ini yozadi — umumiy hisobot quruvchisi yo'q. Ko'pchiligi `$_REQUEST` massivlaridan `WHERE` bandlarini xavfsiz qurish uchun `QueryBuilder::params(...)` dan foydalanadi.
4. Excel eksportlari xuddi shu SQL ni PHPExcel/PhpSpreadsheet ga qayta ishga tushiradi (eksport endpointiga ega kontrollerlar).
5. Kirish `Access::check('operation.report.<key>', ...)` bilan tekshiriladi — **`operation.report.*`** prefiksiga e'tibor bering (`report.*` emas), bu bu modul `operation` ostida yashagan paytdan qolgan tarixiy nuqson.

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ foydalanuvchisi
  participant W as report kontrolleri
  participant DB as d0_ defter DB

  U->>W: GET /report/<ctrl>/index
  W->>DB: dropdown ma'lumotlari + kirish tekshiruvi
  W-->>U: HTML qobiq + dropdownlar
  U->>W: POST /report/<ctrl>/getData (filtrlar)
  W->>DB: QueryBuilder orqali qo'lda SQL
  W-->>U: JSON yoki render qilingan jadval
  Note over W,DB: Tafsilot drill-downlar nomlangan amallarga<br/>(getDetail, debtDetails, ...) uradi<br/>har biri o'z SQL bilan
```

## Top 5 kontroller tafsilotda

### `ReportController` (11 amal)

Legacy "uy" hisoboti — bu moduldagi eng yuqori trafikli sahifa. Tarixiy sabablar bilan bir nechta hisobot turlari bitta kontrollerda joylashgan. Kirish: `operation.report.summa`.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Davlat/shahar/key-account bo'yicha kesilgan oylik to'langan miqdor yig'masi. Sana oralig'i, valyuta, KA bo'yicha filtrlar. |
| `actionIndex2` | Xuddi shu hisobotning muqobil tartibi (eski panjaraga o'rganib qolgan foydalanuvchilar uchun saqlangan). |
| `actionDebtDetails` | Obuna bo'yicha qarz drill-down. |
| `actionDebtWithMonth` | Oy bo'yicha eskirgan qarz. |
| `actionCashless` | Faqat naqd bo'lmagan to'lov bo'lagi (bank o'tkazmalari, karta). |
| `actionDetailsByDiler` | Diler bo'yicha drill-down (buyurtmalar, to'lovlar, obunalar, qarz). |
| `actionDebtByDiler` | Diler bo'yicha to'lanmagan qarz yig'masi. |
| `actionDetailService` | Xizmat to'lovi tafsiloti (litsenziya bo'lmagan to'lov turlari). |
| `actionAmountOfSubscribtionByMonth` | Oy bo'yicha obuna soni × miqdor. (Ha, "Subscribtion" — URL da xato saqlangan.) |
| `actionAddComment` | Qatorga menejer izohini biriktiradi (qarz tushuntirishi). |
| `actionReportByType` | Tip bo'yicha umumiy pivot (front-end dan filtr o'lchovni tanlaydi). |

### `PivotController` (6 amal)

To'lov ma'lumotlarining kross-o'lchovli pivot. Foydalanuvchi bo'yicha nomlangan tartiblarni saqlaydi/yuklaydi. Kirish: `operation.report.pivot`.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | `indexUpdate` ko'rinishini — Vue pivot qobig'ini render qiladi. |
| `actionFilter` | Dropdown to'plamini (countrysales, davlatlar, shaharlar, valyutalar) qaytaradi. |
| `actionGetData` | Tanlangan o'lchov to'plami bo'yicha to'lov qatorlarini yig'adi. |
| `actionList` | Foydalanuvchining saqlangan pivot tartiblarini ro'yxatlaydi. |
| `actionSave` | `(name, filters, layout)` uchligini saqlaydi. |
| `actionDelete` | Saqlangan tartibni o'chiradi. |

### `ActiveCustomersController` (7 amal)

Faol obunalar soni. SaaS/CS jamoasi optimallashtiradigan KPI. Kirish: asosiy ko'rinish uchun `operation.report.active.customers`, tarif bo'yicha ko'rinish uchun `operation.report.clients.by.packages`.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Asosiy sahifa — davlat + valyuta filtri bo'yicha faol mijozlar soni. |
| `actionDetail` | Diler darajasiga drill-down (litsenziya turi bo'yicha filtrlanadigan — `Package::getSubscripTypes("all")`). |
| `actionTariff` | "Paket bo'yicha mijozlar" ko'rinishi (alohida kirish kaliti). |
| `actionGetData` | `index` uchun yig'ma feed. |
| `actionGetDetail` | `detail` uchun tafsilot feedi. |
| `actionGetTariff` | `tariff` uchun tarif bo'yicha feed. |
| `actionGetReport` | Birlashtirilgan hisobot — `(country, tariff, month)` bo'yicha faol mijozlar sonini eksport qiladi. |

### `KeyAccountController` (5 amal)

KA-menejer samaradorligi. Har bir KA ning diler kitobini + uning ostidagi distribyutor taqsimotini ko'rsatadi. Kirish: `operation.report.key_account`.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | `indexUpdate` ni — KA liderlar jadvali qobig'ini render qiladi. |
| `actionFilter` | Menejerlar ro'yxatini qaytaradi (`User WHERE ROLE = 9 AND ACTIVE = 1`). |
| `actionGetData` | KA darajasidagi jamilar — to'langan, obunachilar, churn delta. |
| `actionGetDataOfDisrtibutor` | (sic) Tanlangan KA uchun distribyutor bo'yicha taqsimot. |
| `actionGetDataOfDealer` | Distribyutor ichidagi diler bo'yicha drill-down. |

Birodar: `KeyAccountReriodController` (sic — sinf nomida xato saqlangan) xuddi shu KPI lar haqida "hozirgi vaqtga" emas, `(fromDate, toDate)` oynasi bo'yicha hisobot beradi.

### `ChurnController` (5 amal)

Oy-o'tib-oy churn taqqoslagich. Tanlangan oy uchun `prev_month` da to'lagan, lekin `this_month` da to'lamagan (yoki tanlangan obuna turi — agent / supervisor / driver / kpi) dilerlarni ro'yxatlaydi. Kirish: `operation.report.churn.index`.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Churn jadvalini render qiladi — dilerlar + soni + sabablar. |
| `actionDetail` | Diler bo'yicha churn ga drill (qaysi obunalar tushib ketdi). |
| `actionGetData` | Jadval uchun JSON feed. |
| `actionAddComment` | Churn qatoriga menejer eslatmasini biriktirish. |
| `actionGetComment` | Mavjud izohlarni o'qish. |

Standart SQL `d0_payment`, `d0_subscription`, `d0_package`, `d0_diler` ni birlashtiradi, `pay.TYPE = 10 AND pay.IS_DELETED = 0 AND dil.IS_DEMO = 0 AND pay.AMOUNT <> 0` bo'yicha filtrlanagan.

## Boshqa kontrollerlar (bir qatorlilar)

- **`PlanSalesController`** (4) — sotuvchi roli uchun plan-vs-fakt. Shahar, raqobatchi, sotuvchi bo'yicha filtrlar. Drill-down ga ega (`actionGetDetail`).
- **`CatchersController`** (3) — "muddati tugashga yaqin dilerlar" hisoboti. `actionSetFirstSubDate` ketgan diler qaytganda `d0_diler.FIRST_SUB_DATE` ni yangilaydi.
- **`KeyAccountReriodController`** (2) — `KeyAccount` bilan bir xil model, lekin `(from_date, to_date)` oy oynasi bo'yicha.
- **`RegionController`** (3) — shahar darajasidagi daromad yig'masi. `actionGetData` sahifalangan; `actionGetDetail` shahar bo'yicha drill.
- **`RevenueController`** (2) — davlat bo'lagi uchun kunlik daromad paneli. `operation.chart.table` kirish kalitini ishlatadi (legacy).
- **`DilerReportController`** (3) — diler bo'yicha oylik xulosa. `actionRun` asosiy materializatsiyalangan jadvalni fon qayta qurishni ishga tushiradi.
- **`ClientReportController`** (2) — oy bo'yicha kalitlangan mijoz obuna yig'masi.
- **`PollReportController`** (3) — ichki so'rovnoma natijalari. Qattiq kodlangan rol oq ro'yxati (3, 4, 5, 7, 9).
- **`FeedbackController`** (4) — diler qayta aloqa jurnali. `ajaxCrudBehavior` ni ishlatadi. `actionReturnAjaxForm` inline tahrirlash formasi.
- **`TgBotController`** (2) — Telegram-bot daromad statistikasi. `actionRun` tanlangan oy uchun `BotStatistic` ni qayta hisoblaydi.
- **`PLController`** (1) — P&L sahifa qobig'i. Sof render — ma'lumot tableau uslubidagi varaqdan klient tomondan yuklanadi. Faqat role 3.
- **`QuestController`** (1 sub-amal) — `tactical-up-sell` amal sinfi, kirgan KA uchun upsell taklif ro'yxatini qaytaradi.
- **`StatisticController`** (1 sub-amal) — `potential-churn` amal sinfi. Oldindan hisoblangan materializatsiyalangan jadvaldan o'qiydi.
- **`ViewController`** (2) — yuqoridagi ikkita `actions()` ga xaritalangan kontroller (`actionTacticalUpSell`, `actionStatistic`) uchun lendinglar.

## Boshqa modullar bilan aloqa nuqtalari

| Qayerdan o'qiydi | Kim ishlatadi |
|---|---|
| `operation` (`d0_payment`, `d0_subscription`, `d0_package`) | Har bir hisobot bu jadvallarni o'qiydi. [operation moduli](/docs/sd-billing/modules/operation) ga qarang. |
| `directory` (`d0_diler`, `d0_distributor`, `d0_dealer_key_account`) | KA mapping va diler ustasi. |
| `setting` (`d0_country`, `d0_city`, `d0_currency`) | Filtr dropdownlari. [setting moduli](/docs/sd-billing/modules/setting) ga qarang. |
| `partner` / `bonus` modullari | KA samaradorlik KPI lari `d0_kpi` dan bonus hisoblanishini o'z ichiga oladi. |
| `operation/Blacklist` | `CatchersController` dilerlarni qora ro'yxat qo'shish oqimiga yetkazib beradi. |

Bu modul hech qanday diler/defter jadvaliga **yozmaydi** — faqat o'zining `d0_report_*` konfiguratsiya jadvallariga (saqlangan pivotlar, izohlar) va `d0_diler.FIRST_SUB_DATE` ga (`Catchers` dan bitta ustun yangilash).

## Tuzoqlar

- **Kirish kalitlari `operation.report.*` ni ishlatadi, `report.*` emas.** Bu modul `operation` ostida joylashgan paytdan qolgan tarixiy nuqson. Yangi `report.*` kaliti ostida yangi amal qo'shish unga ishora qiluvchi RBAC qatori yo'qligi sababli jim ravishda 403 qaytaradi.
- **`actionAmountOfSubscribtionByMonth` — xato.** URL imlo xatosi bilan ulangan. Front-end havolalari aniq mos kelishi kerak.
- **`Reriod` xato, "period" emas.** `KeyAccountReriodController` — bu kontroller sinfi va URL dagi imlo — kirish nazorati qatorlari migratsiyasisiz qayta nomlamang.
- **`PollReportController` eski uslubdagi `accessRules()` ni ishlatadi.** U `Access::check` ni chetlab o'tadi va Yii rol-id ro'yxatiga (3, 4, 5, 7, 9) ishonadi. Yangi rol qo'shish massivni qo'lda yangilashni talab qiladi.
- **Keshlash yo'q.** Har bir sahifa yuklash SQL ni qayta ishga tushiradi. Eng katta hisobotlar (`ActiveCustomers` tarif bo'yicha, `Pivot`) yuklangan HQ DB da 5-10 soniya olishi mumkin. Indekslarni sozlang, kontrollerni emas.
- **`DilerReportController` va `TgBotController` dagi `actionRun` qimmat.** Ular materializatsiyalangan xulosa jadvallarini qayta quradi. Ularni ommaviy marshrutlarda ochib bermang; admin ortida darvozalang va operator konsolidan ishga tushiring.
- **`QuestController` va `StatisticController` har biri faqat bitta amalga ega.** Ular o'zining JS to'plami bilan to'liq ekranli Vue ilovalarini qo'llab-quvvatlash uchun (`ReportController` da bo'lish o'rniga) o'z kontrollerlarida yashaydi. Ularni birlashtirmang.
- **`PLController` faqat render qobig'i.** Barcha ma'lumotlar klient tomondan yuklanadi. Agar sahifa bo'sh bo'lsa, brauzer tarmoq tabiga qarang — bu JS fetch, server tomonidagi muammo emas.
- **`CatchersController` `d0_diler` ni mutatsiya qiladi.** `actionSetFirstSubDate` — moduldagi yagona yozish — diler qatoridagi bitta ustunni yangilaydi. Boshqa yozishlar (saqlangan pivot, izohlar) `d0_report_*` ga uradi.

## Shuningdek qarang

- [operation moduli](/docs/sd-billing/modules/operation) — bu modul hisobot beradigan har bir to'langan miqdor qatori manbai
- [setting moduli](/docs/sd-billing/modules/setting) — davlat / valyuta ma'lumotnoma ma'lumotlari
- [subscription-flow](/docs/sd-billing/subscription-flow) — bu hisobotlar kuzatadigan hayot tsikli
- [balance-and-money-math](/docs/sd-billing/balance-and-money-math) — miqdorlar qanday normallashtiriladi
- [dashboard](/docs/sd-billing/dashboard) — bu hisobotlar ustiga qurilgan yuqori darajadagi panel
- [sd-main `report` moduli](/docs/modules/report) — ijarachi bo'yicha diler hisobotlari (boshqa ko'lam)
- [sd-cs `report` moduli](/docs/sd-cs/modules/report) — HQ da dilerlar aro ops hisobotlari
