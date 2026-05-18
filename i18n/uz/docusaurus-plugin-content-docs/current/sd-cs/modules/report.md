---
sidebar_position: 7
title: "report · HQ hisobotlari"
audience: Backend engineers, QA, HQ analysts, country managers
summary: 30 kontroller, ~146 amal. HQ dagi diler aro hisobot qatlami — har dilerning d0_* sxemasiga dealer ulanishi orqali faqat-o'qish uchun ulanadi va server tomonida agregatlaydi. HTML, sahifalangan JSON va Excel ishlab chiqaradi.
topics: [sd-cs, report, hq, aggregate, excel, pivot, dealer-loop]
---

# `report` moduli

`sd-cs/protected/modules/report/` — bu HQ boshqaruv tekisligining **diler
aro hisobot yuzasi**. 30 kontroller va ~146 amal hammasi bir xil shaklni
kuzatadi: filtr shaklini oladi, ko'rinadigan diler filiallari bo'ylab
yelpig'ich qiladi, har dilerning `d0_*` jadvallaridan o'qiydi, qatorlarni
PHP da birlashtiradi va HTML / sahifalangan JSON / Excel qaytaradi.

Dilerlar va HQ hisobot chiqishi o'rtasida **kesh qatlami yo'q** — har
sahifa yuklanishi foydalanuvchi ko'ra oladigan har dilerda asosiy SQL ni
qayta ishga tushiradi. Kontroller bo'yicha WHERE bandlarini sozlash —
asosiy ishlash dastagi.

## Bu modul sd-main ning `report` moduldan qanday farq qiladi

| | sd-main `report` | sd-cs `report` (bu sahifa) |
|---|---|---|
| Qamrov | Bitta tenant — bitta filialning o'z bazasi | Ko'p tenant — bitta HQ foydalanuvchi N dilerni bir vaqtda ko'radi |
| Ulanish | `Yii::app()->db` (tenant bazasi) | `Yii::app()->dealer` sikl ichida har filialga almashtiriladi |
| Filtrlar | `filial_id` yo'q | `filial_id` massivi *doim* yuqori darajadagi filtr |
| Saqlash | Yo'q | `cs_*` config jadvallarida saqlangan-filtr / saqlangan-pivot qatorlari (PivotInventory, Movement, Planning) |
| Excel quvuri | `xlsxwriter` (oqim) + PHPExcel | `PhpSpreadsheet` (PhpOffice) — xotirada, kichikroq standart shiftlar |

Agar sizga tenant bo'yicha hisobot oilalari (sale-detail, RFM, defect,
expeditor, visit va h.k.) kerak bo'lsa, sizga
[sd-main `report` moduli](/docs/modules/report) kerak.

## Hisobotlar katalogi

30 kontroller, amallar soni bo'yicha tartiblangan:

| Kontroller | Maqsadi | # amallar | Workflow sahifasi |
|---|---|---:|---|
| `PivotInventory` | Diler aro stok pivoti — eng katta kontroller. Saqlangan hisobotlar + dashboardlar. | 22 | [pivot-inventory](/docs/sd-cs/workflows/pivot-inventory) |
| `Store` | Ombor bo'yicha stok — qiymat, hajm, soni; kunlik va oylik. | 13 | [report-inventory](/docs/sd-cs/workflows/report-inventory) |
| `Inventory` | Inventar snapshot — mahsulot / ombor / kategoriya bo'yicha. | 9 | [report-inventory](/docs/sd-cs/workflows/report-inventory) |
| `Sell` | Hamma ko'rinadigan filiallar bo'yicha jamlangan sotuvlar puli. | 8 | [report-sell](/docs/sd-cs/workflows/report-sell), [report-sale](/docs/sd-cs/workflows/report-sale) |
| `Classification` | Mijoz tasnifi yig'indilari (A/B/C, kanallar, segmentlar). | 6 | — |
| `SummaryBonus` | Dilerlar bo'yicha agregatlangan bonus hisoblanishi / to'lovi. | 6 | — |
| `Movement` | Stok harakati pivoti — kirimlar, ko'chirishlar, hisobdan chiqarishlar. | 5 | — |
| `Nmedov` | Tenantga xos "Nmedov" sotuvlar pivoti. | 5 | — |
| `Photo` | Har diler bo'yicha foto-merchandising audit natijalari. | 5 | [report-photo](/docs/sd-cs/workflows/report-photo) |
| `PlanProduct` | Dilerlar bo'yicha mahsulot bo'yicha reja vs fakt. | 5 | [report-plan](/docs/sd-cs/workflows/report-plan) |
| `Planning` | Reja sozlamasi + plan-vs-fact xulosasi. | 5 | [report-plan](/docs/sd-cs/workflows/report-plan) |
| `Purchase` | Xarid buyurtmalari yig'indilari (yetkazib beruvchi tomoni). | 5 | — |
| `Stock` | Qayta buyurtma nuqtasi bayroqlari bilan SKU bo'yicha stok. | 5 | [report-inventory](/docs/sd-cs/workflows/report-inventory) |
| `Agent` | Agent darajasidagi sotuvlar yig'indisi. | 4 | [report-agent](/docs/sd-cs/workflows/report-agent) |
| `BonusSale` | Bonus boshqargan sotuvlar atributsiyasi. | 4 | — |
| `Material` | Marketing materiallari tarqatish auditi. | 4 | — |
| `Neon` | Tenantga xos "Neon" pivoti. | 4 | — |
| `Okb` | OKB (umumiy mijozlar bazasi) qamrov darajasi. | 4 | — |
| `Akb` | AKB (faol mijozlar bazasi) qamrov darajasi. | 3 | — |
| `AnalyzeAkb` | AKB trendi / dinamika tahlili. | 3 | — |
| `Plan` | Reja xulosasi (kun / oy). | 3 | [report-plan](/docs/sd-cs/workflows/report-plan) |
| `AgentVisit` | Agent tashrif qamrovi hisoboti. | 2 | [report-agent](/docs/sd-cs/workflows/report-agent) |
| `AkbCategory` | Mahsulot kategoriyasi bo'yicha kesilgan AKB. | 2 | — |
| `Bonus` | Promo-bonus tarqatish ko'rinishi. | 2 | — |
| `ClientData` | Dilerlar bo'yicha mijoz-master yig'indisi. | 2 | — |
| `Debt` | To'lanmagan qarz yig'indisi. | 2 | [report-debt](/docs/sd-cs/workflows/report-debt) |
| `Kpi` | KPI hisoblash — oqimli JSON javob. | 2 | [report-kpi](/docs/sd-cs/workflows/report-kpi) |
| `Licence` | Diler bo'yicha litsenziya foydalanish. | 2 | — |
| `Log` | Operator amali log ko'rsatuvchi. | 2 | — |
| `Shipper` | Shipper / ekspeditor ishlashi. | 2 | — |

Manba: `protected/modules/report/controllers/*Controller.php`. Amallar
yig'indisi har faylda `grep -c "public function action"` dan olingan.

## Umumiy hisobot mexanikasi

Bu moduldagi har kontroller bir xil retseptning yupqa o'zgarishi.
Uni bir marta bilish — 30 dan har birini o'qiy olish degani.

1. `actionIndex` filtr shaklini render qiladi. U `Yii::app()->db`
   (`cs_*` config bazasi) dan dropdownlarni (mintaqalar, hududlar,
   mahsulot guruhlari, narx turlari) yig'adi.
2. AJAX chaqiriq filtr qiymatlarini `actionGetData` ga (yoki
   `actionPivotData`, `actionGetClients` va h.k.) POST qiladi.
3. `BaseModel::getOwnModels()` joriy HQ foydalanuvchisi ko'rishga
   ruxsat etilgan filial qatorlarini qaytaradi (`cs_user_filial`
   tomonidan filtrlangan).
4. Kontroller har filial bo'yicha aylantirib, model jadval nomini
   diler tomonidagi `d0_fN_<table>` shakliga qayta yozish uchun
   `Model::setFilial($prefix)->tableName()` ni chaqiradi.
5. Xom SQL `Yii::app()->dealer->createCommand(...)` orqali beriladi.
   Natija qatorlari pivot o'lchamlari bo'yicha kalitlangan xotiradagi
   PHP massiviga birlashtiriladi.
6. Birlashgan massiv JSON sifatida (HTML ko'rinish) serializatsiya
   qilinadi yoki `PhpSpreadsheet` workbookga (`actionExport*`) yoziladi.

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ user
  participant W as sd-cs report controller
  participant CS as cs3_ (control)
  participant BD as b_ (dealer warehouse)

  U->>W: GET /report/name/index
  W->>CS: cs_user_filial → visible filials
  W->>CS: dropdowns (cs_region, cs_product_cat, ...)
  W-->>U: HTML form
  U->>W: POST /report/name/getData (filters)
  loop For each visible filial
    W->>W: Model::setFilial(prefix)
    W->>BD: SQL on d0_fN_ tables
    BD-->>W: rows
  end
  W->>W: merge rows in PHP, pivot
  W-->>U: JSON (or stream chunks)
  Note over U,W: Excel export re-runs the same loop into PhpSpreadsheet
```

`Yii::app()->dealer` — bu sikl ichida ishlatiladigan yagona ulanish —
`setFilial($prefix)` faqat modelda jadval nomini qayta yozadi, u
bazani almashtirmaydi. Sxema xaritasi uchun
[Multi-DB](/docs/sd-cs/multi-db) ga qarang.

### Oqimli JSON (faqat Kpi)

`KpiController::actionGetData` o'z javobini bo'lak-bo'lak yozadi:

- `Content-Type: application/json; charset=utf-8`, keyin `echo "["`
  yuboradi,
- har filialdan keyin JSON parchasini `echo` qiladi,
- massivni `]` bilan yopadi.

Bu ko'p dilerli oy uchun butun KPI matritsasini xotirada saqlashdan
qochish imkonini beradi. Hozir boshqa hech bir kontroller bu naqshni
ishlatmaydi — qolganlari to'liq natijani qurib, keyin `json_encode`
bir marta qiladi.

## 5 ta yuqori kontroller batafsil

### `PivotInventoryController` (22 amal)

Moduldagi eng katta kontroller. *Stock Pivot* sahifasini ta'minlaydi:
HQ foydalanuvchi o'lchamlarni (filial, mintaqa, hudud, mahsulot
kategoriyasi, guruh, subkategoriya, mijoz kategoriyasi / kanali) tanlaydi
va kontroller saqlanadigan pivotni render qiladi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Pivot UI qobig'ini render qilish. |
| `actionCommonCatalog` | O'lcham tanlash uchun umumiy mahsulot/diler katalog feed. |
| `actionDilerCatalog` | Diler aro SKU lar uchun har diler katalog feed. |
| `actionPivotData` | Asosiy pivot — dilerlar bo'ylab yelpig'ich va agregatlash. |
| `actionReports` | Joriy foydalanuvchi uchun saqlangan pivot konfiguratsiyalarini ro'yxatlash. |
| `actionSaveReport` | Filtr+tartib birlashmasini `cs_*` da nomlangan pivot sifatida saqlash. |
| `actionDeleteReport` | Saqlangan pivotni olib tashlash. |
| `actionFilials` | Filial o'lchami tanlovi. |
| `actionInventoryTypes` | Inventar-turi filtr manbai. |
| `actionProductCats` | Mahsulot-kategoriyasi o'lchami. |
| `actionProductGroups` | Mahsulot-guruhi o'lchami. |
| `actionProductSubcats` | Mahsulot-subkategoriyasi o'lchami. |
| `actionClientCats` | Mijoz-kategoriyasi o'lchami. |
| `actionClientChannels` | Mijoz-kanali o'lchami. |
| `actionUnits` | O'lchov birligi o'lchami. |
| `actionProducts` | Mahsulot o'lchami (katta ro'yxat — sahifalangan). |
| `actionTerritories` | Hudud o'lchami. |
| `actionRegions` | Mintaqa o'lchami. |
| `actionDashboard` | Inventar-dashboard plitkasi qobig'ini render qiladi. |
| `actionDashboardData` | Dashboard uchun plitka ma'lumotlari feed. |
| `actionOkb_inv` | OKB-inventar cross-pivoti (mijozlar × stok-qoldiq). |
| `actionCategoryData` | Dashboard uchun kategoriya darajasidagi yig'indi. |

### `StoreController` (13 amal)

Ombor bo'yicha stok hisoboti. Uchta vaqt kesimi (bir martalik,
kunlik-aylanma, oylik), har biri o'z ma'lumotlar feed va Excel
endpointiga ega.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Ombor bo'yicha stok shakli. |
| `actionGetData` | Joriy filtr uchun ombor bo'yicha agregatlangan stok. |
| `actionGetProducts` | Drill-down: tanlangan ombor(lar) uchun SKU bo'yicha stok. |
| `actionExport` | Ombor yig'indisi Excel. |
| `actionExportProducts` | SKU drill-down Excel. |
| `actionDaily` | Kunlik-aylanma stok ko'rinishi (so'nggi N kun). |
| `actionGetDailyData` | Kunlik ko'rinish uchun ma'lumotlar feed. |
| `actionGetDailyProducts` | Kunlik ko'rinish uchun SKU bo'yicha qatorlar. |
| `actionExportDaily` | Kunlik ko'rinish Excel (uslub 1). |
| `actionExportDaily2` | Kunlik ko'rinish Excel (uslub 2 — alternativ tartib). |
| `actionExportDaily1Products` | Kunlik ko'rinish uchun SKU bo'yicha Excel (uslub 1). |
| `actionExportDaily2Products` | Kunlik ko'rinish uchun SKU bo'yicha Excel (uslub 2). |
| `actionGetMonthlyData` | Oylik yig'indi feed. |

### `SellController` (8 amal)

"Jamlangan sotuvlar puli". Foydalanuvchi kirishi mumkin bo'lgan har
filialni ko'radi; har birining Order + OrderDetail qatorlarini
birlashtiradi. Oxirgi foydalanuvchi ko'rinishi uchun
[report-sell workflow](/docs/sd-cs/workflows/report-sell) ga qarang.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Sotuvlar filtr shakli (filial, mintaqa, guruh, brend, davr). |
| `actionGetFilials` | Filial dropdown manbai — faqat ko'rinadigan filiallar. |
| `actionGetData` | Tanlangan o'lcham bo'yicha agregatlangan sotuvlar. |
| `actionGetClients` | Mijoz bo'yicha drill-down. |
| `actionGetStore` | Ombor bo'yicha drill-down. |
| `actionGetProducts` | SKU bo'yicha drill-down. |
| `actionExport` | Yig'indi Excel. |
| `actionExportProducts` | SKU drill-down Excel. |

### `MovementController` (5 amal)

Stok harakati pivoti — kirimlar (xarid), ko'chirishlar, hisobdan
chiqarishlar, sotuv chiqishi. Saqlangan tartiblarni PivotInventory
qilgani kabi saqlaydi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Movement-pivot UI qobig'i. |
| `actionPivotData` | Dilerlar bo'yicha agregatlangan harakat qatorlari. |
| `actionReports` | Saqlangan movement tartiblarini ro'yxatlash. |
| `actionSaveReport` | Movement-pivot tartibini saqlash. |
| `actionDeleteReport` | Saqlangan tartibni olib tashlash. |

### `PhotoController` (5 amal)

Foto-merchandising audit. Har bir foto dilerning ob'ekt saqlovchisida
yashaydi; bu kontroller audit qarorlarini kataloglaydi, lekin
binarylarni o'zida joylamaydi.
[report-photo](/docs/sd-cs/workflows/report-photo) ga qarang.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Foto-audit filtr shakli. |
| `actionGetData` | Filtr o'lchami bo'yicha guruhlangan audit-natija sanovlari. |
| `actionGetClients` | Mijoz bo'yicha drill-down. |
| `actionGetFilials` | Filial dropdown manbai. |
| `actionGetPhotos` | Audit hukmlari bilan sahifalangan foto ro'yxati. |

## Modullararo aloqalar

### O'qishlar (per-dealer `d0_*`)

| Kontrollerlar oilasi | O'qiladigan diler jadvallari |
|---|---|
| PivotInventory, Stock, Store, Inventory, Movement | `d0_fN_store`, `d0_fN_store_remains`, `d0_fN_order_detail`, `d0_fN_order`, `d0_product` |
| Sell, Agent, AgentVisit, Plan, PlanProduct, Planning | `d0_fN_order`, `d0_fN_order_detail`, `d0_fN_client`, `d0_fN_visiting`, `d0_fN_plan`, `d0_fN_agent` |
| Akb, AkbCategory, AnalyzeAkb, Okb, ClientData, Classification | `d0_fN_client`, `d0_fN_client_transaction`, `d0_fN_visiting` |
| Debt, BonusSale, SummaryBonus, Bonus | `d0_fN_order`, `d0_fN_client_transaction`, `d0_fN_bonus`, `d0_fN_kpi` |
| Kpi | `d0_fN_kpi`, `d0_fN_kpi_task`, `d0_fN_kpi_task_template`, `d0_fN_supervayzer`, `d0_fN_user` |
| Photo, Material, Log, Shipper, Neon, Nmedov, Purchase, Licence | tenantga xos jadvallar — kontroller manbasiga qarang |

### Yozishlar (faqat HQ `cs_*`)

Report moduli hech qachon diler bazalariga yozmaydi. Yagona yozishlar
saqlangan filtr / pivot tartiblarini saqlovchi HQ config jadvallariga:

| Kontroller | Saqlash jadvali |
|---|---|
| `PivotInventoryController` | `user_id` ga qamrov qilingan saqlangan-hisobot qatorlari |
| `MovementController` | bir xil shakl, alohida jadval |
| `PlanningController` | reja-shablon saqlashlari |

Saqlangan-pivot sxemasi uchun
[Hisobotlar va pivotlar umumiy](/docs/sd-cs/reports-pivots) ga va asosiy
`cs_*` config jadvallari uchun [Ma'lumot sxemalari](/docs/sd-cs/data-schemes)
ga qarang.

## Tuzoqlar

- **N-diler so'rovlar.** Har hisobot foydalanuvchining ko'rinadigan
  filiallari bo'ylab aylantiriladi. 30 dilerli country-manager
  ko'rinishi har hisobot yuklash uchun 30 round-trip beradi — har biri
  o'z so'rov rejasi bilan. WHERE bandlarini har filial SQL ida erta
  qo'shing, birlashtirish bosqichida emas.
- **Kesh yo'q.** Bu moduldagi hech narsa natijalarni eslab qolmaydi.
  *Apply* bosish to'liq yelpig'ichni qayta ishga tushiradi. Agar bir xil
  filtr 30 soniya oldin ishlagan bo'lsa — kontroller baribir SQL ni beradi.
- **Excel o'lcham shiftlari.** Eksportlar `PhpSpreadsheet` orqali
  xotirada o'tadi. PHP so'rovi xotirani Excel qatorlardan oldin
  tugatadi; ~50k qator har eksport uchun amaliy shift. Og'ir eksportlar
  oy / mintaqa bo'yicha bo'linishi kerak.
- **Oqimli JSON bir martalik.** Faqat `KpiController::actionGetData`
  oqim qiladi. Har boshqa large-result kontroller avval to'liq PHP
  massivini quradi, keyin `json_encode` bir marta qiladi. Kpi qilgani
  uchun qolganlar oqim qiladi deb taxmin qilmang.
- **Saqlangan pivotlar foydalanuvchi-qamrovli.** Saqlangan-hisobot
  qatorlari `cs_*` da `user_id` bilan yashaydi. Foydalanuvchi boshqa
  foydalanuvchining saqlangan pivotlarini, agar config qatorini
  bo'lishmasa, ko'rmaydi — jamoa / rol-darajasi ulashish yo'q. RBAC
  kontrollerni darvozalaydi, individual saqlashlarni emas.
- **`allowedActions` page RBAC ni chetlab o'tadi.** Ko'pchilik
  kontrollerlar ma'lumot-feed amallarini (`getData`, `getClients`, ...)
  `$allowedActions` da ro'yxatlaydi. Bu amallar `cs_access_role` ga
  qarshi qayta tekshirilmaydi. RBAC faqat `actionIndex` ni darvozalaydi.
  Agar feed amali foydalanuvchi ko'rmasligi kerak bo'lgan ma'lumotni
  oqizib chiqarsa, RBAC uni to'xtatmaydi — filial sikli to'xtatishi kerak.
- **`setFilial` har chaqiriqda.** `Model::setFilial($prefix)` model
  jadval nomini *faqat shu model instansi uchun* qayta yozadi. Bir xil
  modelni filiallar bo'ylab `setFilial` ni qayta chaqirmasdan qayta
  ishlatish sukut bilan oldingi filial jadvaliga mo'ljallaydi.
- **Tenantga xos kontrollerlar (`Neon`, `Nmedov`).** Bular maxsus
  mijozlar sxemalariga qattiq bog'langan. Umumlashtirmang — agar uchinchi
  tenantga o'xshash hisobot kerak bo'lsa, yangi kontroller yozing.

## Shuningdek qarang

Mavjud workflow chuqur tahlillari:

- [report-sale](/docs/sd-cs/workflows/report-sale) — Sale yig'indisi
- [report-sell](/docs/sd-cs/workflows/report-sell) — Sell puli
- [report-agent](/docs/sd-cs/workflows/report-agent) — Agent yig'indisi
- [report-debt](/docs/sd-cs/workflows/report-debt) — Qarz yig'indisi
- [report-plan](/docs/sd-cs/workflows/report-plan) — Reja vs fakt
- [report-inventory](/docs/sd-cs/workflows/report-inventory) — Stok
- [report-kpi](/docs/sd-cs/workflows/report-kpi) — KPI hisoblash
- [report-photo](/docs/sd-cs/workflows/report-photo) — Foto audit
- [pivot-inventory](/docs/sd-cs/workflows/pivot-inventory) — Stok pivot

Hozircha workflow sahifasi yo'q kontrollerlar (TODO: har hisobot bo'yicha chuqur tahlil):

- `AkbController`, `AkbCategoryController`, `AnalyzeAkbController`,
  `OkbController`, `ClientDataController`, `ClassificationController`
- `BonusController`, `BonusSaleController`, `SummaryBonusController`
- `MovementController`, `StockController`, `StoreController` (o'z
  sahifa darajasi — hozir `report-inventory` ga birlashtirilgan)
- `PlanProductController`, `PlanningController`, `PlanController`
- `MaterialController`, `LicenceController`, `LogController`,
  `ShipperController`, `PurchaseController`
- `NeonController`, `NmedovController` (tenantga xos — hujjatlanmagan
  qolishi mumkin)

Bog'liq platforma hujjatlari:

- [Arxitektura](/docs/sd-cs/architecture) — ikki-baza ulanish xaritasi
- [Multi-DB](/docs/sd-cs/multi-db) — `setFilial` qanday ishlaydi
- [Hisobotlar va pivotlar](/docs/sd-cs/reports-pivots) — saqlangan-pivot sxemasi
- [sd-main `report` moduli](/docs/modules/report) — bu modulning per-tenant
  birodari
