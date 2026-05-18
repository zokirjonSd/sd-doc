---
sidebar_position: 4
title: directory · master ma'lumotlar
audience: Backend engineers, Tenant admins, Data engineers, QA
summary: HQ ga tegishli master-ma'lumot va diler-konfiguratsiya saqlovi — mahsulot katalogi, narxlash, bonuslar, chegirmalar, geografiya, diler sozlamasi va ADT mos yozuvlar ma'lumotini qamrab oluvchi 57 kontroller va 144 model.
topics: [sd-cs, directory, master-data, catalog, dealer, pricing, bonus, discount, royalty, geography, adt]
---

# `directory` moduli (sd-cs)

`directory` — sd-cs dagi eng katta modul: **57 kontroller va 144
ActiveRecord modeli**. Bu HQ ga tegishli master-ma'lumot qatlami —
har tenantning `b_demo` ombori keyinroq o'qiydigan yoki diler operatsion
tomonlariga (`d0_fN_*`) pivot va sync yo'llari orqali qaytadigan
hamma narsani head-office xodimlari konfiguratsiya qiladigan yagona joy.

Agar `dashboard`, `report` va `pivot` *o'qish* yuzalari bo'lsa,
`directory` — bu *yozish* yuzasi. U mahsulot katalogini, narx va
chegirma dvigatelini, bonus qoidalarini, diler / filial registrini,
geografiya daraxtini (mamlakat / mintaqa / hudud), tasniflash
lug'atlarini (mijoz sinfi, kanal, tur, ADT brendi / qadog'i / segmenti),
rejalarni, royalty shartnomalarini, bilim bazasini va Telegram-bot
ulanishini boshqaradi.

## Asosiy javobgarliklar

| Soha | HQ bu yerda nima qiladi | Asosiy tegiladigan jadvallar |
|------|-------------------|------------------------|
| **Mahsulot katalogi** | Mahsulot, kategoriya, guruh, brend, segment, birlik, ADT parametrlarini aniqlash | `d0_product`, `d0_product_category`, `d0_product_group`, `d0_adt_*` |
| **Diler / filial konfig** | Tenantlarni ro'yxatga olish, ularni hududlarga xaritalash, mahsulot ko'rinishini, foto kategoriyalarini, valyutani belgilash | `d0_filial`, `cs_filial_detail`, `d0_filial_product`, `d0_filial_photo_category`, `d0_filial_currency` |
| **Narxlash** | Narx turlari (sotish / xarid), prays-listlar, ustamalar, eski narxlar arxivini boshqarish | `d0_price`, `d0_price_type`, `d0_price_type_filial`, `d0_product_price_markup` |
| **Bonus / chegirma** | Promo qoidalari, istisnolar, diler ustidan yozish, qo'l chegirmalarini konfiguratsiyalash | `d0_bonus*`, `d0_skidka*`, `d0_rlp_bonus` |
| **Royalty** | Filial bo'yicha royalty shartnomalari va tranzaksiyalar daftari | `d0_royalty`, `d0_royalty_filial`, `d0_royalty_transaction` |
| **Geografiya** | Filial qamrovi uchun ishlatiladigan mamlakat / mintaqa / hudud daraxti | `cs_country`, `cs_region`, `cs_territory` |
| **Tasniflash** | Mijoz sinfi / kanali / turi / kategoriyasi, foto kategoriyalari, rad etish sabablari, inventar turlari | `d0_client_class`, `d0_client_channel`, `d0_client_type`, `d0_reject*`, `d0_inventory_*` |
| **Rejalashtirish** | Agent va mahsulot rejalari (oylik maqsadlar, KPI shablonlari) | `d0_plan*`, `d0_kpi*` |
| **Bilim va aloqa** | Bilim bazasi postlari, ilova ichidagi bildirishnomalar, Telegram-bot konfigi | `d0_knowledge_*`, `d0_notification`, `d0_telegram_bot*` |
| **Tara / qadoq** | Qaytariladigan qadoq masteri + mahsulot bog'lanishi | `d0_tara` |
| **ADT (Audit Doctor Team)** | Audit tomonidan ishlatiladigan brend / qadoq / ishlab chiqaruvchi / segment / xususiyat / so'rovnoma lug'atlari | `d0_adt_*` |

## Papka tartibi

```
protected/modules/directory/
├── DirectoryModule.php          # Imports directory.models.*, directory.components.*, pivot.models.*
├── controllers/                 # 57 controllers
│   ├── Product*.php             # 6 controllers (catalog backbone)
│   ├── Adt*.php                 # 9 controllers (audit dictionaries)
│   ├── Client*.php              # 4 controllers (client classification)
│   ├── Plan*.php                # 3 controllers (planning)
│   ├── Bonus / Skidka / Rlp     # 4 controllers (promo engine)
│   ├── Price* / Royalty / Tara  # 5 controllers (pricing & royalty)
│   ├── Country / Region / …     # 3 controllers (geography)
│   ├── Knowledge* / Notification / TelegramBot   # comms
│   ├── Inventory* / Reject* / TaskType / OrderComment / PhotoReportCategory
│   ├── Group / Currency / Shipper / Unit / TradeDirection / Closed / Dealer
│   └── ApiController.php        # JSON helper endpoint
├── forms/
│   └── FilialForm.php           # Server-side filial-edit form
└── models/                      # 144 ActiveRecord classes (grouped below)
```

Modul `pivot.models.*` ni import qiladi, chunki ko'pchilik yozish
amallari ta'sirlangan filial uchun pivot qayta qurilishini navbatga
qo'yishi kerak.

## Kontrollerlar — soha bo'yicha guruhlangan

57 kontroller sakkizta mavzu guruhiga bo'linadi. Eng amallarga
to'la 10 kontroller batafsil quyida hujjatlashtirilgan; qolganlari
quyidagi uzun jadvalda ro'yxatlangan.

### Top-10 kontroller (batafsil)

| Kontroller | Amallar | Nimaga egalik qiladi |
|------------|--------:|--------------|
| `ProductController` | 10 | Katalog muharriri. `index`, `getProduct`, `update`, `delete`, `preview`, `import` (XLSX), `uploadPhotos`, `saveUpdates`, `getAttributeLabels`. Birliklar, kategoriyalar, guruhlar, brendlar, ishlab chiqaruvchilar, qadoqlar, segmentlar, savdo yo'nalishlari, custom xususiyatlarni yuklaydi — SKU ni tavsiflash uchun kerakli har lug'at. `d0_product` + `d0_product_values` (custom atribut saqlovi) ga yozadi. |
| `DealerController` | 9 | Filial / tenant muharriri. `index`, `list`, `update`, `delete`, `open`, `updateproduct` (filial bo'yicha SKU whitelist), `updatePhotoCategory` (filial bo'yicha foto-hisobot xaritalash), `updateCurrency` (filial → valyuta bog'lanishi). Ekran `Filial` + `FilialDetail` + `Territory` + `FilialProduct` + `FilialCurrency` + `FilialPhotoCategory` ni join qiladi. |
| `SkidkaController` | 8 | Chegirma qoidasi muharriri. `index`, `getSkidka`, `availableSkidka`, `availableExcSkidka`, `updateExclude`, `updateRelation`, `update`, `delete`. `Skidka` + `SkidkaFilial` (diler qamrovi) + `SkidkaExclude` (mahsulot/mijoz opt-out) + `SkidkaRelation` (mahsulot bog'lanishlari) ni boshqaradi. |
| `BonusController` | 8 | Bonus qoidasi muharriri — buy-X-get-Y promo uchun `SkidkaController` ning ko'zgusi. `Bonus`, `BonusFilial`, `BonusExclude`, `BonusRelation`, `BonusLimit` ni boshqaradi. `availableBonus` va `availableExcBonus` amallari qoida quruvchi uchun mahsulot nomzodlari ro'yxatlarini qaytaradi. |
| `PriceTypeController` | 7 | Prays-list muharriri. `index`, `update`, `getPrices`, `setPrices`, `delete`, `getTemplate` (XLSX shablon yuklab olish), `import` (XLSX yuklash). `TYPE` maydoni orqali sell-side va purchase-side narx turlarini qo'llab-quvvatlaydi. |
| `TaraController` | 6 | Qaytariladigan qadoq masteri. `index`, `list`, `products` (bog'langan SKU), `create`, `update`, `updateProducts`. Tara — qaytariladigan qadoq tushunchasi (TODO: maxsus tushuncha sahifasi). |
| `PlanProductController` | 6 | Mahsulot darajasidagi oylik reja katakchasi. `index`, `getData`, `set`, `getProducts`, `getCategories`, `import`. |
| `NotificationController` | 6 | Ilova ichidagi bildirishnomalar. `index`, `getData`, `update`, `sendFilial` (tanlangan filiallarga tarqatish), `deleteFilial`, `delete`. |
| `InventoryController` | 6 | Jihoz inventari (mijozlardagi sovutgich / javon aktivlari). `index`, `pivotData`, `reports`, `saveReport`, `deleteReport`, `visitings`. |
| `PlanController` | 5 | Umumiy reja katakchasi (agent / kategoriya). `index`, `getData`, `set`, `preview`, `import`. |

### Top 11–15 kontroller

| Kontroller | Amallar | Nimaga egalik qiladi |
|------------|--------:|--------------|
| `RegionController` | 5 | Mintaqa CRUD + ro'yxat (geografiya). |
| `TerritoryController` | 5 | Hudud CRUD + ro'yxat. |
| `CountryController` | 5 | Mamlakat CRUD + ro'yxat. |
| `ProductCompetitorController` | 5 | Raqobatchi mahsulot lug'ati (audit tomonidan ishlatiladi). |
| `GroupController` | 5 | Mahsulot guruhlari (yuqori darajadagi katalog tuguni). |
| `AdtParamsController` | 5 | Custom ADT parametrlari (Property1 / Property2). |

### Uzun kontroller jadvali (qolganlari)

| Kontroller | Amallar | Guruh | Maqsadi |
|------------|--------:|-------|---------|
| `ProductCategoryController` | 3 | Catalog | Kategoriya CRUD |
| `ProductSubcategoryController` | 4 | Catalog | Subkategoriya CRUD |
| `ProductGroupController` | 3 | Catalog | Guruh CRUD |
| `ProductCatGroupController` | 4 | Catalog | Cat→Group ko'prik |
| `ProductPropertiesController` | 2 | Catalog | Custom atribut ta'riflari |
| `AdtBrandController` | 3 | ADT | Brend lug'ati |
| `AdtPackController` | 3 | ADT | Qadoq lug'ati |
| `AdtProducerController` | 3 | ADT | Ishlab chiqaruvchi lug'ati |
| `AdtSegmentController` | 3 | ADT | Segment lug'ati |
| `AdtPropertyController` | 3 | ADT | Xususiyat lug'ati |
| `AdtCommentController` | 3 | ADT | Audit izoh kutubxonasi |
| `AdtAuditController` | 4 | ADT | Audit shablon muharriri |
| `AdtPollController` | 4 | ADT | Audit so'rovnoma muharriri |
| `ClientCategoryController` | 3 | Client | Kategoriya lug'ati |
| `ClientChannelController` | 3 | Client | Kanal lug'ati |
| `ClientClassController` | 3 | Client | Sinf lug'ati |
| `ClientTypeController` | 3 | Client | Tur lug'ati |
| `PriceListController` | 3 | Pricing | Faqat o'qish uchun prays-list browser |
| `RoyaltyController` | 3 | Pricing | Royalty stavkalari |
| `RlpBonusController` | 3 | Promo | RLP bonus qoidalari |
| `SkidkaManualController` | 3 | Promo | Qo'l / bir martalik chegirmalar |
| `RejectController` | 3 | Ops | Rad etish sabablari |
| `RejectDefectController` | 3 | Ops | Defektga xos rad etishlar |
| `InventoryTypeController` | 3 | Ops | Inventar jihoz turlari |
| `InventoryGroupController` | 2 | Ops | Inventar jihoz guruhlari |
| `TaskTypeController` | 3 | Ops | Vazifa turlari (KPI / agent vazifalari uchun) |
| `KpiTaskTemplateGroupController` | 3 | Ops | KPI shablon guruhlanishi |
| `KnowledgePostController` | 4 | Comms | KB maqolalari |
| `KnowledgeCategoryController` | 3 | Comms | KB kategoriyalari |
| `TelegramBotController` | 3 | Comms | Telegram-bot konfigi |
| `PhotoReportCategoryController` | 3 | Ops | Foto-hisobot kategoriyalari |
| `OrderCommentController` | 3 | Ops | Buyurtma darajasidagi izoh shablonlari |
| `PlanAgentController` | 3 | Planning | Agent darajasidagi reja katakchasi |
| `CurrencyController` | 3 | Geo | Valyuta masteri |
| `UnitController` | 3 | Catalog | O'lchov birligi masteri |
| `TradeDirectionController` | 3 | Catalog | Savdo yo'nalishi lug'ati |
| `ShipperController` | 3 | Catalog | Tashuvchi / shipper masteri |
| `ClosedController` | 4 | Ops | Davr yopilishi konfigi (period close) |
| `ApiController` | 2 | Misc | Inline AJAX tomonidan ishlatiladigan JSON helper |

## Modellar — tushuncha bo'yicha guruhlangan

144 model klassi taxminan 12 tushuncha guruhiga bo'linadi. Quyidagi
har guruh sarlavhali shaxslarni ro'yxatlaydi; qolganlari xuddi shu
shaklda.

| Guruh | Soni | Asosiy shaxslar | Nima saqlaydi |
|-------|------:|--------------|----------------|
| **Mahsulot masteri** | ~22 | `Product`, `ProductCategory`, `ProductSubcategory`, `ProductGroup`, `ProductCatGroup`, `ProductCompetitor`, `ProductUnit`, `ProductValues`, `ProductCaseType`, `ProductPriceMarkup`, `Properties`, `Units`, `Tara` | Asosiy SKU jadvali plyus uning lug'at fan-out va custom-atribut saqlovi |
| **ADT (audit) ma'lumotnomasi** | ~16 | `AdtBrand`, `AdtPack`, `AdtProducer`, `AdtSegment`, `AdtProperty`, `AdtProperty1`, `AdtProperty2`, `AdtPoll`, `AdtPollQuestion`, `AdtPollVariant`, `AdtPollResultData`, `AdtAudit`, `AdtAuditBindProducts`, `AdtComment`, `AdtParams` | Har audit workflow tomonidan ishlatiladigan ma'lumotnoma |
| **Diler / filial** | ~12 | `Filial`, `FilialDetail`, `FilialCurrency`, `FilialGroup`, `FilialOrder`, `FilialPhotoCategory`, `FilialProduct`, `Diler`, `UserDiler`, `UserFilial`, `ParentPhotoReport`, `WorkingDays` | Tenant registri + tenant bo'yicha konfig (SKU whitelist, foto kategoriyalari, valyuta, ishchi kalendar) |
| **Geografiya** | ~4 | `Country`, `Region`, `Territory`, `City` | Mamlakat→mintaqa→hudud→shahar daraxti |
| **Narxlash** | ~8 | `Price`, `PriceType`, `PriceTypeFilial`, `OldPrice`, `OldPriceType`, `ProductPriceMarkup`, `Currency`, `Exchange`, `ExchangeDetail`, `FilialCurrency` | Sell + purchase narx turlari, arxivlangan narxlar, FX |
| **Bonus / chegirma** | ~14 | `Bonus`, `BonusExclude`, `BonusFilial`, `BonusLimit`, `BonusOrder`, `BonusOrderDetail`, `BonusRelation`, `Skidka`, `SkidkaBudget`, `SkidkaExclude`, `SkidkaFilial`, `SkidkaManual`, `SkidkaManualFilial`, `SkidkaOrder`, `SkidkaRelation`, `RlpBonus` | To'liq promo dvigatel (qoida, qamrov, istisnolar, qo'llanilish tarixi) |
| **Royalty** | ~3 | `Royalty`, `RoyaltyFilial`, `RoyaltyTransaction` | Filial bo'yicha royalty shartnomalar + daftar |
| **Mijoz tasnifi** | ~9 | `Client`, `ClientCategory`, `ClientChannel`, `ClientClass`, `ClientType`, `ClientFinans`, `ClientTransaction`, `CreatedStores`, `SalesCategory` | Field-force ilovalari mijozlarni teglaydigan tasnif lug'atlari |
| **Inventar (jihoz)** | ~6 | `Inventory`, `InventoryCheck`, `InventoryCheckPhoto`, `InventoryGroup`, `InventoryHistory`, `InventoryType`, `PhotoInventory` | Aktiv registri (mijozlardagi sovutgich / javonlar) va audit tarixi |
| **Rejalashtirish va KPI** | ~7 | `Plan`, `PlanCategory`, `PlanProduct`, `Planning`, `Kpi`, `KpiTask`, `KpiTaskTemplate`, `KpiTaskTemplateGroup`, `TaskType` | Reja katakchalari, KPI shablonlari |
| **Stok va savdo ops** | ~16 | `Order`, `OrderDetail`, `OrderDetailHistory`, `OrderComment`, `OrderDefect`, `OrderDefectDetail`, `OrderReplace`, `OrderReplaceDetail`, `Store`, `StoreCorrector`, `StoreDetail`, `StoreLog`, `StoreReserve`, `Purchase`, `PurchaseDetail`, `PurchaseRefund`, `PurchaseRefundDetail`, `Consumption`, `ConsumptionChild`, `ConsumptionParent`, `Excretion`, `WarehouseDetail`, `Lot`, `LotDistribution`, `Reject`, `RejectClient`, `RejectDefect` | Directory ekranlari SKU → stok / buyurtmalar / rad etishlarga cross-reference qila olishi uchun model sifatida ko'rsatilgan operatsion jadvallar |
| **Comms va misc** | ~10 | `Notification`, `KnowledgePost`, `KnowledgeCategory`, `KnowledgeBind`, `KnowledgeBindDealer`, `TelegramBot`, `TelegramBotConfig`, `TelegramBotUser`, `TelegramGroup`, `Shipper`, `ShipperTransaction`, `Cashbox`, `PaymentDeliver`, `Group`, `Closed`, `TradeDirection`, `TaskType`, `Visit`, `Visiting`, `PhotoReport`, `Agent`, `Supervayzer`, `Properties` | Bildirishnomalar, KB, Telegram, plyus directory ekranlarida qayta ishlatiladigan ops modellariga aliaslar |

> Yig'indi 144 dan biroz ko'p, chunki bir nechta model ikki guruhga
> tegishli (masalan, `Properties` — ham katalog, ham custom atribut;
> `Currency` — geo + narxlash). Yuqoridagi guruh sanovlari — bu
> qolgan hujjatlarda ishlatiladigan kanonik tayinlash.

## Diqqatga sazovor jarayonlar

### Yangi diler (filial) sozlash

```mermaid
sequenceDiagram
  autonumber
  participant A as HQ admin
  participant DC as DealerController
  participant F as Filial / FilialDetail
  participant FP as FilialProduct
  participant FC as FilialCurrency
  participant FPC as FilialPhotoCategory
  participant PIV as pivot rebuild queue

  A->>DC: POST /directory/dealer/update
  DC->>F: insert Filial (prefix=fN) + FilialDetail (territory_id)
  Note over F: Cross-DB link: filial_id is written into both<br/>b_demo.d0_filial and cs_filial_detail
  A->>DC: POST /directory/dealer/updateproduct
  DC->>FP: replace FilialProduct rows for this filial
  A->>DC: POST /directory/dealer/updateCurrency
  DC->>FC: upsert FilialCurrency
  A->>DC: POST /directory/dealer/updatePhotoCategory
  DC->>FPC: replace FilialPhotoCategory rows
  DC->>PIV: enqueue pivot rebuild for new fN
  DC-->>A: 200 ok
```

Yangi filial `cs_user_filial` yangilangan har HQ foydalanuvchisi uchun
`getOwnFilials()` da darhol ko'rinadi, va filial bo'yicha jadval
prefiksini qayta yozish (`setFilial('fN')`) sxema klon ishi `d0_fN_*`
jadvallarini provijinlashni tugatishi bilan ishlay boshlaydi (`directory`
tashqarisida boshqariladi).

### HQ da mahsulot katalogini boshqarish

```mermaid
flowchart TD
  A[HQ user opens<br/>/directory/product/index] --> B[ProductController::actionIndex<br/>loads ~10 dictionaries]
  B --> C{Action?}
  C -->|edit row| D[POST /directory/product/update<br/>Product::save]
  C -->|XLSX import| E[POST /directory/product/import<br/>PhpSpreadsheet → batched insert]
  C -->|attribute change| F[POST /directory/product/saveUpdates<br/>ProductValues upsert]
  C -->|upload photo| G[POST /directory/product/uploadPhotos<br/>filesystem + Product::PHOTO]
  D --> H[d0_product]
  E --> H
  F --> I[d0_product_values]
  G --> H
  H --> J[Sync fanout: pivot rebuild +<br/>downstream d0_fN_product_filial views]

  class A,B,C,D,E,F,G action
  class H,I success
  class J approval
  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success  fill:#dcfce7,stroke:#166534,color:#000
  classDef approval fill:#fef3c7,stroke:#92400e,color:#000
```

Katalog **diler-global** (filial prefiksi ichida emas, `b_demo.d0_product`
da yashaydi). Filial bo'yicha qamrov `FilialProduct` orqali sodir
bo'ladi — bu jadval har filial qaysi SKU larni sotishini tanlaydi.

## Modullararo aloqalar

| Yo'nalish | Nima oqadi | Qayerga tushadi |
|-----------|------------|----------------|
| **directory → pivot** | Har katalog / narx / bonus yozuvi `pivot.models.*` orqali (`DirectoryModule::init` da import qilingan) ta'sirlangan filial uchun pivot qayta qurilishini triger qiladi. | `cs3_demo` da `pivot_config` qatorlari, `b_demo` da materializatsiyalangan kublar |
| **directory → report** | Hisobotlar shu masterlarni (`d0_product`, `d0_price`, `d0_filial`) filial-qamrovli jadvallar orqali join qilib o'qiydi. To'g'ridan-to'g'ri chaqiriq yo'q — umumiy sxema. | `b_demo.d0_*` (`report` dan faqat o'qish) |
| **directory → api / api3** | Mobil mijozlar SKU / narx / diler ma'lumotini ommaviy API orqali oladi; `directory` kontrollerlari — kanonik yozuv yo'li. | Bir xil diler-global jadvallar |
| **directory ← sd-main** | sd-main `DealerConnection` orqali `b_demo.d0_fN_*` ga operatsion ma'lumotni yozadi; ba'zi directory ekranlari (masalan, `InventoryController::pivotData`) bu jadvallarni qayta o'qiydi. | `setFilial('fN')` orqali aro o'qish |
| **directory ↔ cs (control)** | `Country / Region / Territory` va `FilialDetail` `cs3_demo` da yashaydi; qolgan hammasi `b_demo` da. Bo'linish `db` vs `dealer` Yii ulanishlari orqali majburlanadi. | `cs_*` vs `d0_*` |

Ulanish mexanikasi uchun [Arxitektura (verified)](../architecture.md)
ga va aro baza bog'lanishi uchun [sd-main integratsiyasi](../sd-main-integration.md)
ga qarang.

## Tuzoqlar

| # | Tuzoq |
|---|--------|
| 1 | **Ikki katta kichik dvigatel o'xshash ko'rinadi, lekin u emas.** `Bonus*` (buy-X-get-Y) va `Skidka*` (foiz / summa chegirmalar) bir xil kontroller tartibini bo'lishadi — `index`, `getXxx`, `availableXxx`, `availableExcXxx`, `updateRelation`, `updateExclude`, `update`, `delete` — lekin butunlay boshqa jadvallarga yozadi. Kodni patch qilishdan oldin ekran qaysi dvigatelni tahrir qilayotganini doim tasdiqlang. |
| 2 | **Legacy dublikatlari.** `OldPrice` / `OldPriceType` `Price` / `PriceType` ni soyalaydi — ular o'tish oldidagi narx arxivini saqlaydi va yangi kod tomonidan yozilmasligi kerak. Xuddi shu naqsh: `Diler` (legacy yozilish) vs `Filial` — `Diler` faqat eski hisobot JOIN lari uchun omon qoladi. |
| 3 | **`ProductValues` — bu keng-ustun saqlov.** Custom atributlar `Product` da ustunlar emas; ular `MODEL_ID + PROPERTY_ID` bo'yicha kalitlangan `d0_product_values` da qatorlar. Atributlar bilan mahsulotni ro'yxatlash uchun `Product` + `ProductValues` + `Properties` ni join qiling. `Properties` ni o'tkazib yuborish atribut nomini yo'qotadi. |
| 4 | **`FilialProduct` — bu filial bo'yicha SKU whitelist.** `d0_product` dagi SKU shu filial uchun `FilialProduct` qatori bo'lmaguncha filialga ko'rinmaydi. Bu qadamni unutgan katalog importi mobil ilovada sokin-bo'sh mahsulot ro'yxatlarini hosil qiladi. |
| 5 | **Geografiya — `cs3_demo` dagi yagona qism.** `Country / Region / Territory` `Yii::app()->db` (control DB) ni ishlatadi; bu sahifadagi har boshqa model `Yii::app()->dealer` (warehouse DB) ni ishlatadi. Ularni bir JOIN da aralashtirib bo'lmaydi — ikkala tomonni oling va PHP da birlashtiring. |
| 6 | **ADT xususiyat fan-out.** ADT da uchta xususiyat jadvali bor — `AdtProperty`, `AdtProperty1`, `AdtProperty2` — audit shablonlari uchun uch darajali taksonomiya sifatida ishlatiladi. Raqamli nomlar versiya qo'shimchalari emas. |
| 7 | **Modellar `directory.models` da yashaydi, lekin hamma joyda qayta ishlatiladi.** `Order`, `OrderDetail`, `Store`, `Visit`, `Agent`, `Supervayzer`, `Client`, `Cashbox` — hammasi directory ekranlari operatsion ma'lumotni o'qiy olishi uchun shu yerga import qilinadi. Ular bu modulga tegishli emas — operatsion yozuvlar sd-main / api3 / agent oqimlari orqali boradi. |
| 8 | **57 kontroller, 1 modul — RBAC har amal bo'yicha.** Modul darajasidagi RBAC darvozasi yo'q. Har amal o'zining `Yii::app()->user->checkAccess('operation.directory.…')` ni qiladi (yoki ommaviy AJAX uchun `allowedActions` ga tayanadi). Aniq tekshiruvsiz yangi amal qo'shish uni har bir login qilgan HQ foydalanuvchisiga ochadi. |
| 9 | **`DirectoryModule` `pivot.models.*` ni import qiladi.** Katalog va narx yozuvlari pivot qayta qurilishlarini navbatga qo'yishi kutiladi. Agar siz model voqealarini chetlab o'tsangiz (xom SQL `INSERT`), pivot fan-out ni ham chetlab o'tasiz — quyi kublar eskirib qoladi. |
| 10 | **`Closed` davr yopilishini boshqaradi.** `ClosedController` boshqa modullar (buyurtmalar, stok) tahrirga ruxsat berishdan oldin tekshiradigan lock-qatorlarni yozadi. Unga oddiy CRUD ekran sifatida emas, faqat yozish "uzgich" sifatida munosabatda bo'ling. |

## Bog'liq sahifalar

- [sd-cs Arxitekturasi (verified)](../architecture.md) — ikki-baza tartibi, `setFilial()` mexanikasi
- [Ma'lumot sxemalari](../data-schemes.md) — `d0_*` / `cs_*` sxemalari to'liq
- [sd-main integratsiyasi](../sd-main-integration.md) — operatsion yozuvlar bu yerga qanday tushadi
- [Defect vs reject holatlari](../../concepts/defect-vs-reject.md)
- [Davr yopilishi mexanikasi](../../concepts/period-close.md)
