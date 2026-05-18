---
title: Narx turi
sidebar_position: 7
audience: All
summary: Buyurtma bo'yicha tanlanadigan nomlangan narx ro'yxati (chakana, ulgurji, maxsus) — har bir qator qaysi mahsulot narxini olishini hal qiladi.
topics: [concept, orders, pricing]
---

# Narx turi

> **Qisqacha** — **Narx turi** — bu buyurtma qurilgan nomlangan narx ro'yxati (masalan, *"Chakana UZS"*, *"Ulgurji USD"*, *"VIP maxsus"*). Har bir buyurtmada aniq bitta narx turi bor; har bir mahsulot qatori shu ro'yxatdan o'zining birlik narxini oladi. Har bir savdo nuqtasi standart narx turiga ega va operator buyurtma yaratish vaqtida qoidalar ruxsat bersa uni almashtirishi mumkin.

## Bu nima

Distributsiyada bir xil mahsulot turli mijoz sinflariga turli narxda sotiladi — supermarket tarmoqlari ulgurji to'laydi, oxirgi iste'molchilar chakana to'laydi, VIP sheriklar maxsus ro'yxat oladi. Mahsulot ustida har bir kanal uchun alohida narx ustunini saqlash o'rniga, SalesDoctor **narx ro'yxatlari to'plamini** (har bir narx turiga bittadan) saqlaydi va buyurtmaga qaysi ro'yxatdan foydalanishni tanlashga imkon beradi.

Har bir narx turi olib yuradi:

- **Nom** va **valyuta**.
- **Ota** narx turi, ro'yxatlar ierarxiyasini qo'llab-quvvatlaydi (masalan, *"Ulgurji USD"* *"Ulgurji asos"* ni kengaytiradi).
- **Qo'lda tahrirlash** bayrog'i (`HAND_EDIT`) — bu ro'yxat operatorga birlik narxini qo'lda o'zgartirishga imkon beradimi?
- **Mijoz uchun** bayrog'i — bu ro'yxat savdo nuqtalariga tayinlanadimi yoki faqat ichki ishlatiladimi?
- `FILIAL` / `DILER` doirasi — ba'zi ro'yxatlar filialga xos.

## Nima uchun muhim

Narx turi quyidagilarni boshqaradi:

- **Buyurtma yakunlari** — noto'g'ri ro'yxatni tanlash tushumni jimgina o'zgartiradi.
- **Chegirma uchun muvofiqlik** — avtomatik chegirma qoidalari narx turi bo'yicha mos kelishi mumkin.
- **Bonus uchun muvofiqlik** — bonus qoidalari ham xuddi shunday.
- **Valyuta** — `Order.PRICE_TYPE` valyutani hisobga olib boradi.
- **Hisobotlar** — sotuvlar hisobotlari kanallarni solishtirish uchun narx turi bo'yicha o'tkaziladi.

QA uchun: buyurtmada narx "noto'g'ri" bo'lib ko'ringanda, birinchi savol — *buyurtmadagi narx turi qaysi*, *mahsulot narxi qancha* emas.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Model | `PriceType` | `protected/models/PriceType.php` |
| Jadval | `d0_price_type` | 24 ustun |
| Savdo nuqtasidagi FK | `Client.PRICE_TYPE_ID` | Savdo nuqtasining *standart* narx turi |
| Buyurtmadagi FK | `Order.PRICE_TYPE`, `Order.OLD_PRICE_TYPE` | Faol ro'yxat + override tarixi |
| KPI dagi FK | `KpiTaskTemplate.PRICE_TYPE` | KPI filtri |
| Qo'lda tahrirlash | `PriceType.HAND_EDIT` | Qatorlarda qo'lda narx o'zgartirishlariga imkon beradi |
| QA workflow | [Narx turlari](../quality/settings/price-types) | Operator tomonidagi qo'llanma |

`d0_price_type` dagi asosiy ustunlar: `PRICE_TYPE_ID, NAME, CURRENCY, PARENT, TYPE, FOR_CLIENT, OLD_PRICE_TYPE, FILIAL, DILER, DESCRIPTION, SORT, ACTIVE, HAND_EDIT`.

Haqiqiy birlik narxlari **alohida** mahsulot-narx jadvalida yashaydi — `PriceType` qatori — bu shunchaki ro'yxatning identifikatori.

## Misol

Diler bitta filialda bu narx turlarini ishga tushirishi mumkin:

| PRICE_TYPE_ID | NAME | CURRENCY | HAND_EDIT |
|---|---|---|---|
| 1 | Chakana UZS | UZS | 0 |
| 2 | Ulgurji UZS | UZS | 0 |
| 3 | VIP — Qo'lda tahrirlash | UZS | 1 |
| 7 | Ulgurji USD | USD | 0 |

`PRICE_TYPE_ID = 2` bo'lgan savdo nuqtasi yangi buyurtmalarda standart sifatida *Ulgurji UZS* ga ega. Operator agar roli ruxsat bersa *VIP* (3) ga o'tishi mumkin; *VIP* operatorga qator bo'yicha birlik narxlarini to'g'ridan-to'g'ri kiritishga imkon beradi, chunki `HAND_EDIT = 1`.

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Faqat valyuta | Valyuta — narx turining bir *xususiyati* — lekin bir xil valyutadagi ikkita ro'yxat butunlay turli narxlarga ega bo'lishi mumkin. |
| Mahsulot narxi | Mahsulot narxi = (narx turi, mahsulot) yacheykasi. PriceType qatori — bu faqat ro'yxat sarlavhasi. |
| Chegirma qoidasi | Chegirma tanlangan narx turi narxini **o'zgartiradi**; narx turining o'zi chegirma mantig'ini olib yurmaydi. |
| Narx turi statik | Operatorlar buyurtmadagi narx turini yaratish vaqtida (agar RBAC ruxsat bersa) almashtirishi mumkin va o'zgarish `OLD_PRICE_TYPE` da qayd qilinadi. |

## Bog'liq tushunchalar

- [Savdo nuqtasi](./outlet.md) — standart `PRICE_TYPE_ID` ni olib yuradi.
- [Bonus vs chegirma](./bonus-vs-discount.md)
- [Narx turlari — QA workflow](../quality/settings/price-types)
- [Server o'zgartirgichlar](../quality/settings/server-toggles-and-period-close) — `appAllowPriceTypes`, `allowManualPriceForAgent`.
- [Buyurtmalar moduli ma'lumotnomasi](../modules/orders)
