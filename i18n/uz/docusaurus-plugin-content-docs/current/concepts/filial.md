---
title: Filial (ijarachi filiali)
sidebar_position: 1
audience: All
summary: Bir diler ma'lumotlar bazasi ichidagi filial / sub-kompaniya — har bir qatordagi asosiy multi-tenancy doirasi.
topics: [concept, multi-tenancy]
---

# Filial — ijarachi filiali

> **Qisqacha** — **Filial** — bu dilerning bir filiali / mintaqaviy ofisi. sd-main dagi deyarli har bir biznes qatori `FILIAL_ID` tashqi kaliti bilan keladi va freymvork uni avtomatik ravishda filtrlaydi. Bitta diler bir xil ma'lumotlar bazasida ko'plab filiallarni boshqarishi mumkin.

## Bu nima

Rus tilidagi ERP va CRM an'analarida *filial* katta kompaniyaning **filial ofisini** anglatadi. SalesDoctor bu atamani to'g'ridan-to'g'ri qarz oldi, chunki platforma MDH mintaqasidagi distributsiya dilerlari uchun qurilgan.

sd-main da:

- **Filial** — bu `d0_filial` dagi bitta qator (model `Filial`, `protected/models/Filial.php`). U `id`, `domain`, `is_main`, `prefix`, `xml_id` ni olib yuradi.
- Aksariyat biznes ma'lumotlari — mijozlar, agentlar, buyurtmalar, to'lovlar, zaxiralar — `BaseFilial` (`protected/models/BaseFilial.php`) ni kengaytiradi. `BaseFilial` har bir so'rovga avtomatik `FILIAL_ID` doirasini qo'shadi.
- Foydalanuvchi **bir vaqtda bitta filialga** kiradi. Faol filial id seansda saqlanadi va `FilialComponent` / `BaseFilial::setFilial()` orqali hal qilinadi.

Joriy filial deyarli har bir ko'rinadigan qatorni boshqaradi. Boshqa filialga o'tish butun ma'lumotlar to'plamini almashtiradi — mijozlar, buyurtmalar, zaxira, KPI.

## Nima uchun muhim

Filiallar mavjud, chunki bitta **diler** kamdan-kam bitta joydan ishlaydi. Distributsiya biznesi Toshkent filiali, Samarqand filiali va Buxoro filialini bitta yuridik shaxsdan boshqarishi mumkin, har biri o'z ombori, o'z dala agentlari va o'z narx ro'yxati bilan.

Filial doirasi har bir filialga imkon beradi:

- Faqat o'z mijozlari va buyurtmalarini ko'rish.
- Ombor bo'yicha alohida zaxira balansini saqlash.
- O'z KPI rejalari va marshrutlarini ishga tushirish.
- Faqat aniq multi-filial kirish orqali foydalanuvchilarni baham ko'rish.

QA va dasturchilar uchun: **SQL qo'shilishida `FILIAL_ID` ni unutish — bu eng ko'p uchraydigan cross-tenant oqishi**. Muvaffaqiyatsizlik rejimlari uchun [sd-main minalari](../security/sd-main-landmines) ga qarang.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Jadval | `d0_filial` | Model `Filial` (`protected/models/Filial.php`) |
| Ota klass | `BaseFilial` | Har bir doirali model uni kengaytiradi |
| Tashqi kalit | `FILIAL_ID` | `d0_client`, `d0_agent`, `d0_order`, `d0_defects` va h.k. da |
| Sessiya kaliti | faol filial id | `FilialComponent` / `BaseFilial::setFilial()` tomonidan o'rnatiladi |
| Kesh prefiksi | `t:{db}:f:{id}:` | `ScopedCache` namespacingi — [multi-tenancy](../architecture/multi-tenancy) ga qarang |

Diler darajasidagi qator `Diler` da yashaydi (`extends BaseFilial` ham), lekin Diler hisob-kitob tizimining **dileri-ijarachisini** ifodalaydi; Filial bu diler ichidagi **operatsion filialni** ifodalaydi.

## Misol

```sql
-- 3-filialning barcha mijozlarini olish (to'g'ri):
SELECT * FROM d0_client WHERE FILIAL_ID = 3;

-- Filtrni unuting va siz har bir filialning ma'lumotlarini oqizasiz:
SELECT * FROM d0_client;        -- YOMON — hech qachon FILIAL_ID siz ishga tushirmang
```

Ilova kodida freymvork filtrni avtomatik qo'shadi:

```php
$clients = Client::model()->findAll();  // BaseFilial jimgina FILIAL_ID = current qo'shadi
```

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Diler | **Diler** — bu SalesDoctor *mijozi* (bitta to'lovli obuna, bitta ma'lumotlar bazasi). Filial — bu *o'sha diler ichidagi filial*. |
| Ijarachi | Texnik yozuvda ko'pincha *diler* ning sinonimi. Bitta ijarachi DB ko'plab filiallarni saqlashi mumkin. |
| Ombor | Ombor (Store) — bu zaxira joylashuvi. Filial bir nechta omborga ega bo'lishi mumkin; filial — bu yuridik/admin doirasi, ombor — inventarizatsiya doirasi. |
| Diler modeli | `Diler` — bu hisob-kitob tizimi tomonidan ishlatiladigan *diler-ijarachi* qatori. U ham `BaseFilial` ni kengaytiradi, lekin boshqa abstraksiya darajasini ifodalaydi. |

## Bog'liq tushunchalar

- [Savdo nuqtasi](./outlet.md) — mijozlar `Client.FILIAL_ID` orqali bir filialga tegishli.
- [Davr yopilishi](./period-close.md) — yopilish sanalari filial bo'yicha.
- [Multi-tenancy arxitekturasi](../architecture/multi-tenancy)
- [Ma'lumotlarni ajratish](../security/data-isolation)
- [sd-main minalari](../security/sd-main-landmines)
