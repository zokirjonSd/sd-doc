---
title: Bonus vs chegirma
sidebar_position: 8
audience: All
summary: Bonus — bu bepul mahsulot; chegirma — narx pasaytirilishi. Turli jadvallar, hisobda turli ta'sirlar.
topics: [concept, orders, pricing]
---

# Bonus vs chegirma

> **Qisqacha** — **Chegirma** qatorning *birlik narxini* kamaytiradi (mijoz kamroq to'laydi). **Bonus** alohida bepul mahsulotli "opa-singil" buyurtmasini yetkazib beradi (mijoz xuddi shu summani to'laydi, lekin ko'proq oladi). Bonuslar `BONUS_ORDER_ID` orqali bog'langan o'z buyurtma qatori sifatida kuzatiladi. Chegirmalar asosiy buyurtmaning qator yakunlarini o'zgartiradi.

## Bu nima

Ikkalasi ham reklama rag'batlantirishlari, lekin ma'lumotlar modeli va hisob oqibatlari farq qiladi.

**Chegirma**

- **Asosiy buyurtmada** yashaydi.
- Yoki **qator bo'yicha** chegirma (bir qatorning birlik narxini o'zgartiradi) yoki **sarlavha** chegirmasi (buyurtmaning oraliq summasini o'zgartiradi).
- `Order.DISCOUNT` — buyurtma darajasidagi summa; `OrderDetail.DISCOUNT` — qator bo'yicha.
- Hisobga tushadigan **tushumni** kamaytiradi.
- Ikki turi: **avto-chegirma** (tizim mos qoidani tanlaydi) va **qo'lda chegirma** (operator/agent uni kiritadi).

**Bonus**

- `d0_bonus_order` da **alohida `BonusOrder` qatorida** yashaydi, `d0_order` dagi `BONUS_ORDER_ID` orqali asosiy buyurtmaga bog'langan.
- O'z qatorlarini `d0_bonus_order_detail` da olib yuradi.
- Yetkazib berish davomida asosiy buyurtma bilan birga sayohat qiladi, lekin hisobda **nol pul qiymati** olib yuradi.
- Uch turi: **avto-bonus** (tizim bepul SKU-larni tanlaydi), **retro-bonus** (agent ularni mobil ilovada tanlaydi) va **qo'lda tahrir** (operator asosiy buyurtma saqlangandan keyin vebdan bonus buyurtmasini tahrir qiladi).

Bog'lanish uchun [Buyurtmalar moduli ma'lumotnomasi](../modules/orders#bonuses) ga qarang.

## Nima uchun muhim

Bonus va chegirma o'rtasidagi tanlov strategik vaznga ega:

| Tanlov | Tushumga ta'siri | Omborga ta'siri | Mijoz tomonidan idrok etishga ta'siri |
|---|---|---|---|
| Chegirma | Sotilgan birlik uchun kamroq tushum | Bir xil jo'natilgan birliklar | "Pastroq narx" |
| Bonus | Sotilgan birlik uchun bir xil tushum | Qo'shimcha jo'natilgan birliklar | "Bepul mahsulot" |

Buxgalteriya uchun bonuslar — *aksiya xarajatlari* (bepul zaxira), tushum eroziyasi emas. QA uchun: **qaytarilgan/rad etilgan asosiy buyurtma o'z bonusini ham bekor qilishi kerak** — yetim bonus buyurtmalari — bu keng tarqalgan bug.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Chegirma | Bonus |
|---|---|---|
| Buyurtma darajasidagi maydon | `Order.DISCOUNT` | `Order.BONUS_ORDER_ID` |
| Qator darajasidagi maydon | `OrderDetail.DISCOUNT` | (`d0_bonus_order_detail` dagi qatorlar) |
| Alohida sarlavha qatori | Yo'q | `BonusOrder` (`d0_bonus_order`) |
| Alohida qatorlar jadvali | Yo'q | `d0_bonus_order_detail` |
| Qoidalar jadvallari | `d0_skidka` (qo'lda), avto-chegirma qoida jadvallari | `d0_bonus_agent`, `d0_bonus_filial` va h.k. |
| QA workflow | [Chegirmalar](../quality/orders/discounts) | [Bonuslar](../quality/orders/bonuses) |
| Sozlamalar | [Chegirma qoidalari](../quality/settings/discount-rules) | [Bonus qoidalari](../quality/settings/bonus-rules) |

`BonusOrder` ustunlari: `BONUS_ORDER_ID, ORDER_ID, DILER_ID, CLIENT_ID, CLIENT_CAT, AGENT_ID, COUNT, VOLUME, CITY_ID, DATE, DATE_LOAD, STATUS, EXPEDITOR, COMMENT, ...` (22 ustun).

## Misol

**Chegirma** — 1 000 000 UZS lik buyurtmadan 5%:

```sql
UPDATE d0_order SET DISCOUNT = 50000, SUMMA = 950000 WHERE ORDER_ID = 50321;
```

Hisob 950 000 UZS ni tushum sifatida ko'radi.

**Bonus** — 100 shisha sotib oling, 5 bepul oling:

```sql
-- Asosiy buyurtma tegilmagan (hali ham 100 shisha @ 10 000 = 1 000 000 UZS)
INSERT INTO d0_bonus_order (ORDER_ID, CLIENT_ID, AGENT_ID, COUNT, ...)
VALUES (50321, 14823, 42, 5, ...);
-- Va d0_bonus_order_detail da 5 bepul shisha
UPDATE d0_order SET BONUS_ORDER_ID = LAST_INSERT_ID() WHERE ORDER_ID = 50321;
```

Hisob 1 000 000 UZS ni tushum sifatida ko'radi; ombor 105 shisha jo'natadi.

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Bonus narxni kamaytiradi | Yo'q — bonus bepul mahsulot qo'shadi. Tushum bir xil bo'lib qoladi. |
| Bepul mahsulot — chegirmali qator | Bonus — bu asosiy buyurtmaga bog'langan **o'z buyurtmasi**. Bepul SKU ni asosiy buyurtmaning `OrderDetail` da topishni kutmang. |
| Asosiy buyurtmani bekor qilish bonusni avtomatik bekor qiladi | Kaskad *bo'lishi kerak*, lekin bu tez-tez bug manbasi — bonus ham bekor qilinganligini tekshiring. |
| Retro-bonus = retroaktiv | Retro-bonus = buyurtma vaqtida **agent bepul SKU-larni tanlaydi** (avto-bonus tizim tanlaydi). "Keyinroq qo'llaniladi" emas. |

## Bog'liq tushunchalar

- [Narx turi](./price-type.md) — chegirma va bonus qoidalari narx turi bo'yicha filtrlashi mumkin.
- [Brak vs qaytarish](./defect-vs-reject.md) — asosiy rad etilganda bonus bilan nima sodir bo'ladi.
- [Bonuslar — QA workflow](../quality/orders/bonuses)
- [Chegirmalar — QA workflow](../quality/orders/discounts)
- [Buyurtmalar moduli ma'lumotnomasi](../modules/orders)
