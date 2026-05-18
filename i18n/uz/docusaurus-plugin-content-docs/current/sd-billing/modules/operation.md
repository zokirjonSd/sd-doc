---
sidebar_position: 11
title: "operation · HQ admin moduli"
audience: Backend muhandislari, QA, HQ ops, sales-admin
summary: 10 kontroller, 41 amal / sub-amal. Kundalik HQ admin sirti — paketlar, tariflar, obunalar, to'lovlar, diler qora ro'yxati va mijoz bildirishnomalari rejalashtiruvchisi. Litsenziya katalogi diler defteri bilan uchrashadigan joy.
topics: [sd-billing, operation, hq-admin, subscription, payment, package, tariff, blacklist, notification]
---

# `operation` moduli

`sd-billing/protected/modules/operation/` — sd-billing'ning **HQ-admin
sirti**. SalesDoctor ops foydalanuvchisi bosadigan deyarli har bir
klaviatura yorlig'i bu yerda yashaydi — diler nima uchun to'layotganini
aniqlash (Package, Tariff), ularning to'lganini qayd qilish (Payment,
Subscription), qo'llab-quvvatlashdan olib tashlash (Blacklist) va
qora ro'yxatga tushishdan oldin ularni ogohlantiruvchi xabarlarni
rejalashtirish (Notification).

Bu sahifa **umumiy ko'rinish** — filtr formalari, SQL, skrinshotlar va
chekka holatlar uchun har bir kontroller workflow sahifalariga qarang.

## Kontrollerlar katalogi

10 ta kontroller. Olti tasida allaqachon maxsus workflow sahifa bor;
qolgan to'rtta — `PackageSMPro`, `SubscriptionSMPro`, `Relation` va
`View` — quyida inline hujjatlashtirilgan.

| Kontroller | Maqsadi | Amallar | Workflow sahifasi |
|---|---|---:|---|
| `PaymentController` | Dilerga yo'naltirilgan to'lov defteri CRUD (naqd kirish tomoni). | 4 | [operation-payment](/docs/sd-billing/workflows/operation-payment) |
| `SubscriptionController` | Diler bo'yicha faol obunalar — yaratish, almashtirish, bonus hisoblash, o'chirish. | 7 | [operation-subscription](/docs/sd-billing/workflows/operation-subscription) |
| `PackageController` | Paket katalogi (litsenziya to'plamlari, davomiyliklar, qo'shimchalar). | 4 | [operation-package](/docs/sd-billing/workflows/operation-package) |
| `TariffController` | Tarif matritsasi — har bir paket har bir davlat/valyuta uchun qancha turadi. | 4 | [operation-tariff](/docs/sd-billing/workflows/operation-tariff) |
| `BlacklistController` | Diler qora ro'yxat qo'shish/olib tashlash/ro'yxat — litsenziya yangilashni darvozalaydi. | 3 | [operation-blacklist](/docs/sd-billing/workflows/operation-blacklist) |
| `NotificationController` | Diler bildirishnoma qoidalari + yuboruvchi (eslatma, tugash ogohlantirishlari). | 10 | [operation-notification-rules](/docs/sd-billing/workflows/operation-notification-rules) |
| `PackageSMProController` | SMPro / chatbot paket katalogi (Package dan chiqarib olingan). | 4 | — (quyida qarang) |
| `SubscriptionSMProController` | SMPro / chatbot obuna defteri. | 4 | — (quyida qarang) |
| `RelationController` | Diler-paket tayinlash ("dilerga qaysi paketlar taklif qilinadi"). | 5 | — (quyida qarang) |
| `ViewController` | Nozik lendinglar — tarif indeksi, qora ro'yxat indeksi. | 2 | — (quyida qarang) |

Jami: ham `actionFoo` usullari ham `actions()` ga xaritalangan amal sinflarini hisoblaganda 47 yozuv. Manba: `protected/modules/operation/controllers/*Controller.php` va `protected/modules/operation/actions/*/`.

## Umumiy mexanikalar

Operation moduli **HQ defter DB** ni o'qiydi/yozadi — `d0_payment`,
`d0_subscription`, `d0_package`, `d0_diler`, `d0_dealer_blacklist`,
`d0_notification` jadvallari. Bu yerda har bir ijarachi uchun fan-out
yo'q — sd-billing bu jadvallar uchun ijarachidir.

Har bir kontroller bir xil Yii-1 shakliga amal qiladi:

1. `actionIndex` filtr/ro'yxat sahifasini render qiladi. Dropdown
   ma'lumotlari `Country`, `City`, `Currency`, `Diler`, `Distributor`,
   `Package`, `User` ga qarshi `QueryBuilder::selectAll()` bilan
   yig'iladi.
2. Vue jadvali POST orqali filtr JSON bilan `actionGetData` ga uradi.
3. Mutatsiyalar `actionCreateOrUpdate` (upsert) va `actionDelete` /
   `actionDeleteOne` orqali boradi.
4. Har bir amalning yuqorisida `Access::check('operation.<area>.<key>',
   Access::SHOW|CREATE|UPDATE|DELETE)` bilan kirish tekshiriladi.
5. `VController` (Vue asosida) JSON konvertini boshqaradi; legacy
   kontrollerlari oddiy `Controller` ni meros qilib oladi va twig/PHP
   ko'rinishlarini to'g'ridan-to'g'ri render qiladi.

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ foydalanuvchisi
  participant W as operation kontrolleri
  participant DB as d0_ defter DB
  participant N as Notification cron

  U->>W: GET /operation/<ctrl>/index
  W->>DB: dropdown ma'lumotlari (Country, Currency, Diler, ...)
  W-->>U: HTML + Vue qobiq
  U->>W: POST /operation/<ctrl>/getData (filtrlar)
  W->>DB: QueryBuilder orqali SQL
  W-->>U: JSON qatorlar
  U->>W: POST /operation/<ctrl>/createOrUpdate
  W->>DB: BEGIN; INSERT/UPDATE; COMMIT
  W-->>U: {success, message}
  N->>DB: SELECT d0_notification WHERE due
  N->>DB: send + mark COMPLETED
```

## Package → Tariff → Subscription → Payment kaskadi

To'rtta asosiy jadval qat'iy chapdan o'ngga kaskad hosil qiladi:

```mermaid
flowchart LR
  A[d0_package<br/>litsenziya to'plami SKU] --> B[d0_tariff<br/>davlat / valyuta bo'yicha narx]
  B --> C[d0_subscription<br/>diler paketni N oyga faollashtiradi]
  C --> D[d0_payment<br/>obunaga bog'langan naqd hodisa]
  D -.tugagan va to'lanmagan.-> E[d0_dealer_blacklist<br/>qo'llab-quvvatlash to'xtatilgan]
  E -.bloklash oldidan ogohlantirish.-> F[d0_notification<br/>rejalashtirilgan diler bildirishnomasi]
```

- **Package** qatorlari `PackageController::actionCreateOrUpdate` da
  yaratilgan o'zgarmas katalog SKU lari. Faol Subscription ga bog'langan
  paket tahrirlanmaydi — ro'yxat SQL dagi `changeable` bayrog'i
  `NOT EXISTS (SELECT 1 FROM d0_subscription ...)`.
- **Tariff** qatorlari Package ni `(country, currency)` jufti uchun
  narxlaydi. `d0_tariff` da alohida qatorlar sifatida saqlanadi;
  `TariffController` amal sinflari (`TariffCreateAction`,
  `TariffUpdateAction`) orqali boshqariladi.
- **Subscription** qatorlari diler Package uchun to'laganda
  chiqariladi. `SubscriptionCreateAction` `d0_subscription` ni yozadi,
  keyin `PaymentController::actionCreateOrUpdate` (yoki cashbox oqimi)
  mos `d0_payment` qatorini yozadi.
- **Payment** `TYPE = 10` bilan — obuna `ACTIVE_TO` sanasini "oziqlantiruvchi"
  litsenziya to'lovi. Boshqa turlar (naqd kirish, naqd bo'lmagan,
  distribyutor hisob-kitobi) xuddi shu jadval orqali oqadi.
- **Blacklist** `BlacklistController` dan qo'lda qo'shiladi, lekin
  `operation/report/Catchers` hisoboti tomonidan ham avto-taklif qilinadi.
- **Notification** kelajakdagi dilerga yo'naltirilgan xabarni
  rejalashtiradi. Yuboruvchi `NotificationController::actionSend` (cron)
  da yashaydi va yetkazib berishdan keyin qatorlarni `COMPLETED` deb
  belgilaydi.

## Top kontrollerlar (tafsilotda)

### `PaymentController` (4 amal)

Naqd kirish defteri. Tip filtrlari (litsenziya, xizmat, qo'lda
hisob-kitob, distribyutor hisob-kitobi) va sana oralig'i bilan har bir
`d0_payment` qatorini ro'yxatlaydi. Workflow tafsiloti:
[operation-payment](/docs/sd-billing/workflows/operation-payment).

| Amal | Maqsadi |
|---|---|
| `actionIndex` | To'lov ro'yxati sahifasini render qiladi. Distribyutorlar, dilerlar, kassalar, valyutalar, to'lov turlari va dilerning o'z kassalarini (`ACCESS_CASHBOX` yoki egalik bo'yicha filtrlangan) yuklaydi. |
| `actionGetData` | Vue jadvali uchun sahifalangan qatorlar. Tip, diler, sana, kassa bo'yicha filtrlar. |
| `actionCreateOrUpdate` | To'lov qatorini upsert. Tegishli kassa harakatini ham yozadi. |
| `actionDelete` | Yumshoq o'chirish (`IS_DELETED = 1`); kassa qatori xuddi shu tranzaksiyada qaytariladi. |

Kirish: `operation.dealer.payment` (SHOW / CREATE / UPDATE / DELETE).

### `SubscriptionController` (7 sub-amal)

`actions/subscription/` dagi amal sinflariga hamma narsani delegatsiya
qiladigan oddiy `Controller`. Workflow tafsiloti:
[operation-subscription](/docs/sd-billing/workflows/operation-subscription).

| Amal kaliti | Amal sinfi | Maqsadi |
|---|---|---|
| `list` | `SubscriptionListAction` | Diler bo'yicha sahifalangan obuna ro'yxati. |
| `info` | `SubscriptionInfoAction` | Tafsilot paneli (sanalar, soni, paket, to'langan miqdor). |
| `create` | `SubscriptionCreateAction` | Yangi obuna qatorini chiqarish. `COUNT` (oylar) × tarif dan `ACTIVE_TO` ni hisoblaydi. |
| `update` | `SubscriptionUpdateAction` | Mavjud obunani tahrirlash (count, dates, package). |
| `delete` | `SubscriptionDeleteAction` | Obunani yumshoq o'chirish. |
| `calculate-bonus` | `SubscriptionCalculateBonusAction` | Diler uchun yangilash bonusini hisoblash. |
| `exchange` | `SubscriptionExchangeAction` | Diler joriy paketini tsikl o'rtasida almashtirish (proporsional). |

### `PackageController` (4 amal)

Litsenziya to'plami katalogi. "SMPro bo'lmagan" paketlar — SalesDoctor
ilova litsenziyalari, chatbot tarif rejalari, xizmat to'plamlari. Kirish:
`operation.package.index`. `actionIndex` sahifa-qobiq valyutalar,
package/client/subscription turlarini yuklaydi va `?view=old` ni
qo'llab-quvvatlaydi. `actionGetData` `changeable` bayrog'ini ochib
beradi = `NOT EXISTS (SELECT 1 FROM d0_subscription WHERE PACKAGE_ID
= p.ID)`. `actionCreateOrUpdate` `Package::model()->getTypes()` va h.k.
ga qarshi tekshiradi. `actionDeleteOne` faqat unga hech qanday
Subscription ishora qilmasagina qattiq o'chiradi. SMPro paketlari
`PackageSMProController` da.

### `TariffController` (4 sub-amal)

Oddiy `Controller`. `actions/tariff/*` ga xaritalanadi —
`TariffListAction` (paket/davlat bo'yicha matritsa), `TariffCreateAction`
(`(package, country, currency, amount)` kortejini qo'shish),
`TariffUpdateAction`, `TariffDeleteAction`. Render qobiq —
`ViewController::actionTariff`. Workflow tafsiloti:
[operation-tariff](/docs/sd-billing/workflows/operation-tariff).

### `BlacklistController` (3 sub-amal)

`actions/blacklist/*` ga xaritalangan oddiy `Controller` —
`BlacklistListAction` (sabab / sotuvchi / sana bilan sahifalangan),
`BlacklistAddAction` (sabab kodi + izoh + ixtiyoriy qo'llab-quvvatlashni
to'xtatish), `BlacklistRemoveAction`. Render qobig'i —
`ViewController::actionBlacklist`, u sabablarni, distribyutorlarni,
davlatlarni, shaharlarni, valyutalarni va sotuvchilarni oldindan
yuklaydi. Workflow tafsiloti:
[operation-blacklist](/docs/sd-billing/workflows/operation-blacklist).

### `NotificationController` (10 amal)

Eslatma / tugash ogohlantirishlari rejalashtiruvchisi. Workflow
tafsiloti: [operation-notification-rules](/docs/sd-billing/workflows/operation-notification-rules).

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Legacy bir sahifalik ro'yxat ko'rinishi (`IndexOld`). |
| `actionIndexNew` | form-page rejim bayrog'i bilan Vue jadvali ro'yxati. |
| `actionForm` | Yaratish/tahrirlash uchun mustaqil forma sahifasi (`formPage`). `?id=` o'rnatilganda `editItem` ni yuklaydi. |
| `actionGetData` | Sahifalangan bildirishnomalar ro'yxati. |
| `actionCreateOrUpdate` | Rejalashtirilgan bildirishnoma qoidasini upsert. |
| `actionSend` | Qatorni sozlangan kanal orqali (TG / SMS / Email) dispetcherlash. Operator va cron tomonidan ishlatiladi. |
| `actionPost` | Qoralama bildirishnomani "yuborishga tayyor" deb belgilash. |
| `actionDelete` | Qoralamalarni ommaviy o'chirish. |
| `actionDeleteOne` | Bitta bildirishnomani o'chirish (allaqachon yuborilgan bo'lsa rad etiladi). |
| `actionCompleted` | Tarixiy / yuborilgan bildirishnomalar ro'yxati. |

## Workflow sahifasiz kontrollerlar (bu yerda hujjatlashtirilgan)

### `PackageSMProController` (4 amal)

`PackageController` bilan bir xil shakl, lekin SMPro paketlariga
nisbatan ko'lamlangan — `SUBSCRIP_SMPRO_USER` va `SUBSCRIP_SMPRO_BOT`.
Asosiy litsenziya katalogiga tegmasdan SMPro tarif jamoasi o'z
katalogini boshqarishi uchun chiqarib olingan.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | SMPro paket ro'yxatini render qiladi. Valyutalar, SMPro turlari, SMPro obuna turlarini yuklaydi. |
| `actionGetData` | Faqat `SUBSCRIP_TYPE IN (SMPRO_USER, SMPRO_BOT)` ga ega paketlarni ro'yxatlaydi. |
| `actionCreateOrUpdate` | Upsert. SMPro-only enumlarga qarshi tekshiradi. Standart `PACKAGE_TYPE = PAID`, `CLIENT_TYPE = PRIVATE`. |
| `actionDeleteOne` | Obuna yo'qligini tekshirib qattiq o'chirish. |

Kirish kaliti: `operation.package.smpro`.

### `SubscriptionSMProController` (4 amal)

SMPro obunalari uchun naqd kirish ko'rinishi. `SubscriptionController`
dan farqli, bu kontroller to'g'ridan-to'g'ri `actionX` usullari (amal
sinflariga delegatsiya qilinmagan) va faqat o'qiydi — u
`d0_subscription` ni `d0_payment` (TYPE = 10) ga birlashtiradi, SMPro
paketlariga filtrlanagan.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Ro'yxat sahifasi. Paketlar, dilerlar, SMPro obuna turlarini yuklaydi. |
| `actionGetData` | Sana oynasi uchun sahifalangan SMPro obuna qatorlari. |
| `actionCreate` | SMPro obunasini chiqarish. |
| `actionDelete` | Yumshoq o'chirish. |

Kirish kaliti: `operation.subscription.smpro`.

### `RelationController` (5 amal)

**Diler-paket tayinlashni** boshqaradi — har bir dilerga kabinetida
qaysi paketlar taklif qilinadi. `d0_diler_package` da qator bo'lmasa
diler yangilashda bu paketni tanlay olmaydi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Aloqa menejerini render qiladi. Paketlar, dilerlar, distribyutorlar, paket turlari, obuna turlarini yuklaydi. |
| `actionGetData` | `d0_diler` va `d0_package` ga birlashtirilgan `d0_diler_package` dan qatorlar ro'yxati. |
| `actionCreateOrUpdate` | Bir tranzaksiyada bir nechta dilerga paketni ommaviy tayinlash. Allaqachon aloqaga ega dilerlarni o'tkazib yuboradi. |
| `actionDeleteOne` | `(dealer, package)` havolasini olib tashlash. |
| `actionShare` | Saqlangan aloqa to'plamini boshqa HQ foydalanuvchisi bilan ulashish (davlatlar o'rtasida paket takliflarini nusxalash uchun ishlatiladi). |

Kirish kaliti: `operation.dealer.package.index`.

### `ViewController` (2 amal)

Ma'lumotlari amal sinflarida yashaydigan ikkita soha (Tariff, Blacklist)
uchun nozik lending renderi. HTML qobig'ini render qilish uchun Yii URL
qoidalari `TariffController::list` dan o'tib aylanmasligi uchun mavjud.

| Amal | Maqsadi |
|---|---|
| `actionTariff` | Tarif matritsasi Vue qobig'ini render qiladi. Kirish: `operation.tariff.index`. |
| `actionBlacklist` | Qora ro'yxat Vue qobig'ini render qiladi. Sabablar, distribyutorlar, davlatlar, shaharlar, valyutalar, sotuvchilarni oldindan yuklaydi. Kirish: `operation.dealer.blacklist`. |

## Boshqa modullar bilan aloqa nuqtalari

| Qayerdan o'qiydi | Kim ishlatadi |
|---|---|
| `cashbox` moduli (`Cashbox`, `CashboxMovement`) | `PaymentController::actionIndex` foydalanuvchining o'z kassalariga filtrlaydi; `actionCreateOrUpdate` tegishli kassa harakatini yozadi. |
| `setting` moduli (`Country`, `City`, `Currency`) | Barcha kontrollerlar — dropdown ma'lumotlari. [setting moduli](/docs/sd-billing/modules/setting) ga qarang. |
| `directory` moduli (`Diler`, `Distributor`, `DealerBlacklist`) | Diler/distribyutor kataloglari va qora ro'yxat saqlash. |
| `notification` moduli (kanal adapterlari) | `NotificationController::actionSend` TG/SMS/Email yuboruvchisiga delegatsiya qiladi. [notifications](/docs/sd-billing/notifications) ga qarang. |
| `report.Catchers` | "Potensial qora ro'yxat" hisoboti dilerlarni `BlacklistAddAction` orqali qo'shish uchun taklif qiladi. |
| `report.ActiveCustomers` | Bu modul orqali chiqarilgan faol obunalarni hisoblaydi. |

## Tuzoqlar

- **`PackageController` vs `PackageSMProController` alohida
  kataloglar.** Ular `d0_package` ni baham ko'radi, lekin
  `SUBSCRIP_TYPE` bo'yicha bo'linadi. Noto'g'ri kontrollerni tahrirlash
  `Package::model()->getSubscripTypes()` dan "subscription type is not
  found" tekshirish xatosini paydo qiladi.
- **`changeable` bayrog'i orqali tahrir bloki.** Kamida bitta Subscription
  unga ishora qiladigan Package yoki Tariff tahrirlanmaydi. Ro'yxat SQL
  `changeable = NOT EXISTS (SELECT 1 FROM d0_subscription WHERE
  PACKAGE_ID = p.ID)` ni ochib beradi. Front-end tahrirlash tugmasini
  kulrang qiladi — back-end yozishdan oldin qayta tekshiradi.
- **To'lovni yumshoq o'chirish faqat `IS_DELETED = 1` emas.** To'lov
  bilan birga yaratilgan kassa harakati xuddi shu tranzaksiyada qaytarilishi
  kerak, aks holda dilerning naqd balansi siljiydi. [balance-and-money-math](/docs/sd-billing/balance-and-money-math) ga qarang.
- **Notification `actionSend` cron orqali chaqirilishi mumkin.** U
  jarayon ichidagi rejalashtiruvchidan chaqirilganda avtorizatsiyani
  qabul qilmaydi. Uni ommaviy marshrutda ochib bermang — u chaqiruvchidan
  qat'iy nazar muddati kelgan qatorlarga yuboradi.
- **`SubscriptionExchangeAction` pro-ration qiladi.** U faqat
  `PACKAGE_ID` ni almashtirmaydi; u eski obunani almashinish sanasida
  yopadi, foydalanilmagan qismni kredit sifatida hisoblaydi va qolgan
  oylar uchun yangi obuna chiqaradi. To'lov tomoni o'zgarmaydi — yangi
  `d0_payment` qatori yo'q.
- **`RelationController::actionShare` bir tomonlama.** Ulashish aloqa
  to'plamini maqsadli foydalanuvchining ko'rinishiga nusxalaydi; manba
  tomonidagi keyingi tahrirlar tarqalmaydi. Qayta sinxronlash uchun
  qayta ulashing.
- **`ViewController` amallari sof render — ma'lumot yozuvi yo'q.** Har
  qanday holat mutatsiyasi mos keladigan domen kontrolleri orqali
  o'tishi kerak. ViewController ga SQL qo'shmang.
- **Notification dagi `actionForm` vs `actionIndexNew`.** Ular bir
  modelni baham ko'radi lekin turli tartiblarni render qiladi. `formPage`
  bayrog'i Vue qobig'iga ro'yxat panjarasini yoki muharrirni
  o'rnatishini aytadi. Mos kelmaydigan bayroq = bo'sh sahifa.

## Shuningdek qarang

Workflow chuqur kirib chiqishlari: [operation-payment](/docs/sd-billing/workflows/operation-payment), [operation-subscription](/docs/sd-billing/workflows/operation-subscription), [operation-package](/docs/sd-billing/workflows/operation-package), [operation-tariff](/docs/sd-billing/workflows/operation-tariff), [operation-blacklist](/docs/sd-billing/workflows/operation-blacklist), [operation-notification-rules](/docs/sd-billing/workflows/operation-notification-rules).

Qardosh ma'lumot sahifalari:

- [report moduli](/docs/sd-billing/modules/report) — ichki hisobotlar
- [setting moduli](/docs/sd-billing/modules/setting) — ma'lumotnoma ma'lumotlari
- [subscription-flow](/docs/sd-billing/subscription-flow) — hayot tsikli
- [payment-gateways](/docs/sd-billing/payment-gateways) — sim-ulanish tomoni
- [balance-and-money-math](/docs/sd-billing/balance-and-money-math) — pul
- [notifications](/docs/sd-billing/notifications) — yuboruvchi quvuri
