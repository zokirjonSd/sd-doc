---
sidebar_position: 6
title: pivot moduli
audience: HQ analysts, country managers, engineers extending pivot screens
summary: 16 pivot-jadval kontrolleri — yupqa server, filial bo'yicha NDJSON uslubidagi streaming, mijoz tomonidagi pivot UI, cs_pivot_config dagi saqlangan konfiguratsiyalar.
topics: [sd-cs, pivot, reports, saved-views, ndjson]
---

# sd-cs · `pivot` moduli

`pivot` moduli 16 pivot-jadval ekraniga ega. Har biri yupqa server: u
filtr parametrlarini qabul qiladi, `BaseModel::getOwnModels()` ni
aylantiradi, har filial uchun bitta og'ir SQL ni ishga tushiradi va
**qatorlarni bitta JSON massivi sifatida qaytarib oqimga uzatadi**,
inkrement bilan yig'iladi. Pivot UI (drag-drop qator / ustun / o'lcham)
mijoz tomonida.

Saqlangan pivot konfiguratsiyalari `cs3_demo.cs_pivot_config` da yashaydi,
har kontrollerda e'lon qilingan `ReportConfigCode` konstantasi bilan
kalitlanadi.

```
protected/modules/pivot/controllers/        — 16 controllers
protected/modules/pivot/views/<feature>/    — thin index views + JS
```

## Pivot ekrani qanday ishlaydi

```mermaid
sequenceDiagram
  autonumber
  participant U as Analyst
  participant W as sd-cs /pivot/<feature>
  participant CS as cs3_demo
  participant BD as b_demo

  U->>W: GET /pivot/<feature>
  W-->>U: shell + filters + saved-reports dropdown
  U->>W: POST /pivot/<feature>/pivotData (JSON body)
  W->>CS: cs_user_filial, cs_user_product, cs_pivot_config
  W->>BD: d0_filial WHERE active='Y'
  W-->>U: write "[" + header row
  loop for each visible filial fN
    W->>BD: SELECT ... FROM d0_fN_<entity> JOIN d0_<global>
    W-->>U: append ",row" per result
  end
  W-->>U: write "]"  (response is one JSON array)
  U->>W: POST /pivot/<feature>/saveReport (name + template)
  W->>CS: INSERT cs_pivot_config(code, name, template)
```

Uchta xususiyat universal:

1. **Yupqa qobiq + oqimli JSON endpoint.** `actionIndex` bo'sh sahifani
   render qiladi; `actionPivotData` (yoki `actionGetData`) ishni qiladi.
2. **`setFilial()` qayta yozish bilan filial bo'yicha sikl.** Bitta model
   klassi `{{order}}` ni `{{fN_order}}` ga qayta yozib N tenantni
   manzillaydi.
3. **`cs_pivot_config` da saqlangan ko'rinishlar.** `actionReports` /
   `actionSaveReport` / `actionDeleteReport` CRUD uchligini hosil qiladi.

## Kontrollerlar

| Kontroller | Amallar | `ReportConfigCode` | Bir qatorli maqsad |
|------------|--------:|--------------------|------------------|
| `AkbController` | 5 | `akb` | Har qanday ruxsat etilgan o'lchov bo'yicha kesilgan AKB va OKB nisbati. **[Workflow](../workflows/pivot-akb.md).** |
| `ConsumptionController` | 4 | `consumption` | Davr davomida mijoz bo'yicha mahsulot iste'moli. Valyuta bo'yicha filtr. |
| `DefectController` | 4 | (konstanta yo'q; `'defect'` ishlatiladi) | Hudud / kategoriya / guruh bo'yicha kesilgan defektli mahsulot qaytarishlari. |
| `DiscountController` | 4 | `sale` | Mijoz / mahsulot bo'yicha chegirma foydalanish (legacy chegirma dvigatel). |
| `ExpeditorController` | 5 | `expeditor` | Ekspeditor (haydovchi) ishlashi: yetkazib berishlar, qaytarishlar, vaqtinda. |
| `LotReportController` | 5 | `lot_report` | Partiya bo'yicha P&L izi. **Vaqt darvozali**: ish soatlarida omborni himoya qilish uchun 10:00 va 19:00 orasida 404 qaytaradi. |
| `NewDiscountController` | 5 | `sale` | Yangi chegirma dvigatel pivoti (`DiscountController` ni almashtiradi). |
| `NewSaleController` | 5 | `sale` | Yangi sotuv dvigatel pivoti (`DATE` o'rniga `order.DATE_LOAD` ni ishlatadi; faqat statuslar 2 + 3). |
| `PlanVisitController` | 7 | `planVisit`, `planVisitDetail` | Tashrif rejasi vs fakt. Drill-down `detail` / `pivotDataDetail` ikkinchi tabga ega. |
| `PurchaseController` | 5 | `purchase` | Mahsulot / shipper / tur bo'yicha kesilgan ta'minotchilarga xarid buyurtmalari. |
| `RfmController` | 6 | (`'rfm'` ishlatiladi) | Mijozlarning RFM segmentatsiyasi (Recency, Frequency, Monetary). Foydalanuvchi bo'yicha chegara sozlamalari. |
| `SaleController` | 5 | (`'sale'` ishlatiladi) | Asosiy sotuvlar pivoti — eng ko'p ishlatilgan pivot ekrani. `getDataCount` hamroh endpointi va ad-hoc ustun joinlari uchun `getJoins` / `getJoin` mexanizmiga ega. |
| `SaleDetailController` | 9 | `sale_detail` | Qator-element darajasidagi sotuvlar pivoti. Eng og'ir endpoint — o'lchamlarni mijozga oldindan yuklaydigan `commonCatalog` / `dilerCatalog` / `filials` / `eachFilialData` yordamchilariga ega. |
| `SkuController` | 4 | `consumption` | Agent / shahar / mijoz-kategoriyasi / diler / mijoz-turi bo'yicha SKU darajasidagi sotuvlar. |
| `TransactionsController` | 7 | `transaction` | Mijoz naqd / naqdsiz tranzaksiyalari. Valyuta, trans-turi, savdo yo'nalishi bo'yicha filtr. |
| `UserAccessController` | 8 | `userAccess` | Foydalanuvchi bo'yicha / filial bo'yicha kirish ko'rsatish pivoti — kim qaysi filialni ko'ra oladi. Faqat ruscha hardkodli xaritadan rol yorlig'ini qaytaradi. |

Har kontroller `actionIndex` ni plyus `$allowedActions` da e'lon qilingan
amallar to'plamini (page-darajasidagi kirish tekshiruvini chetlab
o'tadigan JSON-faqat endpointlar) ko'rsatadi. Aniq ro'yxat uchun har
kontroller faylini ko'ring.

## Saqlangan ko'rinishlar modeli

```mermaid
flowchart LR
  C[Controller<br/>::ReportConfigCode = 'akb'] -->|reads / writes| P
  P[(cs3_demo.cs_pivot_config<br/>code, name, template, user_id)]
  U[User] -->|Save report| C
  U -->|Load report| C
  U -->|Delete report| C

  class C,U action
  class P approval
  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef approval fill:#fef3c7,stroke:#92400e,color:#000
```

`template` — JSON sifatida to'liq pivot konfiguratsiyasi (qator /
ustun / o'lcham / filtrlar — JS pivot kutubxonasi serializatsiya
qilganidek). `PivotConfig::getReports(code)` joriy foydalanuvchi uchun
saqlangan ko'rinishlarni sanab chiqadi; `actionSaveReport` upsert
qiladi; `actionDeleteReport` o'chiradi.

E'tibor bering, bir nechta kontroller bir xil `ReportConfigCode` ni
bo'lishadi (`SaleController`, `NewSaleController`, `DiscountController`,
`NewDiscountController` hammasi `'sale'` ni ishlatadi). Bir ekrandan
saqlangan ko'rinishlar boshqalarning saqlangan ko'rinishlar dropdown
ida paydo bo'ladi — bu atayin, chunki asosiy ustunlar kesishadi, lekin
saqlangan ko'rinishni ekranlar o'rtasida migratsiya qilishda ehtiyot
bo'ling.

## Workflow sahifalari

Uch kontroller bugun maxsus workflow sahifalariga ega:

| Kontroller | Workflow |
|------------|----------|
| `AkbController` | [pivot-akb](../workflows/pivot-akb.md) |
| (inventar pivotlari, modullararo) | [pivot-inventory](../workflows/pivot-inventory.md) |
| `RfmController` | [pivot-rfm](../workflows/pivot-rfm.md) |

Qolgan 13 kontroller — **stublar** — SQL kodda yashaydi, lekin oxirgi
foydalanuvchiga qaratilgan workflow sahifa hali yo'q. Kelajak ish:

| Kontroller | Status |
|------------|--------|
| `ConsumptionController` | stub |
| `DefectController` | stub |
| `DiscountController` | stub |
| `ExpeditorController` | stub |
| `LotReportController` | stub (vaqt darvozasiga e'tibor bering!) |
| `NewDiscountController` | stub |
| `NewSaleController` | stub |
| `PlanVisitController` | stub (drill-down ga ega) |
| `PurchaseController` | stub |
| `SaleController` | stub (keyingi yozish uchun eng qimmatli sahifa) |
| `SaleDetailController` | stub (eng og'ir; 9 amalga ega) |
| `SkuController` | stub |
| `TransactionsController` | stub |
| `UserAccessController` | stub |

Har stubni chizishda `sd-cs-workflow-author` ko'nikmasidan
(`sd-docs/skills/sd-cs-workflow-author/SKILL.md`) foydalaning.

## Modullararo aloqalar

| O'qiydi | Qayerdan | Nima uchun |
|-------|------|-----|
| `cs_pivot_config` | `cs3_demo` | saqlangan ko'rinishlar (har pivot kontroller tomonidan CRUD) |
| `cs_user_filial` | `cs3_demo` | filial qamrovi (`BaseModel::getOwnFilials`) |
| `cs_user_product` | `cs3_demo` | foydalanuvchi bo'yicha mahsulot / kategoriya / guruh blacklist (`UserProduct::getUserRestrictions`) |
| `cs_plan*` | `cs3_demo` | `PlanVisitController` uchun maqsadlar, sale-vs-plan yon plitkalar |
| `d0_filial` | `b_demo` | tenant registri |
| `d0_product`, `d0_product_category`, `d0_product_group`, `d0_adt_brand`, `d0_currency`, `d0_client_category` | `b_demo` | filial bo'yicha har so'rovga joinlanadigan diler-global o'lchamlar |
| `d0_fN_order`, `d0_fN_order_detail` | `b_demo` filial bo'yicha | sotuvlar tomoni hisoblovchilari (ko'pchilik kontrollerlar) |
| `d0_fN_visit`, `d0_fN_visiting`, `d0_fN_client`, `d0_fN_agent` | `b_demo` filial bo'yicha | qamrov tomoni hisoblovchilari (AKB, PlanVisit, Sku) |
| `d0_fN_consumption`, `d0_fN_defect`, `d0_fN_purchase`, `d0_fN_lot`, `d0_fN_client_trans` | `b_demo` filial bo'yicha | xususiyatga xos jadvallar |

## Tuzoqlar

- **Javoblar oqim JSON massivlari, NDJSON emas.** Endpoint `[` ni yozadi,
  keyin vergul-prefiksli JSON qatorlarini, keyin `]` ni. Oqim o'rtasidagi
  qulash hujjatni qisqartiradi va mijoz haqiqiy bo'lmagan JSON oladi.
  Agar pivot katakcha bo'sh bo'lsa, network tabni oching va xom javob
  tanasini yopilmagan `[` uchun tekshiring.
- **`actionPivotData` ko'pchilik kontrollerda `php://input` dan JSON
  o'qiydi**, lekin bir nechtasi (`SaleController`, `PurchaseController`,
  `DefectController`, `RfmController`, `DiscountController`,
  `AkbController`) `$_GET` dan o'qiydi. Bir kontrollerdan so'rov
  shaklini boshqasiga ko'chiriladi deb taxmin qilmang.
- **Ba'zi kontrollerlarda bog'lanmagan `$period` tekshiruvlari.** Bir
  nechta kontroller `if ($period < 0) { ... die(); }` ni o'z ichiga
  oladi, bu yerda `$period` shu shoxda hech qachon tayinlanmagan — refaktor
  qoldiqlari. Zararsiz (har doim falsy), lekin kontrollerlar orasida
  copy-paste qilishda noto'g'ri o'qish oson.
- **`LotReportController` vaqt darvozali.** Mahalliy server vaqti 10:00
  va 19:00 orasida `actionIndex` `unavailable` ko'rinishini render
  qiladi va `actionPivotData` `404` qaytaradi. Bu ombor yuklamasi
  himoyachisi; test rejasi muhim.
- **`UserAccessController` da ruscha hardkodli rol yorlig'i xaritasi.**
  Tarjima UI tomoniga bog'liq — server tomonidagi payload faqat RU.
- **`NewSaleController` `order.STATUS IN (2, 3)` ni filtr qiladi**,
  shu paytda `SaleController` statusni cheklamaydi. Ikki ekranni
  bir xil sana oralig'iga qarshi taqqoslash boshqacha yig'indilar
  beradi; bu kutilgan.
- **`SaleController` da `getJoins` / `getJoin` bor.** Bu ikki amal
  foydalanuvchining saqlangan ustun tanlovlari asosida SQL join
  bo'laklarini qaytaradi — ular sotuv pivoti boshqa ekranlar
  qo'llab-quvvatlamaydigan ixtiyoriy o'lchov joinlarini qo'llab-quvvatlagani
  uchun mavjud. Ularni ichki deb hisoblang.
- **Vaqt darvozasi, `php://input` vs `$_GET`, status filtrlari va
  hardkodli rol yorliqlari** — pivot kontrollerlari orasida sakraganda
  eng tez-tez uchraydigan to'rt syurpriz — kodni o'qishda bu ro'yxatni
  yonida saqlang.

## Shuningdek qarang

- [sd-cs arxitekturasi](../architecture.md) — ikki-baza modeli va
  `setFilial()` mexanizmi.
- [`dashboard` moduli](./dashboard.md) — bir xil filial bo'yicha sikl,
  lekin mijoz tomoni pivotsiz bir kunlik oynada.
- [`reports-pivots`](../reports-pivots.md) — report vs pivot bo'linishiga
  qush nigohi.
- [Workflow · pivot-akb](../workflows/pivot-akb.md) — "pivot workflow
  sahifasi qanday ko'rinadi" uchun kanonik havola.
- [Workflow · pivot-inventory](../workflows/pivot-inventory.md),
  [pivot-rfm](../workflows/pivot-rfm.md) — boshqa ikki yozilgan
  workflow sahifa.
- [Uslub bo'yicha qo'llanma](../workflows/style.md) — qolgan 13 stubni
  chizish uchun ovoz / tuzilma.
