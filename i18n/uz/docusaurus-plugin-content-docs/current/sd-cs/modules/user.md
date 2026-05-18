---
sidebar_position: 3
title: user moduli
audience: [engineering, hq-admin, security]
summary: HQ foydalanuvchilarni boshqarish, login, RBAC rol/ruxsat muharriri va diler loginlarini HQ bilan sinxronlashtirib turuvchi cs_user-dan-d0_user write-through.
topics: [sd-cs, user, auth, rbac, access-control]
---

# sd-cs `user` moduli

`user` moduli HQ tomonida identifikatsiya va kirishni boshqarishga egalik
qiladi. U `cs_user` jadvalini boshqaradi, loginni hal qiladi, `AccessManager`
ga ulangan rol-va-ruxsat muharririni ko'rsatadi va — eng muhimi — har bir
operator HQ va diler tomonidagi yuzalarga bitta credential bilan login
qila olishi uchun har dilerning `d0_user` qatorini HQ foydalanuvchi yozuvi
bilan sinxron saqlaydi.

To'rt kontroller, jami o'n to'rt amal. Login yo'li — odatiy Yii
cookie-sessiya autentifikatsiyasi; qolgan hammasi `AccessManager` ruxsat
satrlari bilan darvozalangan.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Egasining rol(lar)i |
|---|---|---|
| Cookie-sessiya logini | LoginForm + UserIdentity; 60 kungacha remember-me ni qo'llab-quvvatlaydi | har qanday |
| HQ user CRUD | Foydalanuvchilarni ro'yxatlash, yaratish, yangilash, o'chirish (`cs_user`) plyus diler tomonidagi ko'zguga write-through | admin |
| Dilerlar bo'yicha yelpig'ich | Har yangilanish ism/telefon/faollikni har dilerning `d0_user` qatoriga tarqatadi (`cs3_<login>` orqali mos keltiriladi) | admin |
| Filial tayinlash | `cs_user_filial` orqali ko'p-ko'p user-filial; foydalanuvchi bo'yicha mahsulot allow-list `cs_user_product` orqali | admin |
| Foydalanuvchi bo'yicha ruxsat ustidan yozish | `AccessUser` yozuvlari rol standarti ustiga muayyan ruxsatlarni berishi yoki bekor qilishi mumkin | admin |
| Rol ruxsati muharriri | Rol + ruxsat kaliti UI matritsasi; `cs_access_role` ga saqlanadi | admin |
| Profil o'z-o'zini tahrirlash | Har login qilgan foydalanuvchi o'z ismi, telefon, parolini yangilay oladi | har qanday |
| V2 / Vue 3 layout kirish | Legacy server-rendered ro'yxat yonida ixtiyoriy Vue 3 SPA kirish | admin |
| Cron view stub | `CroneController::index` rejalashtirilgan diagnostik ish tomonidan ishlatiladigan view ni render qiladi | system |

## Papka

```
protected/modules/user/
  controllers/
    CroneController.php       (1 action)
    DefaultController.php     (8 actions)
    LoginController.php       (2 actions)
    RoleController.php        (3 actions)
  models/
    User.php                  # cs_user
    UserFilial.php            # cs_user_filial
    UserProduct.php           # cs_user_product
    AccessUser.php            # cs_access_user (per-user overrides)
    AccessRole.php            # cs_access_role (role defaults)
    UserIdentity.php          # Yii identity class
    LoginForm.php
  components/
    AccessManager.php         # central permission map, Yii application component
  views/
    default/                  # legacy server-rendered list, create, update
    login/
    role/
    crone/
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Auth |
|---|---|---|---|
| `LoginController` | Login shakli + test stub | `index` (login shaklini GET/POST hal qiladi), `actionTest` (`Yii::app()->user` ni dump qiladi) | mehmonga ruxsat (`checkIsGuest = false`); login POST allaqachon autentifikatsiya qilingan bo'lsa redirekt qiladi |
| `DefaultController` | HQ user CRUD + ruxsat boshqaruvi | `v2`, `list`, `index`, `update`, `getAccess`, `setAccess`, `delete`, `profile` | `AccessManager::hasAccess('user.default.*')`, `profile` (har sessiya) va `delete`/`setAccess` (faqat admin orqali `Yii::app()->user->isAdmin()`) bundan mustasno; `$allowedActions = ['profile', 'v2', 'list', 'update']` AJAX uchun anonim-marshrut framework kirishiga ruxsat beradi |
| `RoleController` | Rol ruxsat matritsasi muharriri | `index` (view render), `list` (AJAX payload), `update` (`AccessRole` qatorlarini saqlaydi) | `$allowedActions = ['list']`; `update` odatda yuqorida admin ga darvozalangan |
| `CroneController` | Takroriy diagnostik sahifa tomonidan ishlatiladigan view ni render qiladi | `index` | Yo'q (autentifikatsiyalangan curl ishga tushiruvchi ichki rejalashtiruvchi tomonidan chaqirilishi kerak) |

### `LoginController` amallari

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionIndex` | GET, POST | GET login shaklini render qiladi. POST `LoginForm` ni tasdiqlaydi, `UserIdentity::authenticate` ni ishga tushiradi, remember-me davomiyligini o'rnatadi (`rememberMe` bo'lsa 60 kun), `/site/index` ga redirekt qiladi. XHR mijozlar uchun `Yii::app()->ajax->success/failure` ni qaytaradi |
| `actionTest` | GET | Diagnostika uchun `Yii::app()->user` ni chop etadi. Ishlab chiqarishda yoqilmasligi kerak |

Eslatmalar:
- `checkIsGuest = false` frameworkni bu kontrollerda mehmonlar uchun
  login ga redirektni majburlashdan saqlaydi.
- `checkAccess = false` butun kontroller uchun `AccessManager` ni o'tkazib yuboradi.
- Remember-me davomiyligi `3600 * 24 * 60` soniya.

### `DefaultController` amallari

| Amal | Metod | Ruxsat darvozasi | Nima qiladi |
|---|---|---|---|
| `actionV2` | GET | `user.default.index` | `vue3-layout` ostida Vue 3 SPA qobig'ini (`//frontend/pages/user/index`) render qiladi |
| `actionList` | XHR (POST/GET) | `user.default.index` | SPA uchun JSON payloadni qaytaradi — filial, rol, mahsulotlar, sozlamalar bilan join qilingan foydalanuvchilar |
| `actionIndex` | GET | (majburlanmagan — `allowedActions` orqali ochiq) | Legacy server-rendered ro'yxat view |
| `actionUpdate` | POST | `id` yo'q bo'lsa `user.default.create`, aks holda `user.default.update` | Bitta foydalanuvchini qo'shish yoki yangilash. `cs_user` ga yozadi, `cs_user_filial` ni almashtiradi, `cs_user_product` deltalarini sinxronlaydi, keyin `name`, `phone`, `active` ni har dilerning `d0_user` qatoriga `cs3_<login>` bo'yicha tarqatadi. Tranzaksiyaga o'rab olingan |
| `actionGetAccess` | XHR | (aniq emas; sessiyaga tayanadi) | Foydalanuvchining samarali ruxsat to'plamini `role_defaults UNION user_grants MINUS user_revokes` sifatida hisoblaydi |
| `actionSetAccess` | XHR | `Yii::app()->user->isAdmin()` | Foydalanuvchi bo'yicha ustidan yozishlarni `cs_access_user` ga saqlaydi. Har ruxsat kalitida qator bo'lishi uchun `AccessManager::$accesses` ni aylantirib chiqadi |
| `actionDelete` | XHR | `Yii::app()->user->isAdmin()` | Foydalanuvchini o'chiradi. `ROLE_ADMIN` akkauntlarini o'chirishdan bosh tortadi |
| `actionProfile` | XHR | (har login qilgan foydalanuvchi) | O'zining `name`, `phone`, `password` ni `Yii::app()->user->profile` orqali yangilaydi |

### `RoleController` amallari

| Amal | Metod | Nima qiladi |
|---|---|---|
| `actionIndex` | GET | Rol x ruxsat matritsasi view ni render qiladi |
| `actionList` | XHR | Matritsa ma'lumotlarini qaytaradi: rollar, to'liq ruxsat daraxti (`module.controller` bo'yicha guruhlangan) va joriy har-rol grantlari. Tenantga xos kalitlarni filtr qiladi (masalan, `report.nmedov.index` xost tenant whitelist ga mos kelmaguncha yashirin) |
| `actionUpdate` | XHR | Matritsani saqlaydi. Har rol uchun har ma'lum ruxsat kaliti uchun `cs_access_role.access` ni 1 yoki 0 ga qo'yadi |

### `CroneController` amallari

| Amal | Nima qiladi |
|---|---|
| `actionIndex` | `crone/index` ni render qiladi — rejalashtirilgan ish tomonidan tizim statusini olinishi mumkin bo'lgan sahifaga render qilish uchun ishlatiladigan stub view |

## Diqqatga sazovor jarayonlar

### HQ foydalanuvchi saqlashning har dilerga tarqalishi

```mermaid
sequenceDiagram
  participant UI as Vue 3 SPA
  participant CS as DefaultController.update
  participant CS_DB as cs_user (HQ)
  participant Dealer as Yii::app()->dealer
  participant D0 as d0_user (each filial)

  UI->>CS: POST { id, name, login, phone, active, role, dealer_id[], product[] }
  CS->>CS: hasAccess(user.default.update) ?
  CS->>CS_DB: begin transaction
  CS->>CS_DB: User.save(name, phone, active, role, password, settings)
  loop every Filial
    CS->>Dealer: setFilial(prefix)
    CS->>D0: UPDATE d0_user SET TEL, NAME, ACTIVE WHERE LOGIN = cs3_<login>
  end
  CS->>CS_DB: replace cs_user_filial rows
  CS->>CS_DB: diff and reconcile cs_user_product rows
  CS->>CS_DB: commit
  CS-->>UI: { id, name, login, dealer_id, ... }
```

Diler tomonidagi mos kelish kaliti — `LOGIN = "cs3_<login>"` — diler
tomonida kirish kerak bo'lgan har HQ foydalanuvchi onboarding davomida
yaratilgan shu prefiksli loginga ega `d0_user` qatoriga allaqachon ega
bo'lishi kerak.

### So'rov vaqtidagi ruxsat aniqlanishi

```mermaid
flowchart LR
  R[Role defaults<br/>cs_access_role] --> M{merge}
  U[Per-user grants/revokes<br/>cs_access_user] --> M
  M --> E[Effective permissions]
  E --> H[AccessManager.hasAccess]
  H --> A{allowed?}
  A -- yes --> Ok([action runs])
  A -- no --> X([CHttpException 403])

  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success  fill:#dcfce7,stroke:#166534,color:#000
  classDef reject   fill:#fee2e2,stroke:#991b1b,color:#000
  class R,U,M,E,H action
  class A action
  class Ok success
  class X reject
```

## Modullararo aloqalar

- **Har boshqa sd-cs moduli** o'z amal handlerlarida
  `Yii::app()->accessManager->hasAccess('<module>.<controller>.<action>')`
  ni chaqiradi. Muharrir o'zgartiradigan ruxsat satrlari — aynan bu
  modullar tekshiradigan kalitlar.
- **`api3/ManagerController`** mobil chaqiruvchilarni `cs_user.phone` ga
  qarshi autentifikatsiya qiladi va menejer nomidan Yii sessiyani
  boshlash uchun `UserIdentity` ni qayta ishlatadi — [api3 moduli](./api3.md)
  ga qarang.
- **`api/V2Controller`** o'zining bcrypt/md5 verifikatsiyasini
  `cs_user.hash` + `cs_user.dealer_password` ga qarshi qiladi,
  `UserIdentity` ni chetlab o'tadi. Ikkala oqim [api moduli](./api.md)
  da hujjatlashtirilgan.
- **diler `d0_user` jadvali** `actionUpdate` dan yoziladi. Yozuv kanonik
  `setFilial(prefix)` + `Yii::app()->dealer` naqshini ishlatadi.
  [sd-cs - sd-main integratsiyasi](../sd-main-integration.md) ga qarang.
- **`cs_user_product`** foydalanuvchi hisobotlarda qaysi katalog
  mahsulotlarini ko'rishini cheklaydi — `report` modulidan murojaat qilinadi.

## Tuzoqlar

- **`actionUpdate` har dilerga yozadi**, hatto faqat `password` maydoni
  o'zgarganda ham — diler tomonidagi UPDATE faqat `TEL`, `NAME`, `ACTIVE`
  ni sinxronlaydi. Shuning uchun parol o'zgarishlari diler logini
  onboarding skriptlari orqali aylantirilmaguncha faqat HQ tomonda qoladi.
- **`actionTest` — bu debug dump.** `LoginController::actionTest` butun
  `Yii::app()->user` ob'ektini chop etadi. Ommaviy xostga deploy
  qilishdan oldin olib tashlang yoki darvozalang.
- **Login da throttling yo'q.** `LoginController::actionIndex` cheksiz
  POST larni qabul qiladi. Brute-force himoyasi reverse proxy da yashaydi.
- **`allowedActions` ruxsat tekshiruvi emas.** U ota `Controller` filtr
  zanjiriga amal sessiya talab qilmasligini aytadi, amal anonim chaqirish
  uchun xavfsiz ekanini emas. `actionList` va `actionUpdate` AJAX
  yo'naltirish uchun u yerda ro'yxatlangan, lekin har biri amal tanasida
  ruxsatlarni majburlaydi.
- **`isAdmin()` `delete` va `setAccess` da yagona darvoza.** Ruxsat
  muharriri ularni admindan bekor qila olmaydi — ular admin roliga
  hardkod qilingan.
- **Tenantga xos ruxsat kalitlari** (masalan, `report.nmedov.index`)
  xost `RoleController::buildIndexData` ichidagi whitelist ga mos
  kelmaguncha rol muharriridan yashirin. Yangi tenantni qo'shish bu
  whitelistni patch qilishni anglatadi.
- **Profil parol yangilash `Yii::app()->user->profile` orqali yozadi**
  va to'liq `User` modelini saqlaydi. Agar `User::beforeSave()` parolni
  qayta-xeshlasa, xesh olasiz; bo'lmasa — plaintext olasiz. Ulardan
  birortasiga tayanishdan oldin tekshirib oling.

## Shuningdek qarang

- [api moduli](./api.md) - `cs_user` ga qarshi V2Controller mobil auth
- [api3 moduli](./api3.md) - telefon asosidagi manager-app logini
- [sd-cs - sd-main integratsiyasi](../sd-main-integration.md) - `d0_user`
  write-through tafsilotlari
- [Xavfsizlik - auth va rollar](../../security/auth-and-roles.md)
- [Xavfsizlik - RBAC](../../security/rbac.md)
- [Xavfsizlik - sessiyalar](../../security/sessions.md)
