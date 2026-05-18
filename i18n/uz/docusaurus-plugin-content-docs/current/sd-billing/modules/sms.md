---
sidebar_position: 4
title: sms moduli
audience: [engineering, billing-ops, integrations]
summary: SMS paket katalogi va diler SMS kvota tizimini qo'llab-quvvatlovchi sotib olingan paket defteri. Eskiz (UZ) va Mobizon (KZ) provayder integratsiyalarini o'raydi va yetkazib berish kvitansiyalarini har bir paket foydalanish hisoblagichiga qaytarib solishtiradi.
topics: [sd-billing, sms, eskiz, mobizon, dlr, quota]
---

# sd-billing `sms` moduli

`sms` moduli — sd-billing SMS kvota tizimi uchun boshqaruv UI. Dilerlar `SmsPackage` qatorlari katalogidan SMS kreditlari to'plamlarini sotib oladi, xarid sotib olish vaqtida narx va chegarani belgilaydigan `SmsBoughtPackage` qatorini ishlab chiqaradi va SD-app xabarlarni yuborgani sari bu qatorlarning `USED_LIMIT` hisoblagichlari yuqori oqim provayderdan yetkazib berish kvitansiyalari (DLR) asosida oshib boradi.

Bu modul katalog va sotib olingan defter CRUD ga egalik qiladi. Haqiqiy yuborish va DLR yo'li `api/SmsController` (Eskiz/Mobizon dan kiruvchi veb-huklar) va `protected/components/Sms.php` (chiquvchi provayder mijozi) da yashaydi. Ikkalasi quyida havola qilingan.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Egasi bo'lgan rol(lar) |
|---|---|---|
| Paket katalogi CRUD | `SmsPackage` qatorlarini yaratish, tahrirlash, o'chirish (nom, valyuta, SMS chegarasi, narx) | role 3 admin |
| Sotib olingan paket defteri | `SmsBoughtPackage` qatorlarini ro'yxatlash va yumshoq o'chirish (har bir diler xaridi uchun bittadan) | role 3 admin |
| Eskiz balansini ko'rsatish | Katalog index sahifasi `Sms::userInfo()` ni chaqiradi va sahifa sarlavhasida jonli Eskiz akkaunt balansini render qiladi | role 3 admin |
| Eskiz token keshlash | `Sms` komponenti bearer tokenini `upload/sms_token.txt` ga 30 kun davomida keshlaydi; cron uni har kuni 08:00 da aylantiradi | system |
| Provayder marshrutlash | UZ trafigi → Eskiz (`notify.eskiz.uz`); KZ trafigi → Mobizon (`api.mobizon.kz`) — diler tomonidan emas, diler davlatiga asosan har bir chaqiruvda tanlanadi | engineering |
| DLR solishtirish | `api/sms/callback` DELIVERED holatidagi qayta chaqiruvlarni iste'mol qiladi, `LIKE %dealer_id%` moslashuvi bo'yicha `SmsBoughtPackage.USED_LIMIT` ni kamaytiradi | system |

## Katalog

```
protected/modules/sms/
  SmsModule.php
  controllers/
    PackageController.php       (5 amal: index, returnAjaxForm, createAjax, updateAjax, delete)
    BoughtController.php        (2 amal: index, delete)
  models/
    SmsPackage.php              # d0_sms_packages katalogi
    SmsBoughtPackage.php        # d0_sms_bought_packages sotib olingan defter
    BoughtPackage.php           # legacy taxallus
  views/
    package/                    # katalog UI (_form.php + index.php)
    bought/                     # sotib olingan defter UI

# boshqa joylarda, lekin havola qilingan:
protected/components/
  Sms.php                       # Eskiz / Mobizon provayder mijozi + token keshi
protected/modules/api/controllers/
  SmsController.php             # kiruvchi DLR veb-hukasi (actionCallback) + chiquvchi yuborish proksilari
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Avtorizatsiya |
|---|---|---|---|
| `PackageController` | `SmsPackage` uchun katalog CRUD | `index`, `returnAjaxForm`, `createAjax`, `updateAjax`, `delete` | Yii `accessControl` filtri; faqat `index` da `roles => [3]` (admin). Boshqa amallar `accessRules()` orqali xuddi shu ruxsat qoidasini meros qiladi |
| `BoughtController` | Sotib olingan defter boshqaruvi | `index`, `delete` | Xuddi shu — `index` da `roles => [3]` bilan `accessControl` |

### `PackageController` amallari

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionIndex` | GET, POST | GET paketlar ro'yxati, valyuta filtri va `Sms::userInfo()` dan jonli Eskiz balansi bilan `views/package/index.php` ni render qiladi. `name=delete` va `delete_id` bilan POST bitta `SmsPackage` ni yumshoq o'chiradi |
| `actionReturnAjaxForm` | XHR | Yaratish yoki yangilash uchun `_form.php` partialni qaytaradi. `update_id` o'rnatilganida mavjud qatorni yuklaydi; aks holda bo'sh yangi modelni xizmat qiladi |
| `actionCreateAjax` | POST/XHR | Yangi `SmsPackage` ni tekshiradi, `CREATED_BY` ni belgilaydi, saqlaydi. `{success: true, id}` yoki `{success: false, errors}` qaytaradi |
| `actionUpdateAjax` | POST/XHR | `loadModel` orqali yuklaydi, `UPDATED_BY` ni o'rnatadi, saqlaydi. Xuddi shu javob shakli |
| `actionDelete` | POST | Ommaviy yumshoq o'chirish: CSV `ids` ni ajratadi, har birida `SmsPackage::deletePackage()` ni chaqiradi, qayta yo'naltiradi |

Kontrollerning `init()` `$this->ajaxCrudBehavior->register_Js_Css()` ni chaqiradi va `behaviors()` xaritasi `SmsPackage` ga qarshi `_form` forma taxallusi va sahifada 10 qator bilan standart sd-billing `AjaxCrudBehavior` ni ro'yxatga oladi.

### `BoughtController` amallari

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionIndex` | GET, POST | GET valyuta bo'yicha filtrlangan sotib olingan defterni render qiladi. `name=delete` va `delete_id` bilan POST `model->deletePackage()` orqali bitta `SmsBoughtPackage` ni yumshoq o'chiradi |
| `actionDelete` | POST | CSV `ids` dan ommaviy yumshoq o'chirish, `redirect` POST maydoniga qayta yo'naltirish |

## Provayder integratsiyasi

`protected/components/Sms.php` chiqish mijozi. U quyidagilarni ochib beradi:

| Metod | Provayder | Endpoint | Avtorizatsiya |
|---|---|---|---|
| `userInfo()` | Eskiz | `GET notify.eskiz.uz/api/auth/user` | `Authorization: Bearer :token:` |
| `send($phone, $txt)` | Eskiz | `POST notify.eskiz.uz/api/message/sms/send` (`4546` dan) | Bearer token |
| `sendKz($phone, $txt)` | Mobizon | `POST api.mobizon.kz/service/Message/SendSmsMessage` | URL dagi API kalit |
| `multy($messages, $host)` | Eskiz | `POST notify.eskiz.uz/api/message/sms/send-batch` (ko'p qabul qiluvchi) | Bearer token |
| `deleteToken()` | n/a | Keshlangan token faylini olib tashlaydi | n/a |

Eskiz tokeni `upload/sms_token.txt` da yashaydi va yo'q bo'lganda konstruksiyada yangilanadi. Har kuni 08:00 da cron ishi 30 kunlik tugashdan oldin aylanishni majburlash uchun `deleteToken()` ni chaqiradi. Ma'lumotlar `Sms.php` da qattiq kodlangan konstantalar:

```
const EMAIL    = "a.bozorov@gmail.com"
const PASSWORD = ":redacted-eskiz-password:"
```

Mobizon API kaliti `sendKz` metodi tanasida qattiq kodlangan. Ikkalasi ham [Security landmines](../security-landmines.md) da belgilangan.

## Xarid, yuborish va DLR solishtirish

```mermaid
sequenceDiagram
  participant Ops as sd-billing admin
  participant Pkg as PackageController
  participant Bought as SmsBoughtPackage
  participant SD as SD-app
  participant Eskiz as Eskiz / Mobizon
  participant Cb as api/sms/callback

  Ops->>Pkg: createAjax (katalog qatorini aniqlash)
  Pkg-->>Ops: SmsPackage saqlandi

  Note over SD,Eskiz: diler paketni sotib oladi
  SD->>Bought: SmsBoughtPackage ni kiritish<br/>PACKAGE_ID, DEALERS, AMOUNT, SMS_LIMIT, USED_LIMIT=0

  Note over SD,Eskiz: diler SMS yuboradi
  SD->>Eskiz: Sms.send phone txt
  Eskiz-->>SD: { status: 'waiting', id }

  Eskiz->>Cb: POST host, status:DELIVERED, sms_count
  Cb->>Bought: WHERE DEALERS LIKE %dealer_id% AND USED_LIMIT < SMS_LIMIT
  loop ochiq paketlar bo'ylab sms_count ni bo'shatish
    Cb->>Bought: bought.USED_LIMIT += min sms_count, getLimit
  end
  Cb->>SD: POST domain /sms/callback/item (DLR ni yo'naltirish)
```

DLR qayta chaqiruv yo'li:

1. `api/sms/callback` xom payloadni audit uchun `log/sms-callback-all.json` ga yozadi.
2. `host` ni `Diler` qatoriga moslashtiradi.
3. `status: DELIVERED` da dilerning to'liq iste'mol qilinmagan barcha `SmsBoughtPackage` qatorlarini topadi va eskidan boshlab `sms_count` ni ular bo'ylab bo'shatadi.
4. `DELIVERED` yoki `REJECTED` da downstream qayta ishlash uchun `{DOMAIN}/sms/callback/item` da dilerning SD-app ga qayta chaqiruvni yo'naltiradi.

## Boshqa modullar bilan aloqa nuqtalari

- **`api/sms/callback`** `SmsBoughtPackage.USED_LIMIT` ni yozadi. `sms` moduli modelga egalik qiladi, lekin yozishlar `api` modulida sodir bo'ladi.
- **`d0_diler.HOST`** DLR larni dilerlarga moslashtirish uchun qidiruv kaliti. SD-app ning chiquvchi qayta chaqiruv URL ni yangilamasdan hostni qayta nomlash solishtirishni jim ravishda buzadi.
- **`Currency`** ham katalog ham defter sahifalarida dropdown manbai — paketlar muayyan valyutada narxlanadi va faqat o'sha valyutadagi xaridlar paketni tortib oladi.
- **`operation` moduli** — xaridlar `SmsBoughtPackage` qatorini kirituvchi operation/dealer oqimi orqali sodir bo'ladi. Bu modul o'qish va tozalash tomoni.

## Tuzoqlar

- **DEALERS ustuni vergul bilan ajratilgan satr, `LIKE %dealer_id%` bilan moslashtirilgan.** id `12` bo'lgan diler `DEALERS = "1,123,5"` bo'lgan sotib olingan paketga mos keladi (id 12 unda yo'q, lekin `12` `123` ning kichik qatori). Bu ma'lum yumshoq xato — yumshatish uchun moslashtirishdan oldin id larni vergullarga (`,12,`) o'rang.
- **Eskiz ma'lumotlari qattiq kodlangan.** `protected/components/Sms.php` literal EMAIL/PASSWORD konstantalari bilan keladi. Aylantirish qayta joylashtirishni talab qiladi. [Security landmines](../security-landmines.md) ga qarang.
- **Mobizon API kaliti URL da.** `Sms::sendKz` URL ni `apiKey=...` ni inline bilan quradi. Kalit to'liq URL larni yozadigan har qanday HTTP debug jurnaliga sizib chiqadi.
- **`Sms::send` har doim `from: '4546'` ni yuboradi.** Hozirda ijarachi bo'yicha taxallus yo'q — har bir O'zbekiston SMS si `4546` dan paydo bo'ladi. Eskiz da maxsus taxalluslarni ro'yxatdan o'tkazganda sozlang.
- **`PackageController` ning `actionIndex` har renderda Eskiz ga uradi.** Sekin Eskiz javoblari sahifani kechiktiradi. Token tugagan bo'lsa `deleteToken()` qaytishi bor, lekin `userInfo` payloadining o'zini keshlash yo'q.
- **`accessControl` `roles => [3]`** yagona avtorizatsiya. operation panjarasi bilan `Access::check('sms.package.index')` integratsiyasi yo'q — admin bo'lmagan rollarga sms ruxsatlarini qo'shish kirish UI ni emas, kontrollerning `accessRules()` ni kengaytirishni talab qiladi.
- **`deletePackage()` yumshoq o'chirish.** Ikkala model ham qatorni olib tashlash o'rniga `IS_DELETED = 1` ni o'rnatadi. Ro'yxat so'rovlari `IS_DELETED = 0` ni o'z ichiga oladi; ad-hoc SQL aniq filtrlashi kerak.
- **DLR yo'naltirish — yoqib qo'yib unutish.** `{DOMAIN}/sms/callback/item` ga yo'naltirish sinxron `Curl::run`, javob bekor qilinadi. SD-app to'xtab qolishi diler tomoni uchun DLR ni tushiradi; sd-billing hisoblagichi hali ham oshib boradi.

## Shuningdek qarang

- [api moduli](./api.md) — kiruvchi DLR `SmsController::actionCallback`
- [Cron and settlement](../cron-and-settlement.md) — 08:00 Eskiz token aylantirish
- [Security landmines](../security-landmines.md) — qattiq kodlangan Eskiz va Mobizon ma'lumotlari
- Manba: `protected/modules/sms/controllers/PackageController.php`, `protected/modules/sms/controllers/BoughtController.php`, `protected/components/Sms.php`
