---
title: Brak vs qaytarish
sidebar_position: 5
audience: All
summary: Brak — bu yetkazib berilgan buyurtmadagi qator bo'yicha qaytarish; qaytarish — bu butun buyurtmadan voz kechish. Turli jadvallar, turli oqibatlar.
topics: [concept, orders, delivery]
---

# Brak vs qaytarish

> **Qisqacha** — **Brak** — *qator bo'yicha* yetkazib berilgan buyurtmadagi ba'zi mahsulotlar shikastlangan yoki kerak emas degan deklaratsiya. Buyurtma *Yetkazilgan* da qoladi. **Qaytarish** (butun buyurtma qaytarilishi) — bu mijoz *butun* yetkazib berishdan voz kechganda; buyurtma **Qaytarilgan (4)** statusiga o'tadi. Ular **turli kod yo'llarini va turli jadvallarni** ishlatadi.

## Bu nima

Bu ikki atama operatorlarni, QA va hatto dasturchilarni chalkashtiradi, chunki ikkalasi ham "buyurtma kutilganidek o'tmadi" — lekin ma'lumotlar modeli keskin ajratilgan.

**Brak**

- *Yetkazilgan* buyurtmada qator-qator qayd qilinadi.
- `EditController::actionPartialDefect` orqali yoziladi (`protected/modules/orders/controllers/EditController.php` ning 689 qatori).
- Buyurtma **STATUS 2 yoki 3 da qoladi** (Jo'natilgan / Yetkazilgan).
- `OrderDetail.DEFECT` qator bo'yicha brak miqdorini saqlaydi; `Order.DEFECT` — buyurtma darajasidagi summa.
- Har bir qator uchun **`d0_defects`** (model `Defects`) ga alohida qator yoziladi.
- Agar ekspeditorda sozlangan `DEFECT_STORE` bo'lsa, `StoreDetail::exchange_expeditor` miqdorni o'sha omborga qaytaradi.

**Qaytarish (butun buyurtma qaytarilishi)**

- Mijoz eshik oldida *butun* yetkazib berishdan voz kechadi.
- Status **4 — Qaytarilgan** ga o'zgaradi.
- Har bir qator brak deb hisoblanadi; zaxiralar buyurtmaning omboriga qaytadi.
- Sof qaytarish uchun `d0_defects` da qator **yo'q** — buyurtmaning o'zi qaytarishni olib yuradi.
- Oddiy status o'zgartirish oqimi bilan boshqariladi, `actionPartialDefect` orqali **emas**.

## Nima uchun muhim

Bu ikki yo'l quyidagilarda farq qiladi:

| Jihat | Brak | Qaytarish |
|---|---|---|
| Buyurtma statusi | Yetkazilgan (2/3) da qoladi | Qaytarilgan (4) bo'ladi |
| Tushumga ta'siri | Qator oraliq summasini kamaytiradi | Butun buyurtma tushumini bekor qiladi |
| Ombor harakati | `DEFECT_STORE` ga (faqat ekspeditorda bo'lsa) | Buyurtmaning `STORE_ID` ga qaytadi |
| Audit qatori | Qator bo'yicha `d0_defects` | Yo'q — `d0_order` da qayd qilingan |
| KPI | Brak % ga sanaladi | Qaytarish darajasiga sanaladi |
| Bonus buyurtma | Biriktirilgan qoladi | Ota bilan birga bekor qilinadi |

QA test rejalari ikkalasini ham aniq qamrab olishi kerak — "brak" ni keng ma'noda ishlatish — bu o'tkazib yuborilgan stsenariylar uchun retsept. [Qisman brak QA](../quality/orders/partial-defect) va [Butun buyurtma qaytarilishi QA](../quality/orders/whole-return) ga qarang.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Brak | Qaytarish |
|---|---|---|
| Jadval | `d0_defects` | `d0_order` (`STATUS=4`) |
| Model | `Defects` (`Defects.php`) | `Order` |
| Harakat | `EditController::actionPartialDefect` | Standart status-o'zgartirish kontrolleri |
| Ombor yordamchisi | `DEFECT_STORE` ga `StoreDetail::exchange_expeditor` | Zaxira `Order.STORE_ID` ga qaytadi |
| Quyidagidan ruxsat etilgan | Faqat `STATUS = 2` yoki `3` | Har qanday keyingi status (qayta ochish qoidalari bilan) |

`Defects` ustunlari: `ID, ORDER_ID, COUNT, CLIENT_ID, STORE_ID, PRODUCT_ID, OP_DATE, TYPE, CREATE_BY, UPDATE_BY, CREATE_AT, UPDATE_AT` (12 ustun).

## Misol

**Brak** — yetkazilgan 100 shishadan 4 tasi singan:

```sql
INSERT INTO d0_defects (ORDER_ID, PRODUCT_ID, COUNT, CLIENT_ID, STORE_ID, OP_DATE, TYPE)
VALUES (50321, 998, 4, 14823, 7, NOW(), 1);

UPDATE d0_order_detail SET DEFECT = 4 WHERE ORDER_ID = 50321 AND PRODUCT_ID = 998;
UPDATE d0_order        SET DEFECT = DEFECT + 4 WHERE ORDER_ID = 50321;
-- STATUS 3 (Yetkazilgan) bo'lib qoladi
```

**Qaytarish** — mijoz barcha 100 shishadan voz kechdi:

```sql
UPDATE d0_order SET STATUS = 4, DATE_STATUS = NOW() WHERE ORDER_ID = 50321;
-- Barcha 100 shisha status-o'zgartirish ishlovchisi orqali buyurtmaning omboriga qaytadi.
-- d0_defects da qator yo'q.
```

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| "Butun buyurtma braki" | 100% brak degan narsa yo'q. Agar har bir qator yomon bo'lsa, operator statusni Qaytarilgan ga o'zgartirishi kerak. |
| `Order.TYPE = 2` (javondan qaytarish) | Bu *boshqa* tushuncha — `TYPE=2` buyurtma — bu noldan yaratilgan boshlang'ich *qaytarish* buyurtmasi. Brak emas, qaytarish emas. |
| Audit modulining braklari | `audit` modulining `AFacing` / `AuditResult` *merchandising so'rovlarini* (javon joylashishi) qayd qiladi, yetkazib berish braklarini emas. Mutlaqo alohida yo'l. |
| Agent tomonidan qaytarish | Agar *agent* buyurtmani qabul qilishdan voz kechsa (masalan, cash-flow tekshiruvi muvaffaqiyatsiz bo'lsa), buyurtma **Bekor qilingan (5)**, Qaytarilgan (4) emas. Yana boshqa bayroq. |

## Bog'liq tushunchalar

- [Davr yopilishi](./period-close.md) — yopilish sanasidan keyin braklar ham, qaytarishlar ham tahrirlanishi mumkin emas.
- [Qisman brak — QA workflow](../quality/orders/partial-defect)
- [Butun buyurtma qaytarilishi — QA workflow](../quality/orders/whole-return)
- [Buyurtmalar moduli ma'lumotnomasi](../modules/orders)
- [Bonus vs chegirma](./bonus-vs-discount.md) — rad etilgan otalarga biriktirilgan bonus buyurtmalari.
