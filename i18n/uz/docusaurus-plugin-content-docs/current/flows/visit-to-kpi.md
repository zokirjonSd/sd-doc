---
sidebar_position: 3
title: Tashrifdan KPI ga (agent tashrifi → audit → bonus)
audience: All
summary: Bitta agent tashrifining boshidan oxirigacha izi — mobil ilovadagi pin tegishidan audit suratlari, so'rovnomalar, supervayzer tomonidan ko'rib chiqish, KPI yig'imi va bonus to'lovigacha.
topics: [flow, cross-module, gps, audit, rating, payment, dashboard]
---

# Tashrifdan KPI ga

Bu sahifa bitta agent tashrifini unga teguvchi har bir modul orqali kuzatadi, agent telefonida "Tashrifni boshlash" ni bosgan paytdan supervayzerning KPI dashboardi yashil nuqtani ko'rsatgan va oylik bonus hisobi shu tashrifni olgan paytgacha.

## Maqsadi

Dala savdo agenti savdo nuqtasiga kiradi. Ular mobil ilovada **Tashrifni boshlash** ni bosadi, bu GPS koordinatalarini oladi. Ular audit suratlarini (javon, sovutgich, narx yorliqlari) olishadi, raqobatchi SKUlar haqida so'rovnomaga javob berishadi, keyin **Tashrifni tugatish** ni bosishadi — yoki savdo nuqtasi yopilgan bo'lsa sabab bilan **O'tkazib yuborish**. Tashrif qatori supervayzer dashbordiga tushadi. Supervayzer suratlarni ko'rib chiqadi, ularni tasdiqlaydi yoki rad etadi. Oy oxirida reyting dvigateli tashriflar sonini, AKB va OKBni, MML hit-rateni va surat-tasdiqlash darajasini har bir agentning KPI ballariga yig'adi. Bal yetti bonus darajasidan birini kesib o'tadi va payment moduli o'zgaruvchan to'lovni beradi.

Bu bitta foydalanuvchi hikoyasi; u oltita modulga tegadi. Bu sahifa har bir holat o'zgarishini boshidan oxirigacha xaritalaydi.

## Ishtirok etgan modullar

| Modul | Bu oqimdagi vazifasi | Asosiy fayl yo'li |
|---|---|---|
| api3 (Auditor) | Agent tashrifi, audit, so'rovnoma, surat yuklash uchun mobil endpointlar | `protected/modules/api3/controllers/AuditorController.php` |
| Visit (model) | Har-kun Visit qatori holat mashinasi, GPS_STATUS, natija bayroqlari | `protected/models/Visit.php` |
| gps / gps2 / gps3 | Xom GPS pinglari, Gps jadvalida qurilma tomonidagi GPS holati | `protected/modules/gps/`, `protected/modules/gps2/`, `protected/modules/gps3/` |
| audit | Tashrif-audit shakllari, foto-hisobot, so'rovnoma-natija veb admin | `protected/modules/audit/controllers/` |
| adt | Auditor (supervayzer) ish maydoni, dashboardlar, store-check | `protected/modules/adt/controllers/` |
| dashboard | Supervayzer jonli plitkalari va har-agent drill-down | `protected/modules/dashboard/` |
| rating | Har-oy KPI shablonlari, vazifalar va chegara darajalari | `protected/modules/rating/` |
| payment / finans | O'zgaruvchan to'lov hisoblash, bonus jurnali, hisob-kitob | `protected/modules/payment/`, `protected/modules/finans/` |
| sd-cs report | Barcha dilerlar bo'ylab HQ-keng KPI yig'imlari | sd-cs `modules/report/` |

## Boshidan oxirigacha ketma-ketlik

```mermaid
sequenceDiagram
    autonumber
    actor Agent as Agent
    actor Supervisor as Supervayzer
    actor HQ as HQ ops
    participant Mobile as Mob. ilova
    participant API as api3 AuditorController
    participant Visit as Visit qatori
    participant Gps as Gps jadvali
    participant Audit as audit / adt
    participant Dash as dashboard
    participant Rating as rating
    participant Pay as payment / finans
    participant CS as sd-cs report

    Note over Agent,Mobile: Kun boshlanadi — rejalashtiruvchi tunda allaqachon rejalashtirilgan Visit qatorlarini yaratdi
    Agent->>Mobile: Marshrutni ochish, savdo nuqtasini bosish
    Mobile->>API: POST /api3/auditor/checkIn (lat, lon)
    API->>Gps: Gps qatorini kiritish (qurilma tomonidagi GPS_STATUS)
    API->>Visit: return_model(agent, client, date)
    Note over Visit: PLANED=1, VISITED=0, GPS_STATUS=0

    Agent->>Mobile: Suratlarga olish (javon, sovutgich, narx yorliqlari)
    Mobile->>API: POST /api3/auditor/setphoto (multipart)
    API->>Audit: audit/photoReport ostida suratlarni saqlash
    API->>Visit: setVisited — VISITED=1, PHOTO=1
    Note over Visit: masofa hisoblandi, GPS_STATUS = 10 yoki 5

    Agent->>Mobile: So'rovnoma savollariga javob berish
    Mobile->>API: POST /api3/auditor/pollResult
    API->>Visit: POLL=1
    API->>Audit: PollResult qatorlarini saqlash

    Agent->>Mobile: Auditga javob berish (SKU mavjudligi, fasing soni)
    Mobile->>API: POST /api3/auditor/auditResult
    API->>Visit: AUDIT=1
    API->>Audit: AuditResult qatorlarini saqlash

    alt Savdo nuqtasi yopiq — agent o'tkazib yuboradi
        Agent->>Mobile: O'tkazib yuborish, sabab tanlash
        Mobile->>API: POST /api3/auditor/commentResult yoki noteResult
        API->>Visit: REJECT=1 (POLL=0 AND AUDIT=0 bo'lganda)
    else Tashrif tugagan
        Agent->>Mobile: Tashrifni tugatishni bosish
        Mobile->>API: har qanday yakuniy harakat CHECK_OUT_TIME ni qo'yadi
    end

    Note over Supervisor,Dash: O'sha kuni — supervayzer ko'rib chiqadi
    Supervisor->>Dash: Tashriflar dashboardini ochish
    Dash->>Visit: PLANED, VISITED, GPS_STATUS, PHOTO, AUDIT o'qish
    Dash->>Audit: photoReport navbatini o'qish
    Supervisor->>Audit: Har bir suratni tasdiqlash yoki rad etish
    Audit->>Audit: PhotoReport.STATUS = approved yoki rejected

    Note over Rating,Pay: Oy oxiri yig'imi
    Rating->>Visit: VISITED=1 AND GPS_STATUS=10 ni sanash
    Rating->>Audit: surat-tasdiqlash darajasi
    Rating->>Rating: haqiqiyni KpiTask.VALUE bilan solishtirish
    Rating->>Rating: MARK..MARK7 bonus darajasini tanlash
    Rating->>Pay: har agent uchun bonus summasini chiqarish
    Pay->>Pay: bonus jurnali yozuvini joylashtirish

    CS->>Rating: agent bo'yicha KPIni tortish (sd-cs report)
    HQ->>CS: HQ-keng KPI leaderboardni ko'rib chiqish
```

## Bosqichma-bosqich tavsif

### Bosqich 1 — Rejalashtiruvchi kunni sepadi (tunda cron)

Agent uyg'onishidan oldin, `api/CronVisitController` allaqachon marshrut rejasi bo'ylab o'tib, har agent va bugun rejalashtirilgan har mijoz uchun bittadan `Visit` qatorini yaratgan. Har bir qator `PLANED = 1`, `VISITED = 0`, `GPS_STATUS = 0`, hech qanday natija bayroqlarisiz boshlanadi. Auditor tashriflari (11-rol) `VisitingAud` dan xuddi shu munosabatni oladi.

Agar agent bugungi rejada bo'lmagan savdo nuqtasiga tashrif buyursa, `Visit::return_model` birinchi harakatda dangasalik bilan rejalashtirilmagan qatorni (`PLANED = 0`) yaratadi.

### Bosqich 2 — Check-in (GPS olindi)

Agent savdo nuqtasi kartasini bosadi. Mobil ilova qurilmaning lat/lon bilan `api3/AuditorController::actionCheckIn` ni chaqiradi. Bu qurilma tomonidagi holat bilan `Gps` qatorini kiritadi (0 off, 1 on, 2 denied, 3 bad network, 4 unknown, 5 not_accurate). Bu hali `VISITED` ni o'zgartirmaydi — bu faqat samarali harakat (surat, so'rovnoma, audit, buyurtma) yuborilganda sodir bo'ladi.

### Bosqich 3 — Surat yuklash (javon, sovutgich, narx yorliqlari)

Suratlar `actionSetphoto` orqali keladi. Har bir surat `STATUS = 0` (ko'rib chiqish kutilmoqda) bilan `audit/PhotoReport` saqlashga tushadi. Tashrifning birinchi surati `setVisited` ni chaqiradi, u:

- `VISITED = 1` ni o'rnatadi.
- Tashrif qatorida `PHOTO = 1` ni o'rnatadi.
- `CHECK_IN_TIME` ni bo'sh bo'lsa qo'yadi.
- Agentning `LON`/`LAT` ni yozadi.
- Savdo nuqtasi pinidan `DISTANCE` ni hisoblaydi.
- Agar masofa 100 m dan kichik yoki teng bo'lsa `GPS_STATUS = 10` ni o'rnatadi, aks holda `5`. (To'liq GPS_STATUS jadvali uchun qarang [Tashrif hayot tsikli](/docs/concepts/visit-lifecycle).)

Bu hisoblash yopishqoq — `DISTANCE` bo'sh bo'lmaganidan keyin, keyingi harakatlar uni qayta hisoblamaydi.

### Bosqich 4 — So'rovnoma va audit yuborish

Agent so'rovnomaga javob beradi (ha-yo'q savollari, masalan, "raqobatchi X javonda bormi"). `actionPollResult` javoblarni `PollResult` ga saqlaydi va tashrifda `POLL = 1` ni o'rnatadi.

Agent keyin audit shakli orqali o'tadi (MMLdagi har qator uchun SKU mavjudligi, fasinglar, narx). `actionAuditResult` `AuditResult` qatorlarini yozadi va `AUDIT = 1` ni o'rnatadi. MML — dilerning minimum-must-list i — keyinroq **MML hit-rate** KPIsining asosi.

### Bosqich 5 — Tashrifni yopish yoki o'tkazib yuborish

Agentda ikkita terminal harakat bor:

- **Tashrifni normal tugatish**: keyingi har qanday yuk `CHECK_OUT_TIME` ni yangilaydi. Hech narsa qatorni aniq yopmaydi; "bajarildi" shunchaki "ko'proq harakatlar yo'q".
- **Savdo nuqtasini o'tkazib yuborish**: agent `actionCommentResult` yoki `actionNoteResult` orqali sababni yuboradi. Agar o'sha paytda `POLL = 0` AND `AUDIT = 0` bo'lsa, kod `REJECT = 1` ni o'rnatadi. Tashrif "agent keldi" deb sanab boriladi, lekin samarali natija bermadi.

`REJECT = 1` terminal emas — keyingi samarali yuk uni `setVisited` orqali tozalaydi.

### Bosqich 6 — Supervayzer ko'rib chiqish (o'sha kun yoki ertasi ertalab)

Supervayzer **adt Dashboard** ni (`adt/DashboardController`) ochadi. Dashboard `PLANED`, `GPS_STATUS`, `AUDIT`, `PHOTO`, `REJECT` ni o'qiydi va katakcha tortadi: agar `VISITED = 1 AND GPS_STATUS = 10` bo'lsa yashil, agar tashrif buyurilgan, lekin uzoq bo'lsa sarg'ish, agar tashrif buyurilmagan bo'lsa qizil.

Suratlar **foto-hisobot navbatiga** (`audit/PhotoReportController::actionAjax`) kiradi. Har bir surat uchun supervayzer yoki tasdiqlaydi (`STATUS = 1`), yoki sabab bilan rad etadi (`STATUS = 2`). Rad etilgan suratlar surat-tasdiqlash darajasiga sanalmaydi.

Noto'g'ri javoblar bilan so'rovnomalar va auditlar `audit/PollResultController` va `audit/AuditController` orqali belgilanishi mumkin. Bular yozuvlarni belgilaydi, lekin `VISITED` ni qaytarib olmaydi.

### Bosqich 7 — Kunlik va haftalik yig'imlar

`dashboard/` plitkalari va `adt/VisitReportController` Visitni Audit va PhotoReport bilan birlashtirib:

- rejalashtirilgan vs tashrif buyurilgan vs tashrif buyurilmagan tashriflarni
- AKB va OKB plitkalarini (qarang [AKB](/docs/concepts/akb))
- har-agent MML hit-rateni
- har-agent va har-savdo nuqtasi surat-tasdiqlash darajasini ko'rsatadi.

Bular jonli qayta-o'qishlar, snapshot emas — ular har sahifa yuklanishida qayta hisoblanadi.

### Bosqich 8 — Oy oxiri KPI muzlatish (rating moduli)

Oy oxirida supervayzer rating modulini ochadi. Har bir agentda `Kpi` qatori plyus bir nechta `KpiTask` qatori bor (qarang [KPI](/docs/concepts/kpi)). Har bir vazifa uchun rating Visit-Audit birlashmasidan agentning haqiqiy ko'rsatkichlarini o'qiydi:

- Buyurtmalar soni, daromad
- AKB, OKB
- Tashrif %, GPS-ishonchli tashrif %
- MML hit-rate
- Surat-tasdiqlash darajasi
- Brak %

Rating har bir haqiqiy ko'rsatkichni `KpiTaskTemplate` (`MARK..MARK7`) dagi yetti chegara bilan solishtiradi, mos keladigan bonus darajasini tanlaydi va bonus summasini yozadi.

Davr yopilganidan keyin (qarang [Davrni yopish](/docs/concepts/period-close) va [`period-close.md`](./period-close.md)), KPI ballari bloklanadi.

### Bosqich 9 — Bonus to'lash (payment / finans)

Rating **payment** moduliga topshiradi. Payment har agent uchun bonus jurnal yozuvini joylashtiradi, uni ish haqi paketiga bog'laydi va finans to'lov kunida kassa harakatini aks ettiradi.

### Bosqich 10 — HQ yig'imi (sd-cs report)

sd-cs read-replikasi har-diler KPI qatorlarini HQ-keng leaderboardga tortadi. HQ ops "Diler X" dan "Agent Y" ga, undan asosiy Visit-Audit birlashmasiga drill qila oladi — lekin ular hech narsani tahrirlay olmaydi, sd-cs faqat o'qish uchun.

## Holat o'zgarishlari

Bir Visit qatorining kun davomida o'zgarishi. Ustunlar `Visit` jadvalining ustunlari.

| Bosqich | PLANED | VISITED | GPS_STATUS | PHOTO | POLL | AUDIT | REJECT | Eslatma |
|---|---|---|---|---|---|---|---|---|
| 1 — rejalashtiruvchi sepish | 1 | 0 | 0 | 0 | 0 | 0 | 0 | tungi cron |
| 2 — check-in (faqat lat yoki lon) | 1 | 0 | 0 | 0 | 0 | 0 | 0 | Gps qatori kiritildi, Visit o'zgarmagan |
| 3 — birinchi surat | 1 | 1 | 10 yoki 5 | 1 | 0 | 0 | 0 | setVisited chaqirildi; DISTANCE bloklandi |
| 4a — so'rovnoma yuborildi | 1 | 1 | 10 yoki 5 | 1 | 1 | 0 | 0 | POLL bayrog'i o'zgaradi |
| 4b — audit yuborildi | 1 | 1 | 10 yoki 5 | 1 | 1 | 1 | 0 | AUDIT bayrog'i o'zgaradi |
| 5a — normal tugatish | 1 | 1 | 10 yoki 5 | 1 | 1 | 1 | 0 | CHECK_OUT_TIME qo'yildi |
| 5b — so'rovnomasiz yoki auditsiz o'tkazib yuborish | 1 | 0 | 0 | 0 | 0 | 0 | 1 | REJECT o'zgaradi |
| 6 — supervayzer ko'rib chiqadi | Visitda o'zgarmagan; PhotoReport.STATUS 0 dan 1 yoki 2 ga o'tadi |
| 8 — oy oxiri muzlatish | Visitda o'zgarmagan; Kpi.STATUS locked ga o'zgarishi mumkin, Closed qatori davrni qoplashi mumkin |

Qardosh-jadval holatlari:

| Jadval | Bosqich | Holat |
|---|---|---|
| Gps | 2 | yangi qator, qurilma GPS_STATUS 0..5 da |
| PhotoReport | 3 | har surat uchun yangi qator, STATUS = 0 |
| PhotoReport | 6 | STATUS = 1 (tasdiqlangan) yoki 2 (sabab bilan rad etilgan) |
| PollResult | 4a | har savol uchun yangi qatorlar |
| AuditResult | 4b | har SKU uchun yangi qatorlar |
| KpiTask | 8 | haqiqiy hisoblandi; bonus darajasi tanlandi; davr yopilganda qator locked deb belgilanadi |
| payment jurnali | 9 | bonus jurnali joylashtirildi |
| Closed | 8 | yangi qator bloklangan davrni qamrab oladi (qarang Davrni yopish) |

## Muvaffaqiyatsizlik rejimlari va tiklash

### Kech-sinxronlovchi agentlar tashriflarini yuklashdan oldin KPI muzlatish ishga tushadi

Marshrut o'rtasida ulanishni yo'qotgan mobil qurilma qaytib ulanganda tashriflarni yuklaydi — ehtimol ertasi kun. Agar supervayzer bu sinxronlash kelishidan oldin davrni yopsa, kech-keladigan tashriflar *yopilgan* oyga tushadi, lekin KPI uchun hisoblanmaydi.

Afzallik tartibida tiklash variantlari:

- Davr yopilishini oy oxiridan keyin bir-ikki kun ushlab turing, shunda kechikkan sinxronlash oynaga ega bo'ladi.
- Agar tashrif yopilgan davrga tushsa, rating modulining admin yo'li orqali qo'lda KPI tuzatishini topshiring (qarang [KPI](/docs/concepts/kpi)).
- Tashrifni o'chirmang yoki qayta postlamang; asl qator audit izi.

### Masofa darvozasi qonuniy tashrifni ishonchsiz deb belgilaydi (GPS_STATUS = 5)

`MIN_GPS_DISTANCE = 100 m` `Visit.php` da qattiq kodlangan. Katta-format savdo nuqtalari (omborlar, savdo markazlari) muntazam ravishda noto'g'ri pozitivlarni beradi. Supervayzer `GPS_STATUS` ni 5 dan 10 ga o'zgartira olmaydi — buning uchun kod yo'li yo'q. Tiklash mijozning kataloglardagi lat yoki lon ni moslashtirish va keyingi tashrifni kutish.

`isRequiredRadiusVisit` har-agent `radius_visit` orqali *qatiyroq* qilishi mumkin, lekin hech qachon kengaytira olmaydi.

### Agent marshrutdan ketgandan keyin surat rad etildi

Agar supervayzer ikki kun keyin suratni rad etsa, agent uni yopilgan tashrifdan qayta olmaydi. Tashrifning `PHOTO = 1` bayrog'i 0 ga qaytmaydi; faqat surat-tasdiqlash *darajasi* o'zgaradi (rad etilgan suratlar son ko'rsatkichidan istisno qilinadi). Bu ataylab — `VISITED` "agent u yerda edi" ni aks ettiradi, `PhotoReport.STATUS` "surat sifati" ni aks ettiradi.

### REJECT muvaffaqiyatli yuk bilan poyga

`REJECT = 1` terminal emas. Agar o'tkazib yuborish yuki va samarali yuk yaqin ketma-ketlikda kelsa, tartib muhim. `setVisited` samarali yo'lda `REJECT = 0` ni o'rnatadi. Agar samarali yuk birinchi qayta ishlanib, o'tkazib yuborish keyinroq kelsa, `REJECT` yana 1 ga o'zgaradi. Tiklash: har qanday samarali harakatni qayta yuboring; supervayzer eng so'nggi holatni ko'radi.

### Davr juda erta yopildi — hisob-kitob to'qnashadi

Agar moliya reyting dvigateli KPIni ishga tushirishdan oldin davrni yopsa, bonus jurnali yopilgan oyga post qila olmaydi. Payment moduli "Buyurtma yopilgan davrda — tahrirlab bo'lmaydi" kabi tekshirish xatosini ko'taradi (o'xshash naqsh). Tiklash: davrni oching (admin yo'li), ratingga tugashga ruxsat bering, jurnalni postlang, qayta yoping.

### Supervayzer suratni tasdiqladi, lekin metadanlarni tekshirmadi

Suratlar EXIF-tozalangan tasvir ma'lumotlari plyus tashrifning `CHECK_IN_TIME` va lat yoki lon ni olib yuradi. Agar supervayzer lat yoki lon savdo nuqtasi ichida tushishini tekshirmasdan ko'r ko'rona tasdiqlasa, agent uzoqda turib (`GPS_STATUS = 5`) surat-tasdiqlash darajasi bilan o'ynashi mumkin. Yumshatish ko'rib chiqish jarayoni, kod emas — dashboarddagi `gps_visited` hisoblash ishonchli va shubhalini ajratadi.

### KPI shablonlari oy o'rtasida o'zgartirildi

Agar admin oy o'rtasida `KpiTaskTemplate` ni (`MARK` chegarasini yoki filtrni o'zgartirsa) tahrirlasa, o'zgarish darhol barcha baholanmagan agentlarga qo'llaniladi. Shablon versiyasi yo'q. Tiklash: oy o'rtasida shablonlarni o'zgartirmang; agar amalga oshishi kerak bo'lsa, kesish sanasini rating yozuvlarida hujjatlashtiring.

### Auditor (11-rol) boshqa jadvalga tashrif buyuradi

Dala auditorlari (`User` da `ROLE = 11`) savdo agentlaridan (`ROLE = 4`) alohida populyatsiya. Ularning rejasi `VisitingAud` da yashaydi, ularning tashriflari xuddi shu `Visit` qator sxemasini oladi, lekin `ROLE = 11` bilan. Supervayzerning adt dashboardi ularni alohida guruhlaydi. Agar auditor tashrifi savdo agenti ostida noto'g'ri fayllansa (kam — oy o'rtasida rol o'zgarganda sodir bo'ladi), KPI bu agentda ikki marta yoki nol bo'lib hisoblanadi. Tiklash: admin yo'lidan tashrifning `ROLE` ni qayta-shtampa qilish; KPI bundan keyin qayta ishlaydi.

### Surat yuklash check-in bilan poyga

Agar agentning qurilmasi check-inda oflayn, lekin birinchi suratda onlayn bo'lsa, `setVisited` ni ishga tushiradigan va `DISTANCE` ni yozadigan surat yuklash. Surat yuklash yukidagi lat yoki lon — GPS-ishonch hukmi hisoblanadigan narsa, check-in lat yoki lon emas. Agar agent tap-check-in va birinchi-surat o'rtasida harakatlangan bo'lsa (masalan, do'konning orqasiga), suratning pini bir necha metr farq qilishi mumkin va hukm o'zgarishi mumkin. Tiklash yo'li yo'q; tashrifning `DISTANCE` birinchi bo'sh bo'lmagan yozuvdan keyin yopishqoq.

### Audit shaklida serverda majburiy savollarni bajarish yo'q

Mobil ilova yuborishdan oldin majburiy savollar javob berilganini tekshiradi, lekin server tomoni qisman `AuditResult` qatorlarini qabul qiladi. Jeyl-broken yoki eskirgan ilova 30 dan 1 ta savol to'ldirilgan auditni yuborib, `AUDIT = 1` ni o'rnatib, AUDIT natija bayrog'i bilan o'ynashi mumkin. Supervayzerning audit ko'rib chiqishi (`audit/AuditController::actionVisits`) bu tuzoq — ular har savol uchun `AuditResult` hisobini o'qiydi. Yumshatish: faqat `AUDIT = 1` ga ishonmang; KPI shablonlari shuningdek `count(AuditResult) >= N` ni tekshirishi kerak.

### Bir nechta supervayzerlar suratlarni tasdiqlashadi

Agar ikki supervayzer bir vaqtning o'zida xuddi shu surat navbatini ko'rib chiqsa, oxirgi yozuv g'alaba qozonadi. `PhotoReport.STATUS` optimistik blokirovkasiz bir-qator yangilanishi. Tiklash: har savdo nuqtasi chelagiga bitta supervayzer tayinlash, yoki poygani qabul qilish. Audit izi (`UPDATE_BY`, `UPDATE_AT`) kim oxirgi qaror qabul qilganini ko'rsatadi.

## Ishlash bo'yicha mulohazalar

Visit jadvali har filial uchun `agents × clients × days_per_month` qator bilan o'sadi — o'rta diler uchun bu taxminan 50 × 500 × 22 = 550 000 qator/oy, plyus har tashrif uchun 5–10 suratdagi PhotoReport, plyus har tashrif uchun 10–30 qatordagi AuditResult. Visit ni AuditResult bilan, PhotoReport bilan birlashtirgan hisobotlar mos ravishda `(DILER_ID, DATE)` va `(VISIT_ID)` da indekslanishi kerak, aks holda supervayzerning kunlik dashboardi oyning 20-kuniga vaqt o'tib ketadi. Rating dvigatelining oy oxiri ishi tizimdagi eng og'ir o'qish; uni tunga rejalashtiring va filiallar bo'ylab seriyalashtiring.

## Shuningdek qarang

- [Tashrif hayot tsikli](/docs/concepts/visit-lifecycle) — GPS_STATUS holat mashinasi batafsil.
- [Audit hayot tsikli](/docs/concepts/audit-lifecycle) — tashrif ichidagi bitta audit shakli yuborilishi nima qiladi.
- [AKB](/docs/concepts/akb) — aktiv mijoz sifatida nima sanaladi.
- [KPI](/docs/concepts/kpi) — yetti-darajali bonus modeli.
- [Davrni yopish](/docs/concepts/period-close) — kitoblar qachon bloklanadi.
- [Davrni yopish oqimi](./period-close.md) — modullar bo'ylab oy oxiri mexanikasi.
- [audit va adt modullari](/docs/modules/audit-adt)
- [rating moduli](/docs/modules/rating)
- [api3 mobile ma'lumotnomasi](/docs/api/api-v3-mobile/auditor)
- Manba fayllar:
  - `protected/modules/api3/controllers/AuditorController.php`
  - `protected/models/Visit.php`
  - `protected/modules/audit/controllers/PhotoReportController.php`
  - `protected/modules/adt/controllers/DashboardController.php`
  - `protected/modules/rating/`
  - `protected/modules/payment/`
