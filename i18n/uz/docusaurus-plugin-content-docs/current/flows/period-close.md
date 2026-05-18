---
sidebar_position: 4
title: Davrni yopish (oy oxiri mexanikasi)
audience: All
summary: Oy oxiri xoreografiyasi boshidan oxirigacha — sozlamalar yopish bayrog'ini qanday almashtiradi, buyurtmalar qanday muzlaydi, KPI qanday bloklanadi, bonuslar qanday to'lanadi, yangi oy qanday toza ochiladi.
topics: [flow, cross-module, settings, orders, finans, payment, rating, report, period-close]
---

# Davrni yopish

Oy oxiri oltita modul bo'ylab muvofiqlashtirilgan o'tish. Bu sahifa admin Yopilgan-kun sozlamalar formasida **Saqlash** ni bosishidan yangi oyning birinchi agent tashrifigacha xoreografiyani kuzatadi.

## Maqsadi

Har kalendar oyining oxirida diler kitoblarni yopishi kerak. Kesish sanasidan eski buyurtmalar muzlaydi: holat, jami yoki qatorlarni tahrirlash mumkin emas. KPI baholashlari oxirgi marta qayta hisoblanadi va bloklanadi. O'zgaruvchan to'lov bonuslari bloklangan KPIga qarshi hisoblanadi va to'lov jurnaliga joylashtiriladi. Keyingi oy keyingi keladigan toza balans bilan ochiladi.

"Yopilgan" nima ma'noni anglatishi haqidagi kontseptual ta'rif [Davrni yopish (kontsepsiya)](/docs/concepts/period-close) da yashaydi. Bu sahifa *operatsion* iz — qaysi modul qaysi bayroqni o'qiydi, qanday tartibda, qanday muvaffaqiyatsizlik rejimlari bilan.

Xuddi shu mexanizm *aylanish yopilishi* (N kundan eski har bir buyurtma faqat o'qish uchun, har kuni oldinga aylanadi) va *qattiq yopilish* (admin aniq sanani yoki kunni mahkamlaydi, undan oldingi hamma narsa doimiy ravishda faqat o'qish uchun) ni boshqaradi. Ikkalasi ham xuddi shu `Closed` jadvaliga yozadi.

## Ishtirok etgan modullar

| Modul | Bu oqimdagi vazifasi | Asosiy fayl yo'li |
|---|---|---|
| settings — Closed | Modul bo'yicha `Closed` qatorlarini yozadigan admin formasi | `protected/modules/settings/controllers/ClosedController.php` |
| Closed (model) | Modul bo'yicha muzlatish yozuvi: MODEL, DATE, DAY, ROLES | `protected/models/Closed.php` |
| ServerSettings | Statik yordamchilar — `maxDaysBetweenDateAndDateLoad()` per-tenant paramsdan `limitDayChangeDateload` ni o'qiydi | `protected/models/ServerSettings.php` |
| orders | Buyurtmani tahrirlash, yaratish, o'chirish yo'llari `Closed` va aylanish oynasini tekshiradi | `protected/modules/orders/controllers/EditController.php`, `OrdersController.php` |
| finans | To'lovlar, xarajatlar, kassa harakatlari `Closed` ni tekshiradi | `protected/modules/finans/`, `protected/modules/clients/controllers/FinansController.php` |
| payment | Bonus to'lovi, tasdiqlash oqimi, bonus jurnalini joylashtiradi | `protected/modules/payment/controllers/ApprovalController.php` |
| rating | Oylik KPI baholash, muzlatish, bonus chiqarish | `protected/modules/rating/` |
| report / sd-cs report | Davr hisobotlari — `Closed` qo'llanilgani uchun qayta o'qish mumkin | `protected/modules/report/`, sd-cs `modules/report/` |
| api3 (mobile) | Davr yopilganda mobil buyurtma yaratish bloklanadi | `protected/modules/api3/controllers/OrderController.php` |
| commands | Oylar orasida ishlaydigan cron ishlari (lot, navbat, buyurtmani tiklash) | `protected/commands/LotCommand.php`, `OrderCommand.php`, `QueueCommand.php` |

## Boshidan oxirigacha ketma-ketlik

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Admin
    actor Accountant as Hisobchi
    actor Manager as Menejer
    actor Agent as Agent
    participant Set as settings Closed
    participant CT as Closed jadvali
    participant SS as ServerSettings
    participant Ord as orders
    participant Fin as finans
    participant Rat as rating
    participant Pay as payment
    participant Rep as report / sd-cs
    participant Mob as api3 mobile

    Note over Admin,Set: Oyning oxirgi kuni — admin yopish-kun formasini ochadi
    Admin->>Set: /settings/closed ga o'tish
    Set->>CT: bu filial uchun mavjud qatorlarni yuklash
    Admin->>Set: modul bo'yicha by_date yoki by_day tanlash
    Admin->>Set: hali tahrirlay oladigan ROLES tayinlash (faqat admin)
    Admin->>Set: Saqlash
    Set->>CT: belgilangan har bir MODEL uchun bitta qator upsert
    Set->>CT: belgilanmagan MODELlar uchun qatorlarni o'chirish

    Note over SS,Ord: Aylanish oynasi mustaqil — har bir tahrirlashda paramsdan o'qiladi
    Ord->>SS: maxDaysBetweenDateAndDateLoad
    SS->>SS: params limitDayChangeDateload ni o'qish (sukut bo'yicha 21)
    Ord->>Ord: agar abs(date - dateload) oynadan kattaroq bo'lsa tahrirni rad etish

    Note over Accountant,Rat: Hisobchi moliyani bloklashdan oldin hisob-kitobni ishga tushiradi
    Accountant->>Fin: filial bo'yicha kassani solishtirish
    Accountant->>Rat: oy oxiri KPI baholashini ishga tushirish
    Rat->>Rat: Visit / Audit / Order dan haqiqiyni olib chiqish
    Rat->>Rat: vazifa bo'yicha MARK..MARK7 darajasini tanlash
    Rat->>Pay: har agent uchun bonus summasini chiqarish
    Pay->>Pay: ApprovalController jurnal postini boshqaradi
    Pay->>Fin: bonus jurnali yozuvini joylashtirish

    Note over Admin,CT: Hisob-kitobdan keyin — admin qattiq yopilishni mahkamlaydi
    Admin->>Set: by_date 2026-04-30 ni tanlash
    Set->>CT: Closed.MODEL=order, DATE=2026-04-30
    Set->>CT: Closed.MODEL=finans, DATE=2026-04-30
    Set->>CT: Closed.MODEL=purchase, exchange va boshqalar

    Note over Manager,Mob: Bu nuqtadan keyin — yopilgan qatorlarni tahrirlash muvaffaqiyatsiz tugaydi
    Manager->>Ord: aprel buyurtmasini tahrirlashga urinish
    Ord->>CT: MODEL=order uchun Closed ni qidirish
    CT-->>Ord: DATE >= order DATE — bloklangan
    Ord-->>Manager: 403 yoki tekshirish xatosi

    Agent->>Mob: orqaga sanalangan buyurtmani yuborishga urinish
    Mob->>CT: Closed ni qidirish
    CT-->>Mob: bloklangan
    Mob-->>Agent: API qatlamida rad etildi

    Note over Rep,Admin: Yangi oy toza ochiladi — hisobotlar takrorlanadigan bo'lib qoladi
    Admin->>Rep: aprel hisobotini qayta ishga tushirish
    Rep->>CT: aprel bloklanganligini tasdiqlaydi
    Rep->>Rep: har ishga tushirishda bir xil raqamlarni qaytaradi
```

## Bosqichma-bosqich tavsif

### Bosqich 1 — Yopishdan oldingi uy-ro'zg'or (oyning oxirgi 2 yoki 3 kuni)

Admin hech narsani bloklashdan oldin, ops ro'yxat bo'yicha o'tadi:

- Har bir agent sinxronlashdi (oflayn tiqilib qolgan qurilmalar yo'q). Mobil sinxronlash oqimi [sinxronlash oqimi QA](/docs/quality/mobile/sync-flow) da.
- pending holatdagi har bir buyurtma ko'tarildi yoki bekor qilindi. `STATUS = 1` da qoladigan pending buyurtmalar keyingi oyga olib o'tiladi — ular bloklanmaydi, faqat orqaga sanalangan bo'lsa muzlatiladi.
- Har bir brak, qaytarish va almashtirish hal qilindi. Yopilgan davrlardagi braklar rad etiladi (qarang [Brak vs qaytarish](/docs/concepts/defect-vs-reject)).
- Filial bo'yicha kassa solishtirildi — to'lov kvitansiyalari `Order.PAID` ga mos keladi.

Aylanish-oynasi tekshiruvi (`ServerSettings::maxDaysBetweenDateAndDateLoad`, sukut bo'yicha 21 kun, `Yii::app()->params['limitDayChangeDateload']` dan manba) butun oy davomida 21 kundan oldingi tahrirlarni jim ravishda rad etib kelgan. Qattiq yopilish bu yuqorida qo'shimcha.

### Bosqich 2 — Hisob-kitob ishga tushirish (ratingdan paymentga finansga)

Qattiq yopilishni mahkamlashdan oldin, hisobchi oy oxirini ishga tushiradi. Rating yopilayotgan oyni qamrab oluvchi `DATE_FROM..DATE_TO` bo'lgan har bir aktiv `Kpi` qatori bo'ylab o'tadi:

- `Visit`, `Audit`, `Order`, `Finans` dan haqiqiyni olib chiqadi.
- Har bir `KpiTask` uchun bonus darajasini tanlaydi — haqiqiy oshib o'tgan eng yuqori `MARK..MARK7` chegarasi.
- Vazifaga bonus summasini yozadi.

Payment keyin har bir agentning bonus jamisi bo'ylab o'tadi. `ApprovalController` (qarang `protected/modules/payment/controllers/ApprovalController.php`) jurnal postini boshqaradi — ikkinchi tasdiqlovchi imzolashi kerak. Tasdiqlashda finans to'lov sanasida (odatda keyingi oyning 10-kunida) kassa-tashqi harakatini joylashtiradi.

O'zgaruvchan to'lov jurnali posti qattiq-yopilishdan *oldin* tugashi kerak, chunki finans bloklangach jurnal bloklangan oyna ichida sanalangan qatorlarni qabul qila olmaydi.

### Bosqich 3 — Qattiq yopilish yozuvi (settings)

Admin `/settings/closed` ni ochadi. Forma ularga modul bo'yicha o'rnatishga imkon beradi:

- `by_date` — aniq kesish sanasi (masalan, 2026-04-30). Bu sanada yoki undan oldin hamma narsa bloklangan.
- `by_day` — nisbiy "N kun orqaga" (masalan, 30). Har kuni qayta hisoblanadi.
- `ROLES` — vergul bilan ajratilgan, hali tahrirlay oladigan rollar (odatda faqat 1-rol — admin).
- `DESCRIPTION` — sabab uchun erkin matn.

`ClosedController::actionIndex` ettita kanonik modul bo'ylab iteratsiya qiladi:

- `order` — Savdo: buyurtmalar, almashtirishlar, qaytarishlar
- `finans` — Kassa: to'lovlar va xarajatlar
- `purchase` — Ombor: mol qabul qilish
- `exchange` — Ombor: qoldiq o'tkazmalari
- `corrector` — Ombor: qoldiq tuzatishlari
- `excretion` — Ombor: hisobdan chiqarish
- `purchase_refund` — Ombor: yetkazib beruvchiga qaytarishlar

Belgilangan har bir modul uchun u `Closed` qatorini upsert qiladi; belgilanmagan har bir modul uchun har qanday oldindan mavjud qatorni o'chiradi. Jadval har-filial — `Closed extends BaseFilial`.

### Bosqich 4 — Tahrirlash yo'llarida qo'llash

Yopilishi mumkin bo'lgan modulga teguvchi har bir yozuv tomonidagi kontroller saqlashdan oldin `Closed` bilan maslahatlashadi:

- `orders/EditController` — `actionEdit`, `actionLines`, `actionStatus` avval `ServerSettings::maxDaysBetweenDateAndDateLoad()` ni chaqiradi, keyin buyurtmaning `DATE` ga qarshi `Closed.DATE` ni tekshiradi.
- `orders/OrdersController` — bulk-edit va bulk-status yo'llari `Yii::app()->params['limitDayChangeDateload']` ni `time() - $accessTime` matematikasi bilan to'g'ridan-to'g'ri ishlatadi.
- `clients/FinansController` va `clients/ShipperFinansController` — to'lov tahriri, qaytarish.
- `finans/ConsumptionController` — xarajat kiritish.
- `payment/ApprovalController` — bonus jurnali.
- `onlineOrder/PaymentController` — hamkor tomonidagi to'lov.
- `api3/OrderController` — mobil buyurtma yaratish yoki tahrirlash; rad etish qurilmaga API xatosi sifatida tushadi.

Agar `Closed` rad etsa, kontroller *"Buyurtma yopilgan davrda — tahrirlab bo'lmaydi"* kabi tekshirish xatosini qaytaradi. Hisobotlar bu qatorlarni o'qishda davom etadi; faqat yozuvlar bloklangan.

### Bosqich 5 — Olib o'tish

Yopilayotgan oydagi pending buyurtmalar (`STATUS = 1`) *avtomatik yopilmaydi*. Ular:

- Hisobot uchun o'zlarining asl oyida qoladi (aprel pending buyurtmasi aprel buyurtmasi bo'lib qoladi).
- Reestr muvofiqligini buzmaydigan cheklangan maydonlar to'plami uchun hali tahrirlanadigan (masalan, yetkazib berish sanasi), `DATE` ulari aylanish oynasi ichida yoki buyurtma qatori hali `Closed` bilan qoplanmagan bo'lsa.
- Keyingi oyning ochilish balansida olib o'tish chelagiga hisoblanadi.

Stok tomoni: `LotCommand` cron oylar orasida lotlarni oldinga yig'ish uchun ishlaydi (qarang [Lot boshqaruvi kontsepsiyasi](/docs/concepts/lot-management)).

### Bosqich 6 — KPI muzlatish

Qattiq yopilish o'rnatilgach, rating modulining oylik baholashi yakuniy. `Kpi` qatori kontroller tomonidan bloklanadi — `KpiNewController` `Closed.MODEL = order` qatori uning `DATE_TO` ni qamrab oluvchi oyni qayta baholashni rad etadi. KPI eksportlari (PDF, Excel) bloklangan ma'lumotlarni qayta o'qiydi va takrorlanadigan bo'lishi kerak.

### Bosqich 7 — Bonus to'lovi (payment jurnali finans ga joylanadi)

Bonus yopilayotgan oyning oxirgi kunida yoki keyingi oyning boshida to'lanishi dilerlik siyosatiga bog'liq. Har qanday holatda jurnal postlash ikkalasini ham hurmat qilishi kerak:

- `Closed.MODEL = finans` kesish — to'lov sanasi undan oldin bo'lishi mumkin emas.
- Aylanish oynasi — agar agentning hisoblashidan 21 kundan ko'p o'tgan bo'lsa, qo'lda bekor qilish (admin roli) talab qilinadi.

### Bosqich 8 — Hisobotlar

`report` (sd-main) va sd-cs `modules/report/` har sahifa yuklanishida jonli qatorlarni qayta o'qiydi. Davrni yopish snapshot yaratmaydi — u ma'lumotlarni takrorlanadigan qilish uchun yozuvlarning yo'qligiga tayanadi. 1-mayda va 31-mayda ishga tushirilgan aprel uchun hisobot bir xil raqamlarni qaytarishi kerak; agar yo'q bo'lsa, nimadir `Closed` ni chetlab o'tdi (odatda admin bekor qilish).

### Bosqich 9 — Yangi oy ochiladi

Hech qanday kod yo'li oyni aniq "ochmaydi". Yangi oy shunchaki yopilish kesish sanasidan keyin `DATE` bo'lgan qatorlar. 1-maydagi birinchi agent tashrifi yangi `Visit` qatoriga tushadi (`PLANED = 1` rejalashtiruvchi cron orqali) va birinchi buyurtma `Closed` bilan maslahatlashmasdan `{{order}}` ga yoziladi (may qoplanmagan).

## Holat o'zgarishlari

Oy uning atrofida yopilganda bitta Order qatorining holati, plyus qardosh-jadval holatlari.

| Bosqich | Order qatori | Closed jadvali | Kpi qatori | payment jurnali |
|---|---|---|---|---|
| 1 — ochiq oy | STATUS o'zgaruvchan; tahrirlanadigan | oxirgi yopilishdan qatorlar | joriy oy uchun aktiv | hali joylashtirilmagan |
| 2 — hisob-kitob ishga tushirildi | o'zgarmagan | o'zgarmagan | haqiqiy hisoblandi, daraja tanlandi | tasdiqlash kutilmoqda |
| 3 — qattiq yopilish yozuvi | o'zgarmagan | yangi qatorlar: order, finans, purchase va boshqalar DATE = 2026-04-30 bilan | o'zgarmagan | o'zgarmagan |
| 4 — tahrirga urinish | kontrollerda rad etildi | qator tahrirni bloklaydi | o'zgarmagan | o'zgarmagan |
| 5 — pending olib o'tish | STATUS = 1; qator aprelda saqlandi | o'zgarmagan | o'zgarmagan | o'zgarmagan |
| 6 — KPI muzlatish | o'zgarmagan | o'zgarmagan | bloklangan — qayta baholash yo'q | bonus summasi barqaror |
| 7 — bonus to'lovi | o'zgarmagan | finans kesish hurmat qilingan | o'zgarmagan | jurnal kesish sanasidan keyin sanalangan postlangan |
| 8 — hisobotni qayta ishga tushirish | o'zgarmagan | aprel bloklanganligini tasdiqlaydi | o'zgarmagan | o'zgarmagan |
| 9 — yangi oy | yangi may buyurtmasi erkin yoziladi | aprel qatorlari hali bloklangan | may uchun yangi Kpi yaratildi | keyingi oy bonusi hisoblanadi |

`Closed` qatorining o'zining holati:

| Ustun | Misol | Ma'no |
|---|---|---|
| MODEL | order | Qatorni qaysi model klassi muzlatadi |
| DATE | 2026-04-30 | Qattiq sana — bu sanada yoki undan oldin bloklangan |
| DAY | 30 | Yoki aylanish — bugundan N kun orqaga |
| ROLES | 1 | Vergul bilan ajratilgan rol IDlari hali tahrirlay oladi |
| DESCRIPTION | Aprel qattiq yopilish | Sabab uchun erkin matn |
| CREATE_AT, UPDATE_AT, CREATE_BY, UPDATE_BY | audit vaqt tamg'alari | kim va qachon |

## Muvaffaqiyatsizlik rejimlari va tiklash

### Barcha agentlar sinxronlamasdan oldin davr yopildi

[Visit-to-KPI oqimi](./visit-to-kpi) muvaffaqiyatsizlik rejimi bilan bir xil — 28-kundan beri oflayn qurilma 2-kunda yuklanadi. Tashriflar yopilgan Visit oynasiga tushadi, lekin `Closed.MODEL = order` aprelda sanalangan har qanday *order* yozuvlarini bloklaydi. Faqat-audit yuklari o'tadi, chunki `audit` yetti-modul ro'yxatida emas. Tiklash: yopilish kesish sanasini bir yoki ikki kunga uzaytiring, yoki kech tashriflar KPI yig'imini o'tkazib yuborishini qabul qiling.

### Bonus jurnali joylasha olmaydi — finans juda erta yopildi

Agar admin bonus jurnali joylashtirilishidan *oldin* `Closed.MODEL = finans` ni 2026-04-30 ga o'rnatsa, `payment/ApprovalController` tekshirishni muvaffaqiyatsiz qiladi. Tiklash: finans ni vaqtincha oching (qatorni o'chiring), jurnalni joylashtiring, qatorni qayta yarating. Audit-iz buzilmagan, chunki ikkala yozuv ham vaqt tamg'asi bilan.

### Ikki yopilish ta'rifi rozi emas

Aylanish oynasi (har-tenant `limitDayChangeDateload`) va qattiq yopilish (`Closed` qatori) mustaqil. 21-kunlik aylanish oynasi plyus ochiq `Closed` jadval bugun minus 21 kun bloklangan deganidir; 60-kunlik aylanish oynasi plyus `Closed.DATE = 2026-04-30` aprelda hamma narsa bloklangan, lekin mart tahrirlanadigan deganidir. Aksariyat dilerlar ikkalasini ham xohlaydi. Siyosatni hujjatlashtiring.

### Hisobotlar ketma-ket ishga tushirishlarda turli raqamlarni qaytaradi

Agar aprel hisobotining ikki ketma-ket ishga tushirilishi rozi bo'lmasa, admin `Closed` ni chetlab o'tdi. Admin yo'li 1-rol bilan kontroller kodi orqali o'tadi; chetlab o'tish ataylab, ammo loglanishi kerak. Nima o'zgarganini aniqlash uchun `Closed.UPDATE_BY` va buyurtmaning `UPDATE_AT` ga qarang.

### Mobil ilova yopilgan davr buyurtmasini yuborishga harakat qilishda davom etadi

Mobil ilovaning dilerning `Closed` jadvaliga ko'rinishi yo'q. U keyingi sinxronlash siklida qayta urinishda davom etadi. Agent umumiy "sinxronlash muvaffaqiyatsiz" tostni ko'radi. Tiklash: yopilish-sanasini agentning ilova konfiguratsiyasida ko'rsating, shunda qurilma orqaga sanalangan yuborishlarni bostiradi. Shu paytgacha ops qo'lda hal qiladi.

### Yopilishdan keyin KPI shablonlari tahrirlandi

Agar admin yopilishdan *keyin* `KpiTaskTemplate` ni (`MARK` chegarasini o'zgartirsa) tahrirlasa, jonli ma'lumotlar yangi chegarani o'qishda davom etadi, lekin bloklangan `KpiTask` qatori eski bonus summasini saqlaydi — kimdir "qayta hisoblash" ni bosib `Closed` tekshiruvi tomonidan rad etilmaguncha. Tizim izchil, lekin chalkash. Yumshatish: shablon tahrirlarini faqat admin orqasida bloklash va shablonlar tahrirlash bo'yicha emas, sana bo'yicha versiyalanadi degan qoidani hujjatlashtirish.

### Davr yopilishi sd-cs ga tarqalmadi

sd-cs read-replicalari sd-main dan tortadi, lekin `Closed` qatorlari har-filial. Agar sd-cs hisoboti yopilish sanalari farq qiladigan filiallar bo'ylab yig'sa, "aprel" jami bloklangan va qisman-ochiq ma'lumotlarni aralashtiradi. Tiklash: sd-cs hisobotlarini *barcha filiallar yopilgan* bo'yicha filtrlang — yoki kechikishni qabul qiling.

### Yetti-modul ro'yxatida purchase yoki exchange ni unutish

Closed forma yetti modulni qamrab oladi, lekin to'g'ridan-to'g'ri SQL orqali (kam, faqat admin) qoldiq tuzatishlari uni chetlab o'tadi. Audit loglari kuzatayotgan kishi bo'lsa buni ushlaydi. Tiklash: to'g'ridan-to'g'ri SQLdan qoching; har bir yozuvni kontrollerlar orqali yo'naltiring.

## Vaqt — oddiy oy oxiri kalendari

rolling-21-day plyus oylik qattiq yopilish bo'yicha ishlaydigan diler uchun:

| Kun | Hodisa |
|---|---|
| -3 (yopilayotgan oyning 28-kuni) | Ops ro'yxati boshlanadi; barcha dala xodimlari yakuniy sinxronlashni amalga oshiradi. |
| -2 (29-kun) | Filial bo'yicha kassani solishtirish; barcha pending braklarni hal qilish. |
| -1 (30-kun) | Agent tashriflarining bu oyning KPIsiga tushishi uchun oxirgi kun. |
| 0 (keyingi oyning 1-kuni) | Hisob-kitob ishga tushirish — rating KPIni baholaydi, payment bonusni chiqaradi. |
| +1 (2-kun) | Bonus jurnali ikkinchi tasdiqlovchi tomonidan tasdiqlandi. |
| +2 (3-kun) | Qattiq yopilish yozildi — `Closed.MODEL = order, finans, purchase, exchange, corrector, excretion, purchase_refund` hammasi yopilayotgan oyning oxirgi kuniga mahkamlangan. |
| +5 (6-kun) | Auditor spot-tekshirish; menejer dashboard ko'rib chiqildi; bloklashdan oldin har qanday kechiqqan tuzatishlar so'raldi. |
| +10 (11-kun) | Bonus to'lash kuni — finans kassa-tashqi harakati joylashadi. |
| +15 (16-kun) | Davr hisobotlari sd-cs orqali HQga tarqaltirildi. |

Dilerlar farq qiladi — ba'zilari 1-kunda yopiladi va 10-kunda to'laydi, boshqalari 5-kunda yopiladi va 15-kunda to'laydi. Mexanika bir xil.

## Sinxronlash oqimi bilan o'zaro ta'sir

Mobil sinxronlash oqimi (qarang [sinxronlash oqimi QA](/docs/quality/mobile/sync-flow)) `Closed` bilan maslahatlashmaydi; u kelganidek barcha navbatdagi yuklarni push qiladi. Server tomonidagi kontroller darvoza. Bu shuni anglatadi:

- Agentning navbatga qo'yilgan aprel-29 buyurtmasi, 4-mayda yuklangan, agar aprel hali qattiq-yopilmagan bo'lsa, *toza* tushadi.
- Xuddi shu yuk 6-mayda (qattiq yopilishdan keyin) yuklanganda sinxronlash xatosi tosti bilan rad etiladi.
- Tiklash: qattiq-yopilish kesish oynasini eng yomon sinxronlash kechikishidan uzoqlashtiring, yoki navbatni bo'shatish uchun yopilish qatorini bir soatga qo'lda bo'shating, keyin qayta yoping.

## Shuningdek qarang

- [Davrni yopish kontsepsiyasi](/docs/concepts/period-close) — yopilgan nimani *anglatadi*.
- [Visit to KPI oqimi](./visit-to-kpi.md) — bu yerda yig'imi muzlaydi oldingi agent oqimi.
- [Brak vs qaytarish](/docs/concepts/defect-vs-reject) — yopilgan davrlardagi brak qoidalari.
- [KPI](/docs/concepts/kpi) — yopilishda bloklanadigan bonus modeli.
- [Lot boshqaruvi](/docs/concepts/lot-management) — oylar bo'ylab stokni olib o'tish.
- [Settings moduli](/docs/modules/settings-access-staff)
- [Server tugmalari va davrni yopish — QA workflow](/docs/quality/settings/server-toggles-and-period-close)
- [Hisob-kitob — QA workflow](/docs/quality/finans/settlement)
- [Qo'lda tuzatish — QA workflow](/docs/quality/finans/manual-correction)
- Manba fayllar:
  - `protected/modules/settings/controllers/ClosedController.php`
  - `protected/models/Closed.php`
  - `protected/models/ServerSettings.php`
  - `protected/modules/orders/controllers/EditController.php`
  - `protected/modules/orders/controllers/OrdersController.php`
  - `protected/modules/payment/controllers/ApprovalController.php`
  - `protected/modules/rating/`
  - `protected/commands/LotCommand.php`, `OrderCommand.php`, `QueueCommand.php`
