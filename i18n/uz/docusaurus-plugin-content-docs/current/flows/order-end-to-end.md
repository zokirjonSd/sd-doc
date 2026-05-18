---
sidebar_position: 1
title: Buyurtma boshidan oxirigacha (sotuvdan yopilgan qarzgacha)
audience: All
summary: Kanonik sotuv-dan-qarzgacha oqimi. Agent mijozga tashrif buyuradi, mobil ilovada buyurtmani oladi, buyurtma serverga sinxronlanadi, qoldiqqa zaxiraga olinadi, furgonga ajratiladi, ekspeditor tomonidan yetkazib beriladi, finans ga qarz sifatida tushadi va nihoyat mijoz kassirga to'laganda hisob-kitob qilinadi.
topics: [flow, orders, stock, vs, finans, payment, sms, sync]
---

# Buyurtma boshidan oxirigacha (sotuvdan yopilgan qarzgacha)

> **TL;DR** — Bitta `Order` qatori kitoblar tenglashishidan oldin **yetti modul** va **uchta ilova** orqali o'tadi. Mobil uni qabul qiladi, api3 sinxronlaydi, `orders` tekshiradi va zaxiraga oladi, `stock`/`vs` inventarni ayriydi, ekspeditor uni yetkazib berildi ga o'tkazadi, `Order::afterSave()` `finans` ga (qarz yaratish) va xabar botlariga (mijozga aytish) tarqaladi va `payment` nihoyat kassir naqd pulni yozganda reestrni yopadi. Har bir holat o'tishi aniq bitta joyda yashaydi — bu sahifa ularning hammasini kuzatadi.

## Maqsadi

Dala agenti chakana savdo nuqtasiga kiradi, mobil ilovani ochadi, mijozni skanerlaydi, narxlar ro'yxatidan qator-bo'yicha buyurtma tuzadi va **Yuborish** ni bosadi. Yigirma soniya keyin — yoki yigirma soat keyin, agar agent yer ostidagi bozorda oflayn bo'lgan bo'lsa — xuddi shu buyurtma ofis ekranida paydo bo'ladi, yetkazib berish reysiga yig'iladi, omborni furgonda tark etadi, ekspeditor tomonidan mijozga topshiriladi va mijoz qarz hisobotida qator sifatida paydo bo'ladi. Mijoz to'laganda (naqd agentga, yoki kassada, yoki o'tkazma orqali), qarz qatori kamayadi; to'liq to'langanda, buyurtma tugagan.

Bu sahifa ushbu sayohat uchun kanonik ma'lumotnoma. Saytdagi har qanday boshqa oqim hujjati (onlayn portal, Telegram bot, B2B api4) bu magistraldan **ajraladi** — ularning hammasi oxirida xuddi shu `orders` yozuvlari va xuddi shu `Order::afterSave()` tarqalishini chaqirishni tugatadi. Agar siz faqat bitta modul-aro sahifani o'qisangiz, shuni o'qing.

## Ishtirok etgan modullar

| Modul | Bu oqimdagi vazifasi | Asosiy fayl yo'li |
| --- | --- | --- |
| `api3` (mobil sinx) | Agentning telefonidan buyurtma JSON ni qabul qiladi, `MOBILE_ORDER_ID` bo'yicha deduplikatsiya qiladi, `Order` qatorini yaratadi | `protected/modules/api3/controllers/OrderController.php` |
| `agents` | Qurilma tokeni bo'yicha agent shaxsini hal qiladi; `VAN_SELLING` rejimini (oddiy vs van-sel vs sotuvchi) aniqlaydi | `protected/modules/agents/` |
| `orders` | Ofis tomonidagi holat mashinasi: tahrirlash, holatni o'zgartirish, bekor qilish, rad etish, ekspeditor tasdiqlashi | `protected/modules/orders/controllers/` (Edit, OrderState, Expeditor) |
| `stock` | Ombor qoldiq balansi; buyurtma yaratilganda zaxira yozuvlarini chiqaradi, jo'natishda ayriydi | `protected/modules/stock/` |
| `vs` (van-stok) | Furgonga bog'langan kichik ombor; van-sel agentlari markaziy stok o'rniga van-stokdan to'g'ridan-to'g'ri post qiladi | `protected/modules/vs/` |
| `finans` | `ClientTransaction` qatorlarini yozadi (buyurtma qarzi, to'lov krediti); mijoz hisobotini va agent PnLni ishlab chiqaradi | `protected/modules/finans/` |
| `payment` | Kassir tomoni tasdiqlash navbati; kutilayotgan tender summalarini joylashtirilgan `ClientTransaction` to'lovlariga aylantiradi | `protected/modules/payment/controllers/ApprovalController.php` |
| `sms` / notification | Holat o'tishlarida inout-report Telegram xabarlarini va SMS yuboradi | `protected/modules/sms/`, `Order::notifyInoutReporter()` |

O'zaro havolalar — modul chuqur tahlillari: [orders](/docs/modules/orders), [stock](/docs/modules/stock), [vs](/docs/modules/vs), [finans](/docs/modules/finans), [payment](/docs/modules/payment), [sms](/docs/modules/sms), [agents](/docs/modules/agents). Kontsept sahifalari: [reys hayot tsikli](/docs/concepts/trip-lifecycle), [to'lov hayot tsikli](/docs/concepts/payment-lifecycle), [tashrif hayot tsikli](/docs/concepts/visit-lifecycle). API: [api v3 mobile — order](/docs/api/api-v3-mobile/order).

## Boshidan oxirigacha ketma-ketlik

```mermaid
sequenceDiagram
    autonumber
    actor Agent as Agent
    participant Mobile as Mob. ilova
    participant API3 as api3<br/>OrderController
    participant Orders as orders<br/>holat mashinasi
    participant Stock as stock + vs
    participant Office as Ofis UI
    actor Expeditor as Ekspeditor
    participant Hook as Order::afterSave
    participant Finans as finans<br/>ClientTransaction
    participant Cashier as Kassir
    participant Payment as payment<br/>Approval
    participant Notify as sms / Telegram

    Agent->>Mobile: Mijozga tashrif, buyurtma tuzish, Yuborishni bosish
    Mobile->>Mobile: Mahalliy saqlash, yuborilmagan deb belgilash
    Mobile->>API3: POST /api3/order/post (onlayn bo'lganda)
    API3->>API3: DEVICE_TOKEN bo'yicha agentni hal qilish
    API3->>API3: MOBILE_ORDER_ID bo'yicha SyncLog dedupi
    API3->>Orders: new Order(STATUS=1)
    Orders->>Stock: Zaxiraga / vs-stokni kamaytirish<br/>(agar van-sel)
    Orders->>Hook: afterSave (isNewRecord)
    Hook->>Finans: ClientTransaction::newOrderTransaction<br/>(agar debtNewOrder)
    Hook-->>Mobile: 200 OK + ORDER_ID
    Mobile->>Mobile: Yuborildi deb belgilash, qoralamani tashlash

    Note over Office,Expeditor: Ofis reysga tayinlaydi
    Office->>Orders: Reys tuzish, EXPEDITORni tayinlash
    Orders->>Stock: Tanlash / yuklash (DOB_STATUS picking → picked)
    Expeditor->>Orders: Yetkazildi deb tasdiqlash (STATUS 1/2 → 3)
    Orders->>Hook: afterSave (holat o'zgardi)
    Hook->>Finans: ClientTransaction::orderTransaction<br/>(haqiqiy qarzni joylashtirish)
    Hook->>Notify: notifyInoutReporter (Telegram)
    Hook->>Notify: Mijozga SMS (agar sozlangan bo'lsa)
    Hook->>Orders: Trip::finishIfAllDelivered

    Note over Agent,Cashier: Hisob-kitob (yetkazib berishdan keyin istalgan vaqtda)
    Agent->>Payment: Savdo nuqtasidan yig'ilgan naqd pulni topshirish
    Cashier->>Payment: Approval navbatida tasdiqlash
    Payment->>Finans: ClientTransaction (PAYMENT krediti)
    Finans->>Finans: Order.DEBTni kamaytirish
    Notify->>Agent: Kvitansiya / tasdiq
```

## Bosqichma-bosqich tavsif

### Bosqich 1 — Mobilda buyurtma olish

**Kim ishga tushiradi:** dala agenti, aktiv tashrif ichida.

**Nima sodir bo'ladi:** mobil ilova `Order` obyektini mahalliy ravishda tuzadi — `CLIENT_ID`, `AGENT_ID`, `DATE`, `OrderDetail` qatorlari massivi (mahsulot, narx, miqdor, birlik, ixtiyoriy chegirma, ixtiyoriy bonus), erkin matn izoh. Buyurtma **mijoz tomonidan** `MOBILE_ORDER_ID` (qurilma bo'yicha monoton) ni oladi va har qanday tarmoq chaqirig'idan oldin darhol qurilmaning oflayn qoralama do'koniga yoziladi. Agent bu sinxronlashni kutayotganda boshqa buyurtmalarni tuzishda davom etishi mumkin.

**Holat qayerda yashaydi:** sof qurilmada. Server hali hech narsa bilmaydi. Agar agentning batareyasi sinxronlashdan oldin tugasa, qoralama keyingi ilova ishga tushishidan omon qoladi.

Shuningdek qarang: [qo'llanma — mobilda buyurtma yaratish](/docs/tutorials/create-order-mobile), [tashrif hayot tsikli](/docs/concepts/visit-lifecycle).

### Bosqich 2 — api3 ga chidamli oflayn sinxronlash

**Kim ishga tushiradi:** ulanish bo'lganda mobil ilovaning fon sinxronlashi.

**Nima sodir bo'ladi:** ilova buyurtma JSON ni `api3/order/post` ga `POST` qiladi. `OrderController::actionPost` (`protected/modules/api3/controllers/OrderController.php`) `Order` modeliga tegishidan oldin uchta narsa qiladi:

1. `HTTP_DEVICETOKEN` sarlavhasi bo'yicha **autentifikatsiya qiladi** — `User::userByDeviceToken` → `Agent`.
2. `SyncLog` jadvaliga qarshi `MOBILE_ORDER_ID` bo'yicha **deduplikatsiya qiladi**. Agar qator allaqachon `STATUS = success` bilan mavjud bo'lsa, server hech narsani qayta yaratmasdan oldindan tayinlangan `ORDER_ID` ni qaytaradi — bu qayta urinishlarni xavfsiz qiladi.
3. `STATUS = wait` bilan **SyncLog slotini zaxiraga oladi**. 120 soniyalik oyna ichidagi parallel qayta urinishlar `die()` bilan qisqartiriladi, shunda xuddi shu buyurtma hech qachon ikki marta kiritilmaydi.

Faqat bu himoyalardan keyin kontroller `Order` qatorini yaratadi (`STATUS = 1`, *Yangi*), har bir `OrderDetail` ni kiritish uchun yukni iteratsiya qiladi va `SyncLog` qatorini yangi yaratilgan `ORDER_ID` bilan `STATUS = success` ga yangilaydi.

**Holat qayerda yashaydi:** serverdagi `{{order}}` jadvali, plyus `(DEVICE_TOKEN, MOBILE_ORDER_ID, DAY)` bilan kalitlangan `{{sync_log}}` qatori.

API ma'lumotnomasi: [api v3 mobile — order](/docs/api/api-v3-mobile/order).

### Bosqich 3 — Server tomonidagi qoldiq zaxiralash

**Kim ishga tushiradi:** yangi `Order` kiritilganda avtomatik ravishda yondiriladigan `Order::afterSave()` va `OrderDetail::updateLotDistribution()`.

**Nima sodir bo'ladi:** nima zaxiraga olinishi agentning sotish rejimiga (`Agent.VAN_SELLING`) bog'liq:

- **Oddiy agent (presale):** buyurtma — *keyinroq yetkazib berish va'dasi*. Markaziy qoldiq balansi hali fizik ravishda **ayrilmaydi** — ofis faqat kutilayotgan majburiyatni ko'radi. Lot boshqaruvi (agar yoqilgan bo'lsa) FIFO/yaroqlilik kuzatishi aniq qolishi uchun vaqtinchalik lot taqsimot qatorlarini yozadi.
- **Van-sel / sotuvchi agent:** agent **furgondan** sotmoqda. Buyurtmaning qatorlari darhol o'sha agentning van-stokidan (`{{vs}}`) ayriladi. Agar furgonda yetarli bo'lmasa, `EditOrderController::actionGetDetail` (va api3 ekvivalentlari) dagi tekshiruv qatorni saqlashdan oldin rad etadi.

Xuddi shu `afterSave` huk `OrderReplace::changeStatus` va `BonusOrder::changeStatus` ni chaqiradi, shunda har qanday bog'langan javondan-qaytarish, almashtirish yoki bonus buyurtmasi ota bilan birga yuradi.

**Holat qayerda yashaydi:** `{{stock_log}}` (markaziy stok harakatlari uchun), `{{vs}}` (van-stok balansi uchun), `{{lot_distribution}}` (lot boshqaruvi yoqilganda).

Shuningdek qarang: [stock moduli](/docs/modules/stock), [vs moduli](/docs/modules/vs).

### Bosqich 4 — Ofis ishlovi va reys tayinlash

**Kim ishga tushiradi:** ofis veb UIdagi operator (logistika muvofiqlashtiruvchi).

**Nima sodir bo'ladi:** ofis yangi buyurtmalarni *Buyurtmalar* ro'yxatida (`orders/list`) ko'radi. Har bir buyurtma uchun operator:

1. `EditController::actionIndex` orqali ko'rib chiqadi va ixtiyoriy ravishda tahrirlaydi — qator miqdorlarini o'zgartiradi, chegirma qo'llaydi, narx turini almashtiradi, `STORE_ID` ni almashtiradi.
2. Yetkazib berish sanasi `DATE_LOAD` va ekspeditorni tanlaydi.
3. Buyurtmani Reysga qo'shadi (qarang [reys hayot tsikli](/docs/concepts/trip-lifecycle)) — Reys jo'natilgunga qadar `waiting` da qoladi.
4. Ixtiyoriy ravishda `DOB_STATUS` (`picking` → `picked`) orqali tanlash kichik holatini harakatlantiradi — ombor xodimlari tayyorgarlikni buyurtmaning asosiy `STATUS` idan mustaqil ravishda kuzatish uchun foydalanadilar.

Reys jo'natilganda, buyurtmalar `STATUS = 1` (Yangi) → `STATUS = 2` (Jo'natildi) ga o'tadi. Inventar endi markaziy stokdan fizik ravishda ayriladi.

**Holat qayerda yashaydi:** `{{order}}.STATUS` = 2, `{{order}}.DATE_LOAD` o'rnatildi, `{{trip}}` va `{{trip_orders}}` to'ldirildi, `{{order}}.EXPEDITOR` va `{{order}}.TRIP_NUMBER` legacy mobil so'rovlar uchun aks ettirildi.

Shuningdek qarang: [orders moduli](/docs/modules/orders), [reys hayot tsikli](/docs/concepts/trip-lifecycle).

### Bosqich 5 — Ekspeditor yetkazib berishni tasdiqlash

**Kim ishga tushiradi:** ekspeditor, o'z ilovasida (`api3/expeditor*` yoki api4 haydovchi ilovasi).

**Nima sodir bo'ladi:** ekspeditor mijozga keladi. Mijoz imzolaydi, qisman qabul qiladi yoki rad etadi. Ekspeditor uchta terminal kichik-holatlardan birini o'zgartiradi:

- **To'liq yetkazildi** — `STATUS = 3` (Yetkazildi). Buyurtma o'zgartirilmasdan boradi.
- **Qisman rad etish** — ekspeditor bir yoki bir nechta qator uchun `COUNT` va `SUMMA` ni pasaytiradi, keyin `STATUS = 3` ni o'rnatadi. Asl miqdorlar `OrderHistory` da saqlanadi.
- **To'liq rad etish** — `STATUS = 5` (Bekor qilindi) yoki bu buyurtmaga qarshi qaytarish yaratiladi.

Saqlash `EditController` → `Order::save()` → `Order::afterSave()` orqali o'tadi. Chunki `oldStatus != STATUS` va `STATUS == 3`, `afterSave` shuningdek `Trip::finishIfAllDelivered($ORDER_ID)` ni chaqiradi — reysdagi har bir buyurtma 3 da bo'lgan paytda reys avtomatik tugaydi.

**Holat qayerda yashaydi:** `{{order}}.STATUS` = 3, `{{order}}.DATE_DELIVERED` o'rnatildi, `{{order_history}}` qatori qo'shildi.

### Bosqich 6 — Yetkazib berishda finans yozuvi

**Kim ishga tushiradi:** `Order::afterSave()`, saqlash yangi yozuv bo'lmasa va `Yii::app()->params['finans']` yoqilgan bo'lsa.

**Nima sodir bo'ladi:** huk `Agent.VAN_SELLING` va ikkita server parametridan birini o'qiydi:

- Agar `debtNewOrder` o'rnatilgan bo'lsa va agent `VAN_SELLING` ∈ \{VANSEL, SELLER\}, **yoki** agar `debtNewOrderAgent` global o'rnatilgan bo'lsa — qarz allaqachon kiritishda yozilgan edi (3-bosqich). Yetkazib berish saqlashi finans filialida hech narsa qilmaydi (yoki summalar o'zgargan bo'lsa yangilaydi).
- Aks holda (oddiy presale holati) — `ClientTransaction::orderTransaction($this)` mijoz reestriga yetkazib berilgan summa uchun yangi debet qatorini joylashtiradi.

Huk shuningdek `startFinans` ni hisobga oladi — o'sha kesish sanasidan eskiroq buyurtmalar o'tkazib yuboriladi (tarixiy buyurtmalar ikki marta sanab bo'lmasligi uchun go-live migratsiyalarida ishlatiladi).

**Holat qayerda yashaydi:** debet summasi = `Order.SUMMA - Order.DISCOUNT` bilan `ORDER_ID = X` belgilangan `{{client_transaction}}` qatorlari. `Order.DEBT` qayta hisoblanadi.

Shuningdek qarang: [finans moduli](/docs/modules/finans), [to'lov hayot tsikli](/docs/concepts/payment-lifecycle).

### Bosqich 7 — Xabar tarqatish

**Kim ishga tushiradi:** `Order::afterSave()` → kechiktirilgan `AfterResponse::run(...)` bloki.

**Nima sodir bo'ladi:** javob chaqiruvchiga yuborilgandan keyin (shunda mobil ilova tezkor 200 ni ko'radi), ish vaqti uchta kechiktirilgan ishni bajaradi:

1. **OnlineOrder ko'prigi** — agar asl `Order` portal/Telegram kirishidan kelgan bo'lsa, `OnlineOrderController::onOrderChange` mijozga qaratilgan holatni qayta tortadi va Telegram yangilanishini push qiladi. Qarang [onlayn buyurtma oqimi](/docs/flows/online-order-fulfillment).
2. **InoutReporter** — `Order::notifyInoutReporter()` har bir sozlangan chatga (yetkazib beruvchi hisobot boti, supervayzer kanallari) Telegram xabarini yuboradi. Bo'ronlardan qochish uchun `BULK_STATUS_CHANGE` davomida o'tkazib yuboriladi.
3. **SD integratsiyasi** — agar integratsiya ulangan bo'lsa, `SDIntegration::sendOrder($ORDER_ID)` buyurtmani tashqi kompaniyaga (1C, ERP, hisobchilik) push qiladi.

SMS yuborish (tenant darajasida yoqilganda) SMS moduli orqali `notifyInoutReporter` ga aralashadi — xuddi shu chat-id hal qilish kodi qayta ishlatiladi.

**Holat qayerda yashaydi:** faqat chiquvchi. Yetkazilgan SMSdagi audit qator (`{{sms_log}}`) dan tashqari huk ichida DB yozuvi yo'q.

Shuningdek qarang: [sms moduli](/docs/modules/sms), [integration moduli](/docs/modules/integration).

### Bosqich 8 — Naqd pul yig'ildi, to'lov tasdiqlandi, qarz hisob-kitob qilindi

**Kim ishga tushiradi:** kassir, *Approval* navbatida (`payment/approval`).

**Nima sodir bo'ladi:** naqd pul kompaniyaga bir nechta yo'llar bo'ylab qaytadi:

- **Van-sel agent joyda yig'di** — agent sotuv paytida mobil ilovada to'lovni yozadi; u kassirning *Approval* navbatiga **pending** sifatida tushadi.
- **Mijoz kassada to'ladi** — old stol to'g'ridan-to'g'ri to'lov qatorini yaratadi.
- **Bank o'tkazmasi** — hisobchilik solishtirish vositasi orqali import qiladi; tasdiqlash navbatiga keladi.

`ApprovalController` (`protected/modules/payment/controllers/ApprovalController.php`) kassirga har bir qatorni tasdiqlash yoki rad etish imkonini beradi. Tasdiqlash `ClientTransaction::paymentTransaction()` ni chaqiradi, u finans ga kredit qatorini yozadi, mijozning ochiq balansini qayta hisoblaydi va to'lov belgilangan buyurtmalar uchun `Order.DEBT` ni kamaytiradi (sukut bo'yicha FIFO yoki agar operator aniq buyurtmalarni tanlasa aniq taqsimlash).

Buyurtmaga qarshi kumulyativ kreditlar buyurtmaning `SUMMA` siga yetganda, buyurtma hisob-kitob qilindi deb hisoblanadi — *to'langan* uchun alohida `STATUS` yo'q (buyurtma 3, Yetkazildi da qoladi), ammo `Order.DEBT` 0 va buyurtma ochiq AR ro'yxatlaridan tushib qoladi.

**Holat qayerda yashaydi:** `{{client_transaction}}` kredit qatori, `{{order}}.DEBT` qayta hisoblandi, `{{payment_approval}}` qatori yangilandi.

Shuningdek qarang: [payment moduli](/docs/modules/payment), [to'lov hayot tsikli](/docs/concepts/payment-lifecycle), [qo'llanma — kassir sifatida to'lovni tasdiqlash](/docs/tutorials/approve-payment-as-cashier).

## Holat o'zgarishlari

| Bosqich | Order.STATUS | Stok holati | Finans holati | Payment holati |
| --- | --- | --- | --- | --- |
| 1. Mobilda olindi | n/p (server qatori yo'q) | o'zgarmagan | o'zgarmagan | n/p |
| 2. Serverga sinxronlandi | 1 (Yangi) | presale uchun o'zgarmagan; lot mgmt yoq bo'lsa pending lot qatorlari | `debtNewOrder` bayrog'iga bog'liq — qarang Bosqich 3 | n/p |
| 3a. Van-sel zaxirasi | 1 (Yangi) | vs balansi kamaytirildi | agar `debtNewOrderAgent`/`debtNewOrder` bo'lsa yangi debet qator | agar agent naqd pul yig'gan bo'lsa pending |
| 4. Reysga yuklandi | 2 (Jo'natildi) | markaziy stok kamaytirildi, DOB_STATUS picked | o'zgarmagan (ikki marta post yo'q) | o'zgarmagan |
| 5. Yetkazildi | 3 (Yetkazildi) | stok holati barqaror | debet qator yaratildi (oddiy presale) yoki no-op (van-sel) | o'zgarmagan |
| 6. Naqd tasdiqlandi | 3 (Yetkazildi) | o'zgarmagan | kredit qator yaratildi, Order.DEBT kamaytirildi | qator tasdiqlandi |
| 7. To'liq to'landi | 3 (Yetkazildi) | o'zgarmagan | Order.DEBT = 0 | hech narsa pending emas |
| Oqim o'rtasida bekor qilindi | 5 (Bekor qilindi) | stok qaytarildi, zaxira chiqarildi | teskari yozuvlar joylashtirildi | oldindan to'langan bo'lmasa hech narsa (qaytarish yo'li) |
| Qisman rad etish | 3 (Yetkazildi, kamaytirilgan summalar) | rad etilgan qatorlar uchun stok qaytarildi | debet faqat kamaytirilgan summaga teng | 6-bosqich kabi |

## Muvaffaqiyatsizlik rejimlari va tiklash

**Mobil serverga yeta olmaydi (tarmoq yo'q).** Buyurtma qurilma qoralama do'konida qoladi. Sinxronlash sikli har bir ulanish o'zgarishida qayta urinadi. Ma'lumotlar yo'qolmaydi, chunki `MOBILE_ORDER_ID` mahalliy-monoton va server uni dedup qiladi — agent ertaga 14:00 da sinxronlashishi mumkin va buyurtma bir marta keladi.

**Sinxronlash tarmoq qatlamida muvaffaqiyatli, ammo server `Order::save` muvaffaqiyatsiz.** `SyncLog` qatori `STATUS = wait` da 120 soniyadan uzoq qoladi, keyin keyingi qayta urinishda axlat yig'iladi. Qayta urinish yangi wait qatorini yaratadi, yana kiritishga harakat qiladi. Agar asosiy tekshirish xatosi doimiy bo'lsa (masalan, narx turi olib tashlangan), agent ilovaning *yuborilmagan* lotogida muvaffaqiyatsizlikni ko'radi va qoralamani tahrirlaydi yoki o'chiradi.

**Ofis ishlovida stok-yo'q.** Operator yoki buyurtmani bo'ladi (stokda bo'lganini yetkazib beradi, qolganini yangi buyurtma sifatida qoldiradi) yoki buyurtmani ushlab turadi. Stok holati turgan joyda qoladi — Reys buyurtmani olib chiqmaguncha hech qanday virtual ayrilish sodir bo'lmaydi.

**Van-sel vaqtida stok-yo'q.** `EditOrderController::actionGetDetail` har qator uchun `left = $available` ni qaytaradi; mobil ilova saqlashni bloklaydi. Agent qatorni tushirishi yoki davom etishdan oldin vs-almashinuvda furgonni qayta to'ldirishi kerak.

**Ekspeditor mijozga yeta olmaydi.** Buyurtma kun davomida `STATUS = 2` (Jo'natildi) da qoladi, keyingi kun qayta-reysga tayinlanadi yoki operator tomonidan bekor qilinadi. Omborni tark etgan stok yuk mashinasida to'xtatiladi — keyingi reys uni yopadi.

**Qisman rad etish.** Ekspeditor 3 ga o'tkazishdan oldin qator miqdorlarini kamaytiradi. `OrderHistory` asl summalarni yozadi; `Order::afterSave` finans ni kamaytirilgan summaga qarshi joylashtiradi; rad etilgan inventar yoki omborga qaytadi (qaytarish / shimollovga aylanadi) yoki keyingi to'xtash uchun furgonda qoladi.

**Xabarni yuborish muvaffaqiyatsizligi.** `notifyInoutReporter` xatolari ushlanadi va `ErrorReporter::sendMessage` orqali xabar qilinadi — ular hech qachon buyurtma saqlashni bloklamaydi (u `AfterResponse::run` ishga tushishidan oldin allaqachon qabul qilingan). SMS qayta urinishlari sms modulining o'z navbati tomonidan boshqariladi.

**Kassir noto'g'ri summani tasdiqladi.** Tasdiqlash navbati tasdiqlashdan oldin tahrirlashni qo'llab-quvvatlaydi; agar allaqachon joylashtirilgan bo'lsa, operator teskari `ClientTransaction` ni yaratadi va to'g'ri summani qayta joylashtiradi. Asl yozuv audit uchun finans da qoladi.

**To'lov shlyuzi vaqti tugadi (onlayn yo'l).** Bu magistral faqat naqd pul bilan ishlaydi; shlyuz vaqti tugashlari uchun qarang [onlayn buyurtmani bajarish](/docs/flows/online-order-fulfillment).

**Qaytarish.** Bekor qilinishi kerak bo'lgan yetkazib berilgan buyurtma (mijoz shikoyati, nuqsonli mahsulot) yoki asl `ORDER_ID` ga bog'langan javondan-qaytarish (`TYPE = 2`) yoki *bekor qilish* (`STATUS = 5`) ga aylanadi. Har qanday yo'l finans ga teskari yozuvlarni joylashtiradi va agar pul allaqachon oqib o'tgan bo'lsa, to'lov tomonidagi qaytarish qatorini navbatga qo'yadi. Aniq semantika uchun qarang [brak vs qaytarish holatlari](/docs/concepts/defect-vs-reject).

## Shuningdek qarang

- Modullar: [orders](/docs/modules/orders), [stock](/docs/modules/stock), [vs](/docs/modules/vs), [finans](/docs/modules/finans), [payment](/docs/modules/payment), [sms](/docs/modules/sms), [agents](/docs/modules/agents), [integration](/docs/modules/integration)
- Kontseptlar: [reys hayot tsikli](/docs/concepts/trip-lifecycle), [to'lov hayot tsikli](/docs/concepts/payment-lifecycle), [tashrif hayot tsikli](/docs/concepts/visit-lifecycle), [brak vs qaytarish](/docs/concepts/defect-vs-reject), [bonus vs chegirma](/docs/concepts/bonus-vs-discount), [davrni yopish](/docs/concepts/period-close)
- API: [api v3 mobile — order](/docs/api/api-v3-mobile/order)
- Qo'llanmalar: [mobilda buyurtma yaratish](/docs/tutorials/create-order-mobile), [vebda buyurtma yaratish](/docs/tutorials/create-order-web), [kassir sifatida to'lovni tasdiqlash](/docs/tutorials/approve-payment-as-cashier), [to'lovni ro'yxatga olish](/docs/tutorials/register-payment)
- Bog'liq oqim: [onlayn buyurtmani bajarish](/docs/flows/online-order-fulfillment)
