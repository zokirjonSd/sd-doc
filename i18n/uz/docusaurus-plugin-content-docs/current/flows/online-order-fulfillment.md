---
sidebar_position: 2
title: Onlayn buyurtmani bajarish (portal / Telegram boti)
audience: All
summary: B2B portal va Telegram-bot buyurtmalari, katalogni ko'rishdan ixtiyoriy onlayn oldindan to'lovgacha va yetkazib berishgacha. onlineOrder, pay (Payme/Click/Apelsin webhooklari), api4 (B2B API), orders, vs, finans, integration (Telegram) va notification ni kesib o'tadi.
topics: [flow, onlineOrder, pay, gateway, integration, telegram, api4, orders, finans, payment]
---

# Onlayn buyurtmani bajarish (portal / Telegram boti)

> **TL;DR** — Mijoz **onlayn portal**ga kiradi yoki **Telegram WebApp boti**ni ochadi, katalogni ko'radi, savatchani tuzadi va yuboradi. Ixtiyoriy ravishda **Payme**, **Click** yoki **Apelsin** orqali oldindan to'laydi. Har bir to'lov shlyuzi `protected/modules/pay/controllers/` dagi webhookga tushadi, u imzoni tekshiradi, tranzaksiya idsi bo'yicha idempotentlikni qo'llaydi va buyurtmani kreditlaydi. Buyurtma oddiy `Order` qatoriga aks ettiriladi, mobil buyurtma kabi yetkazib berish oqimiga qo'shiladi va Telegram boti mijozga holat yangilanishlarini stream qiladi. Magistral yetkazib berish, finans va to'lov bosqichlari kanonik [order end-to-end](/docs/flows/order-end-to-end) oqimini qayta ishlatadi — bu sahifa faqat **onlayn-ga xos** segmentlarni qamrab oladi.

## Maqsadi

Chakana mijoz (supermarket xaridori, dorixona xaridi menejeri, HoReCa xaridi xodimi) savdo agentining keyingi tashrifini kutishni xohlamaydi. U brauzer xatcho'pini yoki Telegram botini ochadi, telefon raqami bilan kiradi, agentlar ko'radigan xuddi shu katalogni ko'radi va o'zi buyurtma joylashtiradi. Buyurtma o'zbek to'lov shlyuzi orqali oldindan to'lanishi yoki yetkazib berishda to'lov uchun belgilanishi mumkin. Ikkala holda ham u har qanday agent qo'ygan buyurtma kabi xuddi shu ofisdagi *Buyurtmalar* ro'yxatiga tushadi, yetkazib berish reysiga qo'shiladi va xuddi shu ekspeditor tomonidan bajariladi.

Bu oqim uch sababga ko'ra mavjud: u agentning qo'ng'iroq/tashrif xarajatini kamaytiradi, mijozlarga ish vaqtidan tashqari buyurtma berish imkonini beradi va distribyutorga marketpleys ilovalari bilan raqobatlashadigan B2B portal beradi. Telegram WebApp varianti mijoz bazasi brauzerlardan ko'ra Telegram ichida yashaydigan bozorlarda ustun.

## Ishtirok etgan modullar

| Modul | Bu oqimdagi vazifasi | Asosiy fayl yo'li |
| --- | --- | --- |
| `onlineOrder` | Portal frontendi; katalog, savatcha, chekaut, buyurtma tarixi, Telegram bot ko'prigi | `protected/modules/onlineOrder/controllers/` |
| `api4` | Portal frontendi va bot ikkalasi ham ishlatadigan B2B API — katalogni o'qish, buyurtma yuborish, holatni so'rash | `protected/modules/api4/controllers/` |
| `pay` | Shlyuz-bo'yicha webhook kontrollerlari (Payme, Click, Apelsin) imzo tekshiruvi va idempotentlik bilan | `protected/modules/pay/controllers/` va `protected/modules/pay/components/` |
| `api4/OnlinePaymentController` | Payme-Go, OptimaQR, OdEngi, Kaspi uchun agregator endpointi — bot WebApp tomonidan ishlatiladi | `protected/modules/api4/controllers/OnlinePaymentController.php` |
| `orders` | To'lov tasdiqlangandan keyin (yoki COD tanlangandan keyin) aks ettirilgan `Order` qatorini oladi; oflayn buyurtmalar bilan bir xil holat mashinasi | `protected/modules/orders/` |
| `stock` / `vs` | Savatcha tuzish vaqtida mavjudlikni tekshiradi va buyurtma tasdiqlanganda zaxiraga oladi | `protected/modules/stock/`, `protected/modules/vs/` |
| `finans` | Yetkazib berishda buyurtma debetini joylashtiradi (oflayn bilan bir xil yo'l) va webhookda shlyuz kreditini joylashtiradi | `protected/modules/finans/` |
| `integration` (Telegram) | Bot ishchisi; webapp qayta chaqiriqlarini qabul qiladi, holat push xabarlarini yuboradi | `protected/modules/integration/` va `onlineOrder/controllers/Telegram*` |
| `payment` | Naqd pul ishtirok etganda (COD yoki qisman naqd) kassir tomoni tasdiqlash navbati | `protected/modules/payment/controllers/ApprovalController.php` |
| `sms` / notification | Buyurtma qabul qilingan, jo'natilgan, yetkazilganda tasdiqlovchi SMS / Telegram xabari | `protected/modules/sms/`, `Order::notifyInoutReporter()` |

O'zaro havolalar — modullar: [onlineOrder](/docs/modules/onlineOrder), [pay](/docs/modules/pay), [integration](/docs/modules/integration). API: [api v4 — online-payment](/docs/api/api-v4-online/online-payment). Magistral oqim: [order end-to-end](/docs/flows/order-end-to-end).

## Boshidan oxirigacha ketma-ketlik

```mermaid
sequenceDiagram
    autonumber
    actor Client as Mijoz
    participant Web as Portal / Telegram WebApp
    participant API4 as api4<br/>Catalog + Order
    participant Online as onlineOrder<br/>OrderController
    participant Gateway as Shlyuz<br/>Payme / Click / Apelsin
    participant Pay as pay<br/>webhook
    participant Orders as orders<br/>Order::save
    participant Hook as Order::afterSave
    participant Stock as stock + vs
    participant Finans as finans<br/>ClientTransaction
    participant Bot as Telegram bot<br/>(integration)
    participant Office as Ofis UI
    actor Expeditor as Ekspeditor

    Client->>Web: Kirish (telefon + OTP / Telegram auth)
    Web->>API4: GET katalog, narxlar, qoldiq
    Client->>Web: Savatcha tuzish, yetkazib berish slotini tanlash
    Web->>API4: POST /api4/order (intent=draft)
    API4->>Online: OnlineOrder yaratish (STATUS pending)

    alt Shlyuz orqali oldindan to'lov
        Web->>Gateway: Yo'naltirish / hisobni ochish
        Client->>Gateway: Karta kiritish / QR skanerlash / to'lash
        Gateway-->>Pay: Webhook (CheckPerform / Create / Perform)
        Pay->>Pay: Imzoni tekshirish, tx_id bo'yicha dedup
        Pay->>Online: OnlineOrderni to'langan deb belgilash
        Pay->>Finans: Shlyuz tomonidan to'lovni kredit qilish
    else Yetkazib berishda to'lov
        Online->>Online: COD deb belgilash; shlyuz aylanishi yo'q
    end

    Online->>Orders: Order qatorini yaratish (STATUS=1, SOURCE=online)
    Orders->>Stock: Qatorlarni zaxiraga olish
    Orders->>Hook: afterSave (yangi)
    Hook->>Bot: Mijozga "buyurtma qabul qilindi" push
    Hook->>Online: onOrderChange (holatni qayta tortish)

    Note over Office,Expeditor: Bu yerdan keyin xuddi shu magistral oqim
    Office->>Orders: Reys, ekspeditor tayinlash
    Expeditor->>Orders: Yetkazib berish (STATUS 1/2 → 3)
    Orders->>Hook: afterSave (holat o'zgarishi)
    Hook->>Finans: Yetkazib berishda debet
    Hook->>Bot: Mijozga "yetkazildi" push
    Hook->>Online: onOrderChange

    alt Qaytarish / bekor qilish
        Office->>Online: Bekor qilish + qaytarish bayrog'i
        Online->>Pay: Qaytarishni boshlash (shlyuz API)
        Pay->>Gateway: Qaytarish chaqirig'i
        Gateway-->>Pay: Webhook (qaytarish tasdiqlandi)
        Pay->>Finans: Teskari yozuvlar
    end
```

## Bosqichma-bosqich tavsif

### Bosqich 1 — Mijoz kirishi va katalogni ko'rib chiqish

**Kim ishga tushiradi:** mijoz, veb-brauzerda, Telegram WebAppda (suhbat ichidagi tugma) yoki to'g'ridan-to'g'ri bot buyruqlari orqali.

**Nima sodir bo'ladi:** portal mobil agent ilovasi bilan bir xil backenddan foydalanadi — `api4` katalog, narxlar, joriy qoldiq, must-buy qoidalari, tavsiya etilgan sotuvlar va har mijoz uchun narx turini bekor qilishni ochiq qiladi. Auth telefon raqami OTP bo'yicha (`api4/login`) yoki Telegram yo'lida bot ishchisi `BOT_TOKEN` ga qarshi tekshiradigan Telegram `initData` imzolangan yuk orqali. Muvaffaqiyatli auth `{{client}}` qatorini hal qiladi va sessiya tokenini keshlaydi.

Mijoz faqat o'zining narx turini, o'zining kredit chegarasini (agar qo'llanilsa) va distribyutori onlayn ko'rinadigan deb belgilagan mahsulotlarning ichki to'plamini (`Product.SHOW_ONLINE` yoki shunga o'xshash bayroq) ko'radi.

**Holat qayerda yashaydi:** mijoz xotirasida sessiya tokeni; hali buyurtma qatori yo'q.

Shuningdek qarang: [onlineOrder moduli](/docs/modules/onlineOrder), [qo'llanma — onlayn portalni sozlash](/docs/tutorials/set-up-online-portal).

### Bosqich 2 — Savatcha tuzish va qoralama yuborish

**Kim ishga tushiradi:** mijoz, *Savatchaga qo'shish* / *Chekaut* ni bosish bilan.

**Nima sodir bo'ladi:** mijoz elementlar qo'shadi, miqdorlarni tanlaydi, ixtiyoriy ravishda promo kodni qo'llaydi, yetkazib berish slotini tanlaydi. Yuborganida mijoz `STATUS = pending` (yoki shunga o'xshash qoralama holati) bilan `OnlineOrder` qatorini oladi — bu **portal tomonidagi** yozuv. Bu hali oflayn `Order` qatori bilan **bir xil emas**. Bu ajratish portalga yarim to'langan niyatlar bilan operatsion `orders` ro'yxatlarini ifloslantirmasdan shlyuz aylanishi orqali savatchani ushlab turishga imkon beradi.

`onlineOrder/OrderController::actionUpdate` va mos keladigan api4 endpointi savatcha matematikasini tekshiradi, qoldiq mavjudligini qayta tekshiradi va `OnlineOrder` qatorini saqlashdan oldin narx turi / chegirma qoidalarini qo'llaydi.

**Holat qayerda yashaydi:** `CONTACT_ID`, qatorlar massivi, jami, to'lov usuli tanlovi, ixtiyoriy shlyuz-tx joy egasi bilan `{{online_order}}` qatori.

### Bosqich 3 — Shlyuz orqali onlayn oldindan to'lov (ixtiyoriy filial)

**Kim ishga tushiradi:** mijoz *Onlayn to'lash* va aniq shlyuzni tanlaydi.

**Nima sodir bo'ladi:** portal tanlangan provayderga yo'naltiradi (yoki WebApp ichida hisob ochadi):

- **Payme** — `m=<merchant_id>` va `ac.order_id=<online_order_id>` bilan hisob URLi. Payme JSON-RPC merchant API keyin `CheckPerformTransaction`, `CreateTransaction`, `PerformTransaction`, `CancelTransaction`, `CheckTransaction`, `GetStatement` metodlari bilan `pay/payme/index` ga qaytib chaqiradi. `PaymeHelper::run()` har bir metodni yuboradi, **Basic-Auth merchant tokenini tekshiradi**, mos keladigan `OnlineOrder` ni `order_id` bo'yicha qidiradi, noma'lum / noto'g'ri-summa buyurtmalar uchun so'rovlarni rad etadi va `tx_id` bo'yicha idempotent.
- **Click** — Click Pass / Click Up oqimi. Webhook `pay/click/index` ga tushadi. Imzo `(click_trans_id, service_id, secret_key, merchant_trans_id, amount, action, sign_time)` ning MD5si — `ClickHelper` qayta hisoblaydi va solishtiradi.
- **Apelsin** — `ApelsinHelper` bilan `pay/apelsin/index`. JSON tanasi ustida HMAC ni tekshiradi.

Har bir yordamchi qayta ishlashdan oldin **shlyuz-tomonidagi log** (`Distr::saveFile`) ni yozadi, shunda nizoli qayta chaqiriqni oflayn qayta o'ynash mumkin. Muvaffaqiyatli `PerformTransaction` (yoki ekvivalent) da yordamchi:

1. `OnlineOrder.PAID` bayrog'ini belgilaydi / `GATEWAY_TX_ID` ni o'rnatadi.
2. Shlyuz bilan belgilangan finans ga kredit qatorini joylashtiradi (`SOURCE = payme|click|apelsin` bilan `ClientTransaction`).
3. Buyurtmani materializatsiya qilish bosqichini ishga tushiradi (Bosqich 4).

**api4-agregator** yo'li (`api4/online-payment/payme-pay`, `api4/online-payment/optima-qr` va boshqalar) Telegram WebApp tomonidan ishlatiladi — u to'lov niyatini yaratishni bir nechta shlyuzlar bo'ylab bitta API yuzasi orqasida birlashtiradi. Webhook tomoni hali ham har-shlyuz moduliga boradi.

**Holat qayerda yashaydi:** `{{online_order}}.PAID = 1`, `{{online_order}}.GATEWAY_TX_ID` o'rnatildi, oldindan to'lov uchun `{{client_transaction}}` kredit qatori.

API ma'lumotnomasi: [api v4 — online-payment](/docs/api/api-v4-online/online-payment).

### Bosqich 4 — Haqiqiy buyurtma sifatida materializatsiya

**Kim ishga tushiradi:** yoki muvaffaqiyatli shlyuz webhooki (oldindan to'langan yo'l) yoki darhol tasdiqlash bosqichi (COD yo'li).

**Nima sodir bo'ladi:** `onlineOrder` `ORDER_ID` join ustuni orqali `OnlineOrder` ga bog'langan yangi `Order` qatorini yaratadi. `Order` `STATUS = 1` (Yangi) bilan `SOURCE = online` bilan (shunda hisobotlar portal-kelib chiqishini agent-kelib chiqishidan ajrata oladi) tug'iladi. `OnlineOrder.ORDER_ID` qaytib to'ldiriladi.

Bu daqiqadan boshlab buyurtma har qanday agent tomonidan olingan buyurtma bilan **bir xil**:

- `Order::afterSave()` ishga tushadi (yangi-yozuv filiali): qoldiqlar zaxiraga olinadi (yoki van-oqim onlayn buyurtmalar uchun vs-ayriladi, bu kam, ammo qo'llab-quvvatlanadi), agar `debtNewOrder` yoqilgan bo'lsa finans debeti yaratiladi, `OrderHistory` qatorlari qo'shiladi.
- Kechiktirilgan `AfterResponse::run` bloki `OnlineOrderController::onOrderChange` ni ishga tushiradi, shunda portal/bot yangi holatni ko'radi, `notifyInoutReporter` ni ishga tushiradi, shunda supervayzer kanallari ko'radi va ERP uchun SD-integratsiyaga push qiladi.

**Holat qayerda yashaydi:** `SOURCE = online` bilan `{{order}}` qatori, asl `{{online_order}}` qatoriga bog'langan, plyus odatiy `{{order_detail}}` qatorlari va `{{order_history}}` audit qatori.

Shuningdek qarang: [order end-to-end](/docs/flows/order-end-to-end) — magistral oqimning 2 va 3 bosqichlari.

### Bosqich 5 — Ofisda tayinlash, jo'natish, yetkazib berish

**Kim ishga tushiradi:** operator (magistral oqim bilan bir xil), keyin ekspeditor.

**Nima sodir bo'ladi:** [order end-to-end](/docs/flows/order-end-to-end) oqimining 4 va 5 bosqichlari bilan bir xil. Operator buyurtmani reysga joylashtiradi, reys jo'natiladi, ekspeditor yetkazib beradi, `STATUS` 1 → 2 → 3 ga o'tadi, `Order::afterSave()` 2 → 3 o'tishida finans ni yangilaydi.

Yagona onlayn-ga xos xatti-harakat `Order::afterSave()` ning `AfterResponse::run` blokida — `$onlineOrder` null emasligini aniqlaganda, u `OnlineOrderController::onOrderChange($onlineOrder)` ni chaqiradi, u:

1. Mijozga qaratilgan holat kartasini qayta tortadi.
2. Bot ishchisi orqali Telegram yangilanishini push qiladi (*Sizning buyurtmangiz yo'lda*, *Sizning buyurtmangiz yetkazib berildi*).
3. Buyurtma yakunlangan bo'lsa, `OnlineOrder::loyaltyBonus()` orqali sodiqlik bonus ballarini beradi.

**Holat qayerda yashaydi:** `{{order}}.STATUS = 3`, `{{order}}.DATE_DELIVERED` o'rnatildi, `{{order_history}}` yangilandi; `{{online_order}}` ko'zgu `BONUS` ustunlari to'ldirildi.

### Bosqich 6 — Hisob-kitob (aralash oldindan to'lov / naqd / kredit)

**Kim ishga tushiradi:** chekautda tanlangan to'lov rejimiga bog'liq.

**Nima sodir bo'ladi:**

- **To'liq onlayn oldindan to'langan.** 3-bosqich allaqachon finans ni kreditlagan. Yetkazib berishda buyurtma debeti (5-bosqich) aniq oldingi kreditni bekor qiladi; `Order.DEBT` 0 ga tushadi. Kassir harakati kerak emas.
- **Yetkazib berishda naqd pul.** Ekspeditor eshik oldida naqd pul yig'adi. Ekspeditor ilovasi to'lov qatorini yozadi (agent yig'gan to'lov bilan bir xil tasdiqlash oqimi), bu kassirning *Tasdiqlash* navbatiga tushadi. Kassir tasdiqlaydi; finans kreditni oladi; `Order.DEBT` kamayadi.
- **B2B krediti (yetkazib berishda to'lov yo'q).** Buyurtma ochiq AR debeti sifatida ketadi. Mijoz uni keyingi sessiyada yopadi — yo onlayn to'lov (keyin yana shlyuz yo'lini oladi), yo tasdiqlash navbatiga import qilingan bank o'tkazmasi, yo kassaga naqd tashrif orqali.
- **Qisman oldindan to'lov.** Qolgan balans yuqoridagi uchtadan biri kabi xatti-harakat qiladi.

**Holat qayerda yashaydi:** `{{client_transaction}}` debet va kreditlari, `{{order}}.DEBT` qayta hisoblandi.

Shuningdek qarang: [to'lov hayot tsikli](/docs/concepts/payment-lifecycle), [order end-to-end — 8-bosqich](/docs/flows/order-end-to-end).

### Bosqich 7 — Telegram bot holatini push qilish

**Kim ishga tushiradi:** `Order::afterSave()` → `AfterResponse::run` bloki, onlayn-manbali buyurtmaning har bir holat o'zgarishida.

**Nima sodir bo'ladi:** integratsiya modulining bot ishchisi Telegramga doimiy ulanishni saqlaydi. `onOrderChange` buyurtma xulosasi va yangi holatdan mahalliylashtirilgan holat xabarini (o'zbek/rus) formatlaydi, bog'langan `{{contact}}` qatorining `CHAT_ID` ni qidiradi va xabarni yuboradi. Bot kiruvchilarni ham boshqaradi: mijoz tezkor buyruq bilan javob berganda (*track*, *cancel*, *repeat*), bot ishchisi `onlineOrder/Telegram*` ishlovchilariga marshrut qiladi, ular joriy buyurtmani o'qiydi va yoki ichki javob beradi yoki WebAppni to'g'ri ekranda ochadi.

Webapp-bot varianti (`WebappBotController`, `onlineOrder/controllers/WebAppController`) Telegram WebApp panelida xuddi shu katalogni ochiq qiladi — bir xil backend, alohida frontend yo'q.

**Holat qayerda yashaydi:** faqat chiquvchi; kiruvchi tomoni `{{online_order}}` qatorini o'zgartirishi mumkin (masalan, bekor qilish).

Shuningdek qarang: [integration moduli](/docs/modules/integration).

## Holat o'zgarishlari

| Bosqich | Order.STATUS | OnlineOrder holati | Shlyuz holati | Finans holati |
| --- | --- | --- | --- | --- |
| 1. Kirish / ko'rib chiqish | n/p | n/p | n/p | o'zgarmagan |
| 2. Savatcha yuborish (qoralama) | n/p | pending | n/p | o'zgarmagan |
| 3a. Shlyuz boshlandi | n/p | pending | tx yaratildi | o'zgarmagan |
| 3b. Shlyuz muvaffaqiyatli | n/p | paid | tx perform-confirmed | kredit joylashtirildi (oldindan to'lov) |
| 3c. Shlyuz muvaffaqiyatsiz | n/p | pending yoki cancelled | tx bekor qilindi | o'zgarmagan |
| 4. Materializatsiya qilindi | 1 (Yangi) | paid yoki COD | tx settled (agar bor bo'lsa) | o'zgarmagan yoki debet joylashtirildi (agar `debtNewOrder`) |
| 5a. Yuklandi | 2 (Jo'natildi) | paid yoki COD | settled | o'zgarmagan |
| 5b. Yetkazildi | 3 (Yetkazildi) | paid yoki COD | settled | debet joylashtirildi (yetkazib berish), 3-bosqich krediti bilan tenglashtirildi |
| 6a. COD naqd tasdiqlandi | 3 (Yetkazildi) | settled | n/p | kredit joylashtirildi, Order.DEBT kamaytirildi |
| 6b. Qaytarish | 5 (Bekor qilindi) yoki qisman | qaytarish kutilmoqda keyin qaytarildi | qaytarish chaqirig'i tasdiqlandi | teskari yozuvlar |

## Muvaffaqiyatsizlik rejimlari va tiklash

**Shlyuz imzosi muvaffaqiyatsiz.** Webhook ishlovchisi shlyuz tomonidan belgilangan xato kodini qaytaradi (Payme: `-32504`, Click: xato `-1`). Shlyuz o'z jadvali bo'yicha qayta uradi. DB yozuvi sodir bo'lmaydi, buyurtma materializatsiya qilinmaydi — mijozning banki *tranzaksiya kutilmoqda* ni ko'rsatadi va yoki avtomatik bekor qiladi yoki operator qo'lda hal qiladi.

**Shlyuz muvaffaqiyatli, ammo bizning webhook ishlovchimiz o'rtada qulab tushadi.** `GATEWAY_TX_ID` bo'yicha idempotentlik keyingi qayta urinishni xavfsiz qiladi — yordamchi mavjud `OnlineOrder.GATEWAY_TX_ID` ni ko'radi va yoki materializatsiya bosqichini o'tkazib yuboradi yoki tugatadi. `Distr::saveFile` logi kerak bo'lsa qayta o'ynash uchun xom yukni saqlaydi.

**Shlyuz vaqti tugashi (tarmoq).** Portal *To'lov kutilmoqda* ni ko'rsatadi va haqiqatni bilish uchun `CheckTransaction` (Payme) yoki Click/Apelsindagi ekvivalentni so'raydi. Agar shlyuz pulni qabul qilgan, lekin webhook 5 daqiqada yondirmagan bo'lsa, operator bek-ofisdan materializatsiya bosqichini qo'lda ishga tushirishi mumkin — xuddi shu idempotentlik himoyalari qo'llaniladi.

**Mijoz chekaut o'rtasida bekor qiladi (brauzer shlyuzdan oldin yopilgan).** `OnlineOrder` qatori `pending` da cheksiz turadi; sweeper-job N soatdan eski qatorlarni avtomatik bekor qiladi (har tenant uchun sozlanadigan). Bu bosqichda qoldiq zaxiraga olinmagan, shuning uchun hech narsa oqib chiqmaydi.

**Savatcha tuzish va tasdiqlash o'rtasida qoldiq tugashi.** 2-bosqich mavjudlikni qayta tekshiradi; agar qator endi qondirilmaydi bo'lsa, portal har-qator `left = $available` ogohlantirishini ko'rsatadi va mijozdan moslashtirishni so'raydi. Agar 4-bosqich materializatsiyasida aniqlansa, buyurtma `pending` da ushlab turiladi va operator uni bo'ladi yoki qisman bajariladi.

**Oldindan to'langan buyurtma operator tomonidan jo'natishdan oldin bekor qilingan.** Operator asosiy `Order` ni bekor qilingan deb belgilaydi (`STATUS = 5`). `onlineOrder` keyingi jarayoni shlyuz yordamchisi orqali qaytarishni ishga tushiradi (`PaymeHelper::cancelTransaction` / Click `cancel` / Apelsin refund). Muvaffaqiyatda finans teskari yozuvlarni joylashtiradi; muvaffaqiyatsizlikda qator *refund pending* da qoladi va hisobchilik qo'lda kuzatadi.

**Telegram push muvaffaqiyatsizligi.** Bot ishchisi eksponensial backoff bilan qayta uradi; xabar N urinishdan keyin tashlanadi va `ErrorReporter::sendMessage` orqali xabar qilinadi. Buyurtmaning o'zi ta'sirlanmagan — holat DB yozuvi allaqachon sodir bo'lgan.

**Shlyuz qayta chaqirig'ining dublikati (shlyuz xatoli).** Barcha uchta yordamchi `tx_id` bo'yicha himoya qiladi — `PerformTransaction` dublikati finans ni qayta kreditlamasdan asl kvitansiyani qaytaradi. Dedup mijoz-tranzaksiya jadvalida `(SOURCE, GATEWAY_TX_ID)` da noyob indeks orqali majburlanadi.

**B2B kredit chegarasi oshib ketdi.** Savatcha tuzish tekshiruvi prognozlangan ochiq balans mijozning `CREDIT_LIMIT` dan oshsa (agar tenant sozlamasi bilan onlayn buyurtmalar uchun qo'llanilsa) yuborishni bloklaydi. Mijoz ichki xatoni ko'radi va savatchani kamaytirishi yoki oldindan to'lashi kerak.

**Shlyuz faqat o'sha kunda teskari aylantirishni qo'llab-quvvatlasa qaytarish.** Agar bekor qilish oynasi o'tib ketgan bo'lsa, operator finans ga qo'lda *refund-to-bank-wire* qatorini yozadi va qaytarishni oflayn ishlaydi; shlyuz tomonidagi tx settled bo'lib qoladi, mijoz tomonidagi balans qo'lda kredit orqali tenglashtiriladi.

## Shuningdek qarang

- Modullar: [onlineOrder](/docs/modules/onlineOrder), [pay](/docs/modules/pay), [integration](/docs/modules/integration), [orders](/docs/modules/orders), [stock](/docs/modules/stock), [vs](/docs/modules/vs), [finans](/docs/modules/finans), [payment](/docs/modules/payment), [sms](/docs/modules/sms)
- API: [api v4 — online-payment](/docs/api/api-v4-online/online-payment)
- Kontseptlar: [to'lov hayot tsikli](/docs/concepts/payment-lifecycle), [reys hayot tsikli](/docs/concepts/trip-lifecycle), [bonus vs chegirma](/docs/concepts/bonus-vs-discount)
- Qo'llanmalar: [onlayn portalni sozlash](/docs/tutorials/set-up-online-portal), [kassir sifatida to'lovni tasdiqlash](/docs/tutorials/approve-payment-as-cashier), [to'lovni ro'yxatga olish](/docs/tutorials/register-payment)
- Magistral oqim: [order end-to-end](/docs/flows/order-end-to-end)
