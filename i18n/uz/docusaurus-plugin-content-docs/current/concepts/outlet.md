---
title: Savdo nuqtasi (mijoz / customer ham deyiladi)
sidebar_position: 2
audience: All
summary: Agent tashrif buyuradigan chakana do'kon. sd-main dagi Client qatori ham yuridik mijozni, ham jismoniy savdo nuqtasini qamrab oladi — ular dizayn bo'yicha birlashtirilgan.
topics: [concept, clients]
---

# Savdo nuqtasi — agent tashrif buyuradigan joy

> **Qisqacha** — **Savdo nuqtasi** — bu dala agenti tashrif buyuradigan chakana savdo punkti: bitta do'kon, bitta manzil, bitta geokodlangan nuqta. sd-main da ma'lumotlar bazasi qatori `Client` (`d0_client`) deb nomlanadi. Xuddi shu qator yuridik mijoz shaxsini ham saqlaydi, shuning uchun "savdo nuqtasi" va "mijoz" sxemada birlashtirilgan.

## Bu nima

Distributsiya terminologiyasida:

- **Savdo nuqtasi** = agent kiradigan *jismoniy* do'kon (bitta vitrina, bitta GPS koordinatalari to'plami).
- **Mijoz** = savdo nuqtasiga egalik qiluvchi *yuridik shaxs* — ko'pincha ko'p do'konli chakana sotuvchi.

SalesDoctor sxemasi ularni ajratmaydi. `d0_client` dagi har bir qator do'kon atributlarini (`ADRESS`, `LAT`, `LON`, `ORIENT`) ham, mijoz atributlarini (`FIRM_NAME`, `CLIENT_CAT`, `PRICE_TYPE_ID`, `BALANS`) ham olib yuradi. Agar bitta mijoz uchta jismoniy do'konga ega bo'lsa, konventsiya — **uchta Client qatori**, ism qo'shimchasi yoki manba tizimi bilan `XML_ID` bog'lanishi bo'yicha ajratilgan.

Ruscha UI bu ekranlarni *Клиенты* (Mijozlar) deb belgilaydi. Ichki ravishda va bu hujjatda biz tashrif / geolokatsiya jihatini ta'kidlaganda **savdo nuqtasi** ni va moliyaviy / shartnoma jihatini ta'kidlaganda **mijoz** ni ishlatamiz.

## Nima uchun muhim

Savdo nuqtasi — bu *marshrutning atom birligi*: har bir tashrif, har bir buyurtma, har bir brak, har bir audit bitta savdo nuqtasiga biriktiriladi. [AKB](./akb.md) va OKB kabi KPI metrikalari yuridik shaxslarni emas, noyob savdo nuqtasi id-larini sanaydi.

Biznes uchun:
- Sotuvlar hisobotlari savdo nuqtasi bo'yicha kesilgan.
- GPS geofence agentning savdo nuqtasining `LAT`/`LON` ga yaqin turganligini tekshiradi.
- Savdo nuqtasining `PRICE_TYPE_ID` qaysi narx ro'yxati uning buyurtmalariga qo'llanilishini hal qiladi.
- Savdo nuqtasining `BALANS` — bu joriy mijoz qarzi.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Jadval | `d0_client` | Model `Client` (`protected/models/Client.php`) |
| Ota klass | `BaseFilial` | `FILIAL_ID` bo'yicha avto-doiralangan |
| Birlamchi kalit | `CLIENT_ID` | Har bir buyurtma / tashrif / brak qatori tomonidan ishlatiladi |
| Geolokatsiya | `LAT`, `LON`, `ORIENT` | Geofence va xarita ko'rinishlari uchun ishlatiladi |
| Narxlash | `PRICE_TYPE_ID`, `BONUS_ID`, `DISCOUNT_ID` | Yangi buyurtmalarga qo'llaniladigan standartlar |
| Kategoriya | `CLIENT_CAT`, `CLIENT_CHANNEL`, `CLIENT_CLASS` | Hisobot guruhlashi va KPI muvofiqligini boshqaradi |
| Balans | `BALANS`, `ALLOW_CONSIG` | Joriy qarz + konsignatsiya bayrog'i |

To'liq 52-ustunli qator [Mijozlar moduli ma'lumotnomasida](../modules/clients) hujjatlashtirilgan.

## Misol

```sql
-- Toshkentdagi bir savdo nuqtasi, "Korzinka" firmasiga tegishli, kategoriya 2:
SELECT CLIENT_ID, FIRM_NAME, NAME, ADRESS, LAT, LON, CLIENT_CAT, PRICE_TYPE_ID, BALANS
FROM d0_client
WHERE FILIAL_ID = 1 AND CITY = 'Tashkent' AND CLIENT_CAT = 2
ORDER BY FIRM_NAME LIMIT 5;
```

Tipik qator:

| CLIENT_ID | FIRM_NAME | NAME | LAT | LON | BALANS |
|---|---|---|---|---|---|
| 14823 | Korzinka | Korzinka Yunusabad-3 | 41.3625 | 69.2871 | -1 250 000 |

(Manfiy `BALANS` = savdo nuqtasi dilerga qarzdor.)

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Mijoz = Savdo nuqtasi | Sxema bo'yicha birlashtirilgan; haqiqiy hayotda bir mijoz bir nechta savdo nuqtasiga egalik qilishi mumkin, har biri alohida Client qatori. |
| Yuridik shaxs yozuvi | `d0_client` normalizatsiya qilinmagan; yuridik shaxs ma'lumotlari (STIR, ro'yxatga olish) alohida jadvalda emas, xuddi shu qatorda yashaydi. |
| `d0_filial_client` | Savdo nuqtalarini *boshqa* filiallarga moslashtiradigan bog'lash jadvali, filiallar aro ko'rinish uchun ishlatiladi — asosiy savdo nuqtasi qatori emas. |
| `Contragent` | Ba'zi hisob-kitob integratsiyalari tomonidan ishlatiladigan alohida yuridik kontragent yozuvi; Client bilan bir xil emas. |

## Bog'liq tushunchalar

- [Filial](./filial.md) — savdo nuqtalari `FILIAL_ID` orqali bitta filialga doiralangan.
- [Tashrif](./visit.md) — har bir agent-savdo nuqtasi o'zaro ta'siri.
- [AKB](./akb.md) — faol savdo nuqtalari soni.
- [Narx turi](./price-type.md) — savdo nuqtasiga biriktirilgan.
- [Mijozlar moduli ma'lumotnomasi](../modules/clients)
