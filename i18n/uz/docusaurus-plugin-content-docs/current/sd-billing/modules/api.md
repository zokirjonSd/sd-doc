---
sidebar_position: 5
title: api moduli
audience: [engineering, integrations, payments]
summary: sd-billing uchun kiruvchi HTTP kirish nuqtasi. To'lov shlyuzlari (Click, Payme, Paynet) veb-huklarini, 1C hisob-kitob yuklamalarini, mobil ilova kirishini, sd-main'dagi license-push iste'molchilarini, SMS shlyuzi qayta chaqiruvlarini, host heartbeat yig'ishini va Telegram bot relelarini joylaydi.
topics: [sd-billing, api, integrations, webhooks, license, payments]
---

# sd-billing `api` moduli

`api` moduli — sd-billing'ning tashqaridan ko'rinadigan kirish nuqtasi. Bilingga ma'lumot itarish kerak bo'lgan har bir tizim — to'lov shlyuzlari, 1C, sd-app mobil mijozi, SMS provayderi, host heartbeat yig'gichi va Telegram botlari — bu yerga keladi. Har bir kontroller o'z avtorizatsiya sxemasini tanlaydi, shuning uchun modulni `/api/` ostida tasodifan yashayotgan o'n bitta mustaqil endpoint oilasi sifatida o'qish yaxshiroq.

O'n bitta kontroller, qirq uchta amal. Avtorizatsiya kontroller bo'yicha o'zgaradi: license endpointlari uchun qattiq kodlangan `TOKEN` konstantasi, to'lovlar uchun shlyuz imzosini tekshirish, SMS shlyuzi uchun belgilangan foydalanuvchi `UserIdentity("sd","sd")`, Quest paneli uchun HTTP Basic va host operatsiyalari uchun bearer-token.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Chaqiruvchi |
|---|---|---|
| Litsenziya so'rovlari va mutatsiyalari | Litsenziya sinxronizatsiyasi, paket sotib olish, paketni o'zgartirish, to'lovlar ro'yxati, distribyutor revizyasi uchun har bir sd-main ijarachisi tomonidan ishlatiladigan 15 ta o'qish/yozish endpoint | sd-main `LicenseService` |
| Mobil ilova avtorizatsiyasi va SQL bajarish | `LOGIN`/`PASSWORD` (md5) bo'yicha kirish, TOKEN chiqarish, biling DB ga erkin SQL bajarish | sd-app desktop mijozi |
| 1C naqd bo'lmagan hisob-kitob yuklamasi | INN bo'yicha `Payment` qatorlarini ommaviy kiritish, valyuta va sanani tekshirish, qator bo'yicha xatolarni qaytarish | 1C tunda ishlovchi vazifa |
| 1C obuna eksporti | Sana oralig'i uchun barcha obunalarni qaytaradi, buxgalterlar bank ko'chirmasi bilan solishtirish uchun ishlatadi | 1C hisobot |
| Click veb-huki | Prepare/Confirm jufti, shlyuz siri bilan `checkSign`, `Payment` ni post qiladi va `Diler::deleteLicense` ni chaqiradi | Click shlyuzi |
| Payme veb-huki | `api.helpers` nomlar maydonidan `PaymeHelper::run()` ga jo'natilgan JSON-RPC | Payme shlyuzi |
| Paynet veb-huki | `paynetuz/services/PaynetService` ga bog'langan SOAP server, `PAYNET_WSDL_URL` da WSDL | Paynet shlyuzi |
| SMS shlyuz adapteri | Eskiz/Mobizon ko'prigi — shablon CRUD, paketli yuborish, yetkazib berish qayta chaqiruvi (DLR) | SMS panel + Eskiz |
| Host heartbeat | Bearer-token API. Avtorizatsiya, faol hostlar ro'yxati, har bir ijarachi bo'ylab faollik yig'gichini fan-out, host bo'yicha tafsilot | ichki rejalashtiruvchi |
| Quest paneli | HTTP Basic avtorizatsiya, exec panel uchun KPI panellarini (price, idokon, ibox, NP, churn, net-sale, golden) hisoblaydi | tashqi panel asbobi |
| Info endpoint | ID yoki host bo'yicha diler qidiruvi, plyus ikkita uzoq ishlovchi Telegram-bot ishlovchilari (SD-token chiqarish, parolni qayta tiklash) | sd-main ijarachilari + Telegram |

## Katalog

```
protected/modules/api/
  controllers/
    AppController.php          (3 amal)   - sd-app kirish + SQL exec
    Api1CController.php        (4 amal)   - 1C naqd bo'lmagan + obunalar
    LicenseController.php      (15 amal)  - sd-main ga litsenziya sinxronizatsiyasi
    ClickController.php        (1 amal)   - Click prepare/confirm
    PaymeController.php        (1 amal)   - Payme JSON-RPC
    PaynetController.php       (1 amal)   - Paynet SOAP
    SmsController.php          (9 amal)   - SMS shablonlari + yetkazib berish
    HostController.php         (4 amal)   - host heartbeat
    QuestController.php        (2 amal)   - KPI panellari
    InfoController.php         (3 amal)   - diler ma'lumoti + Telegram botlari
    MaintenanceController.php.absolute        - o'chirilgan / arxivlangan
  helpers/
    PaymeHelper.php                          - Payme JSON-RPC dispetcheri
  components/
    sendSuccessResponse / sendFailResponse helpers
```

`MaintenanceController.php.absolute` dagi `.absolute` qo'shimchasi fayl Yii sinflari avtoyuklashidan chiqarib tashlanganini bildiradi — u arxivlangan, faol emas.

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Avtorizatsiya |
|---|---|---|---|
| `AppController` | sd-app desktop mijozi | `actionAuth`, `actionGetPrinters`, `actionExecute` | TOKEN chiqarish uchun md5 parol, keyin har bir chaqiruvda TOKEN |
| `Api1CController` | 1C hisobot integratsiyasi | `actionIndex`, `actionAddCashless`, `actionGetSubscriptionsOld`, `actionGetSubscriptions` | `UserIdentity` orqali tekshirilgan Basic-uslubidagi login+parol |
| `LicenseController` | Barcha sd-main ijarachilari bo'ylab tarqatilgan litsenziya sinxronizatsiyasi | 15 ta amal — [license-push workflow](../workflows/license-push.md) ga qarang | qattiq kodlangan `const TOKEN = "2Mhoba9PjqmBBY7srSrRciAvdbAB3ALG"` |
| `ClickController` | Click shlyuzi veb-huki | `actionIndex` (ham `ACTION_PREPARE` ham confirm ni boshqaradi) | `ClickTransaction::checkSign` plyus belgilangan `UserIdentity("click")` |
| `PaymeController` | Payme JSON-RPC veb-huki | `actionIndex` (`PaymeHelper::run` ga delegatsiya qiladi) | Payme HMAC, helper ichida tekshirilgan |
| `PaynetController` | Paynet SOAP veb-huki | `actionIndex` (`PaynetService` ni SoapServer ga bog'laydi) | belgilangan `UserIdentity("paynet")`; imzo SOAP tanasi ichida |
| `SmsController` | SMS shlyuz boshqaruv tekisligi | Shablonlar, paketlar, yuborish, qayta chaqiruv uchun 9 ta amal | `init()` belgilangan `UserIdentity("sd","sd")` sifatida kiradi |
| `HostController` | Ijarachilar aro host telemetriyasi | `actionAuth`, `actionActiveHosts`, `actionActivities`, `actionActivityByHost` | `actionAuth` chiqargan, `validateToken()` tekshirgan bearer token |
| `QuestController` | KPI panel feedi | `actionIndex`, `actionDetail` | HTTP Basic, username + `User.TOKEN` |
| `InfoController` | Diler ma'lumoti + Telegram botlari | `actionIndex`, `actionSdToken`, `actionChangePassword` | avtorizatsiyasiz; Telegram botlari chat a'zoligi va `User.PHONE_NUMBER` orqali darvozalanadi |

### `LicenseController` amallari

15 ta amal, har biri bitta umumiy `const TOKEN` bilan himoyalangan. Bu modulning ishchi oti — sd-main parkidagi har bir ijarachi litsenziya holatini sinxronlash uchun bu endpointlarni chaqiradi. To'liq payload sxemalari, tartib va yon ta'sirlari maxsus workflow sahifasida joylashgan; bu jadval faqat indeks.

| Amal | Metod | Nimaga ishlatiladi |
|---|---|---|
| `actionIndex` | POST | Bitta diler uchun litsenziya qatorlarini qaytarish |
| `actionIndexBatch` | POST | Ko'p dilerlar uchun litsenziya qatorlarini bitta chaqiruvda qaytarish |
| `actionPackages` | POST | Dilerga mavjud paketlar ro'yxati |
| `actionBotPackages` | POST | Faqat bot uchun paketlar ro'yxati (Telegram orqali sotib olingan paketlar uchun kichik to'plam) |
| `actionHalfPackages` | POST | Yarim narxdagi yangilash paketlari |
| `actionBuyPackages` | POST | Paket xaridini qo'llash. Subscription yozish uchun `UserIdentity("sd","sd")` sifatida kiradi |
| `actionChangePackage` | POST | Mavjud obunadagi joriy paketni o'zgartirish |
| `actionRevise` | POST | Qo'lda aralashuvdan keyin balansni solishtirish |
| `actionPayments` | POST | Diler uchun to'lovlar ro'yxati |
| `actionCheckMin` | POST | Minimal balans muvofiqligini tekshirish |
| `actionBonusPackages` | POST | Bonus paketlari ro'yxati |
| `actionExchangeable` | POST | Almashtiriladigan obuna juftlari ro'yxati |
| `actionExchange` | POST | Obuna almashinuvini qo'llash. `UserIdentity("sd","sd")` sifatida kiradi |
| `actionDistrRevise` | POST | Distribyutor bo'yicha solishtirish |
| `actionDeleteOne` | POST | Bitta litsenziya qatorini o'chirish |

To'liq chaqiruv ketma-ketligi, qayta urinish semantikasi va `TOKEN` konstantasining roli uchun [license-push workflow](../workflows/license-push.md) ga qarang.

### `HostController` amallari

Host-telemetriya sirti. Bearer-token avtorizatsiyasi, plyus pik soatlarda (08:00 — 19:00 server vaqti) `actionAuth` dan tashqari har bir amalni bloklaydigan qattiq kesish. Kesish `beforeAction` `checkPeakHours()` ni chaqirishi orqali amalga oshiriladi, agar joriy soat oyna ichida bo'lsa HTTP 403 ni qaytaradi.

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionAuth` | POST | `LOGIN`/`PASSWORD` (md5) bo'yicha kirish, `User::generateToken` orqali yangi token yaratish, uni qaytarish. Pik soat darvozasini chetlab o'tadi |
| `actionActiveHosts` | GET | `STATUS = STATUS_ACTIVE` bilan har bir `Diler` ni ro'yxatlaydi. Har bir qator uchun `[id, host, domain]` qaytaradi |
| `actionActivities` | GET | Fan-out yig'gich. Domen bilan har bir faol host uchun `curl_multi_*` orqali `{$host->DOMAIN}/api/analytics?date_from&date_to` ni `billing:F0X86tLD...` bilan HTTP Basic orqali chaqiradi. Natijalarni va host bo'yicha xatolarni yig'adi |
| `actionActivityByHost` | GET | Host bo'yicha tafsilot. `by` parametriga asoslanib `/api/analytics/ordersByDay` yoki `/api/analytics/ordersByCategory` ga marshrutlaydi |

Avtorizatsiya tafsiloti: token — `Authorization: Bearer <token>` dan ajratib olingan `User.TOKEN`. Xuddi shu ustun `AppController::actionExecute`, `QuestController::validateCredentials` va boshqa joylarda qayta ishlatiladi — bittasini aylantirsangiz boshqalari buziladi.

### `AppController` amallari

Legacy sd-app desktop mijozi tomonidan ishlatiladigan uchta amal.

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionAuth` | POST | `LOGIN`/`PASSWORD` (md5 `User.PASSWORD` ga solishtiriladi) bo'yicha kirish. Muvaffaqiyat bo'lsa `User.generateToken` orqali yangi token yaratadi. Faqat POST |
| `actionGetPrinters` | GET | Butun `d0_printers` jadvalini JSON sifatida qaytaradi — id, model, dpi, width, char_per_line, char_encoding, charset_id. Avtorizatsiyasiz. Inline izoh bo'yicha "agent ilovasi hali ham ishlatadi" deb saqlangan |
| `actionExecute` | POST | Erkin `sql` va `token` ni qabul qiladi. Tokenni `User.TOKEN` ga solishtirib tekshiradi, keyin SQL ni `Yii::app()->db->createCommand` orqali ishga tushiradi. Qatorlarni yoki istisno xabarini qaytaradi. Xavfsizlik tuzog'i — pastga qarang |

### `Api1CController` amallari

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionIndex` | POST | Sog'liq tekshiruvi. `checkAuth` ni chaqiradi va muvaffaqiyat qaytaradi |
| `actionAddCashless` | POST | Naqd bo'lmagan to'lovlarni ommaviy kiritish. Tana `{inn, payment_1c, amount, currency, date, comment}` massivi. Qator bo'yicha tekshirish (inn bo'sh emas, amount > 0, to'g'ri sana). Har bir qator uchun `TYPE = TYPE_CASHLESS` bilan `Payment` kiritadi. Qator bo'yicha xatolarni qaytaradi |
| `actionGetSubscriptionsOld` | POST | Sana bo'yicha legacy obuna eksporti |
| `actionGetSubscriptions` | POST | Sana bo'yicha joriy obuna eksporti. Buxgalter solishtirishi uchun ishlatiladigan tekis `Subscription` qatorlarini qaytaradi |

`checkAuth` `login`/`password` ni sarlavhalardan yoki tanadan o'qiydi, foydalanuvchini qidiradi, sessiyani boshlash uchun `UserIdentity` ni chaqiradi va o'tkazib yuborilganda `_sendFailResponse(401, ...)`.

### `ClickController`, `PaymeController`, `PaynetController` amallari

Har bir shlyuz bitta `actionIndex` ni ochib beradi va ichkarida dispatcherlaydi. Chuqur oqimlar [payment-gateways](../payment-gateways.md) da yashaydi. Xulosa:

| Kontroller | `actionIndex` nima qiladi |
|---|---|
| `ClickController` | `$_REQUEST` ni o'qiydi. Sotuvchi kalitiga qarshi `ClickTransaction::checkSign` ni chaqiradi. `data['action']` bo'yicha shoxlanadi — prepare `ClickTransaction(STATUS=PREPARE)` ni yaratadi, confirm uni `COMPLETE` ga aylantiradi, `Payment(TYPE=CLICKONLINE)` ni post qiladi, `Diler::deleteLicense()` ni chaqiradi. JSON-RPC konventsiyasiga ko'ra -1, -2, -4, -5, -6, -8, -9 xato kodlarini yuboradi |
| `PaymeController` | `api.helpers.PaymeHelper` ni import qiladi va `(new PaymeHelper())->run()` ni chaqiradi. Helper JSON-RPC ni parslaydi, `CheckPerformTransaction`, `CreateTransaction`, `PerformTransaction`, `CancelTransaction` va h.k. ni dispetcherlaydi. HMAC helper ichida tekshiriladi |
| `PaynetController` | `Content-Type: text/xml` ni o'rnatadi, `UserIdentity("paynet")` sifatida kiradi, `SoapServer(PAYNET_WSDL_URL)` ni yaratadi va `extensions/paynetuz` dan `PaynetService` ni bog'laydi |

### `SmsController` amallari

`init()` har bir amaldan oldin ishlaydi — u belgilangan `sd` foydalanuvchisi sifatida kiradi. Shunday qilib har bir amal samarali ravishda admin imtiyozlari bilan ishlaydi va har bir chaqiruvchi avtorizatsiyasi yo'q. URL ga yetadigan har kim bularni chaqirishi mumkin.

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionPackages` | POST | Valyuta bilan birlashtirilgan `SmsPackage` qatorlari ro'yxati. `currency` bo'yicha filtr |
| `actionCreateTemplate` | POST | Diler uchun `SmsTemplate` yaratish |
| `actionCheckingTemplates` | POST | Shablonlarni provayder katalogiga qarshi tekshirish |
| `actionBuySmsPackage` | POST | SMS paket sotish — balansni kamaytirish, `Diler.SMS_COUNT` ni oshirish |
| `actionOne` | POST | Hozir bitta SMS yuborish |
| `actionSend` | POST | Paketli yuborishni rejalashtirish |
| `actionSendingForward` | POST | Allaqachon yuborilgan SMS yozuvlarini provayderga qayta yuborish uchun yo'naltirish |
| `actionBoughtSmsPackages` | POST | Diler sotib olgan paketlar ro'yxati |
| `actionCallback` | POST | DLR veb-huki — provayder buni SMS bo'yicha yetkazib berish holati bilan chaqiradi |

### `QuestController` amallari

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionIndex` | GET | `{price, idokon, ibox, np, churn, up-sall, net-sale, golden}` KPI to'plamini qaytaradi. Har bir kalkulyator kontrollerda xususiy metod |
| `actionDetail` | POST | Muayyan KPI turi uchun drill-down. Hozir faqat `type=net-sale` ni amalga oshiradi |

Avtorizatsiya — HTTP Basic: `Authorization: Basic <base64>` sarlavhasi `username:token` ga dekodlanadi. `username` `User.LOGIN` ga, `token` `User.TOKEN` ga aynan to'g'ri keladi (xashlashsiz). Foydalanuvchi faol bo'lishi kerak.

### `InfoController` amallari

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionIndex` | POST | Diler qidiruvi. Tana `{dealer_id, host}`. `dealer_id` bo'sh bo'lsa hostga qaytadi. `{id, host, domain, is_demo, status, db_name, db_status}` plyus barcha dilerlar bo'ylab `{max_id, min_id}` qaytaradi |
| `actionSdToken` | POST | "Get Token" boti uchun Telegram-bot veb-huki. `php://input` ni Telegram yangilanish sifatida o'qiydi, `/start`, `/mychatid`, `Get Token`, kontakt ulashish va diler nomi buyruqlarini dispetcherlaydi. Muvaffaqiyat bo'lsa `Distr::getSdToken` orqali bir soatlik SD-token chiqaradi va chuqur havola bilan javob beradi |
| `actionChangePassword` | POST | Parolni qayta tiklash boti uchun Telegram-bot veb-huki. Foydalanuvchini kontakt ulashish orqali aniqlaydi, yangi 10 belgili parol yaratadi, uni `User.PASSWORD` (md5) ga yozadi, spoilerda ochiq matnli parol bilan javob beradi. Javob payloadini `/log/password/<USER_ID>.txt` ga loglaydi |

Ikkala Telegram ishlovchisi ham kontroller tanasida qattiq kodlangan bot tokenlarini olib yuradi — [security landmines](../security-landmines.md) ga qarang.

## Boshqa modullar bilan aloqa nuqtalari

```mermaid
flowchart LR
  A[sd-main ijarachilari] -->|TOKEN konstantasi| L[LicenseController]
  A -->|md5 + token| App[AppController]
  C[Click shlyuzi] -->|checkSign| Cl[ClickController]
  Pm[Payme shlyuzi] -->|HMAC| Py[PaymeController]
  Pn[Paynet shlyuzi] -->|SOAP| Pa[PaynetController]
  C1[1C tungi vazifa] -->|user+pass| C1c[Api1CController]
  Eskiz[Eskiz/Mobizon] -->|DLR| Sm[SmsController]
  Tg[Telegram botlari] -->|chat_id| In[InfoController]
  Sch[Ichki rejalashtiruvchi] -->|Bearer token| Hc[HostController]
  Hc -->|HTTP Basic billing user| Tn[Har bir sd-main ijarachisi /api/analytics]
  Qd[Tashqi KPI paneli] -->|Basic auth| Q[QuestController]

  classDef api  fill:#dbeafe,stroke:#1e40af,color:#000
  classDef ext  fill:#fef3c7,stroke:#92400e,color:#000
  class L,App,Cl,Py,Pa,C1c,Sm,In,Hc,Q api
  class A,C,Pm,Pn,C1,Eskiz,Tg,Sch,Tn,Qd ext
```

- **`operation` moduli** — ko'pgina license chaqiruvlari ortidagi ma'lumotlar yozuvchisi. `LicenseController::actionBuyPackages` `sd` sifatida Yii sessiyasini ochadi, keyin `Subscription`, `Payment`, `Tariff` modellari orqali dispetcherlaydi. [operation-payment](../workflows/operation-payment.md) ga qarang.
- **`Diler::deleteLicense`** confirm da Click, Payme va Paynet ishlovchilaridan chaqiriladi — bu sd-main ni keyingi litsenziya tekshiruvida yangi balansni olishga majbur qiladi.
- **`notification` modulining `NotifyCron`** bu modul bevosita yozmaydigan `notification` jadvalini iste'mol qiladi — lekin `LicenseController::actionBuyPackages` darhol bildirishnomalarni yoqadi.
- **`Logger::writeLog2`** — `ClickController`, `PaymeController` (bilvosita) va `Api1CController` tomonidan muvofiqlik auditlari uchun ishlatiladigan standart so'rov/javob jurnali.

## Tuzoqlar

- **`AppController::actionExecute` ixtiyoriy SQL ni bajaradi.** U `sql` va `token` ni POST maydonlari sifatida qabul qiladi va biling DB ga qarshi bajaradi. Token haqiqiyligi yagona darvoza. `User.TOKEN` ni o'g'irlagan har kim butun biling ma'lumotlar bazasini ta'lim qilishi yoki o'zgartirishi mumkin. [security landmines](../security-landmines.md) ga qarang.
- **`actionGetPrinters` da umuman avtorizatsiya yo'q.** URL ga yetadigan har kimga butun `d0_printers` jadvalini qaytaradi. URL ni ommaviy deb hisoblang.
- **`LicenseController::TOKEN` ommaviy domen konstantasi.** U `LicenseController.php` manba faylida ochiq matnda joylashtirilgan. Repo'ning har qanday sizib chiqishi tokenni sizdiradi. Uni aylantirish har bir sd-main ijarachisining `LicenseService` konfigatsiyasini yangilashni talab qiladi.
- **`HostController` pik soat kesishi.** `actionAuth` dan tashqari har bir amal 08:00 va 19:00 server vaqti orasida HTTP 403 qaytaradi. Bu oyna tashqarisida rejalashtirilgan chaqiruvlar muvaffaqiyatli bo'ladi; oyna ichidagi chaqiruvlar `"This API is not available during peak hours"` bilan jim ravishda muvaffaqiyatsiz bo'ladi.
- **`HostController::actionActivities` har bir ijarachida `/api/analytics` ni chaqirish uchun ishlatiladigan qattiq kodlangan HTTP Basic ma'lumotnomasini** `billing:F0X86tLDJ6OgD6nDZx07SLOzQf5MqgQ8` olib yuradi. Uni aylantirish sd-main'ning `analytics` kontrolleri avtorizatsiyasini ham yangilashni anglatadi.
- **`SmsController::init` so'rovni `sd` sifatida login qiladi.** Har bir amal admin imtiyozlari bilan ishlaydi. Har bir amal uchun avtorizatsiya yo'q. Yagona darvoza — URL ga yetib borish.
- **`InfoController::actionChangePassword` ochiq matndan olingan parollarni diskga yozadi** `/log/password/<USER_ID>.txt` ga. Shell kirishiga ega har kim oxirgi parolni qayta tiklash hodisalarini o'qishi mumkin.
- **`MaintenanceController.php.absolute` ataylab inert.** `.absolute` qo'shimchasi uni avtoyuklashdan chiqarib tashlaydi. Uni `.php` ga qayta nomlash u olib yuradigan har qanday tozalash mantiqini faollashtiradi — buni qilishdan oldin manbaga qarang.
- **To'lov shlyuzi kontrollerlari istisno tashlamaydi.** Ular xatolarni yutib yuboradi va shlyuzga xos JSON kodlarini qaytaradi. Muvaffaqiyatsizliklar `Logger::writeLog2` chiqishida ko'rinadi, ilova jurnalida emas.

## Shuningdek qarang

- [License push workflow](../workflows/license-push.md) — to'liq `LicenseController` oqimi
- [Payment gateways](../payment-gateways.md) — Click, Payme, Paynet chuqur oqimlari
- [Operation payment workflow](../workflows/operation-payment.md) — `Payment` yozuvlari ortidagi to'lov hayot tsikli
- [Auth and access](../auth-and-access.md) — `UserIdentity` va `User.TOKEN` qanday chiqariladi
- [Security landmines](../security-landmines.md) — SQL exec endpoint, qattiq kodlangan tokenlar, ochiq matnli parol jurnali
- [Notifications](../notifications.md) — ilova ichidagi va navbatga olingan bildirishnoma tizimi
- [access moduli](./access.md) — bu ishlovchilardan chaqirilgan bir nechta amallarni darvozalaydigan ruxsatlar panjarasi
