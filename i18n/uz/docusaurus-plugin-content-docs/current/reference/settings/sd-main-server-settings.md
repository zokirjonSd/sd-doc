---
sidebar_position: 2
title: sd-main · server sozlamalari
audience: Backend muhandislari, DevOps, qoʻllab-quvvatlash, integratsiya hamkorlari
summary: sd-main’dagi maʼlumotnoma jadvallaridan tashqari har bir runtime "rychag"ning toʻliq katalogi — `ServerSettings` reader API, dinamik `params.json`, statik `params.php`, yuqori darajadagi `main.php` override’lari va konfiguratsiya kabi ishlovchi qattiq kodlangan konstantalar kichik toʻplami.
topics: [sd-main, settings, server-settings, params, params-json, feature-flags, toggles, configuration, runtime, ServerSettings]
---

# sd-main · server sozlamalari

Bu — `sd-main`’dagi maʼlumotnoma jadvali qatori **boʻlmagan** har bir runtime "rychag"ning muhandislik darajasidagi katalogi. Agar siz "tashrif masofasini / pul yaxlitlashni / debt-on-order-create xulqini qayerda oʻzgartiraman" deb kelgan boʻlsangiz — bu shu sahifa.

Per-tenant maʼlumotnoma uchun (narx turlari, kanallar, bonus qoidalari) [sd-main · tenant konfiguratsiyasi](./sd-main-tenant-settings.md)’ga qarang. Operator UI flow uchun [Sozlamalar moduli](/docs/modules/settings)’ga qarang.

## 1. sd-main konfig qatlamlari qanday ishlaydi

sd-main boot’da yagona tekis `Yii::app()->params[...]` massivini hal qiladi. Bu massiv — ortib boruvchi ustuvorlik tartibida toʻrtta qatlamning birlashmasi:

```mermaid
flowchart LR
  A[main_static.php<br/>shared scaffold] --> M[array_replace_recursive]
  B[main.php<br/>tenant overrides] --> M
  C[params.php<br/>static defaults + secrets] --> P[CMap::mergeArray]
  D[params.json<br/>dynamic UI-editable] --> P
  P --> M
  M --> R[Yii::app()-&gt;params]
```

Qatlam 1 — **`protected/config/main_static.php`** — Yii scaffolding: modullar, komponentlar (db, redis, session, authManager, urlManager, log), `onBeginRequest` til marshrutizatori. Har tenant’da bir xil. Faqat relizda tahrir qiling.

Qatlam 2 — **`protected/config/main.php`** — `name`, `timeZone`, db kredlari va `params` submassiv uchun per-tenant override’lar. `team`, `vsAvailableStatus`, `excelFormat`, demo `simulate_host` bloki kabi narsalarni oʻz ichiga oladi.

Qatlam 3 — **`protected/config/params.php`** — statik PHP-massivli params: timezone boʻyicha `phone_numbers`, `billing` va `param_user` HTTP-basic kredlari, `kaspi_kz_ip_address`, `trusted_proxies`. Muhandislar tomonidan tahrirlanadi, ops emas.

Qatlam 4 — **`protected/config/params.json`** — dinamik, `/settings/view/general`’dan runtime’da tahrirlanadi. Bu **Settings → General params** UI yozadigan fayl. Bu fayldagi har qanday narsa kesishuvchi kalitlar uchun `main.php`’dan ustun keladi.

Bundan tashqari **`upload/status_config.txt`** ham bor — `protected/` ostida boʻlmagan qoʻshni JSON fayl, buyurtma sub-statuslari taʼriflarini saqlaydi, `ServerSettings::substatuses()` tomonidan oʻqiladi. Xuddi shu tarzda **`upload/isContragent.txt`** — `INFORMATION_SCHEMA.TABLES`’ning birinchi probidan keyin `ServerSettings::isContragent()` tomonidan ishlatiladigan bir qatorli boolean kesh.

Va nihoyat — bir nechta **class konstantalari** (`Visit::MIN_GPS_DISTANCE`, API sahifa hajmi cheklovlari, traceIQ timeoutlari, FilialComponent kesh TTL’i) konfiguratsiya kabi ishlaydi, lekin runtime’da oʻzgartirib boʻlmaydi; ularni relizda kodda oʻzgartirasiz.

Shuningdek tenant-overlay fayli bor, **`protected/config/main_local.php`** — gitignored, `array_replace_recursive` bilan oxirgi yuklanadi. Bu yerda tenant deploy db kredlari, `name`, `timeZone` va boshqa har qanday 2-qatlam kalitini repo’dagi `main.php`’ga tegmasdan override qiladi. Agar docker-compose oʻrnatishi `main.php`’dagi tahrirlaringizni "eʼtiborsiz qoldirsa", `main_local.php` ularni soyalanmayotganini tekshiring.

```mermaid
flowchart TD
  Code[PHP code] -->|reads| SS[ServerSettings::xMethod()]
  SS -->|isset?| YP[Yii::app()-&gt;params key]
  YP -->|merged from| PJ[params.json dynamic]
  YP -->|merged from| PP[params.php static]
  YP -->|merged from| MP[main.php params block]
  SS -.->|file_get_contents| FS[upload/status_config.txt<br/>upload/isContragent.txt]
  SS -.->|reflection| CACHE[static prop cache<br/>per-request]
```

Keshlash: aksariyat `ServerSettings::xxx()` metodlari soʻrov yashash davrida private static propertyga memoizatsiya qiladi. Substatus keshi — chaqiruvchilar tomonidan tozalanadigan yagona — `ParamStoreService::saveSubstatuses` `status_config.txt` qayta yozilgandan keyin `ServerSettings::$_substatuses`ni null qilish uchun `ReflectionClass`’ni ishlatadi.

## 2. `ServerSettings` reader katalogi

`protected/models/ServerSettings.php`’dagi har bir public static metod. Haqiqat manbai shu yoʻlda yashaydi; metod tanasi — spetsifikatsiya. Metodlar alifbo tartibida.

"Reads from" ustunidagi belgilash:
- `params['key']` `Yii::app()->params['key']`ni anglatadi
- Fayl yoʻllari webroot’ga nisbatan

| Metod | Reads from | Default | Scope | Nimani boshqaradi | Asosiy isteʼmolchilar |
|-------|-----------|---------|-------|-------------------|----------------------|
| `allowDisablingStockCheck` | `params['allowDisablingStockCheck']` (boolean, qatʼiy `=== true`) | `false` | tenant | Buyurtma sahifalari "stock bormi?" tekshiruvini chetlab oʻtishi mumkinmi | Order create flow, vansell stock checks |
| `allowManualPriceForAgent` | `params['allowManualPriceForAgent']` (boolval) | `false` | tenant | Agent roli mobil ilovasi qoʻlda narx turlarini kirita oladi | api3, api4 order creation |
| `allowManualPriceForVansell` | `params['appAllowPriceTypes']` (boolval) | `false` | tenant | Vansell roli mobil ilovasi yoʻlda narx turlarini almashtira oladi | api4 vansell actions |
| `appConfig` | `params['appConfig']` | `true` | tenant | Mobile config endpoint’ga ochib beriladigan master bayroq; falsy app-side feature flaglarni oʻchiradi | `api3/AppConfigController` family |
| `countryCode` | `params['formalCurrency']`’dan olingan | `'UZ'` | tenant | Formal valyutani ISO mamlakatga (`сум`→UZ, `тенге`→KZ, `сом`→KG) yuridik shakllar, fakturalar, ESF uchun xaritalaydi | EsfService, factura generators, SMS templates |
| `enableDeleteConsumptionOfClientTransaction` | `params['enableDeleteConsumptionOfClientTransaction']` (boolval) | `false` | tenant | Mijoz tranzaksiyasining orqa tomoni boʻlgan `consumption` toʻlov qatorini oʻchirishga ruxsat berish | clients/FinansController |
| `enableDeleteConsumptionOfShipperPayment` | `params['enableDeleteConsumptionOfShipperPayment']` (boolval) | `false` | tenant | Shipper tomonidagi toʻlovga biriktirilgan `consumption` toʻlov qatorini oʻchirishga ruxsat berish | finans payment deletion |
| `enableInventoryDeletion` | `params['enableInventoryDeletion']` (=== true) | `false` | tenant | Inventory hujjatlarini oʻchirish mumkin (bekor qilish emas) | inventory module |
| `enableLotManagement` | `params['enableLotManagement']` (=== true) | `false` | tenant | Order, Purchase, Exchange, StoreCorrector, defects, refunds’da lot/seriya/expiry kuzatuvi — 12+ modelda ustunlar toʻplami va join mantigʻini almashtiradi | Order.php, Purchase.php, OrderDetail.php, OrderDefectDetail.php, Exchange.php, StoreCorrector.php (47 call sites) |
| `enableOnWebExpeditorDefectStore` | `params['enableOnWebExpeditorDefectStore']` (boolval) | `false` | tenant | Webda "expeditor defect store" UI’sini koʻrsatish (odatda faqat mobil) | web defect handling |
| `enableVisitOrdering` | `params['enableVisitOrdering']` (boolval) | `false` | tenant | Buyurtma kiritish tashrif ichida majburiy (ad-hoc emas) | api4 CreateOrderAction |
| `enableWriteExpToTransaction` | `params['enableWriteExpToTransaction']` (=== true) | `false` | tenant | Shipper/expeditor hisob-kitobni yopganda, expeditor tomonidagi summani alohida ClientTransaction qatoriga yozish | shipper finance flow |
| `forKamilka` | `params['forKamilka']` | `false` | tenant | Vendorga xos xulq bayrogʻi (legacy mijoz "Kamilka") — bir nechta hisobot formatlash filiallarini himoyalaydi | Telegram report, custom reports |
| `hasAccessToDeleteOrders` | `params['enableDeleteOrders']` (=== true) | `false` | tenant | Operator buyurtmalarni oʻchirishi mumkin (bekor qilishdan tashqari) | orders module |
| `hasAccessToDeletePurchase` | `params['enableDeletePurchase']` (=== true) | parametrni toʻgʻridan-toʻgʻri oʻqiydi, falsy’ga fallback | tenant | Operator purchase hujjatlarini oʻchirishi mumkin | purchase module |
| `hasNotAccessToEditPurchase` | `params['disableEditPurchase']` (=== true) | parametrni toʻgʻridan-toʻgʻri oʻqiydi | tenant | Teskari nomlangan guard — true boʻlganda purchase tahrirlash formalari read-only | purchase module |
| `integration($type)` | `params['integration-' + type]` (=== true) | `false` | tenant | Generic per-integration bayroq. `integration('idokon')`, `integration('1c')` va h.k. sifatida ishlatiladi | order detail page, integration UI |
| `isBonusEvaluationEnabled` | `params['enableBonusEvaluation']` (=== true) | `false` | tenant | Buyurtma saqlashda bonus-evaluation engine’ni ishga tushirish | bonus module |
| `isContragent` | `upload/isContragent.txt` fayl bayrogʻi, `INFORMATION_SCHEMA.TABLES`’ni `contragent` jadvali uchun probtirib va faylni yozadigan auto-detect fallback bilan | auto-detected, na fayl, na jadval boʻlsa `false` | tenant | Counterparty-style buxgalteriya modeli — har bir mijozda balansga ega bosh contragent bor. Butun finans + tranzaksiya codepath’ni almashtiradi. **464 call sites** — codebase’dagi eng katta natijaga ega yagona bayroq | ClientTransaction.php, Client.php, Order.php, ClientFinans.php, OnlineOrder.php, Cache.php |
| `isDemo` | `params['isDemo']` (=== true) | `false` | tenant | Demo-tenant guards (real SMS, billing, integratsiyalarni bostirish) | top of various controllers |
| `isMarkupPerProductEnabled` | `params['enableMarkupPerProduct']` (=== true) | `false` | tenant | Menyuda "markup per product" hisobotini koʻrsatish va uning maʼlumotini hisoblash | report module, SideMenu2 |
| `liteVersion` | `params['liteVersion']` (=== true) | `false` | tenant | Low-tier tenantlar uchun ilgʻor menyu yozuvlari / hisobotlarini yashirish | SideMenu2 |
| `maxDaysBetweenDateAndDateLoad` | `params['limitDayChangeDateload']` (intval, 0’dan katta boʻlishi kerak) | `21` | tenant | Buyurtma `date_load`’i `date`’dan farqlanishi mumkin boʻlgan maksimal kunlar. Formalar bu oynadan tashqaridagi oʻzgarishlarni rad etadi | order date pickers |
| `maxSecondsBetweenDateAndDateLoad` | hosila: `maxDaysBetweenDateAndDateLoad() * 86400` | derived | tenant | API soʻrov validatsiyasi uchun soniyalarda bir xil guard | api3/api4 order create/update |
| `rateAndFirm` | `params['rateAndFirm']` (=== true) | `false` | tenant | Finans sahifalarida "rate va firm" (exchange-rate + legal-entity) selektorlarni render qilish | clients/finans views (21 sites) |
| `receptionByOrder` | `params['receptionByOrder']` | `false` | tenant | Reception hujjati erkin shakl emas, buyurtmaga havola qilish orqali quriladi | warehouse reception |
| `roundingDecimalsMoney($default = 2)` | `params['roundingDecimalsMoney']`, fallback `params['numberFormat']` | `2` | tenant | `Formatter::asMoney()`, `Formatter::asMoneyDown()`, har bir pul chiqarishida ishlatiladigan kasr xonalari | Formatter.php (88 sites hisobotlar, buyurtmalar, finans boʻylab) |
| `roundingDecimalsQuantity` | `params['roundingDecimalsQuantity']`, fallback `params['numberFormat']` | `2` | tenant | Miqdor uchun kasr xonalari (`Formatter::asNumber`) | Formatter, order/purchase detail views (38 sites) |
| `roundingDecimalsVolume` | `params['roundingDecimalsVolume']`, fallback `params['numberFormat']` | `2` | tenant | Hajm/ogʻirlik uchun kasr xonalari | Formatter, report exports (22 sites) |
| `scheduledReporterBySvr` | `params['scheduledReporterBySvr']` | `false` | tenant | Telegram reporter per-agent emas, supervisor darajasida ishlaydi. Telegram digestlarini kim olishini oʻzgartiradi | TelegramReport.php (25 sites) |
| `setAutoDateLoad` | `params['setAutoDateLoad']` (numeric yoki legacy boolean true → 0) | `null` (= "auto-set qilma") | tenant | Yangi buyurtmaning `date_load`’ini ishga tushirishda joriy sanaga qoʻshiladigan kunlar soni. `0`=bugun, `1`=ertaga, `null`=hech narsa qilma | order create forms, api4 create actions |
| `setEnableLotManagement($enabled)` | faqat setter — static keshga yozadi | — | request | `params.json`’ga tegmasdan joriy soʻrov uchun lot-management bayrogʻini majburlash uchun Test/CLI yordamchisi | unit-test helpers, batch jobs |
| `setLimitDublicateClients` | `params['setLimitDublicateClients']` | `null` | tenant | Import batchda ruxsat etilgan dublikat-mijoz mosliklari maksimal — null limiterni oʻchiradi | client import |
| `stateSave` | `params['stateSave']` (=== true) | `false` | tenant | Foydalanuvchi sessiyasida DataGrid/sort/filter holatini saqlash — orders/clients gridlarida ishlatiladi (28 sites) | views/widgets across modules |
| `stockModel` | `params['stockModel']` (`'FEFO'` yoki `'FIFO'` boʻlishi kerak) | `'FEFO'` | tenant | Stock chiqarish tartibi — First-Expiry-First-Out vs. First-In-First-Out. Lot-pick mantigʻini boshqaradi | stock allocation, vansell loading |
| `substatuses` | `upload/status_config.txt` (JSON) | `[]` | tenant | Asosiy status (1..5) va substatus id (`status * 10 + n`) boʻyicha kalitlangan custom sub-status yorliqlari | order list, order detail, mobile API substatus picker |
| `updatePaymentDeliver` | `params['updatePaymentDeliver']` (=== true) | `false` | tenant | Shipper marshrutni yopganda, deliver-side toʻlov qatorlarini qayta yaratish (qayta yozish) | clients/finans payment_deliver.php |
| `useLocalCode1C` | `params['useLocalCode1C']` (=== true) | `false` | tenant | 1C bilan sinxronlashda obyektlarni 1C kodi emas, `local_code` boʻyicha kalitlash | sync module |
| `visitDistance` | `params['visitDistance']` (intval, `>50` va `<=250` boʻlishi kerak) | `50` | tenant | GPS pin tick uchun tashrif "on-site" hisoblanadigan radius (metrlar). Eslatma: amalga oshirish `<=50` qiymatlarni rad etadi, shuning uchun samarali pol 51 | dashboard supervayzer, GPS reports |

Formatter eng yuqori leverage isteʼmolchi — `roundingDecimalsMoney`’ni 0’dan 2’ga oʻtkazish har bir hisobot, har bir Excel eksport va har bir mobil API payloadda har bir bosilgan narxni butun tenant boʻylab oʻzgartiradi.

### Eng faol isteʼmolchilar, chaqiruv chastotasi boʻyicha

`protected/` boʻyicha `ServerSettings::<method>` grep’i taxminan shu taqsimotni qaytaradi. Roʻyxat shakli oʻzi foydali — qaysi bayroqlarni eng ehtiyotkorlik bilan testlashni kerakligini aytadi.

| Metod | Chaqiruv joylari (taxminan) | Izoh |
|-------|----------------------------|------|
| `isContragent` | 464 | Eng tarqalgan bayroq — client, order, online-order, transaction, finance, cache qatlamlariga tegadi |
| `roundingDecimalsMoney` | 88 | Hisobotlar, eksportlar, pul-chop etish formatlovchilari |
| `enableLotManagement` | 47 | Har bir detail modelni (Order, Purchase, Exchange, Defect, Refund, Replace, StoreCorrector) tarmoqlaydi |
| `roundingDecimalsQuantity` | 38 | Miqdor chiqarish |
| `countryCode` | 33 | Yuridik shakllar (faktura, ESF), SMS shablonlari |
| `stateSave` | 28 | orders/clients/finans/reports boʻylab grid holatini saqlash |
| `scheduledReporterBySvr` | 25 | Telegram digest marshrutlashi |
| `roundingDecimalsVolume` | 22 | Hajm chiqarish |
| `rateAndFirm` | 21 | Finans sahifalari — rate/firm tanlovchi |
| `setAutoDateLoad` | 7 | Order create flow |
| `maxDaysBetweenDateAndDateLoad` | 6 | Buyurtma sanasi validatsiyasi |
| `stockModel` | 5 | Stock-pick mantigʻi |
| `hasAccessToDeleteOrders` | 4 | Delete tugma guardlari |
| `enableInventoryDeletion` | 4 | Inventory delete guardlari |
| `enableDeleteConsumptionOfClientTransaction` | 3 | Finans toʻlov oʻchirish |
| `updatePaymentDeliver` | 3 | Shipper closeout |
| Boshqalari | har biri 1–2 | Niche xususiyatlar (forKamilka, liteVersion, isDemo va h.k.) |

## 3. `params.json` — dinamik, UI’da tahrirlanadigan params

Haqiqat manbai: `protected/modules/settings/components/ParamStoreService.php::DEFAULT_PARAMS`. Sozlamalar sahifasi forma render qilish uchun bu massivni oʻqiydi; saqlashda foydalanuvchi tanlovlarini `protected/config/params.json`’ga yozadi.

| Kalit | Tur | Default | Nimani boshqaradi | Kim tahrir qiladi | Risk |
|-------|-----|---------|-------------------|-------------------|------|
| `team` | integer (1..10) | `3` | Tashrifga biriktirilishi mumkin boʻlgan agentlar | Settings admin | low |
| `roundingDecimalsMoney` | integer (0..6) | `2` | Pul chiqarishlarida kasr xonalari (Formatter) | Settings admin | **high** — har bir narx koʻrsatuvchi chiqarishga tegadi |
| `roundingDecimalsQuantity` | integer (0..6) | `2` | Miqdor chiqarishlarida kasr xonalari | Settings admin | medium |
| `roundingDecimalsVolume` | integer (0..6) | `2` | Hajm/ogʻirlik chiqarishlarida kasr xonalari | Settings admin | medium |
| `startFinans` | datetime (`Y-m-d H:i:s`) | unset | Moliya faqat shu sanadan boshlab hisoblanadi. P&L, balanslar, qarzlar uchun qattiq pol sifatida ishlatiladi | Backend engineer | **high** — uni siljitish barcha tarixiy jamilarni oʻzgartiradi |
| `formalCurrency` | string | `сум` | Formalarda va hisobotlarda koʻrsatilgan ramziy valyuta nomi; shuningdek `ServerSettings::countryCode()`’ni boshqaradi | Settings admin | medium — country code fakturalarni boshqaradi |
| `disableOrderListV1` | boolean | `true` | Legacy order list v1’ni menyudan yashirish | Settings admin | low |
| `enableMarkupPerProduct` | boolean | `true` | Menyuda "markup per product" hisobotini koʻrsatish | Settings admin | low |
| `dailyKPI` | boolean | `true` | Menyuda daily KPI’ni koʻrsatish | Settings admin | low |
| `enableDeleteOrders` | boolean | `true` | Operatorlar buyurtmalarni oʻchirishi mumkin | Settings admin | medium — qaytarib boʻlmaydigan oʻchirishlar |
| `enableDeletePurchase` | boolean | `true` | Operatorlar xaridlarni oʻchirishi mumkin | Settings admin | medium |
| `visitDistance` | integer (50..250) | `50` | Tashrif GPS-tick masofa chegarasi (metrlar). Reader `<= 50`’ni rad etadi, shuning uchun samarali pol 51 | Settings admin | low |
| `vsAvailableStatus` | selection (`1..4`) | `'3'` | Vansell mobil stock qaysi buyurtma statusida koʻrinadi (`1`=new, `2`=to-ship, `3`=released, `4`=done) | Settings admin | medium — agentlar stockni qachon koʻrishini oʻzgartiradi |
| `newAddOrder` | boolean | `true` | Yangi buyurtma yaratish sahifasini majburlash; legacy add-order URL’ni redirect qiladi | Settings admin | medium |
| `selectableShipper` | boolean | `true` | Filiallararo movement hujjatlarida shipper tanlovchi koʻrsatiladi | Settings admin | low |
| `integration-idokon` | boolean | `false` | Buyurtma sahifasida idokon integratsiyasi blokini yoqish | Backend engineer | low |
| `setAutoDateLoad` | integer (0..365) | `1` | Yangi buyurtmaning `date_load`’ini ishga tushirishda bugunga qoʻshiladigan kunlar. "Bugun" uchun 0 oʻrnating | Settings admin | low |
| `leavePrice` | boolean | `false` | Foydalanuvchi qoʻlda narx turiga oʻtganda, asl mahsulot narxini saqlash (qayta tiklamaslik) | Settings admin | low |
| `debtNewOrder` | boolean | `false` | Agar `true`, mijoz-qarz tranzaksiyasini buyurtma yaratishda yaratish (status 1); agar `false`, faqat delivery’da (status 3) — va vansell/seller buyurtmalari avtomatik delivered’ga oʻtadi. **Butun AR/cash flow vaqtini oʻzgartiradi** | Backend engineer | **high** |
| `salesdoc` | array | unset | SD integratsiyasi — ikkinchi server (set-order). Sub-kalitlar: `username`, `password`, `server`, `chat_id`, `prefix` | Integrations engineer | medium |
| `salesdoc_status` | array | unset | SD integratsiyasi — asosiy server (set-status). Sub-kalitlar: `username`, `password`, `server`, `chat_id`, `multi_server` | Integrations engineer | medium |
| `excelFormatCount` | selection (0/1/2) | `2` | Count ustunlari uchun Excel cell format: 0=oddiy float, 1=space-separated, 2=currency-style | Settings admin | low |
| `excelFormatVolume` | selection (0/1/2) | `2` | Volume ustunlari uchun Excel cell format | Settings admin | low |
| `excelFormatSum` | selection (0/1/2) | `2` | Sum ustunlari uchun Excel cell format | Settings admin | low |
| `enableInventoryDeletion` | boolean | `true` | Inventory hujjatlari oʻchirilishi mumkin | Settings admin | medium |
| `disableEditPurchase` | boolean | `true` | Purchase formalari read-only | Settings admin | medium |
| `allowDisablingStockCheck` | boolean | `true` | Buyurtma berishda stock tekshiruvini chetlab oʻtish mumkin | Settings admin | medium |
| `enablePurchaseDraft` | boolean | `false` | Purchase yakunlanishidan oldin "draft" pre-state ga ega | Settings admin | low |

Saqlashda `ParamStoreService::save()` shu tartibda uch ish qiladi:
1. Tekis `excelFormatCount` / `excelFormatVolume` / `excelFormatSum` forma maydonlarini ichki `excelFormat.count|volume|summa` blokiga ajratadi.
2. `updateMainConfig()`ni chaqiradi — [Gotchas](#7-gotchas)’ga qarang.
3. `json_encode` va `file_put_contents` `params.json`’ga.

Validatsiya tur boʻyicha ishlaydi — integer min/max, string regex, datetime format, boolean strict — va kalit boʻyicha xato massivini qaytaradi. Sozlamalar UI’i har bir xatoni inline koʻrsatadi.

### `Yii::app()->params`’da mavjud, lekin `DEFAULT_PARAMS`’da yoʻq kalitlar

Baʼzi params `ServerSettings` tomonidan oʻqiladi, lekin `ParamStoreService::DEFAULT_PARAMS`’da sanab oʻtilmagan, shuning uchun ularni sozlamalar UI orqali tahrir qilib boʻlmaydi. Ular serverda `main.php` (yoki `main_local.php`)ni tahrirlash orqali oʻrnatilishi kerak.

| Kalit | Qayerda oʻqiladi | Eslatma |
|-------|------------------|---------|
| `limitDayChangeDateload` | `ServerSettings::maxDaysBetweenDateAndDateLoad` | `date_load` validatsiyasi uchun kunlar oynasi |
| `enableBonusEvaluation` | `ServerSettings::isBonusEvaluationEnabled` | Buyurtma saqlashda bonus engine’ni ishga tushiradi |
| `enableDeleteConsumptionOfShipperPayment` | `ServerSettings::enableDeleteConsumptionOfShipperPayment` | Shipper-payment consumption qatorlarini oʻchirishga ruxsat berish |
| `enableDeleteConsumptionOfClientTransaction` | `ServerSettings::enableDeleteConsumptionOfClientTransaction` | Mijoz tranzaksiyalari uchun ham xuddi shu |
| `enableOnWebExpeditorDefectStore` | `ServerSettings::enableOnWebExpeditorDefectStore` | Webda expeditor defect store’ni koʻrsatish |
| `enableVisitOrdering` | `ServerSettings::enableVisitOrdering` | Buyurtma kiritishdan oldin tashrifni talab qilish |
| `enableWriteExpToTransaction` | `ServerSettings::enableWriteExpToTransaction` | Expeditor summasini alohida ClientTransaction’ga ajratish |
| `appAllowPriceTypes` | `ServerSettings::allowManualPriceForVansell` | Vansell narx turlarini almashtira oladi |
| `allowManualPriceForAgent` | `ServerSettings::allowManualPriceForAgent` | Agent qoʻlda narxlarni kirita oladi |
| `scheduledReporterBySvr` | `ServerSettings::scheduledReporterBySvr` | Telegram digest supervisorga marshrutlash |
| `stockModel` | `ServerSettings::stockModel` | `'FEFO'` yoki `'FIFO'` |
| `numberFormat` | Barcha `roundingDecimals*` reader’lar | Uchta aniq kalit uchun universal fallback |
| `updatePaymentDeliver` | `ServerSettings::updatePaymentDeliver` | Shipper close’da deliver toʻlov qatorlarini qayta yaratish |
| `useLocalCode1C` | `ServerSettings::useLocalCode1C` | 1C sync local_code boʻyicha kalitlash |
| `rateAndFirm` | `ServerSettings::rateAndFirm` | Finans’da rate/firm tanlovchini koʻrsatish |
| `liteVersion` | `ServerSettings::liteVersion` | Ilgʻor menyu yozuvlarini yashirish |
| `isDemo` | `ServerSettings::isDemo` | Demo-tenant suppression flag |
| `appConfig` | `ServerSettings::appConfig` | Mobil mijozlar uchun master config |
| `forKamilka` | `ServerSettings::forKamilka` | Vendorga xos kalit |
| `largosir` | `ZagruzGroupOverhead2.php`’dagi toʻgʻridan-toʻgʻri `params['largosir']` oʻqishlar | Vendorga xos eksport layout |
| `telFormat` | `SupplierInoutReportHandler.php`’dagi `params['telFormat']` | Supplier hisoboti ishlatadigan telefon raqami formati |
| `dolgPoAgentam` | `TopMenu.php`’dagi `params['dolgPoAgentam']` | Yuqori menyuda "Debt by agents" havolasini koʻrsatish |
| `pnlStartDate`, `pnlUseMinusCorrectionPrice` | `Finans.php` | P&L pol sanasi va correction-price toggle |
| `simulate_host.enable` | `Telegram.php` | Simulator rejimida Telegram xabarlarini no-op’ga marshrutlash |

## 4. Statik `params.php` kalitlari

Bu kalitlar boot’da birlashtiriladi va muhandislar tomonidan tahrirlanishi mo‘ljallangan, UI emas.

| Kalit | Default qiymat | Nimani boshqaradi |
|-------|----------------|-------------------|
| `phone_numbers` | timezone boʻyicha xarita (`Asia/Tashkent`, `Asia/Almaty`, `Asia/Yekaterinburg`, `Asia/Dushanbe`, `Asia/Bishkek`) | Help footer’da koʻrsatilgan qoʻllab-quvvatlash telefonlari; har timezone bloki `sales`, `support`, `billing`, `tg_support`’ga ega |
| `billing` | `username: billing`, parol hashi | Billing tomonidagi webhook endpoint’lari uchun HTTP-basic kredlari |
| `param_user` | `login: params`, parol hashi | Tashqi sync vositalari foydalanadigan legacy params endpoint uchun kredlar |
| `kaspi_kz_ip_address` | `194.187.247.152` | Kiruvchi Kaspi (KZ) callbacks uchun manba IP allowlist yozuvi |
| `trusted_proxies` | `[]` | `X-Forwarded-For`’i hurmat qilinadigan IP’lar roʻyxati |
| `kaspi_basic_auth` | `null` | Oʻrnatilganda chiqish Kaspi chaqiruvlari uchun basic-auth header sifatida ishlatiladi |
| `internal_sms_token` | `null` | Ichki SMS gateway uchun Bearer token; null kanalni oʻchiradi |

Qoʻshimcha xulq: `params.php` oʻzi yupqa shim — avval `params.json`ni oʻqiydi, soʻngra uni `CMap::mergeArray` bilan statik defaultlar ostiga birlashtiradi. Dinamik kalitlar yutadi.

### `main.php` yuqori darajadagi params

`protected/config/main.php` boshqa `params` blokini belgilaydi (per-tenant override qatlami). Repo’dagi namunada kuzatilgan kalitlar:

| Kalit | Namuna qiymat | Eslatma |
|-------|---------------|---------|
| `limitDayChangeDateload` | `9999` | `ServerSettings::maxDaysBetweenDateAndDateLoad()` tomonidan oʻqiladi |
| `disableOrderListV1` | `true` | UI yozadigan bilan bir xil kalit — params.json oʻrnatsa main.php qiymati yutqazadi |
| `enableMarkupPerProduct` | `true` | Bir xil |
| `integration` | `true` | Master integratsiya bayrogʻi (generic versiya, `integration-<type>` emas) |
| `vsAvailableStatus` | `3` | Vansell stock koʻrinish chegarasi |
| `V21CstoreRezerv` | `24` | V2 1C integratsiyasi uchun legacy reservation oynasi (soatlar) |
| `enableProductBox` | `true` | Mahsulot quti (multi-unit qadoqlash) UI’ni koʻrsatish |
| `enableDeleteOrders` | `true` | UI yozadigan bilan bir xil kalit |
| `enableNewCreateOrder2` | `true` | v2 create-order sahifasini ishlatish |
| `enableOrderList2` | `true` | v2 order-list sahifasini ishlatish |
| `enableImportOrders` | `true` | Buyurtma import vidjetini koʻrsatish |
| `allowDisablingStockCheck` | `true` | UI kaliti bilan bir xil |
| `numberFormat` | `2` | Barcha rounding decimal reader’lari uchun global fallback |
| `team` | `7` | UI kaliti bilan bir xil |
| `warehouse.by.currency` | `['d0_2','d0_3']` | rate-by-warehouse ishlatilganda valyuta kursi saqlanadigan jadvallar |
| `adminEmail` | `a.bozorov@gmail.com` | Tizim xatosi xatlari qabul qiluvchisi |
| `dbPrefix` | `d0_` | Bir nechta legacy komponent uchun zarur, ulanish allaqachon olib yursa ham |
| `dbName` | `test200` | Baʼzan xom `INFORMATION_SCHEMA` probida ishlatiladi (masalan, `ServerSettings::isContragent`) |
| `newAddOrder` | `true` | UI kaliti bilan bir xil |
| `enableFakturaUZ` | `true` | UZ faktura yuridik shakl UI’ni koʻrsatish |
| `excelFormat` | `{count: 1, volume: 0, summa: 2}` | `ParamStoreService::save` tomonidan yigʻilgan birlashtirilgan submassiv |
| `simulate_host` | blok | Billing API uchun Demo/simulator stand-in — `enable`, `host`, `id`, `status`, `left_days`, `active_to`, `free_to`, `balans`, `credit_limit`, `credit_date`, plus rol boʻyicha `subcription` matritsasi |

`main.php` shuningdek default `mysql:host=db;dbname=sd_main` ulanish satri, `username`/`password`/`tablePrefix` bilan `components.db` blokini yetkazadi. Productionda bu `main_local.php` (gitignored) tomonidan override qilinadi, u `array_replace_recursive` bilan oxirgi yuklanadi.

`main_static.php` yuklanadigan modullarni sanaydi (`rating`, `access`, `audit`, `finans`, `planning`, `doctor`, `dashboard`, `stock`, `settings`, `orders`, `clients`, `agents`, `partners`, `api`, `api2`, `api3`, `api4`, `sync`, `inventory`, `report`, `gps`, `store`, `gps2`, `gps3`, `adt`, `team`, `pay`, `vs`, `onlineOrder`, `staff`, `sms`, `warehouse`, `markirovka`, `integration`, `payment`), Redis layout’ini (`redis_session` DB 0’da, `queueRedis` DB 1’da, `redis_app` DB 2’da), session timeout (`CCacheHttpSession` orqali `7200` soniya), auth-manager keshlashi (`600` soniya), ruxsat etilgan UI tillari (`ru`, `en`, `uz`, `tr`) va default cookie tili (`ru`). Bular kundalik maʼnoda "sozlamalar" emas — faqat kod relizida oʻzgartiring.

## 5. Bayroq sifatida ishlatiladigan qattiq kodlangan konstantalar

Codebase’dagi konfiguratsiya sifatida ishlovchi konstantalar (yaʼni siz qasddan oʻzgartirishingiz mumkin boʻlgan raqamli/boolean chegara), `STATUS_NEW` kabi holat qiymatlari emas.

| Konstanta | Qiymat | Fayl | Nimani boshqaradi |
|-----------|--------|------|-------------------|
| `Visit::MIN_GPS_DISTANCE` | `100` | `protected/models/Visit.php` | Dashboard va API tomonidan tashrif nuqtasi "on-site" deb hisoblanadigan metrlar. `ServerSettings::visitDistance()`’dan farq qiladi — bu birinchisi tick render qilish uchun, bu nuqtalar/scoring uchun (api3/api4 reject/replace/defect/create amallari `distance <= MIN_GPS_DISTANCE`’ni tekshirib `gps = 10` vs `5`’ni belgilaydi) |
| `FilialComponent::CACHE_TTL` | `3600` | `protected/components/FilialComponent.php` | Per-filial kesh hayot davri (soniyalar) |
| `SaleDetailNewController::CACHE_TTL_SECONDS` | `300` | `protected/modules/report/controllers/SaleDetailNewController.php` | Sale-detail hisoboti kesh oynasi |
| `MustBuyRuleService::DEFAULT_CONFLICT_MODE` | `'sum'` | `protected/components/MustBuyRuleService.php` | Ikki must-buy qoidasi bir-biri bilan toʻqnashganda konflikt yechish rejimi (`sum` qoʻshadi, boshqalari almashtiradi) |
| `MustBuyRuleService::DEFAULT_PRIORITY` | `100` | xuddi shu | Yangi must-buy qoidalar uchun default ustuvorlik |
| `TraceIqProductService::TIMEOUT_CONNECT` | `10` | `protected/modules/integration/actions/traceiq/TraceIqProductService.php` | TraceIQ HTTP connect timeout (soniyalar) |
| `TraceIqProductService::TIMEOUT_REQUEST` | `30` | xuddi shu | TraceIQ HTTP request timeout (soniyalar) |
| `V2Controller::DEFAULT_RES_LIMIT` | `1000` | `protected/modules/api/controllers/V2Controller.php` | v2 API javobida maks yozuvlar |
| `V2Controller::DEFAULT_REQ_LIMIT` | `250` | xuddi shu | v2 API soʻrovida qabul qilinadigan maks yozuvlar |
| `SdController::DEFAULT_RES_LIMIT` | `1000` | `protected/modules/api/controllers/SdController.php` | sd-prefiksli legacy endpoint’lar uchun bir xil |
| `SdController::DEFAULT_REQ_LIMIT` | `100` | xuddi shu | — |
| `V4Controller::DEFAULT_RES_LIMIT` | `1000` | `protected/modules/api/controllers/V4Controller.php` | v4 uchun bir xil |
| `V4Controller::DEFAULT_REQ_LIMIT` | `100` | xuddi shu | — |
| `AdtAudit::ADT_REQUIRED` `/` `ADT_NO_REQUIRED` | `1` `/` `0` | `protected/models/AdtAudit.php` | ADT audit javoblari majburiy yoki opsionalmi — audit saqlash mantigʻida feature gate sifatida murojaat qilingan |
| `Integration::SERVICE_*` | string kalitlar | `protected/models/Integration.php` | `smartupx`, `iiko`, `traceiq`, `ibox` uchun identifikatorlar — `integration-<service>` parametr suffikslari sifatida ishlatiladi |

Status-kod konstantalari (`Order::STATUS_*`, `OnlineOrder::STATUS_NEW`, `VsReturn::STATUS_NEW`, `VsExchange::STATUS_DELIVERED`, `FilialMovementRequest::STATUS_DRAFT`) holat qiymatlari, konfiguratsiya emas, va qasddan bu yerda sanab oʻtilmagan.

## 6. Dinamik param’ni qanday oʻzgartirish

Tenant ops uchun kutilgan flow:

1. `params` ruxsatiga ega foydalanuvchi sifatida kiring (odatda tenant administrator roli).
2. **Settings → General params**’ga oʻting (URL pattern: `/settings/view/general`).
3. Forma `ParamStoreService::DEFAULT_PARAMS`’dan render qilinadi. Har qator `name`, `description`, joriy qiymat va cheklovlarni (min/max, enum opsiyalari, format) koʻrsatadi.
4. Qiymatlarni tahrirlang, yuboring. Server tomonidan validatsiya `ParamStoreService::validate`’dan ishlaydi. Xatolar har kalit boʻyicha qaytariladi va inline render qilinadi.
5. Muvaffaqiyatda `params.json` `json_encode` + `file_put_contents` bilan atomik qayta yoziladi. Keyingi soʻrov yangi qiymatlarni oladi, chunki `params.php` har bootda `params.json`’ni qayta oʻqiydi.

Operator hujjatlari: [Sozlamalar moduli](/docs/modules/settings)’ga qarang.

Aniq substatuses uchun xuddi shu kontroller `saveSubstatuses`’ni ochib beradi, u `upload/status_config.txt`’ga yozadi va reflection orqali `ServerSettings::$_substatuses` static keshini tozalaydi. Bu kesh tozalanishisiz uzoq vaqt yashovchi PHP-FPM ishchilari oʻzlarining jarayoni davom etgan davrda eski substatus xaritasini xizmat qilishda davom etardi.

Mutlaqo yangi dinamik param qoʻshish uchun (muhandislik vazifasi):
1. `ParamStoreService::DEFAULT_PARAMS`’ga yozuv qoʻshing.
2. Agar reader kerak boʻlsa, `ServerSettings`’ga `Yii::app()->params['<key>']`’ni memoized static property bilan oʻrab beradigan static metod qoʻshing.
3. Bu katalogda va operator yoʻriqnomasida hujjatlashtiring.
4. Deploy qiling. Sozlamalar sahifasi yangi kalitni avtomatik oladi.

## 7. Gotcha’lar

**`array_merge_recursive` vs `array_replace_recursive`.** Har qanday dinamik param’ni saqlash `ParamStoreService::updateMainConfig()`’ni (va `checkMainConfigMergeRecursive()`’ni) triggerlaydi, u `token_get_all`’dan foydalanib `protected/config/main.php`’dagi har bir `array_merge_recursive` uchrashuvini `array_replace_recursive`’ga qayta yozadi. Sabab: `array_merge_recursive` bir xil kalit uchun qiymatlarni *qoʻshib qoʻyadi* (shuning uchun boolean kalitini almashtirish sizni `false` oʻrniga `[true, false]` bilan qoldiradi), `array_replace_recursive` esa qayta yozadi — bu kerakli birlashtirish semantikasi. **Yon taʼsir:** har bir dinamik-param saqlashi diskdagi `main.php`’ni mutatsiya qiladi. Agar `main.php` git’da bog'langan yoki versiyaga pinlangan bo'lsa, sozlamalar UI’dan keyin dirty working tree’ni kuting. Patched forma — toʻgʻri.

**Substatus saqlashda static kesh tozalash.** `ParamStoreService::saveSubstatuses` shu bilan tugaydi:

```php
$reflection = new ReflectionClass('ServerSettings');
$property = $reflection->getProperty('_substatuses');
$property->setAccessible(true);
$property->setValue(null, null);
```

Bu codebase’da soʻrov oʻrtasida `ServerSettings` static keshini qayta tiklaydigan yagona joy. Boshqa barcha reader’lar oʻzlarining birinchi-oʻqilgan qiymatini soʻrov davomida ushlab turadi (va PHP-FPM ostida bu hayot davri bitta HTTP soʻrov — soʻrovlar orasida static yangi). Agar yangi file-backed reader qoʻshsangiz, fayl yoziladigan har qanday joyga ekvivalent cache-flush qoʻshing.

**`isContragent` birinchi probda fayl yozadi.** Yangi tenant’da `ServerSettings::isContragent()`’ning birinchi chaqiruvi `INFORMATION_SCHEMA.TABLES`’ni `contragent` jadvali borligi uchun soʻroq qiladi, soʻngra boolean javobni `upload/isContragent.txt`’ga yozadi. Keyingi chaqiruvlar faylni oʻqiydi. Qayta probni majburlash uchun (masalan, contragent modeliga yoki undan migratsiyadan keyin) shu faylni oʻchiring. **Caveat:** jadval-nomi probi DB nomini xom SQL’ga interpolatsiya qiladi — faqat DB nomi serverda boshqarilgani uchun xavfsiz, foydalanuvchi inputi emas.

**Substatus do‘koni `protected/`’dan tashqarida yashaydi.** `upload/status_config.txt` `webroot/upload/`’da, foydalanuvchi yuklash, foto, eksport bilan bir xil katalogda. `ServerSettings::substatuses()` tomonidan `$_SERVER['DOCUMENT_ROOT'] . "/upload/status_config.txt"` orqali yuklanadi. Agar tenant’ning maʼlumotlar bazasini `upload/` katalogini koʻchirmasdan boshqa muhitga koʻchirsangiz, substatus yorliqlari boʻshga qaytadi va har bir buyurtma xom raqamli substatuslarni koʻrsatadi. Backup skriptlari SQL dump yoniga `upload/`’ni kiritishi kerak.

**`debtNewOrder` bayroq emas, xulq-oʻzgartiruvchi.** `debtNewOrder`’ni almashtirish faqat UI elementni almashtirmaydi — `false`’ga oʻrnatilganda, vansell/seller buyurtmalari yaratishda yetkazilgan statusga (3) avtomatik koʻtariladi, shunda debt tranzaksiyasi bir vaqtda yaratiladi. Xuddi shu buyurtma aks holda status 1’da deliver bosqichi ishga tushgunga qadar qarzsiz turadi. Bu bayroqni davr oʻrtasida almashtirish sizni aralash-shaklli buyurtma toʻplami va keyingi hisobotlarda sezilarli darajada boshqa qarz balanslari bilan qoldiradi. Faqat davr chegarasida oʻzgartiring.

**`visitDistance` `<=50` qiymatlarini eʼtiborga olmaydi.** Reader — `if ($t > 50 && $t <= 250) ... self::$_visitStatusDistance = $t;`. 50’ni oʻrnating va default (50 ham) saqlanadi. 30’ni oʻrnating va default (50) saqlanadi. Minimal samarali qiymat — 51. Bu qasddan — 50m dan past radiuslar urban tower aniqligida juda koʻp false negatives beradi — lekin sozlamalar UI’sidan ravshan emas.

**`stockModel` faqat ikkita satrni qabul qiladi.** `'FEFO'` yoki `'FIFO'`’dan boshqasi `'FEFO'`’ga qaytadi. Sozlamalar UI’i hozirda bu rychagni koʻrsatmaydi, shuning uchun u muhandis-tahrirlangan.

**`numberFormat` legacy fallback.** Har bir `roundingDecimals*` reader oʻzining default’iga oldin `numberFormat`’ga fallback qiladi. Agar tenant’da `numberFormat: 0` va aniq rounding override’lari yoʻq boʻlsa, har bir pul/miqdor/hajm maydoni butun songa yaxlitlanadi. Bu kamdan-kam siz xohlagan narsa — uchta aniq kalitni oʻrniga oʻrnating.

**`params.json`ni oʻqish fayl tizimiga bogʻlangan.** `params.json` `params.php`’ning har bir boot’ida oʻqiladi. U kichik (bir necha KB), shuning uchun bu haqiqiy performans tashvishi emas, lekin agar fayl *yetishmasa*, `main.php`’dan statik defaultlar jimgina ustun keladi — sizga ogohlantirish kelmaydi. Deploy’dan keyin fayl mavjudligi va boʻsh emasligini tasdiqlang.

**`largosir` va boshqa vendor bayroqlari katalogni chetlab oʻtadi.** Tarixiy mijozga xos kalitlarning bir qismi `Yii::app()->params[...]`’dan `ServerSettings` orqali emas, toʻgʻridan-toʻgʻri oʻqiladi. Ular muddatli bosim ostida qoʻshilgan va hech qachon abstraksiyaga oʻrab qoʻyilmagan. Xulq bu katalog orqali config-driven deb taxmin qilishdan oldin `protected/`’ni `params['<key>']` boʻyicha grep qiling.

**`integration` ikki xil kalit.** `params['integration']` (`main.php`’da oʻrnatilgan yalang bool) legacy master kalit. `params['integration-<service>']` — `ServerSettings::integration($type)` tomonidan oʻqiladigan zamonaviy per-service kalit. Ikkala shakl ham baʼzi code path’larda birga mavjud; yangi kodda typed shaklini afzal koʻring.

**Redis kesh prefiks konvensiyalari.** `tenantContext` `t:{db}:...` (tenant-keng, filiallar boʻylab ulashilgan) va `t:{db}:f:{id}:...` (per-filial) prefikslari bilan scoped cache instance’larini ishlab chiqaradi. `redis_session` komponenti qoʻshimcha ravishda subdomain izolyatsiyasi uchun oʻz kalitlariga `HTTP_HOST:` qoʻshadi. Agar siz tenant keshini qoʻlda yuvishingiz kerak boʻlsa, `redis_app` DB’dagi (redis instance’da database 2) `t:{db}:*`’ni skanerlang. Har bir foydalanuvchini chiqarib yuborishni nazarda tutmasangiz, database 0’ni yuvmang.

**Auth kesh TTL.** `DbAuthManager.cachingDuration = 600` (10 daqiqa). Ruxsat oʻzgarishlari ochiq sessiyali foydalanuvchilar uchun darhol kuchga kirmaydi — ular 10 daqiqagacha kutishlari kerak yoki kesh tozalanishi kerak. Eng tez-tez uchraydigan operator chalkashligi ("Men unga ruxsat berdim va u hali ham sahifani koʻra olmaydi") shu bilan bogʻlanadi.

**Sessiya timeouti.** `CCacheHttpSession.timeout = 7200` (2 soat). Mobil API tokenlari shu bilan bogʻliq boʻlmagan oʻz hayot davriga ega.

**Cookie tili default rus tilida.** `main_static.php`’dagi `onBeginRequest` `$_GET['lang']` ham, `$_COOKIE['lang']` ham boʻlmaganda `lang`’ni `ru`’ga default qiladi. Ruxsat etilgan qiymatlar: `ru`, `en`, `uz`, `tr`. Boshqa narsa `ru`’ga majburiy keltiriladi. Cookie `httponly`, `samesite=Lax`, 30 kunlik hayot davri, HTTPS’da xavfsiz.

## 8. Yana qarang

- [Sozlamalar katalogi indeksi](./index.md) — boshqa sozlamalar yuzalari (tenant config, sd-billing, sd-cs) uchun tanlovchi
- [sd-main · tenant konfiguratsiyasi](./sd-main-tenant-settings.md) — maʼlumotnoma jadvallari (narx turlari, kanallar, bonus/skidka qoidalari)
- [Sozlamalar moduli yoʻriqnomasi](/docs/modules/settings) — operator UI walkthrough
- [Glossariy](/docs/quality/glossary) — `contragent`, `vansell`, `FEFO`, `filial`, `substatus` taʼriflari
- Manba fayllar (barchasi `/Users/jamshid/projects/salesdoctor/sd-main/protected/` ostida):
  - `models/ServerSettings.php`
  - `modules/settings/components/ParamStoreService.php`
  - `controllers/ServerSettingsController.php`
  - `config/main.php`, `config/main_static.php`, `config/main_local.php`, `config/params.php`, `config/params.json`
  - `models/Visit.php` (`MIN_GPS_DISTANCE`)
  - `components/Formatter.php` (rounding decimals reader’larining asosiy isteʼmolchisi)
