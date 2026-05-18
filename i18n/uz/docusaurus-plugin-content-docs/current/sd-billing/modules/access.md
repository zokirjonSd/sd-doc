---
sidebar_position: 1
title: access moduli
audience: [engineering, hq-admin, security]
summary: sd-billing uchun foydalanuvchi bo'yicha ruxsatlar panjarasi. Rol bo'yicha standart qiymatlar ustiga bit-bayroqli kirish matritsasini saqlaydi va administratorlarga SHOW/CREATE/UPDATE/DELETE ni har bir foydalanuvchi va har bir amal bo'yicha o'zgartirishga imkon beradi.
topics: [sd-billing, access, rbac, permissions, security]
---

# sd-billing `access` moduli

`access` moduli — bu sd-billing'da foydalanuvchi bo'yicha ruxsatlar bekor qilinishi uchun muharrir. U `d0_access_users` ni o'qiydigan va yozadigan UI hamda AJAX endpointlarni boshqaradi — bu jadval `d0_access_role` dagi rol standart qiymatini (har bir rol uchun bir qator) alohida amallar uchun foydalanuvchi bo'yicha ruxsatlar bilan to'ldiradi.

sd-billing'da ruxsatlar `operation.dealer.payment` kabi kalitga nisbatan to'rt-bitli bayroq sifatida hisoblanadi. Bitlar:

```
DELETE = 8
SHOW   = 4
UPDATE = 2
CREATE = 1
```

`Access::has($operation, $type_access)` samarali bitmaska (rol standart qiymati YOKI foydalanuvchi bekor qilinishi) ni o'qiydi va so'ralgan amal bilan bit-AND qiladi. `Access::check()` xuddi shu narsani qiladi va bit tozalanganda `CHttpException(403)` ni tashlaydi. Administratorlar (`ROLE_ADMIN = 3` yoki `User.IS_ADMIN = 1`) barcha tekshiruvlarni chetlab o'tadi.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Egasi bo'lgan rol(lar) |
|---|---|---|
| Amallar panjarasi | Har bir amal kalitini, har bir foydalanuvchini (chaqiruvchi foydalanuvchi va API/admin akkauntlaridan tashqari) va ularning joriy foydalanuvchi bo'yicha ruxsatlarini ko'rsatadi | admin, manager, key-account |
| Foydalanuvchi bo'yicha o'zgartirgich | Bir foydalanuvchi va bir amal uchun bitta bit (SHOW, CREATE, UPDATE, DELETE) ni qo'shadi yoki olib tashlaydi | admin, manager |
| Davlat bo'yicha cheklash | Admin bo'lmagan operatorlar faqat `d0_user_country` ular bilan kesishadigan foydalanuvchilarni ko'radi | admin, manager, key-account |
| Bitmaska normallashtirish | Natijaviy bitmaska ni `[0, 15]` ichida ushlab turadi, shuning uchun bir vaqtning o'zida o'zgartirishlardan kelib chiqadigan buzilish chiqib ketmaydi | admin |

## Katalog

```
protected/modules/access/
  AccessModule.php
  controllers/
    UserController.php       (4 amal)
  models/
    AccessOperation.php      # d0_access_operations
    AccessRelation.php       # rol-amal standart qiymatlari
    AccessUser.php           # d0_access_users (foydalanuvchi bo'yicha ruxsatlar)
  views/
    user/                    # amallar panjarasi ko'rinishi
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Avtorizatsiya |
|---|---|---|---|
| `UserController` | Foydalanuvchi bo'yicha ruxsat muharriri | `index`, `getData`, `userOperation`, `userAccess` | `index` da `Access::check('operation.access.index', Access::SHOW)`; AJAX amallari SHOW biti tozalanganda bo'sh payload (yoki `success: false`) qaytaradi, va `userAccess` qo'shimcha ravishda berish uchun CREATE va bekor qilish uchun DELETE ni tekshiradi |

### `UserController` amallari

| Amal | Metod | Ruxsat darvozasi | Nima qiladi |
|---|---|---|---|
| `actionIndex` | GET | `operation.access.index` SHOW | Amallar panjarasi ko'rinishini render qiladi (`views/user/index.php`) |
| `actionGetData` | POST/XHR | `operation.access.index` SHOW | Uchta massiv qaytaradi: `users` (faol, API emas, admin emas, o'zi emas, davlat bo'yicha cheklangan), `operations` (`type='operation'` bo'lgan `d0_access_operations` dagi har bir qator) va `roles` (`Access::permissions()` dan rol standart qiymatlari xaritasi) |
| `actionUserOperation` | POST/XHR | `operation.access.index` SHOW | `user_id` berilganda, shu foydalanuvchi uchun `d0_access_users` dan foydalanuvchi bo'yicha bekor qilish qatorlarini qaytaradi, saqlangan butun son `access` ni bit-AND qilish orqali `show`, `create`, `update`, `delete` mantiqiy qiymatlariga ajratilgan |
| `actionUserAccess` | POST/XHR | Berish uchun CREATE, bekor qilish uchun DELETE | Bir foydalanuvchi uchun bir amalda bitta bitni o'zgartiradi. Tana maydonlari: `id`, `operation`, `method` (`show` / `create` / `update` / `delete` dan biri), `access` (bool). Mos keladigan bit qiymatini (4, 1, 2, 8) qo'shadi yoki ayiradi, agar yo'q bo'lsa `AccessUser` qatorini yaratadi |

## Rol standart qiymati bilan o'zaro ta'sir

`d0_access_users` dagi to'rt-bitli `access` butun soni — bu `d0_access_role` dagi rol standart qiymati ustidagi delta. So'rov vaqtidagi samarali ruxsatlar:

```mermaid
flowchart LR
  R[Rol standart qiymati<br/>d0_access_role.access] --> M{bit-bo'yicha YOKI}
  U[Foydalanuvchi bekor qilishi<br/>d0_access_users.access] --> M
  M --> E[Samarali bitmaska]
  E --> H[Access.has op, bit]
  H --> A{bit o'rnatilganmi?}
  A -- ha --> Ok([amal bajariladi])
  A -- yo'q --> X([CHttpException 403])

  classDef action  fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success fill:#dcfce7,stroke:#166534,color:#000
  classDef reject  fill:#fee2e2,stroke:#991b1b,color:#000
  class R,U,M,E,H,A action
  class Ok success
  class X reject
```

`actionUserAccess` bitni YOKI orqali kiritmaydi — u berishda `+= $bit` va bekor qilishda `-= $bit` qiladi, keyin natijani `[0, 15]` ga cheklaydi. Bu xavfsiz, chunki UI har doim qaytib yuborishdan oldin saqlangan qiymatni aks ettiradi va ikki marta berishlar 15 ga cheklanadi.

## sd-billing'dagi rol ID lari

Kontekst uchun — panjara boshqaradigan foydalanuvchi ID lari quyidagi rollarga ega (`protected/models/User.php` dagi konstantalar):

| Rol ID | Konstanta | Ko'rsatiladigan nom |
|---|---|---|
| 3 | `ROLE_ADMIN` | Администратор — barcha tekshiruvlarni chetlab o'tadi |
| 4 | `ROLE_MANAGER` | Менеджер |
| 5 | `ROLE_OPERATOR` | Оператор |
| 6 | `ROLE_API` | API — panjaradan filtrlanadi |
| 7 | `ROLE_SALE` | Продавец |
| 8 | `ROLE_MENTOR` | Ментор |
| 9 | `ROLE_KEY_ACCOUNT` | Ключевой менеджер |
| 10 | `ROLE_PARTNER` | Партнер |

Admin va API rollari `actionGetData` dan SQL orqali chiqarib tashlanadi (`u.ROLE NOT IN (ROLE_API, ROLE_ADMIN)`). Harakat qilayotgan foydalanuvchi ham filtrlanadi (`u.USER_ID <> $selfUserId`), shuning uchun operator panjaradan o'z ruxsatlarini tahrirlay olmaydi.

## Boshqa modullar bilan aloqa nuqtalari

- **sd-billing'ning har bir boshqa moduli** amal ishlovchilarida `Access::check('<module>.<controller>.<action>', Access::SHOW|CREATE|UPDATE|DELETE)` ni chaqiradi. Bu panjara tahrirlaydigan amal kalitlari aynan shu satrlardir.
- **`operation.dealer.payment`** — kanonik misol. [To'lovni qayd qilish jarayoni](../workflows/operation-payment.md) ga qarang. Kassa-cheklangan kirishga ega bo'lgan operatorlar bu amalda CREATE/UPDATE/DELETE foydalanuvchi bo'yicha berilishiga va bo'sh bo'lmagan `Cashbox.USER_ID` mappingiga bog'liq.
- **`User.ACCESS_CASHBOX`** — bu alohida ustun darajasidagi bayroq (bu yerda tahrirlanmaydi), u ruxsatlardan qat'iy nazar kassa ko'rinishini kengaytiradi. Tafsilotlar uchun operation-payment hujjatiga qarang.
- **`d0_access_operations`** — bu beriladigan amal kalitlarining haqiqat manbai ro'yxati. Bu yerga qator qo'shmasdan kodda yangi amal kalitini qo'shish panjara uni ko'rsatmasligini anglatadi.

## Tuzoqlar

- **`actionUserAccess` qo'shish/ayirish orqali mutatsiya qiladi, YOKI/AND orqali emas.** Agar UI qaysidir tarzda allaqachon berilgan bitni qayta yuborsa, butun son 15 dan oshadi va cheklanadi. Allaqachon bekor qilingan bitda bekor qilishni qayta yuborish uni manfiy qiymatga olib boradi va 0 ga cheklaydi. Ikkalasi ham tiklanadi, lekin hech biri qattiq ma'noda idempotent emas.
- **Rad etilgan o'zgartirish uchun xato xabari rus tilida qattiq kodlangan.** `actionUserAccess` so'zma-so'z `"К сожалению, у вас нет доступа к этому действию"` qaytaradi — bu javobda i18n qatlami yo'q.
- **`actionGetData` har doim to'liq amallar va rollar massivlarini qaytaradi**, hatto davlat cheklovi bo'yicha mos keluvchi foydalanuvchilar bo'lmasa ham. Panjara bo'sh qatorlarni render qiladi; foydalanuvchilarni ko'rmasangiz, davlat mappinglarini tekshiring.
- **Davlat bo'yicha cheklash `d0_user_country` ni ishlatadi**, foydalanuvchining asosiy davlat ustunini emas. `d0_user_country` qatorlari yo'q foydalanuvchi `COUNTRY_ID` dan qat'i nazar admin bo'lmagan tahrirlovchilar uchun ko'rinmas bo'ladi.
- **`actionUserAccess` dagi rad etish tekshiruvi `getData()` tahlil qilingandan keyin ishlaydi.** Noto'g'ri shakllangan POST lar kirish tekshiruvi ishga tushishidan oldin tashlaydi.
- **Audit izi yo'q.** O'zgartirishlar log qatorini yozmaydi. Kim nimani berganini kuzatish uchun DB-darajasidagi binlogni yoqing yoki `AccessUser::save()` chaqiruvini o'rab oling.

## Shuningdek qarang

- [auth and access](../auth-and-access.md) — rol ID lari, rol standart qiymatlari, `Access::check` semantikasi
- [To'lovni qayd qilish jarayoni](../workflows/operation-payment.md) — `Access::check` va `ACCESS_CASHBOX` bayrog'i o'zaro ta'sirining aniq misoli
- [Security landmines](../security-landmines.md) — ruxsat muharriridagi ma'lum bo'shliqlar
- Manba: `protected/modules/access/controllers/UserController.php`
