---
sidebar_position: 3
title: sd-main · tenant konfiguratsiyasi
audience: [admin, integrator, devops]
summary: Per-tenant maʼlumotnoma katalogi — sd-main’dagi har bir jadval, uning qatorlari bir diler (DILER) uchun runtime narxlash, bonuslar, chegirmalar, filiallar, KPI va tashrif rejalarini shakllantiradi.
topics: [settings, reference-data, pricing, bonuses, kpi, filial, multi-tenant]
---

# sd-main per-tenant konfiguratsiya katalogi

Bu sahifa **tenant maʼlumotlar bazasi ichida** yashaydigan va kundalik xulqni boshqaradigan lookup va qoidalar jadvallarini sanaydi: narxlash, aksiyalar, filial joylashuvi, KPI hisob-kitoblari, tashrif jadvallari. Har bir tenant (bitta `DILER`) bu jadvallarning oʻz nusxasiga ega — ular dilerlar oʻrtasida ulashilmaydi.

Platforma boʻylab bayroqlar uchun [Global server bayroqlari](./index.md) va [Settings moduli umumiy maʼlumoti](../../modules/settings.md)’ga qarang.

## 1. Tenant konfiguratsiyasi qanday tashkil qilingan

sd-main konfiguratsiyani uchta chelakda saqlaydi:

1. **Lookup jadvallari** — tekis lugʻatlar (`Currency`, `Cashbox`, `Channel`, `Region`). Har opsiyaga bitta qator. `/settings/currency`, `/settings/channel` va h.k. kabi per-entity yoʻllar ostidagi klassik CRUD ekranlari orqali tahrirlanadi.
2. **Qoidalar jadvallari** — buyurtma motori har savatga baholaydigan koʻp qatorli JSON-ga oʻxshash qoidalar (`Bonus`, `Skidka`, `KpiTaskTemplate`). Har qator sana diapazoni, product/client filtri va qiymatga ega.
3. **Ierarxiya jadvallari** — `Filial`’ga bogʻliq har narsa per-branch behaviour mixin’ini (`BaseFilial` / `FilialBehavior`) meros qilib oladi. Qator `FILIAL` ustunini olib yuradi va soʻrov faqat joriy filial uchun qatorlarni koʻradi.

Barcha jadvallarda `ACTIVE` (Y yoki N), `TIMESTAMP_X`, `CREATE_BY`, `UPDATE_BY`, `SYNC` va `TIME` ustunlari bor, shuning uchun sd-cs sync pipeline’i delta’larni jo‘nata oladi. Soft-delete — norma — qatorni jismonan olib tashlash oʻrniga `ACTIVE=N`.

Oddiy soʻrov yoʻli: buyurtma yaratish `PriceType` plus `Price`’ni oʻqiydi, `Skidka` va `Bonus`’ni qoʻllaydi, natijani `OrderDetail` va bonus jadvallariga (`BonusOrder`, `SkidkaOrder`) snapshot qiladi. Snapshot qilingandan keyin buyurtma qoida qatorlarini qayta oʻqimaydi — qoidalardagi oʻzgarishlar oʻtgan buyurtmalarni orqaga qayta yozmaydi.

## 2. Narx turlari va narxlar

Agentga koʻrsatilgan har bir mahsulot narxi va buyurtmaga yozilgan har bir qator jamisini boshqaradi.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `PriceType` | `{{price_type}}` | Header qator — har narxlar roʻyxati uchun bitta (masalan, "Optom UZS", "Chakana UZS", "Diler USD"). |
| `Price` | `{{price}}` | Berilgan `PRICE_TYPE_ID` ostidagi per-mahsulot narxi. |
| `OldPriceType` | `{{old_price_type}}` | edit-existing-order flow tomonidan ishlatiladigan tarixiy snapshot. |
| `OldPrice` | `{{old_price}}` | `OLD_PRICE_TYPE_ID` kalitli tarixiy mahsulot narxlari. |
| `PriceTypeFilial` | `{{price_type_filial}}` | Qaysi narx turlari qaysi filialda koʻrinishini xaritalaydi. |

**CRUD UI:** `/settings/priceType/admin` (roʻyxat), `/settings/priceType/update` (header), `/settings/prices/index` (per-mahsulot bulk grid). Kontrollerlar: `PriceTypeController.php`, `PricesController.php`.

**RBAC:** `operation.settings.priceType`. Per-mahsulot narx gridi `operation.settings.price` (legacy) va bulk-edit batch endpoint uchun `operation.settings.changePrice` bilan himoyalangan.

**Cross-module oʻqishlar:** `orders/EditController`, `vs/CreateOrderController`, `api3/CatalogController`’dagi buyurtma yaratish, `ProductPriceMarkup` narx ustamasi motori, `PriceService` komponenti va `Catalog::getPriceList()`.

**Gotcha’lar:**
- `TYPE=1` — xarid (закуп), `TYPE=2` — sotuv. Sales agentlariga faqat sotuv narx turlari ochib beriladi.
- `HAND_EDIT='Y'` narx turini **qoʻlda** anglatadi — per-mahsulot `Price` jadvali chetlab oʻtiladi va operator narxlarni toʻgʻridan-toʻgʻri buyurtma qatorida yozadi. `PriceType::isManual()` va `PriceType::getPrices()`’ga qarang (manual boʻlganda boʻsh qaytaradi).
- `FOR_CLIENT='Y'` narx turini aniq bogʻlangan mijozlarga cheklaydi (VIP narxlar roʻyxati uchun ishlatiladi).
- `OLD_PRICE_TYPE` — `OldPriceType`’ga foreign key — narx oʻzgarganda eski qiymat u yerga snapshot qilinadi, shuning uchun eski buyurtmani tahrirlash hali u yaratilgan narxni koʻradi.
- `DEALER_PRICE=1` narx turini diler xarid narxi sifatida belgilaydi (faqat bittasiga ruxsat etiladi). `FilialComponent::isOnlyFilial()` tomonidan himoyalangan — bosh ofis filiallari boʻlmaganlar diler narx turlarini yarata olmaydi.
- `MIN_PRICE_TYPE_ID` polni belgilaydi: menejer buyurtmani narxlaganda qator havola qilingan narx turi ostida saqlangan narxdan past tushmaydi.
- `VALYUTA_ID` `CURRENCY`’ni koʻrsatish uchun bekor qiladi — bitta tenant bir xil currency kodida ham UZS, ham USD narxlar roʻyxatini boshqarganda foydali.

## 3. Valyutalar

Toʻlov vositalarini va FX belgilarini belgilaydi.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `Currency` | `{{currency}}` | Toʻlov usuli koʻrinishidagi valyuta (cash UZS, bank UZS, cash USD, card UZS, e-wallet). |
| `FilialCurrency` | `{{filial_currency}}` | Multi-branch tenantlar uchun har filial har kun uchun FX kursi. |

**CRUD UI:** `/settings/currency/admin`. Kontroller: `CurrencyController.php`.

**RBAC:** `operation.settings.currency`.

**Cross-module oʻqishlar:** har bir moliya flow (`clients/FinansController`, `clients/ComputationController`), kassa ekranlari, buyurtma yaratish (tanlangan toʻlov usulini narx turiga xaritalash uchun), sd-billing reconciliation.

**Gotcha’lar:**
- `TYPE=1` — naqd (`Наличный`), `TYPE=2` — naqdsiz (`Безналичный`). "valid cashboxes" filtri va bank-statement integratsiya targetini boshqaradi.
- `Currency` qatori haqiqiy ISO valyutadan koʻra **toʻlov usuli**’ga oʻxshaydi — odatda sizda `UZS cash`, `UZS bank`, `USD cash` uchta qator boʻladi, faqat ikkita ISO kod ishtirok etsa ham.
- `CSS_CLASS` va `TITLE` agent UI’sida toʻlov tugmachalarida toʻgʻridan-toʻgʻri koʻrinadi.
- **Diler-valyuta moslik cheklovi:** diler yaratilganda tizim uning `CURRENCY_ID`’sini bu qatorlardan biriga pinlaydi. Shu diler uchun har bir `PriceType` `Currency`’ga havola qilishi kerak, uning ISO `CODE`’si mos kelishi kerak. UZS’ga pinlangan bitta diler ostida UZS va USD narx turlarini aralashtirish buyurtma saqlashda otib chiqadi.
- Tahrirlar shuningdek `FilialComponent::isOnlyFilial()` bilan himoyalangan — faqat bosh ofis filiali valyutalarni qoʻshishi yoki qayta nomlashi mumkin.

## 4. Kassalar

Toʻlovlarni qabul qiluvchi naqd qutilar va bank schyotlari.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `Cashbox` | `{{cashbox}}` | Har kassa yoki schyot uchun bitta qator. |
| `CashboxDisplacement` | `{{cashbox_displacement}}` | Kassalararo oʻtkazmalar (juftlangan yozuvlar). |

**CRUD UI:** finance moduliga oʻrnatilgan (sozlamalarda alohida `CashboxController` yoʻq — `finans/cashboxDisplacement` ostida boshqariladi, va `Cashbox` modeli `clients/FinansController`’dagi oʻrnatilgan admin gridlari orqali tahrirlanadi).

**RBAC:** moliya rol gateleri (rol `6` — kassir roli). Mustaqil `operation.settings.cashbox` yoʻq — koʻrinish `KASSIR` ustuni boʻyicha filtrlanadi.

**Cross-module oʻqishlar:** `clients/FinansController`, `clients/ShipperFinansController`, `clients/computation/*` koʻrinishlari — barchasi dropdownni filtrlash uchun `Report::getSpravochnik('Cashbox', ['KASSIR' => ['IN' => [userId, '']]])`’ni chaqiradi.

**Gotcha’lar:**
- `KASSIR` `USER_ID`’ni (yoki vergul-roʻyxatni) olib yuradi. Boʻsh satr "har qanday kassir"ni anglatadi. `KASSIR=42` boʻlgan qator `USER_ID=42`’dan boshqa har bir foydalanuvchiga koʻrinmaydi — bu cashbox-per-cashier UX.
- `ACCESS_CASHBOX` foydalanuvchi bayrogʻi (`User` qatorida oʻrnatilgan) override: `ACCESS_CASHBOX=Y` boʻlgan foydalanuvchi `KASSIR` filtridan qatʼi nazar har bir kassani koʻradi. Kassirlar oʻrtasida hisoblashuvchi moliya menejerlari uchun ishlating.
- Kassadagi `CURRENCY` unga yoziladigan tranzaksiyalar valyutasiga mos kelishi kerak. Period-close mismatch’larni bloklaydi.
- Kassa — `BaseFilial` modeli — har bir filial faqat oʻz qatorlarini koʻradi.

## 5. Bonus qoidalari (X olish-Y olish promo motori)

sd-main’dagi eng katta qoidalar motori. Bitta `Bonus` qatori promo’ni belgilaydi; sun'iy yoʻldoshlar doirani va istisnolarni tasvirlaydi.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `Bonus` | `{{bonus}}` | Promo header — tur, trigger qiymati, sovgʻa mahsulotlari roʻyxati, sana oynasi. |
| `BonusRelation` | `{{bonus_relation}}` | "X sotib olish ham bonus Y’ga hisoblanadi" cross-mahsulot havolalar. |
| `BonusExclude` | `{{bonus_exclude}}` | Har bonus uchun mijoz yoki mahsulot istisnosi. |
| `BonusLimit` | `{{bonus_limit}}` | Kvota: max sovgʻa per mijoz / per sana / per agent. |
| `BonusFilial` | `{{bonus_filial}}` | Multi-branch tenantlar uchun branch scoping. |
| `BonusAgent` | `{{bonus_agent}}` | Promo’ni agentlar roʻyxati bilan cheklash. |
| `BonusCity` | `{{bonus_city}}` | Promo’ni shaharlar roʻyxati bilan cheklash. |
| `BonusOrder`, `BonusOrderDetail`, `BonusOrderHistory` | snapshots | Materialized per-buyurtma natijalar — savat saqlanganda bir marta yoziladi. |

**CRUD UI:** `/settings/bonus/admin`. Kontroller: `BonusController.php`.

**RBAC:** `operation.settings.bonus`.

**Cross-module oʻqishlar:** buyurtma yaratish (`orders/EditController::checkBonus`, `vs/CreateOrderController`), mobil API `api3` va `api4` buyurtma endpointlari, `report/Bonus*Controller` ostidagi bonus hisoboti.

**`BONUS_TYPE` maʼlumoti (`Bonus::$bonusTypes`’dagi literal qiymatlar):**

1. miqdor asoslangan — trigger mahsulotlarining miqdor summasi
2. buyurtma summasi asoslangan — sotuv qiymati summasi
3. hajm asoslangan — litr / kg summasi
4. MML mahsulotlari (min per SKU)
5. MML mahsulotlari (max per SKU)
6. MML mahsulotlari (jami)
7. MML kategoriyasi (min per SKU)
8. MML kategoriyasi (max per SKU)
9. MML kategoriyasi (jami)
10. blok bonus (butun blok) — toʻliq qutini sotib olish
11. blok bonus (jami) — qutilar boʻylab summa

**Gotcha’lar:**
- `BONUS_PRODUCTS` sovgʻa mahsulot ID’larining vergul-roʻyxati — bir nechta sanab oʻtilganda agent checkout’da birini tanlaydi (yoki motor `MANUAL` tomonidan boshqarilgan eng arzonni avtomatik tanlaydi).
- `IS_PUBLIC='Y'` har bir mijoz promo’ni koʻrishini anglatadi; `IS_PUBLIC='N'` include flag inversiyali `BonusExclude`’da sanab oʻtilgan mijozlarga cheklaydi (semantika "`IS_PUBLIC=N`’da exclude jadval include-list sifatida ishlaydi" — tarixiy gʻalatilik).
- `ONLY_ONE_TIME=1` miqdorlar koʻp uchun ruxsat bersa ham, promo’ni buyurtma uchun bitta trigger’ga cheklaydi.
- `MAX_BONUS` bitta buyurtma uchun sovgʻa soni cheklovi.
- `DATE_FROM` / `DATE_TO` qoʻshib oluvchi; `DATE`’si oyna tashqarisidagi buyurtmalar triggerlanmaydi.
- `MANUAL=Y` avtomatik sovgʻa tanlashni oʻtkazib yuboradi — motor sovgʻa roʻyxatini chiqaradi va agent qoʻlda tanlaydi. "Ikki pivo olib bepul stakan oling — rangni tanlang" uchun ishlatiladi.
- `BogO` bayrogʻi legacy buy-one-get-one yorligʻi uchun mavjud.
- `PARENT` bonuslarni zanjirlaydi (bir bonusning sovgʻasi boshqa bonusning triggeri boʻladi).

## 6. Chegirma qoidalari (Skidka)

Bonus’ning singlisi-motor — bir xil shakl, lekin natija — sovgʻa emas, narx pasaytirishi.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `Skidka` | `{{skidka}}` | Chegirma headeri. |
| `SkidkaRelation` | `{{skidka_relation}}` | Cross-mahsulot trigger xaritasi. |
| `SkidkaExclude` | `{{skidka_exclude}}` | Istisno qilingan mahsulotlar yoki mijozlar. |
| `SkidkaBudget` | `{{skidka_budget}}` | Har promo uchun byudjet konverti. |
| `SkidkaFilial`, `SkidkaAgent`, `SkidkaStore` | scoping | Filiallar, agentlar yoki omborlarga cheklash. |
| `SkidkaManual`, `SkidkaManualAgent`, `SkidkaManualFilial` | menejer granti | Nazoratchi maʼlum mijozga beradigan chegirmalar. |
| `SkidkaOrder` | snapshot | Materialized per-buyurtma chegirma qatorlari. |

**CRUD UI:** `/settings/skidka/admin` (qoida asosida), `/settings/skidkaManual/admin` (qoʻlda grantlar). Kontrollerlar: `SkidkaController.php`, `SkidkaManualController.php`.

**RBAC:** `operation.settings.skidka` va `operation.settings.skidkaManual`.

**Cross-module oʻqishlar:** buyurtma yaratish flow’lari, chegirma audit hisoboti, kassa hisoblashuvchisi.

**`SKIDKA_TYPE` maʼlumoti (`Skidka::$skidka`’dagi literal qiymatlar):**

1. miqdor asoslangan
2. buyurtma summasi asoslangan
3. hajm asoslangan
4 / 14 / 6. MML mahsuloti (min son / min summa / jami son)
7 / 9. MML kategoriyasi (min / jami)
10. kit chegirmasi

**Gotcha’lar:**
- `SKIDKA` qatorning `CALC_TYPE`’iga qarab absolyut summa yoki foiz.
- `BUDGET` kumulyativ ravishda majburlanadi — `SkidkaBudget.SPENT` `BUDGET`’dan oshganida chegirma triggerlanishni toʻxtatadi.
- `MIN_SKU` unique-SKU polini majburlaydi (kit chegirmasi triggerlanishi uchun savatda kamida N ta turli mahsulot boʻlishi kerak).
- `NUM_CATEGORIES` — kategoriya asosida MML qoidalari uchun kategoriya-pol counterpart.
- `IS_PUBLIC` semantikasi `Bonus`’ni aks ettiradi (yuqoriga qarang).
- `SkidkaManual`’dagi menejer bergan qoʻlda chegirmalar qoida jadvalini butunlay chetlab oʻtadi — ular toʻgʻridan-toʻgʻri bitta mijozning keyingi N buyurtmalariga qoʻllaniladi va hech qachon sana boʻyicha avtomatik tugamaydi.

## 7. Savdo turlari, kanallar va sotuv nuqtalari

Mijozlarni tasniflaydigan va mahsulotlarni marshrutlaydigan lookup’lar.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `TradeDirection` | `{{trade_direction}}` | Mahsulot daraxti uchun katalog guruhlash (masalan, oziq-ovqat, ichimliklar, uy-roʻzgʻor). Narxlar roʻyxatini biznes yoʻnalishi boʻyicha boʻlish uchun ishlatiladi. |
| `ClientChannel` | `{{client_channel}}` | Savdo kanali tasnifi (HoReCa, anʼanaviy, zamonaviy, B2B). MML va bonus filtrlashni boshqaradi. |
| `ClientCategory` | `{{client_category}}` | Erkin shakldagi kategoriya teg stack’i — narxlash qoidalari va segmentatsiya hisobotlarida ishlatiladi. |
| `ClientClass` | `{{client_class}}` | Klass (A / B / C). AKB segmentatsiya hisobotida ishlatiladi. |
| `ClientType` | `{{client_type}}` | Tur (yuridik, jismoniy). |
| `OutletPlan`, `OutletFact` | `{{outlet_plan}}`, `{{outlet_fact}}` | Davr uchun har sotuv nuqtasi maqsadi va haqiqiy sotuvlari. |

**CRUD UI:** `/settings/tradeDirection`, `/settings/channel`, `/settings/clientCategory`, `/settings/clientClass`, `/settings/clientType`. Kontrollerlar: `TradeDirectionController.php`, `ChannelController.php`, `ClientCategoryController.php`, `ClientClassController.php`, `ClientTypeController.php`.

**RBAC:** `operation.settings.tradeDirection`, `operation.settings.channel`, `operation.settings.clientCategory`, `operation.settings.clientClass`, `operation.settings.clientType`.

**Cross-module oʻqishlar:** kanal/kategoriya boʻyicha segmentlovchi har bir hisobot, `Bonus` va `Skidka` qoida moslagichlari, rejalashtirish modulining sotuv nuqtasi maqsad ekranlari.

**Gotcha’lar:**
- `TradeDirection` ID’lari `Product.TRADE_ID`’dan havola qilinadi — mahsulotlarni savdo yoʻnalishlari oʻrtasida koʻchirish mobil ilovada qaysi katalog sahifa ularni koʻrsatishini jimgina oʻzgartiradi.
- `ClientChannel` shuningdek `CLIENT_CHANNEL`’dagi CSV satr sifatida bonus/skidka qoidalari tomonidan havola qilinadi. ID ustunini qayta nomlash shuning uchun halokatli — har doim yangi qator qoʻshing va qayta bog‘lang, ID’ni mutatsiya qilmang.
- `ClientCategory` va `ClientClass` mustaqil — yagona mijoz ikkalasini ham olib yuradi. Hisobotlar koʻpincha ularni join qiladi.

## 8. Filial va geografik ierarxiya

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `Filial` | `{{filial}}` | Filial qatorining oʻzi: `id`, `domain`, `is_main`, `prefix`, `xml_id`. |
| `FilialDetail` | `{{filial_detail}}` | Har filial uchun manzil, kontakt va soliq ID maydonlari. |
| `Region` | `{{region}}` | Region jadvali — yuqori darajadagi geografik tugun. |
| `City` | `{{city}}` | Shahar jadvali; `Region`’ga foreign key. |
| `StructureFilial` | `{{structure_filial}}` | Filialni ota filialga (bosh ofis, sun'iy yoʻldosh) bogʻlovchi ierarxik daraxt. |
| `ProductFilial`, `FilialProduct` | per-branch mahsulot enable/disable | Mahsulot mavjud boʻlgan har (branch, product) uchun bitta qator. |
| `RoyaltyFilial` | `{{royalty_filial}}` | Filiallararo royalti ulush koeffitsienti. |

**CRUD UI:** filiallarni boshqarish `staff` yoki `filial` admin modulida (sozlamalar sub-sahifasida emas); shahar va region `/settings/city`, `/settings/region` ostida. Kontrollerlar: `RegionController.php`, `CityController.php`.

**RBAC:** `operation.settings.region`, `operation.settings.city`. `Filial`’ni tahrirlash bosh ofis filialida boʻlishni talab qiladi (`FilialComponent::isOnlyFilial()`).

**Cross-module oʻqishlar:** **har bir** filial-aware model. `FilialBehavior` opt-in qilingan jadvallarda har oʻqishga `WHERE FILIAL=:current` bandini kiritadi. `FilialComponent::current()` faol filialni soʻrov domenidan (`sales.acme.uz` vs `tashkent.acme.uz`) hal qiladi.

**Gotcha’lar:**
- `is_main=1` bosh ofisni belgilaydi. Koʻpchilik tahrir amallari shu filialga cheklangan (valyutalar, diler narx turlari, diler yaratish).
- `domain` soʻrov qaysi filialga tegishliligini farqlash uchun ishlatiladigan subdomain. DNS notoʻgʻri sozlangani filiallar oʻrtasida qatorlarni oqizadi.
- `prefix` `XML_ID` yaratish va sd-cs replikatsiya kalitlarida ishlatiladi — hech qachon live filialning prefiksini tahrirlamang.
- Shahar va region mijozlar (`Client.REGION`, `Client.CITY`), bonuslar (`BonusCity`), hududlar (`Territory`) va marshrut rejalashtirish moduli tomonidan havola qilinadi. Bogʻlangan mijozlari boʻlgan regionni olib tashlash hisobotlarni jimgina buzadi.

## 9. Buyurtma sub-statuslari

Yetti kanonik buyurtma statusini toʻldiruvchi erkin shakldagi sub-state teglari.

**Saqlash:** `upload/status_config.txt` (web root ostidagi JSON fayl). Runtime’da uni soʻrov uchun keshlovchi `ServerSettings::substatuses()` orqali oʻqiladi:

```php
// protected/models/ServerSettings.php
public static function substatuses(): array {
    if (is_null(self::$_substatuses)) {
        $filepath = $_SERVER['DOCUMENT_ROOT'] . "/upload/status_config.txt";
        if (file_exists($filepath)) {
            self::$_substatuses = json_decode(file_get_contents($filepath), true);
        }
        if (is_null(self::$_substatuses)) self::$_substatuses = [];
    }
    return self::$_substatuses;
}
```

**CRUD UI:** `/settings/params/index` — dinamik params ekrani `GetSubstatusesAction` va `SaveDynamicParamAction` orqali quvvatlanadigan JSON tahrirlovchini ochib beradi.

**RBAC:** `operation.settings.params`.

**Cross-module oʻqishlar:** `orders/EditController`, `orders/OrdersController`, `order-status.php` view layout’i, sale-detail hisoboti.

**Gotcha’lar:**
- Bu fayl, jadval emas — sd-cs sync uni oʻtkazib yuboradi. Har bir tenant oʻz nusxasini saqlaydi va yangi tenant boʻsh massiv bilan yetkaziladi.
- Sub-status qoʻshish ota statusning allaqachon mavjudligini talab qiladi — JSON shakli ota `STATUS` ID boʻyicha kalitlangan va yorliq satrlari massivi bilan (yuqoridagi kod bloki va har tenant bilan yetkazilgan literal `upload/status_config.txt` namunasiga qarang).
- Mobil ilova roʻyxatni per session keshlaydi — sub-status nomini oʻzgartirish faqat agent qayta sinxronlashganda kuchga kiradi.
- Sub-status oʻzgarishlari status hooklarini triggerlamaydi (royalti hisob-kitobi yoʻq, bildirishnoma fan-out’i yoʻq). Ular faqat UI yorlig'i.

## 10. Soliq va QQS sozlamalari

sd-main alohida soliq stavkasi lugʻat jadvalini saqlamaydi. Buning oʻrniga QQS **har mahsulot uchun** saqlanadi va mijozning soliq ID’si mijozda saqlanadi.

| Ustun | Yashaydi | Maʼnosi |
| --- | --- | --- |
| `Product.VAT_RATE` | `{{product}}` | Bu SKU uchun foiz QQS stavkasi. NULL QQS-ozod degan maʼnoni anglatadi. |
| `Product.EXCISE_RATE`, `Product.EXCISE_RATE_TYPE` | `{{product}}` | Aktsiz boji stavkasi va "foiz vs. mutlaq" bayrogʻi. |
| `Product.IKPU`, `Product.IKPU_PACK_CODE`, `Product.IKPU_UNIT_CODE` | `{{product}}` | Oʻzbekiston fiskal tasniflagichi (IKPU / MXIK). |
| `Product.ETTN_CODE`, `Product.GTIN` | `{{product}}` | E-waybill va global savdo predmeti raqami. |
| `Client.CODE_NDS` | `{{client}}` | Mijozning QQS roʻyxatdan oʻtish ID’si. |

**CRUD UI:** `/settings/product/update` ostidagi mahsulot kartasi — maydonlar "Fiscal" tabida koʻrinadi. Kontroller amali: `settings/SaveProductAction`.

**RBAC:** `operation.settings.product`.

**Cross-module oʻqishlar:** OFD (fiskal maʼlumotlar operatori) integratsiyasi `Product.VAT_RATE`’dan foydalanib kvitansiyalar yozadi; e-waybill eksportchi `ETTN_CODE` va `IKPU`’ni oʻqiydi; `api4/PaymeGoCheckAction` va `PaymeGoPayAction` Payme payload’ida QQS’ni aks ettiradi.

**Gotcha’lar:**
- `VAT_RATE` — decimal ustun — UI’dan yozilgan boʻsh satr rad etiladi (`application.log` xatolariga qarang). Har doim `null`’ga yoki raqamga keltiring.
- QQS roʻyxatdan oʻtgandan QQS-roʻyxatdan oʻtmaganga oʻtuvchi tenant har bir mahsulotning `VAT_RATE`’ini nolga oʻzgartirishi kerak; aks holda OFD integratsiyasi soliq qatorini chiqaradi.
- `Client.CODE_NDS` faqat informatsion — buyurtma QQS olib yurishini boshqarmaydi.

## 11. MML — Must-Match List

Per-kanal majburiy mahsulotlar roʻyxati. sd-main 2026’da maxsus `Mml*` modelni yetkazmaydi — MML mahsulotdagi bayroq plus kategoriya atributi sifatida kodlangan, soʻngra bonus va skidka turlari 4-9 tomonidan baholanadi.

| Ustun | Yashaydi | Maʼnosi |
| --- | --- | --- |
| `Product.IS_MML` | `{{product}}` | Y/N bayrog'i — bu SKU MML savatining qismi. |
| `Product.POWER_SKU` | `{{product}}` | MML savati ichidagi yuqori ustuvor SKU. |
| `Bonus.BONUS_TYPE in (4..9)` | rule | MML baholaydigan bonus shakllari. |
| `Skidka.SKIDKA_TYPE in (4, 6, 7, 9, 14)` | rule | MML baholaydigan chegirma shakllari. |

**CRUD UI:** mahsulot kartasi bayrog'i (`/settings/product/update`); qoida qatorlari `/settings/bonus/admin` va `/settings/skidka/admin` ostida.

**RBAC:** 5 va 6 boʻlimlar bilan bir xil.

**Cross-module oʻqishlar:** doʻkon tekshiruv audit moduli (`audit/StorecheckController` va `adt/StoreCheckController`) — u agent javon ustida tekshirishi kerak boʻlgan MML SKU’larni sanaydi. Webapp katalogi (`onlineOrder/WebappBotController`) MML’ni yuqori qismda guruhlaydi.

**Gotcha’lar:**
- MML qoida turi 4 (min son) savat `VALUE` MML birliklaridan kamroq ushlaganda **bonusni bloklaydi**. Ehtiyot bilan ishlating — bu "hammasi yoki hech narsa".
- MML kategoriya qoidalari (7, 9) kategoriyani maxsus kategoriya tegidan emas, `Product.PRODUCT_CAT_ID`’dan oʻqiydi. Mahsulotni qayta kategoriyalash audit tarixini bekor qiladi.
- Mobil ilova sync MML roʻyxatini alohida lugʻat sifatida itarmaydi; u `Product.IS_MML='Y'`’ni filtrlash orqali uni uchayotganda qayta quradi.

## 12. KPI shablonlari

Bonus-pool hisob-kitobi uchun qayta foydalanish mumkin boʻlgan formula shablonlari.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `KpiTaskTemplate` | `{{kpi_task_template}}` | Bitta formula qatori — koʻrsatkich, ogʻirlik, maqsad, toʻlov egri chizigʻi. |
| `KpiTaskTemplateGroup` | `{{kpi_task_template_group}}` | Rol yoki agent havzasiga belgilangan shablonlar to‘plami. |
| `KpiTask` | `{{kpi_task}}` | Shablonning per-agent per-davr nusxasi (davr ochilganda yaratiladi). |
| `Kpi`, `KpiGroup`, `KpiGroupLink` | legacy KPI jadvallari | Eski tekis KPI jadvallari — shablon motori foydasiga bosqichma-bosqich olib tashlanmoqda. |
| `ExpeditorKpiSetup`, `ExpeditorKpiJob` | ekspeditor varianti | Yetkazib berish haydovchilari uchun alohida KPI konfiguratsiyasi (har tushishda toʻlanadi). |

**CRUD UI:** `/settings/kpi*` admin sahifalari. Shablon dizayneri `modules/settings/views/kpi*` ostida yashaydigan SPA.

**RBAC:** `operation.settings.kpi`.

**Cross-module oʻqishlar:** dashboard `kpi/*` kontrollerlari, davr-yopilishi batch job (davr yopilishi har faol shablondan `KpiTask`’ni instansiyalaydi), payroll eksportchi.

**Gotcha’lar:**
- Shablonlar `TIMESTAMP_X` boʻyicha versiyalangan — davr ochilgandan keyin shablonni tahrirlash ishlayotgan `KpiTask` qatorlarini orqaga oʻzgartirmaydi.
- Bonus-pool formulasi shablondagi JSON `formula` maydoni sifatida kodlangan (KPI baholovchi tomonidan tahlil qilinadi). Notoʻgʻri kotirovkalangan JSON agentning toʻlovini jimgina nolga aylantiradi.
- Shablon "rol + filial + shahar" kesishuvini maqsad qilishi mumkin — ustunni boʻsh qoldirish "barcha qiymatlar mos keladi"’ni anglatadi, bu koʻpincha kutilmagan.
- Ekspeditor KPI alohida stack (`ExpeditorKpiSetup`), chunki yetkazib berish haydovchilari per-davr maqsadlariga ega emas — ular har tushishda toʻlanadi.

## 13. Tashrif rejasi

Haftalik tashrif jadvallari — qaysi agent qaysi mijozni qaysi hafta kuni tashrif qiladi.

| Model | Jadval | Maqsadi |
| --- | --- | --- |
| `Plan` | `{{plan}}` | Header — nomi, oyi, yili, bajarish maqsadi. |
| `PlanProduct` | `{{plan_product}}` | Reja uchun mahsulot aralashmasi maqsadi (avval bu SKU’larni itaring). |
| `AgentPlan` | `{{agent_plan}}` | Per-agent haftalik takrorlanish — qaysi mijozlar qaysi hafta kunida. |
| `OutletPlan` | `{{outlet_plan}}` | Per-sotuv nuqtasi oylik maqsad hajmi (sotuv maqsadi). |
| `OutletFact` | `{{outlet_fact}}` | Haqiqiy sotuvlar — davr yopilishida buyurtma protsessori tomonidan toʻldiriladi. |
| `DoPlanning` (eskirgan) | — | Legacy rejalashtirish modeli, faqat read-only tarix uchun saqlangan. |

**CRUD UI:** `/planning/plan` va `/planning/outlet`. (Legacy `/settings/plan` `.obsolete`.) Kontrollerlar: `planning/OutletController`, marshrut rejalashtirish ekranlari.

**RBAC:** `operation.planning.plan`, `operation.planning.outlet`.

**Cross-module oʻqishlar:** GPS moduli agentning haqiqiy marshrutini rejaga taqqoslaydi; kunlik hisobot motori oʻtkazib yuborilgan tashriflarni belgilaydi; menejer dashboardi fakt-vs-reja farqlarini koʻrsatadi.

**Gotcha’lar:**
- `Plan.PLAN` — davr uchun rejalashtirilgan mijoz ID’larining vergul-roʻyxati. Live rejani oyning oʻrtasida tahrirlash mobil ilova keshlaydigan tashrif ketma-ketligi indekslarini qayta raqamlaydi.
- `AgentPlan` hafta kuni bayroqlarini bitfield satr sifatida olib yuradi — bit 1 dushanba, bit 7 yakshanba. Mobil ilova aniq yetti belgini kutadi; qisqa satrlar "reja yoʻq" sifatida koʻriladi va mijozlar roʻyxati agent ekranidan yoʻqoladi.
- `OutletPlan` oy boshida oʻrnatiladi va davr-yopilishida muzlatiladi. Uni oy oʻrtasida oʻzgartirish dashboardning fakt-vs-reja nisbatini buzadi.

## 13a. Bonus vs Skidka — qachon qaysi birini ishlatish

Ikkala motor diskda deyarli bir xil koʻrinadi. sd-main operatorlari amalda foydalanadigan asosiy qoida:

- Trigger inventarni isteʼmol qilganda **Bonus**’ni tanlang: "10 shisha sotib oling, 1’ni bepul oling". Bepul birlik buyurtmaga nol narxli qator sifatida boradi va stockdan ayriladi.
- Hech narsa sovgʻa qilinmaganda, faqat pul boʻlganda **Skidka**’ni tanlang: "10 shisha sotib oling, 5 foiz chegirma oling". Chegirma mavjud qatorga qoʻllaniladi — qoʻshimcha stock harakati yoʻq.
- Koʻp-mahsulotli trigger alohida SKU sovgʻa qilmagan boʻlsa, **Bonus turi 10** (blok)’dan koʻra **Skidka turi 10** (kit)’ni tanlang.
- Bitta mijoz uchun (masalan, strategik bitim) narxlashni bekor qilishni xohlaydigan menejer override boshqa mijozlarga sizib chiqmasligi uchun `Skidka`’ni tahrirlamasdan `SkidkaManual`’ni ishlatishi kerak.

`BonusOrder` va `SkidkaOrder` materialized jadvallari qaysi qoida ishlaganligi va motor nimani hisoblaganligi audit izini olib yuradi. Agent "yoʻqolgan sovgʻa" yoki "notoʻgʻri chegirma" haqida shikoyat qilganda birinchi qaragan joy.

## 14. Migratsiya maslahatlari (Excel va yangi tenant urug‘i)

Bu jadvallarni bulk-yuklashda (Excel import, `Smartup` sync yoki egachi tenantdan `Smartup5x`) bu tartibga rioya qiling:

1. **Avval Filial.** Hammasidan oldin filial qatorini va uning `FilialDetail`’ini yarating. Yomon filial ulanishi har bir keyingi qoʻshilishni buzadi, chunki `FilialBehavior` faol filial boʻyicha oʻqishlarni filtrlaydi.
2. **Region keyin City keyin Territory.** Foreign-key zanjiri. Shaharlar regionlarga havola qiladi; mijozlar shaharlarga havola qiladi.
3. **Currency, soʻngra PriceType, soʻngra Price.** PriceType valyuta talab qiladi; Price narx turi va mahsulotga muhtoj.
4. **TradeDirection keyin Product.** Mahsulotlar savdo yoʻnalishiga havola qiladi.
5. **ClientCategory, ClientClass, ClientChannel, ClientType.** Mijozlar import qilinmasdan oldin barcha toʻrttasi mavjud boʻlishi kerak (mijozlar barcha toʻrttasiga havola qiladi).
6. **Cashbox Currency tahriridan oldin va har qanday moliya importidan oldin.** Cashbox yaratish valyuta tomonidan himoyalangan.
7. **Bonus va Skidka oxirgi.** Ikkalasi ham mahsulot, mijoz, valyuta, kanal va shaharga havola qiladi — ular har bir lookup oʻrnatilgandan keyin import qilinishi kerak.
8. **KPI shablonlari va Tashrif rejalari eng oxirida.** Ular allaqachon yuklangan boʻlishi kerak boʻlgan agentlar (foydalanuvchilar) va mijozlarga havola qiladi.

Bulk yuklashdan keyin tavsiya etilgan tekshirishlar:

- Keshlangan mahsulotlar roʻyxatini qayta qurish uchun `Catalog::warmupAll()`’ni ishga tushiring — bunsiz mobil ilova eskirgan narx turlarini koʻradi.
- Domain-to-branch resolver yangi qatorni olishi uchun har qanday `Filial` qoʻshilgandan keyin `FilialComponent::invalidateCache()`’ni qayta ishga tushiring.
- `/settings/priceType/admin`’ni oching va har faol narx turi `Price`’da kamida bir qatorga ega ekanligini tasdiqlang — boʻsh narx turlari mobil UI’da jimgina qoʻlda rejimga qaytadi.
- Admin paneldan dry buyurtmani ishga tushiring va `Bonus`, `Skidka` va `MML` shakllari kutilganidek baholanishini tasdiqlang. Materialized jadvallar (`BonusOrder`, `SkidkaOrder`) qaysi qoidalar ishlaganini ochib beradi.
- Bitta agent qurilmasini tenantga sinxronlashtiring va `status_config.txt` sub-statuslari yuklanishini tasdiqlang — yetishmagan fayl sub-status dropdown’ni jimgina oʻchiradi.
- Davr yopish ekranini oching va har faol shablon uchun har agent uchun bitta `KpiTask` qatori yaratilganligini tasdiqlang.

Nihoyat — **yangi tenantni urugʻlashda** bu jadvallarni qoʻlda yaratishdan koʻra, `Smartup5x` cross-tenant copier orqali maʼlum-yaxshi shablon tenantni klonlashni afzal koʻring. Copier barcha foreign-key havolalarini saqlaydi va `XML_ID` ustunlarini avtomatik qayta prefiks qiladi. Qoʻlda qurilgan tenantlar odatda runtime mavjud deb kutgan `BonusOrder` / `SkidkaOrder` materialized jadvallarini oʻtkazib yuboradi (boʻsh yaxshi, yetishmagan emas).

## 15. Tez maʼlumotnoma — kontrollerlar va kirish satrlari

| Guruh | Kontroller | Admin URL | Kirish satri |
| --- | --- | --- | --- |
| Narx turlari | `PriceTypeController` | `/settings/priceType/admin` | `operation.settings.priceType` |
| Narxlar (per mahsulot) | `PricesController` | `/settings/prices/index` | `operation.settings.price`, `operation.settings.changePrice` |
| Valyutalar | `CurrencyController` | `/settings/currency/admin` | `operation.settings.currency` |
| Kassalar | (`clients/FinansController`’ga oʻrnatilgan) | `/clients/finans/*` | `KASSIR`, `ACCESS_CASHBOX` bayrogʻi bilan rol himoyalangan |
| Bonuslar | `BonusController` | `/settings/bonus/admin` | `operation.settings.bonus` |
| Chegirmalar (qoida) | `SkidkaController` | `/settings/skidka/admin` | `operation.settings.skidka` |
| Chegirmalar (qoʻlda) | `SkidkaManualController` | `/settings/skidkaManual/admin` | `operation.settings.skidkaManual` |
| Savdo yoʻnalishi | `TradeDirectionController` | `/settings/tradeDirection/admin` | `operation.settings.tradeDirection` |
| Mijoz kanali | `ChannelController` | `/settings/channel/admin` | `operation.settings.channel` |
| Mijoz kategoriyasi | `ClientCategoryController` | `/settings/clientCategory/admin` | `operation.settings.clientCategory` |
| Mijoz klassi | `ClientClassController` | `/settings/clientClass/admin` | `operation.settings.clientClass` |
| Mijoz turi | `ClientTypeController` | `/settings/clientType/admin` | `operation.settings.clientType` |
| Region | `RegionController` | `/settings/region/admin` | `operation.settings.region` |
| Shahar | `CityController` | `/settings/city/admin` | `operation.settings.city` |
| Filial | filial admin (staff moduli) | `/staff/filial/*` | faqat bosh ofis filiali |
| Sub-statuslar | `ParamsController` (params SPA) | `/settings/params/index` | `operation.settings.params` |
| Mahsulot (QQS, IKPU) | `ProductController` va `ViewController` | `/settings/product/update` | `operation.settings.product` |
| Bonus / Skidka (MML) | `BonusController`, `SkidkaController` | yuqoridagidek | yuqoridagidek |
| KPI shablonlari | `kpi/*` kontrollerlari | `/settings/kpi/*` | `operation.settings.kpi` |
| Tashrif rejasi | `planning/OutletController` (va marshrut rejalovchi) | `/planning/outlet/*` | `operation.planning.plan`, `operation.planning.outlet` |

## Bogʻliq maʼlumotnomalar

- [Settings moduli umumiy maʼlumoti](../../modules/settings.md)
- [Global server bayroqlari](./index.md)
- [Filial konsepsiyasi](../../concepts/filial.md)
- [Davrni yopish mexanikasi](../../concepts/period-close.md)
- [KPI davr yopish mexanikasi](../../concepts/period-close.md)
