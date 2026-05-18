---
sidebar_position: 5
title: Mobil sinxronlash nizolarini hal qilish
audience: ops, dev, support
summary: Bir xil mijoz, buyurtma yoki qoldiq holati ikkala tomonda o'zgargan bo'lsa, SalesDoctor mobil ilovasi oflayn ishni server bilan qanday solishtiradi.
topics: [sync, api3, orders, clients, stock, audit, conflict-resolution]
---

## Maqsadi

SalesDoctor mobil qurilmasida dala agenti muntazam ravishda oflayn ishlaydi. Tashriflar
yoziladi, buyurtmalar tuziladi, suratlar olinadi va mijoz tahrirlari mahalliy
ravishda navbatga qo'yiladi. Telefon ulanishni qayta tiklaganda, agentning navbati
`api3` HTTP endpointlari orqali serverga yuboriladi. Navbat yuborilgunga qadar
xuddi shu obyektlar server tomonida harakatlanishi mumkin: ofis foydalanuvchisi
xuddi shu mijozni tahrirlagan bo'lishi mumkin, boshqa agent allaqachon o'sha qoldiqdan
jo'natgan bo'lishi mumkin, yoki xuddi shu mobil tomonidan yaratilgan buyurtma IDsi
allaqachon mavjud bo'lishi mumkin, chunki oldingi qayta urinish allaqachon yetib kelgan.

Ushbu oqim sinxronlash qatlami ushbu to'qnashuvlarni qanday aniqlashini,
har bir obyekt uchun qaysi tomon g'alaba qozonishini, idempotentlik yozuvi qayerda yashashini
va avtomatik hal qilish biznes xohlagan narsa bo'lmasa, operator yoki qo'llab-quvvatlash
muhandisi nima qila olishini hujjatlashtiradi.

## Ishtirok etgan loyihalar va modullar

| Loyiha / Modul | Bu oqimdagi roli | Asosiy fayl yo'li |
| --- | --- | --- |
| sd-main / `api3` | Mobil batch POSTlarini qabul qiladi, dedup tekshiruvini bajaradi, o'zgarishni qo'llaydi | `protected/modules/api3/controllers/OrderController.php` |
| sd-main / `api3` | Ekspeditor yetkazib berish tasdiqlari va konsignatsiya tahrirlari | `protected/modules/api3/controllers/ExpeditorController.php` |
| sd-main / `api3` | Mobildan mijoz yaratish va mijoz yangilash | `protected/modules/api3/controllers/ClientController.php` |
| sd-main / `api3` | Auditor tashrif va suratlar postlari | `protected/modules/api3/controllers/AuditorController.php` |
| sd-main / `sync` | Yengil tenant-bo'yicha sinxronlash yordamchilari (konfiguratsiya va qidirish) | `protected/modules/sync/SyncModule.php` |
| sd-main / modellar | Qurilma, kun, mobil buyurtma IDsi bilan kalitlangan idempotentlik jurnali | `protected/models/SyncLog.php` |
| sd-main / `orders` | Server tomonidagi buyurtma modeli va holat mashinasi | `protected/models/Order.php` |
| sd-main / `clients` | Merge-uslubidagi yangilanishlarning maqsadi bo'lgan mijoz modeli | `protected/models/Client.php` |
| sd-main / `stock` | Bajarishni nazorat qiladigan qoldiq va lot modellari | `protected/models/StoreDetail.php` |
| sd-main / `audit` | Mobildan tashrif va suratlar yozish yo'llari | `protected/models/Visit.php`, `protected/models/Photo.php` |

## Boshidan oxirigacha ketma-ketlik

```mermaid
sequenceDiagram
    autonumber
    participant App as Mob. ilova (oflayn navbat)
    participant Net as Ulanish
    participant Api as sd-main api3 kontroller
    participant Log as SyncLog jadvali
    participant Domain as Order / Client / Stock modellari
    participant Audit as Audit jurnali

    App->>Net: ulanish tiklandi
    Net->>Api: mobileOrderId, deviceToken bilan POST batch
    Api->>Log: 20s dan eski eskirgan "wait" qatorlarini o'chirish
    Api->>Log: DAY, DEVICE_TOKEN, MOBILE_ORDER_ID bo'yicha SELECT
    alt qator mavjud emas
        Api->>Log: INSERT status=expOrderWait
        Api->>Domain: create/update qo'llash (holat tekshirilgan)
        Domain-->>Api: muvaffaqiyat yoki domen xatosi
        Api->>Log: UPDATE status=expOrderSuccess, ORDER_IDni to'ldirish
        Api-->>App: javob elementi ok=true
    else qator status=expOrderWait bilan mavjud
        Api->>Api: sleep(1) va die — oldingi so'rov hali yo'lda
        Api-->>App: bo'sh tana, ilova keyinroq qayta urinadi
    else qator status=expOrderSuccess bilan mavjud
        Api->>Api: domen ishini o'tkazib yuborish, allaqachon sinxronlangan deb hisoblash
        Api-->>App: javob elementi ok=true (idempotent qayta o'ynash)
    end

    Note over Api,Domain: Client va Visit uchun DOMAIN bosqichi<br/>shuningdek server vaqt tamg'alarini tekshiradi va<br/>maydon bo'yicha last-write-wins yoki server-wins ni qo'llaydi.
    Api->>Audit: tashrif / surat / holat o'zgarishini yozish
```

## Idempotentlik kaliti

Kompozit kalit `(DAY, DEVICE_TOKEN, MOBILE_ORDER_ID)` — "agent qayta urindi" va
"agent ikkita buyurtma yaratdi" o'rtasida turgan yagona narsa. Maydonlar
ushbu manbalardan keladi:

- `DAY` — kontroller ishlayotgan paytdagi server tomonidagi `date("Y-m-d")`.
  Yarim tundan o'tish kalit maydonini qayta tiklaydi. Yarim tunni kesib o'tadigan qayta urinish
  shuning uchun yangi yozuv sifatida qaraladi — bu dizayn bo'yicha, chunki mobil ilova
  operator aralashuvisiz kun chegaralari bo'ylab cheksiz qayta urinish kutilmaydi.
- `DEVICE_TOKEN` — kirishda berilgan, mobil keystorda saqlangan. U
  foydalanuvchi chiqib qayta kirgan, ilova qayta o'rnatilgan yoki foydalanuvchi
  boshqa telefonda kirganda o'zgaradi. Bu uchta stsenariy
  haqiqiy "yangi boshlash" signallari, shuning uchun token rotatsiyasiga
  dedupni mag'lub etishga ruxsat beriladi.
- `MOBILE_ORDER_ID` — buyurtma, mijoz yoki tashrif mahalliy ravishda birinchi marta
  yaratilganda qurilmada yaratilgan UUIDga o'xshash satr. Bir xil qiymat har bir qayta
  urinishida, hatto ilova qayta ishga tushirilganda ham yuboriladi.

`STATUS` ustuni keyin bir elementning hayot tsiklini tasvirlaydi:
domen ishi davom etayotganda `expOrderWait`, domen yozuvi qabul qilinganda
`expOrderSuccess`. Order kontrolleri `expOrderSuccess` o'rniga `success` ishlatadi,
va Client kontrolleri `STATUS` da literal `client` satrini ishlatadi; 
kontrollerlar konstantani baham ko'rmaydi.

## Bosqichma-bosqich tavsif

1. **Navbatni yuborish.** Mobil ilova endpoint bo'yicha POST tanalari outboxini saqlaydi
   (`expeditor/save`, `order/save`, `client/save`, `auditor/visit`,
   `photo/upload`). Radio qaytganda, har bir outbox batchlarda qayta ijro etiladi.
   Har bir element xuddi shu `deviceToken` (kirishda berilgan) va qayta urinishlar
   bo'ylab barqaror mijoz tomonidan yaratilgan `mobileOrderId` (yoki `client_id`,
   `visit_id`) olib yuradi.

2. **Eskirgan qatorlarni tozalash.** Har bir kontroller `(DAY, DEVICE_TOKEN, MOBILE_ORDER_ID)`
   ga mos keladigan, 20 soniyadan eski va yakuniy `expOrderSuccess` / `success`
   holatida bo'lmagan `sync_log` qatorlarini o'chirish bilan ochiladi.
   Bu kelajakdagi qayta urinishlarni to'sib qo'yadigan tarmoq tushishidan keyin qoldirilgan
   yetim qatorlardan himoya qiladi.

3. **Dedup qidirish.** Kontroller xuddi shu uchta ustun bo'yicha kalitlangan `sync_log`
   dan tanlaydi. Natija filialni boshqaradi:
   - **Qator yo'q** — server bu element haqida birinchi marta eshitayapti. Yangi
     `expOrderWait` (yoki mijoz/tashrif uchun `success`) qatorini kiritib davom eting.
   - **120 soniyadan yosh `expOrderWait`** — oldingi so'rov hali
     yo'lda. Ishlovchi `sleep(1)` va `die()` ni amalga oshiradi, shunda ilova tezda qayta urinadi.
   - **120 soniyadan eski `expOrderWait`** — oldingi so'rov o'lgan.
     Wait qatorini o'chiring va yangi sifatida ko'rib chiqing.
   - **`expOrderSuccess` / `success`** — allaqachon qo'llanilgan. Domen ishini o'tkazib
     yuboring va muvaffaqiyat konvertini qaytaring. Mobil ilova `status: 1, ok: true`
     ni ko'radi va outbox yozuvini tozalaydi.

4. **Himoya ostida domen yozuvi.** Kontroller domen bosqichiga o'tganda,
   mutatsiyadan oldin server tomonidagi invariantlarni qayta tekshiradi:
   - Buyurtmani yetkazib berish uchun server `Order.STATUS == 2` (yetkazib berishni
     kutmoqda) ni talab qiladi. Boshqa ekspeditor yoki holat o'rnatilgan bo'lsa, javob
     mahalliylashtirilgan xato xabari bilan `status: 3` va wait qatori
     **saqlanadi** (shunda ilova qayta urinishni to'xtatadi va xatoni foydalanuvchiga ko'rsatadi).
   - Mijozni tahrirlash uchun kontroller `Client.UPDATED_AT` ni mobil yukidagi
     `client.updatedAt` maydoni bilan solishtiradi. Maydonma-maydon merge:
     telefon, manzil, GPS va kontakt nomi server vaqt tamg'asi yangiroq bo'lsa
     server-wins; qolgan hammasi last-write-wins.
   - Qoldiqqa ta'sir qiluvchi yozuvlar uchun (yetkazib berish, brak, almashtirish),
     `StoreDetail` joriy miqdorlarni tranzaksiya ostida qayta o'qiydi. Yetishmovchilik
     sharti salbiy balansni qabul qilish o'rniga `status: 3` va "qoldiq o'zgardi"
     xatosini beradi.

5. **Mobil tomonidan yaratilgan ID to'qnashuvi.** Agar bir xil `mobileOrderId` xuddi shu
   `(deviceToken, day)` chelagida ikki marta paydo bo'lsa, birinchi chaqiriqdagi
   `sync_log` qatori ikkinchisini qisqartiradi. Buyurtma hech qachon ikki marta yaratilmaydi.
   Boshqa qurilma mijoz tomonidan yaratilgan bir xil IDni qayta ijro etsa —
   telefonni zaxiradan tiklash mumkin — `sync_log` mos kelmaydi (boshqa
   `DEVICE_TOKEN`), va ikkinchi yozuv ikkinchi buyurtma yaratadi. Bu holat uchun
   operator tiklanishi quyidagi **Muvaffaqiyatsizlik rejimlari** da tasvirlangan.

6. **Ikki agent bir xil mijozni tahrirlaydi.** `ClientController` orqali o'tadigan mobil
   oqim buyurtma holatlari o'rniga `STATUS=client` bilan `sync_log` ni yozadi. Xuddi
   shu `(DAY, DEVICE_TOKEN, MOBILE_ORDER_ID)` uchligi yagona qurilmada
   ikki marta qo'llashning oldini oladi. Qurilmalararo nizolar serverning `UPDATED_AT`
   ustuni yordamida maydon granulalik darajasida hal qilinadi: besh daqiqa oldin
   tushgan ofis tahriri ofis foydalanuvchisi haqiqatan tegadigan maydonlar uchun saqlanadi,
   va mobil yuk faqat o'zi tasdiqlaydigan maydonlarni qaytadan yozadi.

7. **Surat yuklashni qayta urinishlar.** Suratlar `PhotoController` orqali o'tadi va
   tashrifga bog'lashdan oldin kontent xeshi bo'yicha saqlanadi. Xuddi shu surat
   baytlarini qayta yuborish fayl tizimi qatlamida no-op; bog'lanish qatori
   `(VISIT_ID, PHOTO_HASH)` bo'yicha upsert qilinadi. Tashrif yopilganidan keyin keladigan
   surat aniq xato bilan rad etiladi, shunda ilova qayta yuborishni to'xtatadi.

8. **Audit izi.** Har bir muvaffaqiyatli yozuv standart sd-main tinglovchilari
   orqali oddiy audit-log qatorini (yaratilgan-tomonidan, yangilangan-tomonidan, oldin/keyin) ham yozadi.
   `sync_log` qatori idempotentlik kvitansiyasi va audit yozuvi
   **emas** — yozuvni "qayta bajarish" uchun uni o'chirmang, chunki bu keyingi
   mobil qayta urinishga ikki marta qo'llanishga ruxsat beradi.

## Holat o'zgarishlari

| Trigger | `sync_log.STATUS` | Server tomoni | Mobil ko'radi |
| --- | --- | --- | --- |
| Birinchi POST, oldingi qator yo'q | `expOrderWait` | qator kiritildi, domen yozuvi jarayonda | hali hech narsa |
| Xuddi shu POST 120s ichida qayta urinildi | o'zgarmagan | erta `die()`, domen ishi yo'q | bo'sh tana, qayta urinadi |
| Domen yozuvi muvaffaqiyatli | `expOrderSuccess` | buyurtma qatori yangilandi, audit qatori yozildi | `ok: true, status: 1` |
| Domen yozuvi muvaffaqiyatsiz (holat o'zgardi, qoldiq yo'q, ekspeditor almashtirildi) | `expOrderWait` saqlandi | mutatsiya yo'q | `status: 3, errors: [...]` |
| Xuddi shu POST muvaffaqiyatdan keyin qayta urinildi | `expOrderSuccess` | erta qaytish, domen ishi yo'q | `ok: true, status: 1` |
| Client POST birinchi marta | `client` | mijoz qatori kiritildi yoki birlashtirildi | `ok: true` |
| Client POST qayta o'ynaldi | `client` | erta qaytish, birlashish yo'q | `ok: true` |
| Visit POST birinchi marta | `visit` (yoki kontroller-bo'yicha) | tashrif + suratlar bog'landi | `ok: true` |
| Photo POST birinchi marta | n/p, fayl xeshi bo'yicha dedup | surat saqlandi, tashrifga bog'landi | `ok: true` |
| Photo POST qayta o'ynaldi | n/p | erta qaytish | `ok: true` |

## Muvaffaqiyatsizlik rejimlari va tiklash

**Mobil buyurtma turli qurilma tokenlari ostida ikki marta yaratildi.** Telefon qayta
flesh qilinganda yoki zaxiradan tiklanganda va mahalliy outbox yangi berilgan
`DEVICE_TOKEN` ga qarshi qayta o'ynaganda sodir bo'ladi. Ikkala chaqiriq muvaffaqiyatli va
diler ikkita buyurtma bilan tugaydi. Tiklash: operator buyurtmalar ro'yxatini ochadi,
`CREATED_AT` va `MOBILE_ORDER_ID` bo'yicha dublikatni aniqlaydi va ikkinchisini
odatiy buyurtmani bekor qilish yo'li orqali bekor qiladi. Bekor qilingan buyurtma uchun
`sync_log` qatori joyida qoldiriladi, shunda noto'g'ri sozlangan qurilmadan
har qanday keyingi qayta urinish uni tirilta olmaydi.

**Sinxronlash doimiy domen xatosida tiqilib qoldi.** Domen bosqichi yozuvni rad etganda
(masalan, `Статус заказа изменен`), `expOrderWait` qatori joyida qoladi va
mobil ilova qayta urinishda davom etadi, chunki `ok: true` ni hech qachon ko'rmaydi.
Tiklash: qo'llab-quvvatlash muammoli `sync_log` qatorini ID bo'yicha o'chiradi, mobil ilova
qayta urinadi va yangi urinish joriy server holatini ko'radi. Agar biznes hali ham
mobil tomonidagi o'zgarishning yetishini xohlasa, operator avval oldingi shartli
server holatini tiklaydi (masalan, buyurtmani `STATUS=2` ga qaytaradi) wait qatorini
o'chirishdan oldin.

**Ikki agent bir xil mijozni tahrirladi.** Birlashtirish maydon darajasida, shuning uchun
odatda ikkala tahrirlash to'plami saqlanadi. Ikki agent bir xil maydonni tahrirlaganda,
keyingi yozuv g'alaba qozonadi. Tiklash: audit-log ikkala tahrirlashni ko'rsatadi va
operator kerakli qiymatni ofis UI orqali qo'lda qo'llashi mumkin.

**Ikki agent bir xil partiyadan jo'natdi.** Ikkinchi `ExpeditorController`
yozuvi `StoreDetail` ni tranzaksiya ostida o'qiydi va balansni salbiyga
olib borishni rad etadi. Birinchi agentning yetkazib berishi tugaydi; ikkinchining
buyurtmasi `status: 3` qaytaradi va agent boshqa partiyadan qayta yig'adi. Tiklash:
operator yo qoldiqlarni muvaffaqiyatsiz buyurtmaga qayta taqsimlaydi yo buyurtmani
qayta yo'naltirish uchun "kutmoqda" ga qaytaradi.

**Surat hech qachon yetib bormaydi.** Soatlab 5xx qaytaradigan takroriy surat POSTlari odatda
SD ilovasidagi fayl tizimi ruxsatlari yoki disk to'lib ketgan muammosi, sinxronlash nizosi
emas. Tiklash: dilerning instansidagi `protected/runtime/application.log*` ni tekshiring,
diskni tuzating va qurilmadan keyingi qayta urinish navbatni tozalaydi.

**`sync_log` jadvali katta.** Har bir muvaffaqiyatli yozuv qator qoldiradi. Jadval
jadval bo'yicha `DAY` bo'yicha bo'linishi yoki kesilishi kerak — odatda kechki
ish oxirgi 30 kunni saqlaydi. Qurilmaning eng uzoq kutilgan oflayn oynasidan
(odatda 7 kun) eskiroq qatorlarni kesish xavfsiz, chunki qurilmaning o'z
outboxi elementlarni undan uzoqroq saqlamaydi.

**Operator UIdan majburiy qayta-sinxronlash.** Mobil sessiyadagi operatorga ochiq
"qayta yuborish" amali bir qurilma uchun bugungi `sync_log` qatorlarini o'chiradi va
outboxni qayta yuborish uchun mobil ilovada bayroqni o'zgartiradi. Tejamkorlik bilan foydalaning — 
u qurilma yuborish o'rtasida qulagan va operator server holati toza ekanligini
bilgan holatlar uchun mo'ljallangan.

**Qo'lda birlashtirish.** Mijoz yozuvida avtomatik maydon darajasidagi birlashtirish
noto'g'ri natija berganda (masalan, ofis manzilni tahrirladi, mobil telefonni tahrirladi,
ammo ofis foydalanuvchisi agent ham manzilni tuzatganini anglamadi),
yechim ofis mijoz formasi orqali qo'lda tahrirlash. Audit logi tarixni saqlaydi;
birlashtirish mantig'i orqaga qarab moslashtirmaydi.

**Kunlararo qayta urinish.** Yarim tundan keyin elementni outboxida ushlab turadigan
mobil qurilma oldingi kunning `sync_log` qatori bilan mos kelmaydi va dublikat
yaratadi. Bu kamdan-kam, ammo dalada tunda ulanishni yo'qotgan SIM-rouming
agentlari uchun haqiqiy. Tiklash qurilma-token rotatsiyasi holati bilan bir xil:
dublikatni qo'lda bekor qiling. Agar dileringizda muntazam ravishda kechasi oflayn
agentlar bo'lsa, operator ikkinchi yozuv mo'ljallangan qayta urinishmi yoki yangi
buyurtmami ekanligini tasdiqlay olishi uchun `sync_log` saqlanishini uzaytirishni o'ylab ko'ring.

## Operator qo'llanmasi

Qo'llab-quvvatlash muhandisining sinxronlash hodisalari uchun kundalik ishi kichik, ammo
oldindan aytib bo'ladigan. To'rtta eng keng tarqalgan runbook:

1. **"Mening buyurtmam ofisga yetib bormadi".** Qurilmani agent IDsi bo'yicha toping,
   bugungi `sync_log` qatorlarini oching. Agar qator `expOrderWait` da bo'lsa va
   vaqt tamg'asi ikki daqiqadan eski bo'lsa, domen yozuvi jim ravishda
   muvaffaqiyatsiz tugagan — mos keladigan `MOBILE_ORDER_ID` uchun ilova logini
   tekshiring. Buyurtma holati harakatlandi (masalan, ofisda bekor qilindi) yoki
   qoldiq tugadi. Oldingi shartni tiklang va wait qatorini o'chiring, shunda keyingi
   mobil qayta urinish yetib kela oladi.

2. **"Xuddi shu buyurtma ikki marta ko'rsatiladi".** Ikkala qatorning bir xil dilerga
   tegishli ekanligini tasdiqlang, keyin `MOBILE_ORDER_ID` va `DEVICE_TOKEN` ni
   solishtiring. Agar tokenlar farq qilsa, qurilma qayta flesh qilingan — eski buyurtmani
   saqlang va yangisini bekor qiling. Agar tokenlar teng, lekin kunlar farq qilsa,
   tungi qayta urinish yozuvni ko'paytirgan — xuddi shu tiklash.

3. **"Agent ilova bitta buyurtmada aylanishda davom etayotganini aytadi".** Ilova
   javob tanasi bo'sh bo'lganda spinner ko'rsatadi. Bo'sh tana kontroller
   `sleep(1)/die()` filialiga tushganini bildiradi, chunki oldingi `expOrderWait`
   qatori 120 soniyadan yosh. Ikki daqiqa kuting va keyingi qayta urinish yoki
   yetib keladi yoki haqiqiy xatoni ko'rsatadi.

4. **"Men mijozni tahrirladim va tahrirlarim yo'qoldi".** Mijoz uchun audit logini
   oching va vaqt jadvalini kuzating. Maydon darajasidagi birlashtirish keyingi
   mobil yozuv faqat o'zi tasdiqlaydigan maydonlarni qayta yozganini bildiradi.
   "Yo'qolgan" maydonlar odatda hali ham mavjud, faqat oldingi versiyada;
   ularni qo'lda qayta qo'llang.

## Glossariy

- **Idempotentlik kaliti** — server qayta o'ynalgan so'rovni taniy oladigan
  kompozit `(DAY, DEVICE_TOKEN, MOBILE_ORDER_ID)` identifikatori.
- **`expOrderWait` / `expOrderSuccess`** — jarayondagi va qabul qilingan holatlar
  uchun Expeditor kontrolleri tomonidan ishlatiladigan `sync_log.STATUS` qiymatlari.
- **`success` / `client`** — mos ravishda Order va Client kontrollerlari tomonidan
  ishlatiladigan ekvivalent holat qiymatlari.
- **Last-write-wins (LWW)** — server tomonidagi vaqt tamg'asiga ko'ra eng so'nggi
  yozuv oldingi qiymatlarni qaytadan yozadigan nizo siyosati.
- **Server-wins** — ikkala tomon o'zgargan bo'lsa, serverning mavjud qiymati
  saqlanadigan nizo siyosati.
- **Maydon darajasidagi birlashtirish** — LWWni qator o'rniga maydon bo'yicha qo'llaydi,
  shunda ajratilgan maydonlarni tahrirlagan ikki agent ham o'z tahrirlarini saqlaydi.
- **Majburiy qayta-sinxronlash** — bir qurilma uchun bugungi `sync_log` qatorlarini
  tozalaydigan va mobil ilovadan outboxni qayta yuborishni so'raydigan operator amali.

## Shuningdek qarang

- [Sync moduli](/docs/modules/sync) — server tomonidagi sinxronlash yordamchilari va
  `sync_log` jadvali ma'lumotnomasi.
- [api/v3-mobile Auditor endpointlari](/docs/api/api-v3-mobile/auditor) — audit
  jamoasi tomonidan ishlatiladigan auditorga moslashgan kirish nuqtalari.
- [api/v3-mobile Expeditor endpointlari](/docs/api/api-v3-mobile/expeditor) — 
  bu oqimda eslatilgan ekspeditor kirish nuqtalari.
- [Tashrif hayot tsikli](/docs/concepts/visit-lifecycle) — tashrif "telefonda
  boshlandi" dan "serverda yopildi" ga qanday o'tadi.
- [Reys hayot tsikli](/docs/concepts/trip-lifecycle) — tashriflar mobil ilova
  yuborishi mumkin bo'lgan kunlik reysga qanday yig'iladi.
- [Davrni yopish](/docs/concepts/period-close) — nima uchun ba'zi "eskirgan" mobil
  yozuvlar `sync_log` ularga ruxsat bersa ham rad etiladi.
