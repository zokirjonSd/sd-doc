---
sidebar_position: 5
title: dashboard moduli
audience: HQ ops, country managers, analysts onboarding to sd-cs
summary: HQ kunlik dashboard — bugungi sotuvlar / tashriflar / qamrov ko'rsatkichlarini har ko'rinadigan diler filiali bo'yicha bir ekranda agregatlaydi.
topics: [sd-cs, dashboard, daily, kpi, multi-tenant]
---

# sd-cs · `dashboard` moduli

HQ kunlik dashboard. Bir ekran, standart bo'yicha "bugun", login qilgan
foydalanuvchi ko'rishga ruxsat etilgan har filial bo'ylab yig'ilgan
sotuv / tashrif / qamrov KPI bilan.

> sd-main ning dashboardi bilan adashtirilmasin. sd-main da bir tenant
> bazasiga bog'langan har diler bo'yicha dashboard bor. **sd-cs ning
> dashboardi HQ darajasidagi**: u `BaseModel::getOwnModels()` (foydalanuvchining
> ko'rinadigan filiallari) ni aylantiradi va har `d0_fN_*` jadval to'plamiga
> qarshi xuddi shu SQL ni ishga tushirib agregatsiya qiladi.

## Qayerda yashaydi

| | |
|---|---|
| URL | `/dashboard/daily` |
| Modul | `protected/modules/dashboard/` |
| Kontrollerlar | `DailyController`, `SupervayzerController` |
| Ulanish | `Yii::app()->dealer` (`b_demo` ombor) |
| Kirish kalitlari | `cs_access_role` da `dashboard.daily.*` |

```
protected/modules/dashboard/
├── controllers/
│   ├── DailyController.php        — 317 LOC · 3 actions
│   └── SupervayzerController.php  —  11 LOC · 1 action (redirect)
└── views/
    └── daily/index.php            — render shell
```

## Asosiy ko'rinishlar

| Ko'rinish | Nima ko'rsatadi | Kim o'qiydi |
|------|---------------|--------------|
| Daily — Sales | Filial bo'yicha summa / hajm / bloklar / AKB, mahsulot kategoriyasi, mijoz kategoriyasi, mahsulot guruhi, subkategoriya yoki brend bo'yicha kesilgan | Country manager, brand lead |
| Daily — Visits | Rejalashtirilgan vs tashrif qilingan, foto, rad etish, GPS-tasdiqlangan, rejalashtirilgan-lekin-tashrif-qilinmagan, filial bo'yicha | Field-sales lead, supervisor |
| Daily — Plan vs Sale | Filial bo'yicha oydan-bugungacha sotuvlar vs reja | Country manager, KPI team |
| Daily — Working days | Oyda jami vs ishlangan kunlar, filial bo'yicha | KPI team (maxraj) |

Supervayzer URL (`/dashboard/supervayzer`) hozir `/dashboard/daily/`
ga 302-redirekt qiladi — bu kelajakdagi supervisor-cheklangan variant
uchun joy egallovchi.

## Kontrollerlar

| Kontroller | Amal | Metod | Maqsadi |
|------------|--------|--------|---------|
| `DailyController` | `actionIndex` | GET `/dashboard/daily` | Qobiqni render qiladi. Dropdownlarni yuklaydi: valyutalar, mahsulot kategoriyalari, mahsulot guruhlari, brendlar, mijoz kategoriyalari, filial guruhlari, mahsulot subkategoriyalari. |
| `DailyController` | `actionGetData` | GET `/dashboard/daily/getData` | Filial bo'yicha kunlik `sale[]`, `visit[]`, `working[]` ni qaytaradi. Whitelist `by` (0=cat, 1=client cat, 2=group, 4=subcat, aks holda brand) GROUP BY ni boshqaradi. |
| `DailyController` | `actionGetDataSale` | GET `/dashboard/daily/getDataSale` | `Plan` dan `plans[]` ga qarshi (oyning birinchi kunigacha tekshirilgan) filial bo'yicha `sold[]` oydan-bugungacha qaytaradi. Plan-vs-sale plitkasi tomonidan ishlatiladi. |
| `SupervayzerController` | `actionIndex` | GET `/dashboard/supervayzer` | `/dashboard/daily/` ga redirekt. |

`DailyController::$allowedActions = ['getData', 'getDataSale']`. Qobiq
`actionIndex` page-access-gate qilingan; ikkita JSON endpoint page-level
tekshiruvni chetlab o'tadi va dashboard modul kirish kaliti bo'lgan
har bir login qilgan foydalanuvchi uchun ochiq.

## Ma'lumot oqimi

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ user
  participant W as sd-cs /dashboard/daily
  participant CS as cs3_demo
  participant BD as b_demo (per-filial)

  U->>W: GET /dashboard/daily
  W->>CS: cs_user_filial, cs_user_product, dropdown tables
  W-->>U: render shell + filters

  U->>W: pick date, by, group_id, brand_id
  W->>W: GET /dashboard/daily/getData
  W->>CS: BaseModel::getOwnFilials()
  W->>BD: d0_filial WHERE active='Y'
  loop for each visible filial fN
    W->>BD: SUM/COUNT FROM d0_fN_order JOIN d0_fN_order_detail<br/>JOIN d0_product, d0_fN_client
    W->>BD: SUM FROM d0_fN_visit JOIN d0_fN_agent, d0_fN_client
    W->>BD: working days from d0_fN_working_days
  end
  W-->>U: JSON { sale, visit, working } keyed by filial.id

  U->>W: GET /dashboard/daily/getDataSale
  W->>CS: cs_plan + cs_plan_category (month-start matched plan)
  loop for each visible filial fN
    W->>BD: SUM(SUMMA|VOLUME|COUNT) FROM d0_fN_order_detail<br/>JOIN d0_fN_order, d0_product · month-to-date
  end
  W-->>U: JSON { sold, plans, type }
```

"Diler almashtirish" — bu `setFilial($filial->prefix)`. Bitta `Order` /
`OrderDetail` / `Client` / `Agent` / `Visit` / `WorkingDays` model klassi
har so'rovdan oldin jadval tokenini `{{order}}` dan `{{f3_order}}` ga
qayta yozish orqali N tenantni bir vaqtning o'zida bittasini
manzillaydi. Mexanizm uchun [arxitektura](../architecture.md#setfilial-table-rewrite)
ga qarang.

## Sales SQL — har KPI nima

`actionGetData` ichida sotuvlar sikli filial bo'yicha hisoblaydi:

| Maydon | Formula |
|-------|---------|
| `count` | `SUM(detail.COUNT)` — yoki `on_block=1` bo'lganda `SUM(detail.COUNT / product.PACK_QUANTITY)` |
| `SUMMA` | `SUM(detail.SUMMA)` — `order.CURRENCY` da qator yig'indilari |
| `VOLUME` | `SUM(detail.VOLUME)` — fizik hajm |
| `block` | `SUM(detail.COUNT / product.PACK_QUANTITY)` |
| `akb` | `COUNT(DISTINCT client.CLIENT_ID)` — bugun buyurtma bergan mijozlar |

Filtr zanjiri (`addNotInCondition`, `compare`):

- `order.DATE BETWEEN :date 00:00:00 AND :date 23:59:59`
- `order.STATUS NOT IN (4, 5)` — bekor qilinganlarni / rad etilganlarni chiqarib tashlash
- ixtiyoriy `product.PRODUCT_GROUP_ID`, `product.BRAND`,
  `cat.ACTIVE='Y'`
- `product.PRODUCT_ID NOT IN UserProduct::findByUser(userId, 3)` —
  foydalanuvchi bo'yicha mahsulot blacklist

## Visit SQL — har KPI nima

| Maydon | Formula |
|-------|---------|
| `planned` | `SUM(t.PLANED)` |
| `visited` | `SUM(t.VISITED)` |
| `akb` | `SUM(t.ORDER)` — buyurtma keltirgan tashriflar |
| `reject` | `SUM(t.REJECT)` |
| `photo` | `SUM(t.PHOTO)` |
| `not_planned` | rejasiz tashrif qilingan |
| `plan_visit`, `plan_order`, `plan_photo` | agent haqiqatda tashrif qilgan / buyurtma bergan / foto olgan reja-slot sanovi |
| `no_plan_visit / order / photo` | rejasiz slot ekvivalentlari |
| `plan_gps`, `no_plan_gps` | `t.GPS_STATUS = 10` (GPS-tasdiqlangan) tashriflar |
| `not_visited` | rejalashtirilgan lekin `t.VISITED = 0` |

Joinlar: `INNER JOIN d0_fN_agent ON agent.AGENT_ID = t.AGENT_ID AND
agent.ACTIVE='Y'` va `INNER JOIN d0_fN_client ON ... AND
client.ACTIVE='Y'`. Filtr `t.ROLE = 4` (sales agent).

## Modullararo aloqalar

| O'qiydi | Qayerdan | Nima uchun |
|-------|------|-----|
| `cs_user_filial` | `cs3_demo` | filial qamrovi |
| `cs_user_product` | `cs3_demo` | foydalanuvchi bo'yicha mahsulot blacklist (`UserProduct::findByUser(uid, 3)` orqali) |
| `cs_filial_group` | `cs3_demo` | ixtiyoriy dropdown filtr "filial guruhi" |
| `cs_plan`, `cs_plan_category` | `cs3_demo` | plan-vs-sale maqsadi |
| `d0_filial` | `b_demo` | tenant registri |
| `d0_product`, `d0_product_category`, `d0_product_group`, `d0_product_subcategory`, `d0_adt_brand`, `d0_client_category`, `d0_currency` | `b_demo` | diler-global o'lchamlar |
| `d0_fN_order`, `d0_fN_order_detail` | `b_demo` filial bo'yicha | sotuvlar raqamlari |
| `d0_fN_client`, `d0_fN_agent`, `d0_fN_visit` | `b_demo` filial bo'yicha | tashriflar raqamlari |
| `d0_fN_working_days` | `b_demo` filial bo'yicha | "ish kuniga o'rtacha" uchun maxraj |

## Tuzoqlar

- **`actionGetData` filial bo'yicha qulashlarni yutib yuboradi.** SQL
  `try / catch (\Throwable $th) { H::p($filial); }` ga o'ralgan — agar
  bitta filialning jadvallari moslashmagan bo'lsa (deploy dan keyin
  sxema drift), shu filial `H::p` orqali dump bo'ladi, qolgan javob
  davom etadi. Agar dashboard kutilganidan kam filiallar ko'rsatsa,
  javob tanasini va web logni `H::p` dumplari uchun tekshiring.
- **`by` whitelist yashirin.** `0`, `1`, `2`, `4` qat'iy o'lchamlarga
  xaritalanadi; **boshqa har qanday qiymat** (`3`, aniqlanmagan yoki
  axlat satr ham) sukut bilan brendga tushadi. `by=brand` deb yozadigan
  yangi foydalanuvchilar tasodifan to'g'ri natijani ko'radi; `by=cat`
  yozadiganlar brendni oladi, kategoriyani emas.
- **`actionGetDataSale` `cs_plan.date` oy boshi bo'lishiga tayanadi.**
  So'rov `findAllByAttributes(['date' => $startDate])`, bu yerda
  `$startDate = date('Y-m-01', ...)`. Oy o'rtasi sanasi bilan saqlangan
  rejalar mos kelmaydi.
- **plan-vs-sale uchun `type_id` sikl ichida o'rnatiladi.** `$type_id`
  o'zgaruvchisi har reja qatorida qayta yoziladi, shuning uchun bir oy
  uchun bir nechta reja har xil birliklarni (`SUMMA`, `VOLUME`, `COUNT`)
  ishlatganda, faqat oxirgisi g'olib chiqadi. Reja muallifligi har oy,
  har filialga bitta birlik ishlatishi kerak.
- **Valyuta konvertatsiya qilinmaydi.** `sale[filial.id]` massivi har
  `(category, currency)` juftligiga bitta qator olib yuradi. Agar filial
  bir kunda ikki valyutada sotsa, shu kategoriya uchun ikkita qator
  olasiz — UI yig'ish yoki bo'lish uchun mas'ul.
- **`SupervayzerController` — stub.** Faqat redirekt qiladi. Tashqi
  asboblarni `/dashboard/supervayzer` ga boshqa payload kutib bog'lamang.

## Shuningdek qarang

- [sd-cs arxitekturasi](../architecture.md) — ikki-baza modeli va
  `setFilial()` jadval qayta yozish mexanizmi.
- [Ko'p bazali ulanish](../multi-db.md) — diler aro ulanish modelining
  tarixiy ko'rinishi.
- [`pivot` moduli](./pivot.md) — bir xil filial bo'yicha siklga
  qurilgan og'irroq slice-and-dice hisobotlar.
- [Workflow · report-sale](../workflows/report-sale.md) — kengroq
  sana oralig'i bilan bir xil filial bo'yicha siklni ishlatadigan
  bitta-ekran sotuvlar hisoboti.
- [Workflow · pivot-akb](../workflows/pivot-akb.md) — filial bo'yicha
  oqayotgan JSON ga qurilgan mijoz tomoni pivot UI.
