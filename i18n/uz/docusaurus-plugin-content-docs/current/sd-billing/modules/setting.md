---
sidebar_position: 13
title: "setting · ma'lumotnoma ma'lumotlari va tizim jurnali"
audience: Backend muhandislari, QA, HQ adminlari, sales-admin
summary: 7 kontroller, 19 amal. Ilova bo'ylab ma'lumotnoma ma'lumotlari — shaharlar, davlatlar, valyutalar, tasniflar, foydalanuvchilar + rollar + tokenlar, plus tizim-harakat jurnali ko'ruvchisi.
topics: [sd-billing, setting, reference-data, currency, country, city, classification, user, system-log]
---

# `setting` moduli

`sd-billing/protected/modules/setting/` — **ma'lumotnoma ma'lumotlari moduli**. sd-billing'ning deyarli har bir sahifasi undan o'qiydi — davlat, shahar, valyuta, foydalanuvchi rollari. U shuningdek tizim-harakat jurnal ko'ruvchisi va foydalanuvchi / rol / API-token admin'ni joylashtiradi.

Yengil (7 kontroller, 19 amal), lekin yuk ko'taruvchi — bu yerda urug' jadvalini buzing va ko'pchilik operation va report modullari sirtidagi dropdownlar buziladi.

## Kontrollerlar katalogi

| Kontroller | Maqsadi | Amallar | Saqlash |
|---|---|---:|---|
| `CityController` | Davlatga ko'lamlangan shahar katalogi CRUD. | 4 | `d0_city` |
| `CountryController` | Davlat katalogi CRUD. | 4 | `d0_country` |
| `CurrencyController` | Valyuta katalogi CRUD + CBU/CBR/NBKR dan FX kurs qayta yuklash. | 4 | `d0_currency` |
| `ClassificationController` | Umumiy "tasniflash" qidiruvi (diler segmentlash teglari). | 4 | `d0_classification` |
| `UserController` | HQ foydalanuvchi, rol va API-token admin. Amal sinflariga delegatsiya qiladi. | 5 sub-amal | `d0_user`, `d0_user_role`, `d0_api_token` |
| `SystemLogController` | Faqat o'qish uchun tizim-harakat jurnal ko'ruvchisi. | 1 | `d0_system_log` |
| `ViewController` | `UserController` uchun lending sahifa renderi. | 1 | yo'q |

Jami: ham `actionFoo` usullari ham `actions()` ga xaritalangan amal sinflarini hisoblaganda 19 yozuv. Manba: `protected/modules/setting/controllers/*Controller.php` va `protected/modules/setting/actions/user/*`.

## Umumiy mexanikalar

Har bir ma'lumotnoma ma'lumotlari kontrolleri 4 amalli CRUD: `Index`, `GetData`, `CreateOrUpdate`, `Delete`. CRUD shakli to'rttalasi uchun ham (City, Country, Currency, Classification) bu bo'lim spetsifikatsiya bo'lishi uchun yetarli darajada bir xil.

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ foydalanuvchisi
  participant C as ma'lumotnoma ma'lumotlari kontrolleri
  participant DB as d0_ (HQ DB)

  U->>C: GET /setting/<ctrl>/index
  C->>DB: dropdownlar uchun SELECT
  C-->>U: Vue ro'yxat + forma modal
  U->>C: POST /setting/<ctrl>/getData
  C->>DB: sahifalangan SELECT
  C-->>U: JSON qatorlar
  U->>C: POST /setting/<ctrl>/createOrUpdate
  C->>DB: INSERT yoki UPDATE
  C-->>U: {success, message}
  U->>C: POST /setting/<ctrl>/delete
  C->>DB: DELETE (havola tekshiruvi bilan)
  C-->>U: {success}
```

Kirish kalitlari barchasi `operation.setting.*` ostida yashaydi:

| Kontroller | Kirish kaliti |
|---|---|
| `CityController` | `operation.setting.city` |
| `CountryController` | `operation.setting.country` |
| `CurrencyController` | `operation.setting.currency` |
| `ClassificationController` | `operation.setting.classification` |
| `UserController` | `operation.setting.user` |
| `SystemLogController` | `operation.setting.systemlog` |
| `ViewController::actionUser` | `operation.setting.user` |

## Kontrollerlar tafsilotda

### `CountryController` (4 amal)

Manzil ierarxiyasining asosi. Davlat qatorlariga City, har bir Diler, Tariff va HQ foydalanuvchining `COUNTRY_IDS` (davlat darajasidagi RBAC ko'lami) tomonidan murojaat qilinadi. Bog'liqliklarga ega davlatni o'chirish rad etiladi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Davlat ro'yxati sahifasini render qilish. |
| `actionGetData` | Sahifalangan davlat qatorlari. |
| `actionCreateOrUpdate` | Upsert `(name, short_code, currency_id, default_city_id?)`. |
| `actionDelete` | Davlatni o'chirish. Agar `City`, `Diler` yoki `Tariff` qatori unga murojaat qilsa rad etadi. |

### `CityController` (4 amal)

`(country, region?)` juftiga ko'lamlangan shahar qatorlari. Har bir diler qatori, region darajasidagi hisobotlar, diler qora ro'yxat filtri tomonidan ishlatiladi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Ro'yxat sahifasi — davlat bo'yicha filtr. |
| `actionGetData` | Davlat nomi bilan birlashtirilgan sahifalangan shahar qatorlari. |
| `actionCreateOrUpdate` | Upsert `(name, country_id, region?, lat?, lng?)`. |
| `actionDelete` | Shaharni o'chirish. Agar `Diler` qatori unga murojaat qilsa rad etadi. |

### `CurrencyController` (4 amal)

Valyuta katalogi + FX kurs yangilash. `actionReload` bu kontrollerda yagona CRUD bo'lmagan amal — u har bir valyutaga bog'langan davlat uchun (UZS → CBU, RUB → CBR, KGS → NBKR, KZT → NBK) bugungi kursni markaziy bank API dan tortib oladi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Valyuta ro'yxati sahifasi. |
| `actionGetData` | Bugungi FX kursi bilan sahifalangan valyuta qatorlari. |
| `actionCreateOrUpdate` | Upsert `(name, short, country_id, decimals?)`. |
| `actionReload` | Markaziy bank API dan bugungi FX kursni olish va `d0_currency.RATE` ni yangilash. Cron-friendly — jarayon ichidagi rejalashtiruvchidan chaqirilganda avtorizatsiyani qabul qilmaydi. |

Ko'p valyutali diler to'lovlariga FX kurs qanday qo'llanilishi uchun [balance-and-money-math](/docs/sd-billing/balance-and-money-math) ga qarang.

### `ClassificationController` (4 amal)

Umumiy tasniflash jadvali — sales-admin tomonidan dilerlarni segmentlash uchun ishlatiladigan teg lug'ati (masalan, "VIP", "At-risk", "Strategic", "Pilot"). Erkin shaklli: Classification qatori shunchaki `(id, name, code, type?, color?)`. Dilerga qo'llanilgan munosabat `d0_diler_classification` da.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Ro'yxat sahifasi. |
| `actionGetData` | Sahifalangan tasniflash qatorlari. |
| `actionCreateOrUpdate` | Tasniflash tegini upsert. |
| `actionDelete` | Tegni o'chirish. Agar biron diler u bilan teglangan bo'lsa rad etadi. |

### `UserController` (5 sub-amal)

HQ foydalanuvchi, rol va API-token admin. `actions/user/` dagi beshta amal sinfiga xaritalanadigan oddiy `Controller`. `actionIndex` yo'q — render qobiq `ViewController::actionUser` da yashaydi.

| Amal kaliti | Sinf | Maqsadi |
|---|---|---|
| `get-users` | `GetUsersAction` | Rol + faol bayrog'i bilan sahifalangan foydalanuvchi ro'yxati. |
| `create-user` | `CreateUserAction` | HQ foydalanuvchisini qo'shish. Parolni xeshlaydi, ixtiyoriy ravishda `COUNTRY_IDS` ga ko'lamlaydi. |
| `update-user` | `UpdateUserAction` | Foydalanuvchi, rol, ko'lamlarni tahrirlash. |
| `get-roles` | `GetRolesAction` | Rol lug'atini (`d0_role`) qaytaradi. |
| `create-token` | `CreateTokenAction` | Foydalanuvchi uchun API token chiqarish. [API moduli](/docs/sd-billing/modules/api) tomonidan ishlatiladi (litsenziya push). |

URL shakli `-` ni ishlatadi (`/setting/user/create-user`), chunki `actions()` xaritasidagi amal kalitlari `-` ni ishlatadi.

### `SystemLogController` (1 amal)

Faqat o'qish uchun tizim-harakat jurnali ko'ruvchisi. Jurnallar boshqa kontrollerlar tomonidan sezgir yozish nuqtalarida `SystemLog::log(...)` orqali yoziladi (to'lov o'chirish, qora ro'yxatga qo'shish, faol obunada paketni tahrirlash va h.k.).

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Jurnal jadvalini render qiladi. Filtrlar: `(from_date, to_date, users[])`. Standart oraliq = faqat bugun. `id DESC` bo'yicha tartiblangan. |

Yozish amallari yo'q — jurnal faqat ichkarida qo'shiladi. O'chirish endpointi yo'q; eski qatorlar alohida retention cron tomonidan tozalanadi (bu modulda emas).

### `ViewController` (1 amal)

Sof render qobig'i.

| Amal | Maqsadi |
|---|---|
| `actionUser` | Foydalanuvchi-admin Vue qobig'ini render qiladi. Ma'lumotlarni yuklamaydi — front-end mount paytida `UserController::get-users` ni chaqiradi. |

## Boshqa modullar bilan aloqa nuqtalari

`setting/*` dan o'qishlar deyarli har bir moduldan keladi:

| O'qiyotgan | Nimani o'qiydi |
|---|---|
| `operation/PaymentController`, `operation/PackageController`, `operation/RelationController` va h.k. | `Country`, `City`, `Currency` dropdownlari. |
| `operation/ViewController::actionBlacklist` | `Country`, `City`, `Currency`, sotuvchilar (`User` dan). |
| `report/*` | Davlat/shahar filtr dropdownlari; KA-menejer ro'yxati uchun `User`. |
| `directory/Diler` | `Country`, `City`, `Currency` ga FK. |
| `api` moduli | `CreateTokenAction` api/v1 litsenziya push tomonidan ishlatiladigan bearer chiqaradi. |
| `dashboard` | Davlat / valyuta filtr selektorlari. |

Bu modul yozishlari `d0_country`, `d0_city`, `d0_currency`, `d0_classification`, `d0_user`, `d0_user_role`, `d0_api_token` bilan cheklangan — modullar aro yozishlar yo'q.

## Tuzoqlar

- **`CurrencyController::actionReload` cron orqali chaqirilishi mumkin.** Jarayon ichidagi rejalashtiruvchidan chaqirilganda avtorizatsiyani qabul qilmaydi — uni ommaviy marshrutda ochib bermang. U markaziy bank HTTP chaqiruvi davomida ham blokirovka qiladi; cron'ni cheklang, partiyalamang.
- **O'chirish rad etiladi, yumshoq emas.** Country / City / Currency / Classification barchasi havola tekshiruvi bilan qattiq o'chiradi. Biriktirilgan dilerlari bo'lgan davlatni o'chirishga urinish xabar bilan `{success: false}` qaytaradi — bu jadvallarda `IS_DELETED` bayrog'i yo'q.
- **`SystemLogController` da sahifalash chegarasi yo'q.** Foydalanuvchi filtri siz keng sana oralig'i barcha mos qatorlarni PHP xotirasiga tortadi. Band HQ uchun foydalanuvchi bo'yicha ko'lamlang yoki 1 kunlik oynani ishlating — back-end chegarasi yo'q.
- **`UserController::create-token` tokenni ochiq matnda bir marta qaytaradi.** Javobdan keyin token `d0_api_token` da xeshlanadi va boshqa olinmaydi. Yo'qolgan bo'lsa, yangisini chiqaring.
- **`get-roles` `d0_role` dan o'qiladi, konstantadan emas.** Yangi rol qo'shish `d0_role` da qator kiritishni + RBAC matritsasida shu rol uchun kirish kalitlarini yozishni anglatadi. Yangilash uchun enum yo'q.
- **Country `short_code` FX manba kaliti.** `CurrencyReload` qaysi markaziy bankni tortishni tanlaganda, u davlatning `short_code` (UZ→CBU, RU→CBR, KG→NBKR, KZ→NBK) bo'yicha marshrutlaydi. Noto'g'ri yozilgan qisqa kod jim ravishda noto'g'ri bankni tanlaydi — yoki hech qaysisini.
- **Shahar kengligi/uzunligi null bo'lishi mumkin.** Ba'zi hisobotlar shahar xarita-pini bo'yicha guruhlaydi; NULL koordinatalari bo'lgan qatorlar bu hisobotlardan tushib ketadi, ularni muvaffaqiyatsiz qilish o'rniga. Front-end himoya qilishi kerak.
- **`Classification` erkin shaklli teg lug'ati.** Ierarxiya yo'q — sub-tasniflar mijoz tomondan amalga oshirilishi kerak. Har bir o'quvchini audit qilmasdan `parent_id` ustunini qo'shmang.
- **`ViewController::actionUser` da ma'lumot yuklash yo'q.** Barcha admin o'qishlari `UserController::get-users` orqali boradi. Front-end tarmoq panelidagi bo'sh sahifalarni qidiring, View qobig'ida emas.

## Shuningdek qarang

- [operation moduli](/docs/sd-billing/modules/operation) — davlat/valyuta dropdownlarining eng og'ir o'quvchisi
- [report moduli](/docs/sd-billing/modules/report) — Country/City/User ni filtr manbalari sifatida ishlatadi
- [balance-and-money-math](/docs/sd-billing/balance-and-money-math) — valyuta kurslari qanday qo'llaniladi
- [auth-and-access](/docs/sd-billing/auth-and-access) — `d0_user`, `d0_role` va `d0_api_token` RBAC bilan qanday o'zaro ta'sir qiladi
- [api-reference](/docs/sd-billing/api-reference) — `d0_api_token` orqali autentifikatsiya qiluvchi endpointlar
- [subscription-flow](/docs/sd-billing/subscription-flow) — tarif matematikasi uchun Currency ga tayanadi
