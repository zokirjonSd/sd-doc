---
title: Reys hayot sikli
sidebar_position: 11
audience: All
summary: Reys — bu bitta yetkazib berish safari (avtomobil + kurer + ekspeditor + tartiblangan buyurtmalar ro'yxati). U 4 holatdan o'tadi — kutmoqda, faol, bajarilgan, bekor qilingan — va u olib boradigan har bir buyurtma yetkazilganda avtomatik tugaydi.
topics: [concept, orders, delivery, expeditor]
---

# Reys hayot sikli

> **Qisqacha** — **Reys** bitta yetkazib berish safari uchun avtomobil, kurer, ekspeditor va `Order` qatorlarining saralangan ro'yxatini o'rab oladi. U dispetcher uni qurganida **kutmoqda** sifatida boshlanadi, kurer jo'natilgandan keyin **faol** bo'ladi va reysdagi har bir buyurtma `STATUS=3` (Yetkazilgan) ga yetganda avtomatik ravishda **bajarilgan** ga o'tadi. **Bekor qilingan** — qo'lda voz kechish. Holat yozuvlari uchta joyga jamlangan — boshqa joyda ixtiro qilinmaydi.

## Bu nima

Reys — bu sd-main ning *yetkazib berish konteyneri* — Buyurtmalar moduli (buyurtmalarni yaratuvchi) va Ekspeditor moduli (ularni olib boruvchi) o'rtasidagi bog'lovchi to'qima. Bir reys = bitta kalendar kunidagi bitta yuk mashina-haydovchi safari.

Reysda bor:

- **Avtomobil** (`CAR_ID` → `{{car}}`) — jismoniy transport vositasi.
- **Kurer** va **ekspeditor** (ikkalasi ham `{{expeditor}}` ga `EXPEDITOR_ID` turidagi FK lar) — odamlar. Ko'pincha bir xil odam, ba'zan ajratilgan.
- **Ombor** (`STORE_ID`) — reys qaysi omborga yuklanadi.
- **Sana** (`DATE`) — safar sanasi.
- **Status** (`STATUS`) — bu yerda hujjatlashtirilgan hayot sikli pozitsiyasi.
- **`{{trip_orders}}` dagi tartiblangan buyurtmalar ro'yxati** (har bir buyurtma uchun bitta qator, to'xtash tartibi uchun `SORT` ustuni).

Har bir `{{order}}` qatori `{{trip_orders}}` ga qo'shilmasdan mobil (api3/api4) va xarita ko'rinishi mos kelishi uchun eski `TRIP_NUMBER` va `EXPEDITOR` ustunlari orqali reysga aks ettiriladi.

## Holat diagrammasi

```mermaid
stateDiagram-v2
    [*] --> waiting : TripSaveAction (create)
    waiting --> active : TripSaveAction (status patch)
    waiting --> cancelled : TripSaveAction (status patch)
    active --> done : Trip::finishIfAllDelivered\noxirgi buyurtma STATUS=3 ga yetadi
    active --> cancelled : TripSaveAction (status patch)
    done --> [*]
    cancelled --> [*]
```

## O'tishlar

| Dan | → Ga | Trigger | Aktor | Yon ta'sirlar |
|---|---|---|---|---|
| *(yo'q)* | **waiting** | `id` siz `POST /orders/trip/save` (yaratish) | Operator / Operatsiyalar (RBAC `operation.orders.update`) | Yangi Trip qatori; `STATUS = 1`; `ACTIVE = 'Y'`; `orderIds[]` dan `trip_orders` qatorlari kiritildi; har bir bog'langan `{{order}}.TRIP_NUMBER` reys id si bilan muhrlanadi, `{{order}}.EXPEDITOR` reys ekspeditori bilan muhrlanadi. |
| **waiting** | **active** | `id` + `status: "active"` bilan `POST /orders/trip/save` | Operator / Operatsiyalar / dispetcher | `STATUS = 2`. Har qanday `orderIds` o'zgarishi `{{trip_orders}}` ni qayta sinxronlashtiradi va `{{order}}.TRIP_NUMBER` / `EXPEDITOR` ni qayta muhrlaydi. Olib tashlangan buyurtmalarda `TRIP_NUMBER = 0` va `EXPEDITOR = ''` qayta o'rnatiladi. (Ombor kamayishi / yig'ish buyurtmaning o'z `DOB_STATUS` tomonidan boshqariladi — bu o'tish tomonidan emas.) |
| **waiting** | **cancelled** | `status: "cancelled"` bilan `POST /orders/trip/save` | Operator / Operatsiyalar | `STATUS = 4`. Buyurtmalar standart bo'yicha reys qatorlarida qoladi — operator ularni ajratish uchun `orderIds` ni aniq bo'shatishi kerak. |
| **active** | **done** | *Oxirgi* kutayotgan buyurtmaning haqiqiy `1→3` yoki `2→3` o'tishida `Order::afterSave` dan `Trip::finishIfAllDelivered($orderId)` | Tizim (Buyurtma statusi o'zgarishi yon ta'siri) | `$trip->save(false)` orqali `STATUS = 3` (validatsiya o'tkazib yuborildi). Himoya o'qiydi: reysda `STATUS != 3` bo'lgan qolgan buyurtmalar yo'q. Idempotent — STATUS=3 buyurtmasini qayta saqlash qayta yonmaydi, chunki ota `Order::afterSave` yordamchini faqat `oldStatus !== 3` da chaqiradi. |
| **active** | **cancelled** | `status: "cancelled"` bilan `POST /orders/trip/save` | Operator / Operatsiyalar | `STATUS = 4`. (Reysdagi allaqachon yetkazilgan buyurtmalar o'zining `STATUS=3` ni saqlaydi — reysni bekor qilish buyurtma statuslarini orqaga qaytarmaydi.) |
| **done** | *(har qanday)* | — | — | Terminal. Agar `STATUS` allaqachon `3` yoki `4` bo'lsa, `finishIfAllDelivered` qisqa tutashuv qiladi. |
| **cancelled** | *(har qanday)* | — | — | Joriy kodda terminal. (Qayta ochish yo'li amalga oshirilmagan.) |

## Buyurtmalar reysga qanday biriktiriladi

`{{trip_orders}}` da `ORDER_ID` da UNIQUE cheklov bor — **bitta buyurtma bir vaqtda ko'pi bilan bitta reysda bo'lishi mumkin**. Biriktirilishi mumkin bo'lgan buyurtmalar hovuzi (`TripQuery::unassignedOrderIds`):

- `o.TYPE = 1` (sotuv)
- `o.ACTIVE = 'Y'`
- `o.STATUS IN (1, 2)` — Faqat Yangi yoki Jo'natilgan. Yetkazilgan / Qaytarilgan / Bekor qilingan buyurtmalar hech qachon qayta yo'naltirilmaydi.
- `o.DOB_STATUS IN ('picking', 'picked')` — ombor jalbida bo'lishi kerak.
- hali hech qanday reysda emas.

Qarama-qarshi `ORDER_ID` bilan `TripSaveAction` qayta yozish tranzaksiyani bekor qiladi va HTTP 409 qaytaradi.

## `finishIfAllDelivered` haqiqatda qanday ishlaydi

```
STATUS 3 ga aylangan va avval 3 bo'lmagan har bir Order saqlashida:
  1. {{trip_orders}}.ORDER_ID → TRIP_ID orqali reysni topish.
  2. Agar reys yo'q bo'lsa, no-op.
  3. STATUS != 3 bo'lgan reysdagi buyurtmalarni sanash.
  4. Agar kutayotgani bo'lsa, no-op.
  5. Trip qatorini qayta o'qish.
  6. Agar STATUS allaqachon 3 (done) yoki 4 (cancelled) bo'lsa, no-op.
  7. Aks holda UPDATE {{trips}} SET STATUS = 3.
```

Yordamchi atayin arzon (ikkita indekslangan o'qish + ko'pi bilan past raqobat `{{trips}}` jadvalida bitta UPDATE), shunda u deadlock-sezgir `store_detail` yozish yo'lidan tashqarida qoladi.

## Qayerda ishlatiladi

Reys statusiga qarab o'qiydigan yoki shoxlanadigan modullar:

| Modul | `STATUS` bilan nima qiladi |
|---|---|
| `orders/trip/*` harakatlari (`TripSaveAction`, `TripDeleteAction`, `TripAvailableOrdersAction`) | Yozish sirti. Save/delete + tayinlanmagan buyurtmalarni qaytarish. |
| `components/TripQuery.php` | O'qish tomonidagi yordamchilar — `tripHeaders`, `unassignedOrderIds` va h.k. |
| `orders/views/trips/list/_map-sidebar.php` | UI nishon — xaritada waiting/active/done/cancelled chiplarni chizadi. |
| `models/Order.php::afterSave` | `1/2→3` da `finishIfAllDelivered` ni ishga tushiradi. |
| Mobil ekspeditor (api3/api4) | Eski `{{order}}.TRIP_NUMBER` + `EXPEDITOR` ustunlarini o'qiydi — reys qatorlari mobilga yuborilmaydi; ekspeditor buyurtmalarni faqat `EXPEDITOR` bo'yicha guruhlangan ko'radi. |
| `modules/pay/components/PaymeHelper`, `modules/pay/controllers/ClickController` | Onlayn-to'lov reys darajasidagi xulosalarni solishtirganda Trip qatorlarini o'qiydi. |
| Van-stock (`modules/vs/*`) | Ekspeditorning ombor paketini `{{order}}.TRIP_NUMBER` orqali aks ettirilgan buyurtmalar bilan moslashtiradi. Van-stock modeli o'z hayot sikliga ega; u `{{trips}}.STATUS` ni to'g'ridan-to'g'ri **o'qimaydi**. |

## Cheka holatlar va tuzoqlar

- **API dan `STATUS = 1 → 3` yoki `1 → 4` yo'q.** Save harakati har qanday qiymatni qabul qiladi, lekin `Trip::statusFromCode` faqat to'rtta ma'lum kodni xaritalaydi; boshqa har qanday narsa `STATUS_WAITING` ga tushadi. Faqat status patchlari hali ham buyurtmalarni qayta muhrlaydi (idempotent), shuning uchun faqat status chaqiruvi xavfsiz qayta urinish.
- **`finishIfAllDelivered` done va cancelled ni o'tkazib yuboradi.** Buyurtmalari keyinroq yetkazilgan bekor qilingan reys done ga o'tkazilmaydi — bekor qilish yopishadi.
- **Bekor qilish buyurtmalarni muhrlash bekor qilmaydi.** `status: "cancelled"` bilan `TripSaveAction` `{{trip_orders}}` qatorlarini va `{{order}}.TRIP_NUMBER` ni joyida qoldiradi. Faqat `TripDeleteAction` ularni tozalaydi.
- **Avto-tugatish yo'lida `save(false)`.** Validatsiya atayin o'tkazib yuborildi — yordamchi o'z himoyalariga ishonadi. Keyinroq qo'shilgan har qanday validatsiya qoidasi, done-time avto-tugashda ishlashi kerak bo'lsa, qo'lda chaqirilishi kerak.
- **`done → biror narsa` qaytarish yo'q.** Agar yetkazilgan buyurtma keyinroq *Yangi* ga qayta ochilsa ([buyurtma statusi o'tishlari](../quality/orders/status-transitions) bo'yicha ruxsat etilgan), ota reys `done` da qoladi. O'sha buyurtmani qayta yetkazib berish `finishIfAllDelivered` ni qayta yondirmaydi, chunki reys allaqachon terminal.
- **Buyurtma sana filtri kunlik.** `TripQuery::unassignedOrderIds($date)` `DATE(o.DATE) = :date` bo'yicha doiraga oladi — dispetcher bugungi reyslarni bugungi buyurtmalardan quradi. Kechagidan picking buyurtmasi `$date` o'tkazib yuborilmasa ko'rinmaydi.

## Shuningdek qarang

- [Buyurtma statusi o'tishlari](../quality/orders/status-transitions) — yuqori holat mashinasi, uning `1/2→3` harakati avto-tugashni boshqaradi.
- [Tashrif hayot sikli](./visit-lifecycle.md) — qo'shni dala tomonidagi holat mashinasi (agent tashriflari, yetkazib berishlar emas).
- [To'lov hayot sikli](./payment-lifecycle.md) — yetkazilgan reysga biriktirilgan pul bilan nima bo'ladi.
- [Davr yopilishi](./period-close.md) — yopilgan davr buyurtmalarining statusi o'zgartirilishi mumkin emas, shuning uchun yopilgan davr buyurtmalari bilan reys bu buyurtmalarni qayta saqlash orqali avto-tugay olmaydi.
- Kod: `protected/models/Trip.php`, `protected/components/TripQuery.php`, `protected/modules/orders/actions/trip/*.php`.
