---
title: To'lov hayot sikli (sd-main)
sidebar_position: 13
audience: All
summary: sd-main da ikkita alohida to'lov hayot sikli mavjud — PaymentDeliver (agent tomonidan yig'ilgan to'lov, oddiy 3-holatli CONFIRM bayrog'i) va PaymentTransfer (filiallar aro pul o'tkazmasi, to'liq 5-holatli mashina). Turli aktorlar, hisobda turli ta'sirlar.
topics: [concept, finance, payment]
---

# To'lov hayot sikli (sd-main)

> **Qisqacha** — sd-main **ikkita mustaqil to'lov holat mashinasini** ishga tushiradi:
>
> 1. **PaymentDeliver** — dala agenti / ekspeditor mijozdan nima yig'di. `CONFIRM = 0 (pending) → 1 (accepted) → 2 (declined)`. Ofisdagi buxgalter hal qiladi.
> 2. **PaymentTransfer** — filiallar o'rtasida harakatlanayotgan naqd pul. `1 (NEW) → 2 (PENDING) → 3 (ACCEPTED) | 4 (REJECTED) | 5 (CANCELLED)`. Ikkita filial kelishishi kerak.
>
> Bu sahifa ikkalasini hujjatlashtiradi. **Hech qaysi biri hisob-kitob / onlayn to'lov subtizimi emas** — bular `modules/pay/*` (Click, Payme) da yashaydi va o'zlarining provayder tomonidagi holatlariga ega; ular oxir-oqibat ClientTransaction qatorlari sifatida materiallashadi, Payment-biror narsa sifatida emas.

## PaymentDeliver — agent tomonidan yig'ilgan to'lov

### Ta'rif

`PaymentDeliver` qatori agent (furgon-sotuvchi, ekspeditor yoki presell agenti) savdo nuqtasida mijozdan naqd pul yoki o'tkazma tasdig'ini yig'ganida yaratiladi. U `{{payment_deliver}}` da o'tiradi va ofis tomonidagi buxgalterning uni *tasdiqlashini* (haqiqiy `ClientTransaction` ga aylantirish) yoki *rad etishini* kutadi.

Jadval: `{{payment_deliver}}`. Model: `PaymentDeliver.php`.

Asosiy ustunlar: `ID, CLIENT_ID, ORDER_ID, SUMMA, CURRENCY, DATE, USER_ID, AGENT_ID, TRADE_ID, TERM, CONFIRM, COMMENT, CREATE_AT, UPDATE_AT`.

`CONFIRM` uchun **enum klassi yo'q** — qiymatlar kod tomonidan nazarda tutilgan:

| `CONFIRM` | Ma'nosi |
|---|---|
| `0` | pending — agent yubordi, buxgalter harakat qilmadi |
| `1` | accepted — buxgalter ma'qulladi, ClientTransaction qayd qilindi |
| `2` | declined — buxgalter rad etdi |

### Holat diagrammasi

```mermaid
stateDiagram-v2
    [*] --> pending : agent yuboradi\n(API v3/v4, yoki veb shakl)
    pending --> accepted : actionConfirm\n(buxgalter qabul qiladi)
    pending --> declined : actionDeletePaymentDeliver\n(buxgalter rad etadi)
    declined --> pending : actionRevert\n(rad etishni bekor qilish)
    accepted --> [*]
    declined --> [*]
```

### O'tishlar

| Dan | → Ga | Trigger | Aktor | Yon ta'sirlar |
|---|---|---|---|---|
| *(yo'q)* | **pending (`CONFIRM=0`)** | Agent mobil (api3 / api4) yoki yangi to'lov veb shaklidan to'lov yuboradi | Agent / furgon-sotuvchi / ekspeditor / pre-seller (rol 4 / TYPE_VANSEL / TYPE_SELLER / TYPE_EXPEDITOR) | Yangi `PaymentDeliver` qatori. `CREATE_AT` muhrlanadi. Ixtiyoriy mijozga Telegram bildirishnomasi (`afterSave` da `PaymentDeliver::notifyClient`). Hali `ClientTransaction` yo'q — pul *talab qilingan*, lekin *qayd qilinmagan*. |
| **pending** | **accepted (`CONFIRM=1`)** | `clients/finans/Confirm` harakati (`actionPayConfirm` uslubi) — `FinansController.php` ~ 4236-qatorga qarang | Kassir / buxgalter (RBAC `operation.clients.finansCreate`) | `CONFIRM = 1`, `SUMMA` va `CURRENCY` buxgalterning tuzatilgan qiymati bilan qayta yozilishi mumkin, `UPDATE_BY` muhrlanadi. **`TRANS_TYPE = 3` (to'lov), `CONFIRM_ID = payment.ID`, `CONFIRM_USER = 1` (vansel) yoki `2` (seller) bilan `ClientTransaction` yaratadi**. Ko'p valyuta: agar to'lov xorijiy valyutada bo'lsa, tegishli USD kursi tasdiqlash vaqtida qayd etiladi. Qisman tasdiqlash: agar buxgalter agent da'vo qilganidan kichikroq `summa` kiritsa, qator qayta yoziladi — farq kuzatilmaydi. |
| **pending** | **declined (`CONFIRM=2`)** | `actionDeletePaymentDeliver` (`/clients/finans/deletePaymentDeliver`) | Kassir / buxgalter | `CONFIRM = 2`. `beforeSave` dan `PaymentDeliver::paymentDeclinedNotification` ni ishga tushiradi — Telegram bildirishnomasi mijozning chatiga uchadi. `ClientTransaction` yaratilmaydi yoki bekor qilinmaydi. |
| **declined** | **pending (`CONFIRM=0`)** | `actionRevertPaymentDeliver` | Kassir / buxgalter | `CONFIRM = 0`. Ofisga asl yuborishni yo'qotmasdan rad etilgan to'lovni qayta ko'rib chiqishga imkon beradi. |
| **accepted** | *(har qanday)* | — | — | **Terminal.** `ClientTransaction` allaqachon hisobda; to'lovni bekor qilish qo'lda moliyaviy tuzatishni talab qiladi ([Settlement](../quality/finans/settlement) ga qarang). |

### Ko'p valyuta / qisman / split eslatmalari

- Bir `PaymentDeliver` qator = bir valyuta. Ko'p valyutali yig'ish **bir nechta qatorlar** sifatida qayd qilinadi.
- Tasdiqlovchi to'lovni ma'lum bir `ORDER_ID` ga biriktirishi mumkin (shunda u ma'lum hisob-fakturaga o'tadi) yoki biriktirmasdan qoldirishi mumkin (mijoz hisobiga umumiy kredit).
- Agar buyurtma allaqachon qisman to'langan bo'lsa, yangi `ClientTransaction` `COMPUTATION` ni o'rnatib, mavjud per-order tranzaksiyani (`oldModel`) kengaytiradi — qarzni to'g'ri davom ettiradigan qisman vs to'liq split.
- `TRADE_ID` (standart `1`) to'lovni ma'lum *trade direction* (subbiznes-yo'nalish) ga yo'naltiradi. Noto'g'ri `TRADE_ID` pulni noto'g'ri kassaga tushiradi.

---

## PaymentTransfer — filiallar aro naqd pul harakati

### Ta'rif

`PaymentTransfer` qatori — bu bitta filial boshqa filialga naqd pul yuboradi (yoki bitta kassa boshqasiga). U **ikki tomonlama**: yuboruvchi filial uni yaratadi; qabul qiluvchi filial qabul qiladi yoki rad etadi.

Jadval: `{{payment_transfer}}`. Model: `PaymentTransfer.php`.

Status enum modelda to'g'ridan-to'g'ri hujjatlashtirilgan:

```php
public static $status = [
    '1' => 'NEW',
    '2' => 'PENDING',
    '3' => 'ACCEPTED',
    '4' => 'REJECTED',
    '5' => 'CANCELLED',
];

public static $operation = [
    '1' => 'SENDING',
    '2' => 'RECEIVING',
];
```

Rollar `OPERATION_ID` bo'yicha ajratiladi: *yuboruvchi filial* `OPERATION_ID = 1` ni ko'radi va *qabul qiluvchi filial* aks etgan qatorda `OPERATION_ID = 2` ni ko'radi.

### Holat diagrammasi

```mermaid
stateDiagram-v2
    [*] --> NEW : qabul qiluvchi tomon ko'zgusi\n(qabul qiluvchi filial ko'radi)
    [*] --> PENDING : yuboruvchi yaratadi\n(actionCreate)
    NEW --> ACCEPTED : qabul qiluvchi tasdiqlaydi\n(actionChangeStatus, OP=2)
    NEW --> REJECTED : qabul qiluvchi rad etadi
    PENDING --> ACCEPTED : (kamdan-kam) yuboruvchi o'zi qabul qiladi
    PENDING --> CANCELLED : yuboruvchi bekor qiladi
    ACCEPTED --> [*]
    REJECTED --> [*]
    CANCELLED --> [*]
```

### O'tishlar

Ruxsat etilgan o'tishlar matritsasi `PaymentTransferController::allowedStatus($role, $newStatus, $filialStatus)` da kodlangan:

```
$data = [
    1 /* SENDER */ => [ 2 /* PENDING */ => [3, 4, 5] ],
    2 /* RECEIVER */ => [ 1 /* NEW */     => [3, 4, 5] ],
];
```

| Dan (`filialStatus`) | Aktor tomoni | → Ga | Trigger | Yon ta'sirlar |
|---|---|---|---|---|
| *(yo'q)* | yuboruvchi | **PENDING (2)** | `actionCreate` | Yuboruvchining `PaymentTransfer` qatori `STATUS = 2` bilan yaratiladi. Qabul qiluvchi filialdagi ko'zgu qator (filiallar aro `BaseFilial::setFilial` yozish orqali) `OPERATION_ID = 2` va `STATUS = 1` (`NEW`) bilan paydo bo'ladi. Yuboruvchi tomonida *chiquvchi da'vo* sifatida `Consumption` qator (`TRANS_TYPE = 4`) yoziladi. |
| **PENDING (2)** | yuboruvchi | **ACCEPTED (3)** | `actionChangeStatus` `status: 3` va kassa qatorlarining `payments[]` massivi bilan | Yuboruvchi STATUS → 3. Har bir `payments[]` elementi yoki `ClientTransaction` yaratadi (agar `trans = 1` bo'lsa) yoki `Consumption` (aks holda). `payments[]` massivining umumiy `summa` si `paymentTransfer.SUMMA` ga aniq teng bo'lishi kerak — aks holda tranzaksiya bekor qilinadi. Valyuta hali ham `ACTIVE = 'Y'` bo'lishi kerak. |
| **PENDING (2)** | yuboruvchi | **REJECTED (4)** | `actionChangeStatus` `status: 4` bilan | Yuboruvchi STATUS → 4. `IDEN = documentId AND TRANS_TYPE = 4` bilan barcha bog'langan `Consumption` qatorlari o'chiriladi. |
| **PENDING (2)** | yuboruvchi | **CANCELLED (5)** | `actionChangeStatus` `status: 5` bilan | REJECTED bilan bir xil: STATUS → 5, `Consumption` qatorlari o'chiriladi. Semantik jihatdan qabul qiluvchi harakat qilishidan oldin o'z-o'zini bekor qilish. |
| **NEW (1)** | qabul qiluvchi | **ACCEPTED (3)** | `actionChangeStatus` `status: 3` va `payments[]` bilan | Qabul qiluvchi STATUS → 3. Bir xil `payments[]` qoidalari: har bir qator `ClientTransaction` (daromad) yoki `Consumption` qatorini yozadi, yig'indi aniq o'tkazma jamiga teng. Kassa `ACTIVE = 'Y'` bo'lishi kerak. |
| **NEW (1)** | qabul qiluvchi | **REJECTED (4)** | `actionChangeStatus` `status: 4` bilan | Qabul qiluvchi STATUS → 4; qabul qiluvchi tomonidagi `Consumption` qatorlari o'chiriladi. |
| **NEW (1)** | qabul qiluvchi | **CANCELLED (5)** | `actionChangeStatus` `status: 5` bilan | Qabul qiluvchi tomonidagi REJECTED bilan bir xil. |
| boshqa narsa | har biri | *`allowedStatus` tomonidan rad etilgan* | — | HTTP 400 `"reload_page"` maslahat bilan — UI ga holat ajralib ketgani uchun yangilanish aytiladi. |

### `actionChangeStatus` dagi ikkita qo'shimcha himoya

`allowedStatus` dan tashqari, kontroller ijarachilarni almashtirgandan keyin filial tomonidagi qatorni qayta o'qiydi (`BaseFilial::setFilial`) va `statusCheck($role, $status)` ni ishga tushiradi:

| Rol | Yozish uchun ruxsat etilgan `$status` |
|---|---|
| 1 (SENDER) | PENDING (2), ACCEPTED (3), CANCELLED (5) |
| 2 (RECEIVER) | NEW (1), ACCEPTED (3), REJECTED (4) |

Bu ikki tekshiruv birgalikda quyidagilarni oldini oladi: yuboruvchining qabul qiluvchi nomidan rad etishi, qabul qiluvchining yuboruvchi nomidan bekor qilishi yoki har qanday rolning ko'zgu qatorning joriy `filialStatus` ga mos kelmaydigan statusni yozishi.

### Qayerda ishlatiladi

| Modul | Nima qiladi |
|---|---|
| `modules/finans/controllers/PaymentTransferController.php` | Butun yozish sirti — create, change-status, list, get. |
| `modules/finans/views/paymentTransfer/main-table.php` | Ro'yxat UI; nishonlar uchun to'g'ridan-to'g'ri `$status` enum ni o'qiydi. |
| `Consumption` (model) | `TRANS_TYPE = 4` va `IDEN = paymentTransfer.DOCUMENT_ID` orqali o'tkazmaga bog'langan chiquvchi/kiruvchi da'vo qatorlarini oladi. |
| `ClientTransaction` | O'tkazma `trans = 1` bilan qabul qilinganda (ya'ni to'g'ridan-to'g'ri mijozning hisobiga tegishi) haqiqiy hisob harakati. |
| `Cashbox` | Qabul qiluvchi kassa qabul qilish vaqtida `ACTIVE = 'Y'` bo'lishi kerak, aks holda `"reload_page"`. |

### Cheka holatlar va tuzoqlar

- **Uchta himoya.** `statusCheck` + `allowedStatus` + almashtirishdan keyin qayta o'qish. Birinchi ikkitasini o'tib, uchinchisini muvaffaqiyatsiz qiladigan o'tish qattiq xato o'rniga `"reload_page"` qaytaradi — UI yangilanishi va yangi server tomonidagi holatni ko'rsatishi kutiladi.
- **Filiallar aro tranzaksiya xavfsizligi.** Harakat bitta DB tranzaksiyasini boshlaydi, lekin uchish o'rtasida filial kontekstini almashtiradi (`FilialComponent::setApi(true); BaseFilial::setFilial(...)`). Qabul qiluvchi tomonidagi qator uchun bekor qilish semantikasi pastki DB ning bir xil instansiya ekanligiga bog'liq (cross-database tranzaksiyalar *atom emas*).
- **Qabul qiluvchi PENDING ni hech qachon ko'rmaydi.** PENDING faqat yuboruvchi uchun; qabul qiluvchi harakat qilmaguncha NEW ni ko'radi.
- **Summa aniq mos kelishi kerak.** `floatval($totalSum) !== floatval($paymentTransfer->SUMMA)` istisno tashlaydi. Qisman qabul yo'q.
- **Rad etishda Consumption qatorlarini o'chirish ClientTransaction larni bekor qilmaydi.** Agar biror narsa standart oqim tashqarisida `ClientTransaction` yaratgan bo'lsa, o'tkazmani rad etish uni tozalamaydi.
- **Terminaldan qayta ochish yo'q.** O'tkazma ACCEPTED, REJECTED yoki CANCELLED bo'lganidan keyin NEW / PENDING ga qaytadigan yo'l yo'q. Xatolar yangi o'tkazma + qo'lda moliyaviy tuzatishni talab qiladi.

---

## Eslatma: bu `modules/pay/*` emas

`modules/pay/` (Click + Payme onlayn to'lov integratsiyalari) — bu *alohida* subtizim. Bu kontrollerlar provayder veb-huklarni qabul qiladi va oxir-oqibat to'g'ridan-to'g'ri `ClientTransaction` qatorlarini yozadi — ular `PaymentDeliver` yoki `PaymentTransfer` orqali **o'tmaydi**. Onlayn to'lov holati provayderning javob kodida yashaydi, hech qanday sd-main hayot sikli ustunida emas. Bu oqim uchun `modules/pay/controllers/PaymeController.php` va `ClickController.php` ga qarang.

## Shuningdek qarang

- [Davr yopilishi](./period-close.md) — yopilgan davrlardagi tasdiqlangan to'lovlar normal oqimlar orqali bekor qilinishi mumkin emas.
- [Brak vs qaytarish](./defect-vs-reject.md) — buyurtmaning brak/qaytarish statusi agentga nimani yig'ishga ruxsat berishiga qanday ta'sir qiladi.
- [Reys hayot sikli](./trip-lifecycle.md) — ekspeditorning yetkazib berish reysi ko'pchilik `PaymentDeliver` qatorlarini yaratadi.
- [Settlement (QA)](../quality/finans/settlement) — to'lovlarni tasdiqlash uchun operator qo'llanmasi.
- [Qo'lda tuzatish (QA)](../quality/finans/manual-correction) — hayot sikli qatorni qulflasa va sizga moliya tomonidagi tuzatish kerak bo'lsa.
- Kod: `protected/models/PaymentDeliver.php`, `protected/models/PaymentTransfer.php`, `protected/modules/finans/controllers/PaymentTransferController.php`, `protected/modules/clients/controllers/FinansController.php`, `protected/modules/payment/controllers/ApprovalController.php`.
