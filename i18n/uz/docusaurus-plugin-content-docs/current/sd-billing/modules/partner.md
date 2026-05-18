---
sidebar_position: 7
title: partner moduli
audience: [engineering, partners, hq-admin]
summary: Sherik o'z-o'ziga xizmat portali. Beshta kontroller va sakkizta amal ROLE_PARTNER ga ega foydalanuvchilarga ularga tayinlangan dilerlarni ko'rish va yengil boshqarish, hamda ular egalik qilgan dilerlar (Diler.SALE_ID orqali) ga doirasidagi obuna, to'lov va hisobot ma'lumotlarini o'qishga imkon beradi.
topics: [sd-billing, partner, self-service, rbac, dealer]
---

# sd-billing `partner` moduli

`partner` moduli — savdo sheriklari uchun o'z-o'ziga xizmat portali. Sherik — `ROLE = ROLE_PARTNER` bilan biling foydalanuvchisi. Bunday foydalanuvchi kirganda, global `PartnerAccessService::checkAccess` filtri uni bu modulga plyus `directory` moduliga, `dashboard/dashboard/index` lending sahifasiga va kirish/chiqish uchun `site/*` ga cheklaydi. Bu oq ro'yxat tashqarisidagi har qanday narsa `CHttpException(403)` ni tashlaydi.

Portal sherikga faqat o'zi egalik qiladigan dilerlarni ko'rsatadi. Egalik `Diler.SALE_ID` orqali kuzatiladi — diler qatoridagi sherikning `User.USER_ID` ga ishora qiluvchi tashqi kalit. Bu moduldagi har bir list so'rovi `Yii::app()->user->isPartner()` true bo'lganda bu ustunga filtrlaydi; admin ko'ruvchilar har qanday sherik-rol foydalanuvchisiga tegishli `SALE_ID` ga ega barcha dilerlarni ko'radi.

Beshta kontroller, sakkizta amal. sd-billing'da boshqa joyda ishlatilgan xuddi shu kebab-case amal sinfi namunasi: kontrollerlar `actions()` da marshrutlarni e'lon qiladi va `application.modules.partner.actions.*` ostidagi mustaqil sinflarga delegatsiya qiladi.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Doiralash |
|---|---|---|
| Diler o'z-o'zini boshqarish | Sherikga tayinlangan dilerni ro'yxatlash, get, yaratish, yangilash | sheriklar uchun `Diler.SALE_ID = current_user.USER_ID`; adminlar uchun barcha SALE_ID ga egalik qiluvchi dilerlar |
| Diler obuna ko'rinishi | Sherik UI da renderlangan diler bo'yicha obuna ro'yxati | diler chaqiruvchi sherikga tegishli bo'lishi kerak |
| Diler to'lov ko'rinishi | Diler bo'yicha to'lov tarixi | diler chaqiruvchi sherikga tegishli bo'lishi kerak |
| Obuna hisoboti | Sherikning barcha dilerlari bo'ylab obuna yig'masi | SALE_ID ga birlashtirilgan dilerlar bo'yicha filtrlangan |
| Qattiq kodlangan marshrut oq ro'yxati | Sherik-rol foydalanuvchilari bu modul + kichik oq ro'yxat tashqarisida navigatsiya qila olmaydi | `PartnerAccessService` tomonidan global ravishda majburlanadi |

## Katalog

```
protected/modules/partner/
  controllers/
    DealerController.php          (4 marshrut, VController ni meros qiladi)
    SubscriptionController.php    (1 marshrut + 1 inline view amal)
    PaymentController.php         (1 marshrut + 1 inline view amal)
    ReportController.php          (1 marshrut)
    ViewController.php            (2 inline view amal)
  actions/
    dealer/
      DealerListAction.php
      DealerGetAction.php
      DealerCreateAction.php
      DealerUpdateAction.php
    subscription/
      DealerSubscriptionListAction.php
    payment/
      DealerPaymentListAction.php
    report/
      SubscriptionListAction.php
  views/
    payment/dealer.php
    subscription/dealer.php
    view/dealer.php
    view/subscription.php

# Moduldan tashqari, lekin yuk ko'taruvchi
protected/components/PartnerAccessService.php       # global filtr
protected/components/VController.php                # mehmonlarni /site/login ga yo'naltiradi
```

`VController::init()` bitta narsani qiladi: agar foydalanuvchi mehmon bo'lsa, `/site/login` ga yo'naltiradi. `DealerController` uni meros qiladi; qolganlari oddiy `Controller` ni meros qiladi. `Controller` filtr zanjiri hali ham `PartnerAccessService::checkAccess` ni ishga tushiradi, shuning uchun amaliy farq faqat mehmonni qayta yo'naltirishdir.

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Avtorizatsiya |
|---|---|---|---|
| `DealerController` | Sherik doirasidagi diler CRUD | `list`, `get`, `create`, `update` (hammasi `actions()` xaritasi orqali) | har amal uchun `authorize([], ['operation.partner.dealer', Access::SHOW or CREATE or UPDATE])`; faqat sherik tarmoqlari `Yii::app()->user->isPartner()` bo'yicha |
| `SubscriptionController` | Diler obuna ma'lumoti | `dealer-subscription-list` (AJAX) + `actionDealer` (ko'rinish renderi) | `operation.partner.dealer` SHOW |
| `PaymentController` | Diler to'lov ma'lumoti | `dealer-payment-list` (AJAX) + `actionDealer` (ko'rinish renderi) | `operation.partner.dealer` SHOW |
| `ReportController` | Dilerlar aro hisobot | `subscription-list` (AJAX) | `operation.partner.report.subscription` SHOW |
| `ViewController` | Kirish sahifalarini render qilish | `actionSubscription`, `actionDealer` | `Access::check('operation.partner.report.subscription' / 'operation.partner.dealer', Access::SHOW)` |

### `DealerController` marshrutlari

To'rttala marshrut ham `actions()` da ro'yxatga olingan POST-standart-XHR endpointlar. Har bir amal sinfi `ApiAction` ni meros qiladi va `$this->authenticate()` keyin `$this->authorize(...)` bilan boshlanadi.

| Marshrut | Amal sinfi | Metod | Nima qiladi |
|---|---|---|---|
| `list` | `DealerListAction` | GET | Diler ro'yxatini qaytaradi. Sherik tarmog'i `dil.SALE_ID = current_user.USER_ID` bo'yicha filtrlaydi. Admin tarmog'i `SALE_ID` `ROLE = ROLE_PARTNER` ga ega har qanday foydalanuvchiga tegishli dilerlarni qaytaradi. Natija UI faqat sherik amallarini adminlar uchun yashirishi mumkinligi uchun `user_role` ni o'z ichiga oladi |
| `get` | `DealerGetAction` | GET | Bitta diler tafsiloti. Chaqiruvchi sherik bo'lmasa (yoki admin boshqa joyda) rad etadi — `if (!$this->user->isPartner()) { ... }` amal ichidagi birinchi darvoza |
| `create` | `DealerCreateAction` | POST | `SALE_ID = current_user.USER_ID` bilan `Diler` qatorini kiritadi. Xuddi shu faqat-sherik darvoza |
| `update` | `DealerUpdateAction` | POST | Mavjud diler maydonlarini yangilash. Faqat-sherik darvoza. Chaqiruvchi `SALE_ID` orqali dilerga egalik qilishi kerak |

Qaytarilgan diler qatori `id, name, host, domain, partner_name, balance, city_id, currency_id, active_to, status, credit_amount, credit_date, min_license, created_at, updated_at` ni olib yuradi. `partner_name` — `SALE_ID` uchun birlashtirilgan `User.NAME` — faqat admin tarmog'ida foydali.

### `SubscriptionController` amallari

| Marshrut yoki amal | Metod | Nima qiladi |
|---|---|---|
| `dealer-subscription-list` | XHR | `DealerSubscriptionListAction`. Bir diler uchun obuna qatorlarini qaytaradi. Chaqiruvchi dilerga egalik qilishi (sherik tarmog'i) yoki admin bo'lishi kerak |
| `actionDealer` | GET | `subscription/dealer.php` ni render qiladi — diler bo'yicha obuna ko'rinishi qobig'i |

### `PaymentController` amallari

| Marshrut yoki amal | Metod | Nima qiladi |
|---|---|---|
| `dealer-payment-list` | XHR | `DealerPaymentListAction`. Bir diler uchun to'lov qatorlarini qaytaradi. Xuddi shu egalik darvozasi |
| `actionDealer` | GET | `payment/dealer.php` ni render qiladi |

### `ReportController` amallari

| Marshrut | Metod | Nima qiladi |
|---|---|---|
| `subscription-list` | XHR | `SubscriptionListAction`. Dilerlar aro obuna hisoboti. Sherik tarmog'i `Diler` ga birlashtiradi va `SALE_ID = current_user` bo'yicha filtrlaydi. `operation.partner.report.subscription` SHOW bilan darvozalanadi |

### `ViewController` amallari

| Amal | Nima qiladi |
|---|---|
| `actionSubscription` | Sherik obuna-hisobot sahifa qobig'ini render qiladi. `Access::check('operation.partner.report.subscription', Access::SHOW)` |
| `actionDealer` | Sherik diler-ro'yxat sahifa qobig'ini render qiladi. `Access::check('operation.partner.dealer', Access::SHOW)` |

## Sherik so'rov oqimi

```mermaid
sequenceDiagram
  participant U as Sherik brauzeri
  participant Site as site/login
  participant Filt as PartnerAccessService.checkAccess
  participant V as ViewController.dealer
  participant Api as DealerController.list
  participant DB as biling DB

  U->>Site: POST hisob ma'lumotlari
  Site-->>U: cookie sessiya
  U->>V: GET /partner/view/dealer
  V->>Filt: filtr zanjiri
  Filt-->>V: ruxsat (module = partner)
  V-->>U: dealer.php ni render qilish

  U->>Api: GET /partner/dealer/list
  Api->>Filt: filtr zanjiri
  Filt-->>Api: ruxsat
  Api->>Api: authenticate + authorize(operation.partner.dealer, SHOW)
  Api->>DB: SELECT FROM d0_diler WHERE SALE_ID = :user_id
  DB-->>Api: qatorlar
  Api-->>U: JSON { dealers, user_role }

  U->>Api: POST /partner/dashboard/dashboard/index (qochishga urinish)
  Api->>Filt: filtr zanjiri
  Filt-->>U: HTTP 403 (faqat dashboard/dashboard/index oq ro'yxatda; boshqa dashboard sub-yo'llar rad etiladi)
```

`PartnerAccessService::checkAccess` filtri yuk ko'taruvchi qism. U `Yii::app()->user->getUser()->isPartner()` ni tekshiradi va keyin joriy `module/controller/action` ni oq ro'yxatga moslashtiradi:

- `module === 'partner'` — ruxsat
- `module === 'directory'` — ruxsat
- `controllerId === 'site'` — ruxsat
- `module === 'dashboard' && controllerId === 'dashboard' && actionId === 'index'` — ruxsat
- boshqa hammasi — `CHttpException(403)` ni tashlash

## Boshqa modullar bilan aloqa nuqtalari

- **`access` moduli** bu yerda tekshirilgan ruxsat kalitlariga egalik qiladi: `operation.partner.dealer`, `operation.partner.report.subscription`. `ROLE_PARTNER` uchun rol standart qiymati bu kalitlarda SHOW ni berishi kerak, aks holda sheriklar o'z portallaridan foydalana olmaydi. [access moduli](./access.md) ga qarang.
- **`directory` moduli** `PartnerAccessService` tomonidan oq ro'yxatga olingan, chunki sherik UI ga shaharlar, valyutalar, distribyutorlarni qidirish kerak. Bu oq ro'yxatsiz dropdownlar 403 oladi.
- **`dashboard` moduli** — faqat `dashboard/dashboard/index` marshruti yetib boriladi. Boshqa har qanday dashboard havolasini bosadigan sherik HTTP 403 oladi.
- **`operation` moduli** bu modul o'qiydigan `Subscription`, `Payment`, `Diler` jadvallariga egalik qiladi. Sherik tomonidan `DealerCreateAction` va `DealerUpdateAction` mutatsiyalari to'g'ridan-to'g'ri `d0_diler` ga yozadi. Ikkalasi o'rtasida operation tomonidan tekshirish yo'q.
- **`api` moduli** sherik portali tomonidan to'g'ridan-to'g'ri ishlatilmaydi, lekin sherikga ko'rinadigan dilerlar `api/LicenseController` orqali sinxronizatsiya qilingan xuddi shu `Diler` qatorlari.

## Tuzoqlar

- **`SALE_ID` — yagona egalik kaliti.** Agar `SALE_ID` null bo'lsa yoki sherik bo'lmagan foydalanuvchiga ishora qilsa, diler hech qachon sherik ro'yxatida ko'rinmaydi — va admin tarmog'ida ham hech qachon ko'rinmaydi (u `SALE_ID IN (...partner users)` bo'yicha filtrlaydi). Bu moduldan tashqarida qo'shilgan yangi dilerlarga aniq `SALE_ID` o'rnatilishi kerak.
- **Global filtr tarixiy ravishda izohlanib qolgan.** [modullar umumiy ko'rinishi](../modules.md) ga qarang — `PartnerAccessService::checkAccess` ilgari asosiy kontrollerda chetlab o'tilgan, sherik-rol foydalanuvchilarini butun admin ilovasi bo'ylab erkin navigatsiya qilishga ruxsat bergan. Unga tayanishdan oldin chaqiruv joyi tirik ekanligini tasdiqlang.
- **`DealerCreateAction` `SALE_ID = current_user.USER_ID` ni yozadi.** Sherik nomidan `create` ni chaqiradigan admin hali ham adminning USER_ID si bilan bosilgan bo'ladi. Dilerni muayyan sherikga tayinlash uchun `sale_id` ni aniq uzating yoki yaratishdan keyin yangilang.
- **Obuna va to'lov ro'yxatlari so'rovdan diler ID ga ishonadi.** Egalik tekshiruvi "chaqiruvchi sherikmi" emas, har doim "chaqiruvchi X dilerga egalikmi". `DealerSubscriptionListAction` va `DealerPaymentListAction` da `dealer_id` parametri `SALE_ID` ga solishtirilganligini tasdiqlang, doiralashga tayanishdan oldin.
- **`ViewController::actionSubscription` va `actionDealer` `Access::check` ni ishlatadi.** AJAX kontrollerlar `authorize` ni (dan `ApiAction`) ishlatadi. Ikkala yo'l xuddi shu ruxsat kalitlarini o'qiydi, lekin muvaffaqiyatsizlik rejimlari farq qiladi — `Access::check` `CHttpException(403)` ni tashlaydi, `authorize` JSON `{success: false, ...}` ni qaytaradi.
- **`DealerController` `VController` ni meros qiladi, qolganlari `Controller` ni meros qiladi.** `VController::init` mehmonlarni `/site/login` ga yo'naltiradi; qolganlari filtr zanjiriga tayanadi. Mos kelmaydigan meros mehmon xatti-harakati URL yo'li bo'yicha farq qilishini anglatadi.
- **`directory` oq ro'yxati keng.** Sherik `directory` moduli ochib bergan har bir directory ni — shaharlar, valyutalar, distribyutorlar, paket turlarini — o'qiy oladi. Agar har qanday directory o'zining API endpointlari orqali sezgir ma'lumotlarni ochib bersa, sheriklar uni o'qishi mumkin.

## Shuningdek qarang

- [Modullar umumiy ko'rinishi](../modules.md) — `partner` qismi rolni va filtrning tarixiy holatini tushuntiradi
- [access moduli](./access.md) — bu yerda darvozalangan ruxsat kalitlari
- [Auth and access](../auth-and-access.md) — `ROLE_PARTNER` va `User.SALE_ID` qanday tayinlanadi
- [Security landmines](../security-landmines.md) — filtr-chetlab o'tish tarixiy muammosi
- [Operation subscription workflow](../workflows/operation-subscription.md) — bu yerda ko'rsatilgan obuna qatorlari uchun haqiqat manbai
- [Operation payment workflow](../workflows/operation-payment.md) — to'lovlar uchun xuddi shu
