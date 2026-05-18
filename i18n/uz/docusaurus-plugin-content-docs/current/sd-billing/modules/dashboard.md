---
sidebar_position: 10
title: "dashboard · Ichki admin UI"
audience: Backend muhandislari, ops muhandislari
summary: 17 kontroller, 116 amal. SalesDoctor xodimlari uchun ichki admin sirti — dilerlar, distribyutorlar, to'lovlar, obunalar, grafiklar va noto'g'ri ishlatilganda ma'lumotlarni doimiy o'chirishi mumkin bo'lgan fix / reset skriptlar to'plami.
topics: [sd-billing, dashboard, admin, internal, fix, reset, dealer-admin]
---

# `dashboard` moduli

`sd-billing/protected/modules/dashboard/` — SalesDoctor xodimlari
uchun **ichki admin UI**. Operatorlar, davlat menejerlari va adminlar
undan tizimdagi har bir dilerni tekshirish, to'lovlarni qayd qilish,
tariflarni biriktirish, litsenziyalarni itarish, distribyutorlarni
boshqarish va prodaksiyon dreyfaganda ad-hoc bir martalik fix
skriptlarini ishga tushirish uchun foydalanadi.

Bu sd-billing'dagi eng katta modul ham kontroller soni, ham amal soni
bo'yicha. Uchta sub-oilani tegishdan oldin alohida ehtiyot bo'lish kerak:

1. **`DealerController`** — Vue asosidagi diler admin (17 amal). Diler
   bilan bog'liq hamma narsa uchun asosiy ekran.
2. **`FixController`** — ad-hoc bir martalik skriptlar (12 amal).
   Bular tiklash vositalari, xususiyat endpointlari emas. Har bir amal
   boshqa tarixiy muammoni hal qiladi.
3. **`ResetController`** — buzg'unchi operatsiyalar (5 amal).
   Ma'lumotlarni o'chiradi. **Tasdiqlangan zaxiraga ega bo'lmagan
   prodaksiyon muhitida hech qachon ishga tushirmang.**

## Kontroller katalogi

17 ta kontroller, 116 ta amal. Amallar soni bo'yicha tartiblangan:

| Kontroller | Maqsadi | # amal |
|---|---|---:|
| `DealerController` | Vue asosidagi diler admin — asosiy ichki ekran. Diler qatorlarini ro'yxatlash, qidirish, tahrirlash, tariflarni biriktirish, obunalarni o'zgartirish, kontaktlarni import qilish, serverga sinxronizatsiya. | 17 |
| `FixController` | Ad-hoc bir martalik skriptlar. Har bir amal — tarixiy tiklash vositasi. | 12 |
| `DistrController` | Distribyutor admin — distribyutorlar, distribute to'lovlar, Excel orqali import, solishtirish. | 11 |
| `DilerController` | Legacy (Vue emas) diler admin — `Diler` qatorlarida to'liq CRUD, bonus biriktirish, tarix, Excel import. | 10 |
| `NotificationController` | Ilova ichidagi bildirishnoma admin. | 8 |
| `ComputationController` | Hisoblash ishga tushirishlari — diler tomonidagi compute ishlari. | 6 |
| `DashboardController` | Yuqori darajadagi panel — litsenziya statistikasi, bot yangilanishlari, o'chirish, balans-fix triggerlari. | 6 |
| `DistrComputationController` | Distribyutor bo'yicha hisoblash ishga tushirishlari. | 6 |
| `SettingController` | Modul doirasidagi sozlamalar. | 6 |
| `SubscripController` | Obuna admin. | 6 |
| `PaymentController` | Ichki to'lov admin — sana yamoqlari, yaratish / yangilash oqimlari. | 5 |
| `ResetController` | Buzg'unchi tozalashlar — diler tarixini o'chirish, balanslarni qayta tiklash, serverlarni fix yoki o'chirish. | 5 |
| `ServiceController` | Xizmat to'lovi admin. | 5 |
| `CountrysaleController` | Davlat-sotuv yig'masi admin. | 4 |
| `DistrPaymentController` | Distribyutor to'lovlari admin. | 4 |
| `ChartController` | Panel uchun grafik feed. | 3 |
| `ServerController` | Server tomondan itarish triggerlari (admin tezkor buyruqlari). | 2 |

Manba: `protected/modules/dashboard/controllers/*Controller.php`.
Amallar yig'indisi `grep -c "public function action"` dan.

## Diler admin qanday yuklanadi

```mermaid
sequenceDiagram
  autonumber
  participant U as Operator
  participant D as DealerController
  participant DB as MySQL
  participant SD as Diler sd-app
  participant CRON as notify cron

  U->>D: GET /dashboard/dealer/index
  D->>DB: Distribyutorlar, dilerlar, countrysales, davlatlar yuklash
  D-->>U: Bootstrap ma'lumoti bilan Vue qobiq render
  U->>D: POST /dashboard/dealer/getData (filtrlar)
  D->>DB: Filtrlar bilan dilerlar so'rovi
  D-->>U: JSON panjara qatorlari
  U->>D: POST /dashboard/dealer/createOrUpdate
  D->>DB: Diler qatorini saqlash
  alt Server biriktirish
    D->>SD: actionSaveServer → tarif / paket itarish
  else Litsenziya itarish kerak
    D->>DB: NotifyCron qatori navbatga qo'yiladi
    CRON-->>SD: GET /api/billing/license (1 daqiqa ichida)
  end
  D-->>U: {"success": true}
```

Ko'pchilik yozish amallari `actionCreateOrUpdate` orqali hal qilinadi,
u ham diler qatorlarini kiritadi ham yangilaydi. Server tomondan
sinxronizatsiya (Vue *Push to server* tugmasi) `actionServer` /
`actionSaveServer` orqali yo'naltiriladi, u to'g'ridan-to'g'ri diler
sd-app bilan HTTP orqali muloqot qiladi — `notify` cron navbati orqali
emas. Litsenziya bilan bog'liq o'zgarishlar navbat orqali boradi.

## Top 3 kontroller tafsilotda

### `DealerController` (17 amal)

Moduldagi yagona eng katta kontroller. Diler bilan qila oladigan
hamma narsa uchun Vue asosidagi diler admin.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Distribyutorlar, dilerlar, countrysales, davlatlar bilan Vue qobiq render qiladi. |
| `actionGetData` | Asosiy panjara feedi — filtr qo'llanilgan sahifalangan diler qatorlari. |
| `actionGetOne` | Bitta diler yuklash — tahrirlash forma ma'lumotlari feedi. |
| `actionCreateOrUpdate` | `Diler` qatorini kiritish / yangilash. |
| `actionServer` | Joriy serverga biriktirilgan tarif / paket holatini o'qish. |
| `actionBonus` | Diler bonus override qatorini o'qish. |
| `actionSaveBonus` | Diler bonus override qatorini yozish. |
| `actionSaveServer` | Tarif / paketni diler sd-app serveriga itarish. |
| `actionDbUsers` | Dilerning sd-app foydalanuvchi akkauntlarini ro'yxatlash (read-through). |
| `actionMonthly` | Diler uchun oylik biling xulosasi. |
| `actionContacts` | Diler kontakt qatorlarini ro'yxatlash. |
| `actionMigrate` | Diler serverida bir martalik migratsiyani ishga tushirish. |
| `actionImportContacts` | Excel dan kontaktlarni ommaviy import qilish. |
| `actionExportContactTemplate` | Kontakt-import Excel shablonini yuklab olish. |
| `actionChangeTariff` | Obuna o'rtasida dilerning faol tarifini almashtirish. |
| `actionAttachTariff` | Yangi diler uchun birinchi marta tarif biriktirish. |
| `actionUpdateMinLicense` | Minimal litsenziyalar qabul qilingan floor ni yamash. |

Avtorizatsiya: `accessRules` asosiy amallar uchun `@` (autentifikatsiya
qilingan) ga ruxsat beradi; har bir amal ichida `getUserCountryIds()`
orqali davlat-doirasidagi filtrlash admin bo'lmaganlar uchun natijalar
to'plamini qisqartiradi.

### `FixController` (12 amal)

Ad-hoc bir martalik tiklash vositalari. Bu yerdagi har bir `action*`
prodaksiyon muhitida biron paytda nimadir noto'g'ri ketgani uchun
mavjud. Bular umumiy maqsadli endpointlar **emas** — chaqirish niyatida
bo'lgan amalning manbasini bosishdan oldin o'qing.

| Amal | Maqsadi | Eslatmalar |
|---|---|---|
| `actionIndex` | Mavjud fix buyruqlari ro'yxati. | Kirish: `operation.fix.index` SHOW |
| `actionGiveDiscount` | Ko'p dilerlarga ko'p oylar uchun ommaviy chegirma qo'llash. | `actionGdProgress` orqali so'rov boshiga 5 ta diler sahifalangan. |
| `actionGdProgress` | `actionGiveDiscount` uchun haqiqiy tsikl. | Offset / limit asosida. |
| `actionWriteServer` | Bir guruh dilerlar uchun server biriktirishlarini qayta itarish. | |
| `actionCheckServer` | Diagnostika — bir guruh uchun server yetishish qobiliyati. | |
| `actionCheckStatusServer` | Diagnostika — bir guruh uchun server holati. | |
| `actionWriteVisit` | Bir martalik — tashrif yozuvlarini qaytarish. | |
| `actionRunAction` | Yii amalini nom bo'yicha diler serverida bajarish. | Aslida eval-by-route. |
| `actionAddOperation` | Yo'q `Operation` qatorini kiritish. | |
| `actionAddTypes` | Yo'q turlarni kiritish. | |
| `actionRemoveAccessBillingAllUsers` | Har bir foydalanuvchidan biling kirishini olib tashlash. | Buzg'unchi — qayta berilmasa adminlar ham kirishni yo'qotadi. |
| `actionRun` | Umumiy runner — boshqa fix oqimlaridan chaqiriladi. | |

Barcha amallar `operation.fix.*` kirish konstantalarida darvozalanadi.
Aksariyati amaliyotda ACL bo'yicha faqat admin uchun.

### `ResetController` (5 amal)

**Buzg'unchi.** Bu yerdagi har bir amal prodaksiyon jadvallaridan
qatorlarni o'chiradi. Kontroller o'zini sana-parol darvozasi bilan
himoya qiladi (`$_GET["pass"] == date("md")`) — lekin bu darvoza
qasddan zaif. Haqiqiy himoya — `accessRules` admin rol tekshiruvi va
URL larning oddiy ekranlardan havola qilinmaganligi.

| Amal | Maqsadi | Nima o'chiradi |
|---|---|---|
| `actionIndex` | Diler tarixini o'chirish — `Diler` qatorini saqlaydi, biriktirilgan hamma narsani tashlaydi. | `d0_log_balans`, `d0_payment`, `d0_services`, `d0_subscription`, `d0_diler_bonus`, `d0_diler_package`, `d0_distr_payment` (type 11), `d0_report_comment`, `d0_active_record_log` (model=Diler), `d0_bot_statistic`, `d0_comp_details`. Keyin `BALANS = 0` ni qayta tiklaydi va `deleteLicense()` ni chaqiradi. |
| `actionDelete` | To'liq diler o'chirish — `Diler` qatorini ham tashlaydi. | `actionIndex` dagi hamma narsa plyus diler qatori. |
| `actionFixServer` | Server biriktirish holatini ma'lum-yaxshi shaklga qayta tiklash. | `d0_server` qatorlariga tegadi. |
| `actionDeleteServer` | Diler uchun `d0_server` dan server qatorlarini tashlash. | `d0_server`. |
| `actionDoneServer` | Server qatorlarini done / nofaol deb belgilash. | `d0_server.STATUS` yamoq. |

`pass` darvozasi `date("md")` — bugungi oy-kun raqamlari. Yil davomida
**365 ta turli qiymat bilan** 4 belgili kun bo'yicha aylanma "parol".
U qasddan oson; haqiqiy qulf — admin rol tekshiruvi va URL ning
noaniqligi.

## Boshqa modullar bilan aloqa nuqtalari

### O'qishlar

| Kontroller oilasi | O'qiladigan jadvallar |
|---|---|
| `Dealer`, `Diler`, `DistrController` | `d0_diler`, `d0_distributor`, `d0_country`, `d0_countrysale`, `d0_currency`, `d0_user` |
| `Payment`, `DistrPayment` | `d0_payment`, `d0_distr_payment`, `d0_cashbox` |
| `Subscrip`, `Computation`, `Service` | `d0_subscription`, `d0_diler_package`, `d0_services`, `d0_tariff` |
| `Fix`, `Reset` | Yuqoridagilarning barchasi plyus `d0_log_balans`, `d0_server`, `d0_report_comment`, `d0_active_record_log`, `d0_bot_statistic`, `d0_comp_details`, `d0_notify_cron` |
| `Chart`, `Dashboard` | `d0_payment` va `d0_diler` bo'ylab yig'ma o'qishlar |
| `Notification`, `Setting` | Ularning o'z master jadvallari |

### Yozishlar

| Kontroller | Yozadi / buzg'unchi operatsiyalar |
|---|---|
| `DealerController` | `d0_diler` (CRUD), `d0_diler_bonus` (saveBonus), `d0_contact` (importContacts), HTTP orqali server tomondan itarish |
| `DilerController` | `d0_diler` (CRUD), `d0_diler_bonus`, Excel import |
| `DistrController` | `d0_distributor`, `d0_distr_payment` (distribute) |
| `PaymentController` | `d0_payment` (createAjax / updateAjax / updateDate) |
| `SubscripController` | `d0_subscription` |
| `FixController` | Ko'p jadvallar — amalga bog'liq |
| `ResetController` | **Buzg'unchi o'chirishlar** — yuqoridagi amallar jadvaliga qarang |
| `DashboardController` | `d0_notify_cron` (deleteLicense), `d0_diler.BALANS` (fixBalance) |

### Modullar aro

- `operation/PaymentController` o'zining ko'p o'qish sxemasini
  `dashboard/PaymentController` bilan baham ko'radi. Panel admin
  parvarish oqimlari (sana yamoqlari, paket operatsiyalari) uchun
  mo'ljallangan, operation kundalik ma'lumot kiritish sirti.
- `bonus/MentorController` `Diler.SALE_ID` orqali dilerlarga
  atributsiyalangan `Payment` qatorlarini o'qiydi. `DealerController`
  orqali SALE_ID ni ommaviy o'zgartirish o'tgan bonus atributsiyani
  siljitadi — bonus modulining tuzoqlariga qarang.
- `cashbox/ConsumptionController` bu modul saqlashga yordam beradigan
  xuddi shu defterni iste'mol qiladi.

## Tuzoqlar

- **`ResetController` ma'lumotlar yo'qotishidan bitta CSRF uzoqlikda.**
  `date("md")` "paroli" har kunlik va oson taxmin qilinadi. Admin roli
  haqiqiy darvoza. Agar admin ma'lumotlari sizib chiqsa, bugungi `md`
  bilan `pass=` parametri orqali `/dashboard/reset/index` dilerning
  tarixini doimiy o'chiradi. **Oxirgi soatda olingan tasdiqlangan
  zaxira bo'lmaganda prodaksiyon muhitida hech qachon ishga tushirmang.**
- **`FixController` amallari bir martalik, xususiyatlar emas.** Ularga
  menyulardan havola qilmang. Takrorlanuvchi ehtiyojlar uchun yangi
  fix amallarni qo'shmang — to'g'ri joy — `operation` yoki cron buyruq.
- **`FixController` dagi `actionRunAction` — eval-by-route.** U Yii
  amalini nom bo'yicha diler serverida chaqiradi. Uni masofadan kod
  bajarish primitivi sifatida ko'ring va shunga mos darvozalang.
- **`DealerController` va `DilerController` bir-birini qoplaydi.**
  `DealerController` — yangiroq Vue asosidagi ekran; `DilerController`
  — legacy Vue bo'lmagan ekran. Ikkalasi `d0_diler` ga yozadi. Ba'zi
  maydonlar (`HOST`, `NAME`, `IS_DEMO`) ikkalasida ham tahrirlanadi —
  bir vaqtning o'zida tahrirlash oxirgi-yozish-g'alaba qozonadi.
- **`actionSaveServer` — diler sd-app ga sinxron HTTP.** `d0_notify_cron`
  ga navbatga qo'yiladigan `deleteLicense()` dan farqli,
  `saveServer` diler hostini to'g'ridan-to'g'ri chaqiradi. Agar diler
  serveri yetib bo'lmaydigan bo'lsa, operator UI da taym-aut ni ko'radi.
- **`actionImportContacts` paketlashsiz ishlaydi.** Katta Excel fayllar
  (>1k qator) PHP `max_execution_time` dan oshib ketishi mumkin.
  Import qilishdan oldin kichikroq fayllarga bo'ling.
- **`actionMigrate` server tomondan migratsiyani ishga tushiradi.** U
  bu UI dan qaytarilmaydi. Bosishdan oldin migratsiya nomini tasdiqlang —
  u diler sd-app shu nom ostida ro'yxatga olgan har qanday narsani
  bajaradi.
- **`FixController` dagi `actionRemoveAccessBillingAllUsers` adminlar
  ham kiritilgan har bir foydalanuvchini ajratadi.** Tiklash to'g'ridan-
  to'g'ri DB kirishini talab qiladi. Tiklash rejasisiz hech qachon
  bosmang.
- **`accessRules` shakllari kontrollerlar bo'ylab farq qiladi.** Ba'zilari
  `roles => array(3)` (faqat admin) qaytaradi; ba'zilari
  `users => array('@')` (har qanday autentifikatsiya qilingan) qaytaradi.
  Bir kontrollerning darvozasini boshqasidan taxmin qilmang.

## Shuningdek qarang

- [`operation.payment` workflow](../workflows/operation-payment.md) —
  mijozga yo'naltirilgan to'lov ekrani; dashboard `PaymentController`
  admin tomondagi hamkasbi.
- [`bonus` moduli](./bonus.md) — `DealerController` va `DilerController`
  bonus daraja formulasini boshqaradigan `*Bonus` amallarini olib yuradi.
- [`cashbox` moduli](./cashbox.md) — bu yerda qayd qilingan to'lov
  qatorlari uchun defter manzili.
- [Cron & settlement](../cron-and-settlement.md) — bu modulning
  `deleteLicense()` chaqiruvlari tomonidan navbatga qo'yilgan
  `d0_notify_cron` qatorlarini qayta ishlovchi `notify` cron.
- [Security landmines](../security-landmines.md) — bu modulning
  buzg'unchi endpointlari tayanadigan auth nuqsonlari.
- Manba: `protected/modules/dashboard/controllers/`.
