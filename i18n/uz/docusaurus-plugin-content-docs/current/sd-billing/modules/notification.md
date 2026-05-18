---
sidebar_position: 6
title: notification moduli
audience: [engineering, operations, support]
summary: Ilova ichidagi qo'ng'iroq bildirishnoma UI va asinxron NotifyCron navbati. Ikkita kontroller (ApiController, ViewController) plus to'qqizta amal sinflari `Notification` jadvali CRUD ni va so'rovnoma ("tally") xususiyatini boshqaradi. Navbat tomonini NotifyCommand iste'mol qiladi va Telegram, license-delete va visit-write yon ta'sirlarini dispetcherlaydi.
topics: [sd-billing, notification, queue, telegram, tally]
---

# sd-billing `notification` moduli

`notification` moduli operatsion panelida ko'rsatiladigan ilova ichidagi qo'ng'iroqqa egalik qiladi — HQ operator UI ga kirgan har bir dilerga yangiliklar, ogohlantirishlar, ehtiyotkorliklar va so'rovnomalarni itarish uchun ishlatadigan keng tarqaluvchi kanal. Ikki kontroller sirtni ochib beradi: `ApiController` to'qqizta amal sinfiga ulangan AJAX backend, `ViewController` to'rtta legacy server tomonidan renderlangan sahifani render qiladi.

Bu modul sd-billing'ning qolgan qismi tashqi xabarlar uchun ishlatadigan asinxron yon kanalga egalik qilmaydi — u `models/NotifyCron.php` da yashaydi va `commands/NotifyCommand.php` tomonidan bo'shatiladi. Kod bazasida ikkala sirt ham "notification" nomini baham ko'radi, shuning uchun bu sahifa ikkalasini ham qoplaydi va har biri chegarani qayerda chizishini tushuntiradi.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Saqlash |
|---|---|---|
| Operator keng tarqalish | Diler ID lari, valyutalar, distribyutorlar yoki rollar bo'yicha maqsad qilingan bildirishnoma yaratish (news, alert, warning) | `TYPE` `{1,2,3}` da bo'lgan `Notification` qatorlari |
| Ilova ichidagi qo'ng'iroq yetkazib berish | Dilerlar o'qilmagan bildirishnomalarni read endpoint orqali tortadi; ochilganda hisoblagich kamayadi | qabul qiluvchi bo'yicha birlashtirilgan `Notification` |
| So'rovnoma (tally) kampaniyalari | "Tally" — bu maqsadli auditoriyaga itarilgan va alohida kuzatilgan tashqi so'rovnoma URL | `TYPE = TYPE_TALLY = 4` bo'lgan `Notification` qatorlari |
| Avto-faollash dispetcherlash | `is_auto` bayrog'i qo'lda `send-notification` ni kutmasdan saqlashda bildirishnomani darhol dispetcherlashga imkon beradi | `Notification.AUTO` |
| Tahrirlash va o'chirish | `EditNotificationAction` va `DeleteNotificationAction` orqali yuborish oldi mutatsiya; yuborilgan bildirishnomalar `IS_DELETED` orqali yumshoq o'chiriladi | `Notification.IS_DELETED` |
| Asinxron tashqi navbat | Alohida `notify_cron` jadvali Telegram xabarlari, license-delete signallari va visit-write triggerlarini olib yuradi — `notify` konsol buyrug'i tomonidan bo'shatiladi | `notify_cron` jadvali |

## Katalog

```
protected/modules/notification/
  NotificationModule.php
  controllers/
    ApiController.php          # actions() orqali ro'yxatga olingan 9 ta amal (inline amal usullari yo'q)
    ViewController.php         # 4 ta inline amal
  actions/
    notification/
      GetNotificationsAction.php
      CreateNotificationAction.php
      EditNotificationAction.php
      SendNotificationAction.php
      DeleteNotificationAction.php
      GetNotificationInfoAction.php
    tally/
      GetTallyAction.php
      CreateTallyAction.php
      UpdateTallyAction.php
  views/
    view/index.php             # qo'ng'iroq ro'yxati
    view/tally.php             # tally ro'yxati
    view/send.php              # tally ishga tushirish tasdiqlash
    view/delete.php            # tally o'chirish tasdiqlash

# Moduldan tashqari, lekin bog'liq
protected/models/Notification.php       # qator modeli
protected/models/NotifyCron.php         # asinxron tashqi navbat modeli
protected/commands/NotifyCommand.php    # notify_cron ni bo'shatuvchi cron ishchisi
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Avtorizatsiya |
|---|---|---|---|
| `ApiController` | AJAX backend. JSON qaytaradi. Barcha endpointlar `actions()` orqali `ApiAction` ni meros qilib oladigan mustaqil amal sinflariga xaritalanadi | `actions()` xaritasi orqali 9 marshrut | har bir amal kirish panjarasiga qarshi `$this->authorize([], ['operation.notification.index', Access::<flag>])` ni chaqiradi |
| `ViewController` | Server tomondan renderlangan sahifalar. Faqat ko'rinishlarni render qiladi; mutatsiya `ApiController` ni chaqiruvchi JS orqali sodir bo'ladi | `actionNotification`, `actionTally`, `actionSend`, `actionDelete` | har amal uchun `Access::check('operation.notification.index'` yoki `'operation.tally.index')` |

### `ApiController` marshrutlari

Kontrollerda `actionX` usullari yo'q — har bir marshrut `actions()` da e'lon qilingan va `application.modules.notification.actions.*` ostidagi sinfga hal qilinadi. Marshrutlar camelCase emas, kebab-case da.

| Marshrut | Amal sinfi | Ruxsat | Nima qiladi |
|---|---|---|---|
| `/notification/api/get-notifications` | `GetNotificationsAction` | `operation.notification.index` SHOW | Tip, holat, sana oralig'i bo'yicha filtrlangan sahifalangan bildirishnoma ro'yxatini qaytaradi |
| `/notification/api/create-notification` | `CreateNotificationAction` | `operation.notification.index` CREATE | `Notification` qatorini kiritadi. Tip `news/alert/warning` satridan 1/2/3 konstantalariga xaritalanadi. Maqsadlar: aniq `dealer_ids` yoki berilgan `currency_ids` va `distributor_ids` dagi barcha dilerlar. Ixtiyoriy `roles` va `is_auto` bayrog'i |
| `/notification/api/edit-notification` | `EditNotificationAction` | `operation.notification.index` UPDATE | Yuborilishidan oldin title, preview, content, maqsadlarni yangilash |
| `/notification/api/send-notification` | `SendNotificationAction` | `operation.notification.index` UPDATE | `STATUS` ni dispetcherlangan ga aylantirish; auditoriya filtrini qabul qiluvchi bo'yicha yetkazib berish qatorlariga kengaytirish |
| `/notification/api/delete-notification` | `DeleteNotificationAction` | `operation.notification.index` DELETE | `IS_DELETED = 1` ni o'rnatish orqali yumshoq o'chirish |
| `/notification/api/notification-info` | `GetNotificationInfoAction` | `operation.notification.index` SHOW | Yetkazib berish hisoblagichi bilan bir bildirishnoma tafsiloti |
| `/notification/api/get-tally` | `GetTallyAction` | `operation.tally.index` SHOW | Tally ro'yxati (`Notification.TYPE = TYPE_TALLY`) |
| `/notification/api/create-tally` | `CreateTallyAction` | `operation.tally.index` CREATE | Tally yaratish. So'rovnoma URL ni `DETAIL` da, tashqi API kalitini `PREVIEW` da saqlaydi |
| `/notification/api/edit-tally` | `UpdateTallyAction` | `operation.tally.index` UPDATE | Tally ni tahrirlash |

`is_auto` semantikasi: 1 ga o'rnatilganda, bildirishnoma aniq `send-notification` chaqirig'isiz saqlashda dispetcherlanishi kerak. Bayroq saqlanadi; haqiqiy avto-dispetcherlash xatti-harakati `Notification` ga post-save xukida (amal sinfida emas) joylashgan.

### `ViewController` amallari

| Amal | Nima qiladi | Ruxsat |
|---|---|---|
| `actionNotification` | Bildirishnoma ro'yxati ko'rinishini render qiladi. JS `ApiController` endpointlariga uradi | `operation.notification.index` SHOW |
| `actionTally` | Tally ro'yxati ko'rinishini render qiladi | `operation.tally.index` SHOW |
| `actionSend` | Tally bo'yicha yuborish tasdiqlash sahifasini render qiladi. Tally mavjudligini, `TYPE = TYPE_TALLY` ga ega ekanligini va yumshoq o'chirilmaganligini tasdiqlaydi. Stub taraqqiyot blokini (`completed: 0, total: 0`) yuklaydi | `operation.tally.index` SHOW |
| `actionDelete` | Tally bo'yicha o'chirish tasdiqlash sahifasini render qiladi | `operation.tally.index` DELETE |

Ham `actionSend` ham `actionDelete` qator yo'q, tally emas yoki allaqachon yumshoq o'chirilgan bo'lsa `CHttpException(404)` ni tashlaydi.

## Ilova ichidagi qo'ng'iroq vs asinxron NotifyCron navbati

```mermaid
flowchart LR
  Op[Operator]
  Op -->|"POST create-notification"| API[ApiController]
  API --> N[(Notification jadvali)]
  Op -->|"POST send-notification"| API
  API --> N
  N -->|"qo'ng'iroq UI tomonidan so'raladi"| Bell[Diler panelining qo'ng'irog'i]

  Bill[Litsenziya hodisalari,<br/>tashrif yozuvlari,<br/>Telegram ogohlantirishlari]
  Bill --> NC[(notify_cron navbati)]
  Cron[NotifyCommand cron] -->|"bo'shatadi"| NC
  NC -->|"TYPE_TELEGRAM"| TG[Telegram bot]
  NC -->|"TYPE_LICENSE_DELETE"| LD[Diler::deleteLicense<br/>fan-out]
  NC -->|"TYPE_VISIT_WRITE"| VW[Tashrif logini yozish]

  classDef ui     fill:#dbeafe,stroke:#1e40af,color:#000
  classDef store  fill:#fef3c7,stroke:#92400e,color:#000
  classDef worker fill:#dcfce7,stroke:#166534,color:#000
  class API,Bell,Op ui
  class N,NC store
  class Cron,Bill,TG,LD,VW worker
```

Ikkita tizim jadvalni baham ko'rmaydi:

- **`Notification`** pull asosida. Diler paneli uni so'raydi. Bu modul kontrollerlari tomonidan yaratiladi va boshqariladi.
- **`NotifyCron`** push asosida. Cron ishchisi Telegramga, sd-main ga va h.k. chaqiradi. Telegram uchun `NotifyCron::create($chat_id, $text, ...)` orqali kod bazasi bo'ylab har qanday chaqiruvchilar va `TYPE_LICENSE_DELETE` va `TYPE_VISIT_WRITE` uchun maxsus zavod usullari tomonidan yaratiladi. `NotifyCommand` (Yii konsol buyrug'i) tomonidan bo'shatiladi.

Uchta `NotifyCron` turi:

| Tip konstantasi | Qiymat | Ishlab chiqaruvchi | Iste'molchi ta'siri |
|---|---|---|---|
| `TYPE_TELEGRAM` | `"telegram"` | Har qanday moduldan `NotifyCron::create(...)` — litsenziya tugashi ogohlantirishlari, to'lov kvitansiyalari, qo'lda operator ping lari | `Telegram::sendNow` orqali Telegram xabarini yuboradi |
| `TYPE_LICENSE_DELETE` | `"license_delete"` | `LicenseController` va `Diler::deleteLicense` dan litsenziya o'zgarishi hodisalari | Litsenziya keshini majburlash uchun ta'sirlangan sd-main ijarachisiga qaytadi |
| `TYPE_VISIT_WRITE` | `"visit_write"` | Tashrifga oid triggerlar, odatda operations dan | Ijarachi tomonida tashrif log yozuvini yozadi |

`NotifyCommand` (`protected/commands/NotifyCommand.php` da) — ishchi. U `notify_cron` qatorlarini so'raydi, `type` bo'yicha dispetcherlaydi va muvaffaqiyatda qatorni qayta ishlangan deb belgilaydi.

## Boshqa modullar bilan aloqa nuqtalari

- **`access` moduli** — ruxsat himoyasi. Har bir `ApiController` marshruti `operation.notification.index` yoki `operation.tally.index` da darvozalanadi. [access moduli](./access.md) ga qarang.
- **`operation` moduli** — bildirishnomalarni boshqarish uchun operator UI yashagan joy — bu modul endpointlarini chaqiradigan ko'rinishlar va JS operatsion panelining qismi.
- **`api/LicenseController`** — `TYPE_LICENSE_DELETE` va `TYPE_TELEGRAM` payloadlari bilan `notify_cron` ga eng katta ishlab chiqaruvchilardan biri. [license push workflow](../workflows/license-push.md) ga qarang.
- **`operation/notification` qoidalari** — balans va litsenziya hodisalarini `notify_cron` qatorlariga aylantiruvchi yoqilish tomoni. [operation-notification-rules](../workflows/operation-notification-rules.md) ga qarang.
- **`Telegram` komponenti** (`protected/components/Telegram.php`) — haqiqiy HTTP wrapper. `NotifyCron` har bir bo'shatilgan qator uchun `Telegram::sendNow` ni post qiladi.

## Tuzoqlar

- **Tally — boshqa TYPE ga ega `Notification`.** Alohida `tally` jadvali yo'q. `Notification.TYPE = 4` qatorni broadcast dan so'rovnomaga aylantiradi va `PREVIEW`/`DETAIL` ustunlari `api_key` va `url` sifatida qayta ishlatiladi. TYPE filtri siz `Notification` ga so'rovlar broadcastlar va so'rovnomalarni aralashtiradi.
- **`ViewController` dagi `actionSend` faqat tasdiqlash sahifasini render qiladi.** Haqiqiy yuborish — `/notification/api/send-notification` ga JS POST. Sahifa amalni o'zi bajarmaydi.
- **`is_auto` `CreateNotificationAction` dan yoqilmaydi.** Amal bayroqni saqlaydi, lekin send pipelineni inline chaqirmaydi. Avto-dispetcherlash xatti-harakati `Notification` model xuklarida yashaydi — bunga tayanishdan oldin `protected/models/Notification.php` da tekshiring.
- **`ApiController` da inline amallari yo'q.** Kontrollerda `actionGetNotifications` ni grep qilish hech narsa qaytarmaydi. Marshrutlar `actions()` da e'lon qilingan va mustaqil sinflarga hal qilinadi — bu AJAX modullari uchun standart sd-billing namunasi, lekin greplarni chalkashtiradi.
- **Ikki bildirishnoma tizimi "notification" so'zini bir-birining o'rniga ishlatadi.** Tikket "bildirishnoma yuborilmadi" deganda, qaysi biri ekanini aniqlang: ilova ichidagi qo'ng'iroq qatori (`Notification` jadvali) yoki asinxron tashqi xabar (`notify_cron` qatori). Sahifalar va saqlash mustaqil.
- **`NotifyCron` qatorlari qayta urinishda omon qoladi, lekin idempotency kalitiga ega emas.** Agar cron ishchisi `TYPE_TELEGRAM` qatorini dispetcher qilsa va Telegram tezligini cheklasa, keyingi ishchi tiki qayta yuboradi. `NotifyCron` da ko'rinadigan `attempts` chegarasi yo'q — qayta urinishlar cheklangan deb taxmin qilishdan oldin `NotifyCommand.php` ni tekshiring.
- **`IS_DELETED` orqali yumshoq o'chirish.** Yuborilgan bildirishnomalar UI dan qattiq o'chirilmaydi. Qo'ng'iroq endpoint `IS_DELETED = 0` ni filtrlashi kerak, aks holda eski qatorlar paydo bo'ladi.

## Shuningdek qarang

- [Bildirishnomalar haqida umumiy ma'lumot](../notifications.md) — qo'ng'iroq kanali ishlab chiqaruvchisi tomoni
- [Operation notification rules](../workflows/operation-notification-rules.md) — `notify_cron` qatorlarini yaratuvchi qoida yoqish dvigateli
- [License push workflow](../workflows/license-push.md) — `TYPE_LICENSE_DELETE` trafigi eng katta manbai
- [access moduli](./access.md) — bu yerdagi har bir endpoint tomonidan tekshirilgan ruxsatlar
- [Cron and settlement](../cron-and-settlement.md) — `NotifyCommand` qismi bo'lgan kengroq cron landshafti
