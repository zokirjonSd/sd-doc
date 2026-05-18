---
title: Tashrif hayot sikli (GPS holat mashinasi)
sidebar_position: 12
audience: All
summary: Visit qatori planned → visited / not-visited / rejected dan o'tadi. GPS_STATUS — alohida o'q (10 = pin savdo nuqtasi yonida, 5 = pin uzoq, 0–4 = qurilma tomonidagi muammo) bo'lib, u tashrif KPI uchun hisoblanadimi yoki yo'qmi hal qiladi.
topics: [concept, mobile, audit, kpi]
---

# Tashrif hayot sikli

> **Qisqacha** — **Tashrif** yo rejalashtiruvchi tomonidan (`PLANED = 1`) yoki rejasiz agent kelib (`PLANED = 0`) yaratiladi. Keyin agent biror harakat qiladi (buyurtma / audit / so'rov / to'lov / store-check / rad etish). Bu harakat `VISITED = 1` ni va mos natija bayrog'ini muhrlaydi, plyus agent pini va mijoz pini orasidagi masofadan `GPS_STATUS` ni hisoblaydi. KPI tashrifni ishonchli deb hisoblash uchun **ham** `VISITED = 1` ga *ham* `GPS_STATUS = 10` ga qo'shiladi.

## Bu nima

Tashrif hayot sikli kod tomonidan alohida ishlanadigan **ikkita mustaqil o'qqa** ega:

1. **Faollik o'qi** — `PLANED`, `VISITED`, `REJECT`, plyus natija bayroqlari `ORDER / AUDIT / POLL / PHOTO / STORE_CHECK / PAYMENT / DELIVERY / ORDER_REPLACE / ORDER_DEFECT`. Bular qo'ng'iroq vaqtida *nima sodir bo'lganini* kuzatadi.
2. **GPS-ishonch o'qi** — `GPS_STATUS`. Bu tashrifning birinchi harakati qayd qilinganda agent haqiqatan savdo nuqtasida bo'lganmi yoki yo'qmi kuzatadi.

Ikkalasi ham mobil ilova payloadlarni jo'natganda oldinga harakatlanadi. Ikkalasi ham bir hovuch API harakatlari va cron ishi tomonidan yoziladi; sd-main da boshqa hech narsa ularni almashtirmaydi.

Shuningdek qarang: sxema darajasidagi kirish uchun [Tashrif (check-in vs)](./visit.md).

## GPS_STATUS qiymatlari (Visit qatori — Gps qatori emas)

| Qiymat | Ma'nosi | Qachon yoziladi |
|---|---|---|
| `0` | o'rnatilmagan / standart | Birinchi harakatdan oldin yangi qator. |
| `1` | mijoz koordinatalari yo'q | API payloadda `client_latitude` yoki `client_longitude` null edi. |
| `2` | agent koordinatalari yo'q | Tashrif qatorida hali `LON`/`LAT` yo'q edi (qurilma pin bermagan). |
| `5` | **tashrif buyurilmagan** — pin savdo nuqtasidan juda uzoq | `distance(client, visit) > Visit::MIN_GPS_DISTANCE` (100 metr). |
| `10` | **tashrif buyurilgan** — pin savdo nuqtasi yonida | `distance(client, visit) ≤ 100 m`. |

`MIN_GPS_DISTANCE` konstantasi `Visit.php` da (38-qator) va diler tomonidan **sozlanmaydi**. Per-agent override agent ilova konfiguratsiyasidan (`radius_visit`) `GpsService::isRequiredRadiusVisit` orqali keladi, u masofa darvozasi o'tgan bo'lsa ham tashrifning `VISITED` ni `0` ga tushirishi mumkin.

> **Gps qatorlari haqida eslatma.** Alohida `Gps` jadvalida ham `GPS_STATUS` ustuni butunlay boshqa qiymatlar to'plami bilan bor — `0 off / 1 on / 2 denied / 3 bad_network / 4 unknown/cancelled / 5 not_accurate` — `CreateGpsAction::getGpsStatus()` tomonidan ishlab chiqarilgan. Bu *qurilma tomonidagi* GPS holati, yuqoridagi tashrif-ishonch holati emas. Hisobotlarni o'qiganda ikkalasini chalkashtirib yubormang.

## Holat diagrammasi

```mermaid
stateDiagram-v2
    [*] --> planned : CronVisitController\ntungi rejalashtiruvchi
    [*] --> unplanned : return_model\nbirinchi agent harakatida
    planned --> visited : mobil harakat\n(buyurtma/audit/so'rov/foto/to'lov)
    unplanned --> visited : xuddi shu harakatlar
    planned --> not_visited : kun harakatsiz tugaydi
    visited --> not_visited : VISITED=0 tushirish\n(ombor/brak/foto qayta olish/radius)
    visited --> rejected : RejectController / buyurtma-bekor qilish\n(POLL=0 AND AUDIT=0)
    not_visited --> visited : keyinroq harakat keladi
    visited --> [*]
    not_visited --> [*]
    rejected --> [*]
```

`planned` va `unplanned` aslida alohida holat qiymatlari emas — ular shunchaki `PLANED = 1` vs `PLANED = 0`. Hayot sikli ostida `VISITED + REJECT + GPS_STATUS` bor.

## O'tishlar

| Dan | → Ga | Trigger | Aktor | Yon ta'sirlar |
|---|---|---|---|---|
| *(yo'q)* | **planned (`PLANED=1`)** | `api/CronVisitController` kechasi | Tizim (cron) | Agent × rejalashtirilgan mijoz × kun bo'yicha yangi Visit qatori, `Visiting` (marshrut rejasi) va hafta kunini qo'shadi. `VISITED = 0`, `GPS_STATUS = 0`. Auditor rol 11 tashriflari `VisitingAud` dan xuddi shunday yaratiladi. |
| *(yo'q)* | **unplanned (`PLANED=0`)** | Rejada bo'lmagan savdo nuqtasi uchun birinchi agent payloadda `Visit::return_model($agent, $client, $date)` | Agent (api3/api4 mobil orqali) | `PLANED = 0`, `ROLE = 4` bilan yangi Visit qatori. Keyinchalik, agar rejalashtiruvchi cron hozir rejada bo'lgan mijoz uchun mavjud rejasiz qatorni ko'rsa, u `PLANED` ni `1` ga almashtiradi. |
| **planned (`PLANED=0`)** | **planned (`PLANED=1`)** | Agent allaqachon hozir rejada bo'lgan mijoz uchun rejasiz tashrif topshirgan kunda `CronVisitController` qayta ishga tushadi | Tizim | `PLANED = 1` (`$model->PLANED = 1; $model->save()`). |
| har qanday | **visited (`VISITED=1`)** | `CreateOrderAction` / `CreateReplaceAction` / `CreateDefectAction` (api4) da `setVisited()`; shuningdek audit/poll topshirishda `api3/AuditorController`; shuningdek buyurtma yaratishda `api3/OrderController` | Agent | `VISITED = 1`; mos natija bayrog'ini o'rnatadi (`ORDER = 1`, `AUDIT = 1` va h.k.); `CHECK_IN_TIME` (erta hodisa) va `CHECK_OUT_TIME` (kech hodisa) muhrlaydi; qurilmadan `LON`/`LAT` yozadi; yuqoridagi jadvalga muvofiq `DISTANCE` va `GPS_STATUS` ni hisoblaydi. Idempotent — `setVisited` faqat `DISTANCE` hali bo'sh bo'lsa `DISTANCE`/`GPS_STATUS` ni qayta hisoblaydi. |
| **visited** | **not_visited (`VISITED=0`)** | Ba'zi muvaffaqiyatsizlik yo'llarida api3 dagi `DefectController`, `StockController`, `FinansController`, `PhotoController`; shuningdek ombor-orqaga qaytarish yo'llarida `OrderController`; shuningdek `GpsService::isRequiredRadiusVisit` false qaytarganda `CreateOrderAction` | Agent / Tizim | *O'rnatilgan* natija bayrog'ini saqlab `VISITED = 0`. Aslida yumshoq qaytarish. |
| **visited** | **rejected (`REJECT=1`)** | `api3/RejectController` (butun buyurtmani rad etish), `api3/OrderController` bekor qilish yo'li, `POLL = 0` va `AUDIT = 0` bo'lganda `AuditorController::actionCommentResult` / `actionNoteResult` | Agent / Auditor | `REJECT = 1`. Tashrif "agent u yerda edi" deb hisoblanadi, lekin samarali natija bermadi. |
| **planned** | **GPS_STATUS=10** | Agent harakati keladi, masofa ≤ 100 m | Agent | Ishonchli: tashrif KPI va `plan_gps_visited` uchun hisoblanadi. |
| **planned** | **GPS_STATUS=5** | Agent harakati keladi, masofa > 100 m | Agent | Ishonchsiz: tashrif `plan_gps_no_visited` deb hisoblanadi. Supervayzer override qilishi mumkin (quyida qarang). |
| **planned** | **GPS_STATUS=1 yoki 2** | Payloadda koordinatalar yo'q | Agent (mobil bug / fiks yo'q) | KPI `plan_gps_unknown` deb hisoblaydi. |
| **unplanned (har qanday GPS)** | **planned, `PLANED=1`** | `api3/AuditorController` supervayzer oqimi (`$visit->PLANED = 0` — supervayzer tomoni; admin/auditor uni qayta belgilashi mumkin) | Supervayzer / Auditor | Override yo'li — marshrutdan tashqari qo'ng'iroqni retroaktiv ravishda reja maxrajiga kiritish uchun `PLANED` ni almashtiradi. |

## Qayerda ishlatiladi

| Iste'molchi | O'qiydi | Nima uchun |
|---|---|---|
| `Visit::dashboard()` (model) | `PLANED`, `VISITED`, `ORDER`, `PHOTO` | KPI / qamrov plitalari. |
| `adt/DashboardController` | `PLANED`, `GPS_STATUS`, `AUDIT`, `PHOTO`, `REJECT` | Supervayzerning kunlik panel. |
| `api3/AuditorController` (`actionVisitsDashboard`) | `GPS_STATUS = 10` / `5` / boshqa | Supervayzerning agent bo'yicha tashrif sifati ko'rinishi. |
| `models/TelegramReport.php` (`firstVisit`) | `CHECK_IN_TIME` | Agentning kunlik birinchi to'xtashida Telegram xabarini itaradi. |
| `api/V2Controller` va `api/V4Controller` agent-tafsilot ekranlari | `GPS_STATUS = 10` → "gps_visit" bayrog'i | Mobil renderlash. |
| KPI moduli | `VISITED = 1 AND GPS_STATUS = 10` filtrlangan hisoblar | Reja-tashrif bajarish %, OKB-with-GPS. |
| AKB / OKB hisobotlari | `{{order}}` ga qo'shilgan `VISITED = 1` | [AKB](./akb.md) hisobi tashrifning `ORDER = 1` bayrog'iga darvoza. |
| `quality/audit/visit-audit` QA workflow | Barcha bayroqlar | Operator tomonidagi tekshirish yo'li. |

## Cheka holatlar va tuzoqlar

- **`VISITED = 1` va `GPS_STATUS = 5` qonuniy.** Agent *qaysidir* savdo nuqtasida edi — shunchaki `{{client}}` dagidan 100 m radiusda emas. Ularni shubhali deb hisoblang, yaroqsiz emas; auditorlar ularni ko'rib chiqadi.
- **`CHECK_IN_TIME` va `CHECK_OUT_TIME` bir marta o'rnatilmaydi, balki o'sib boradi.** `setVisited` qavsni kengaytiradi: eng erta hodisa check-in bo'ladi, eng kechi check-out bo'ladi. Kech audit payload `CHECK_OUT_TIME` ni soatlar oldinga siljitishi mumkin.
- **Masofa yopishqoq.** Bir marta `DISTANCE` bo'sh bo'lmaganida, hech qanday keyingi harakat `GPS_STATUS` ni qayta hisoblamaydi. Ikkala pinni ham bergan birinchi harakat butun tashrif uchun ishonch hukmini hal qiladi.
- **Supervayzer `PLANED` ni almashtirishi mumkin, lekin `GPS_STATUS` ni emas.** Hech qanday kod yo'li supervayzerga `GPS_STATUS = 5` ni `10` ga override qilishga ruxsat bermaydi. Nizolar mijozning lat/lon ni sozlash va keyingi tashrifni kutish bilan hal qilinadi.
- **`REJECT` haqiqiy terminal holat emas.** `REJECT = 1` qiladigan kod yo'llari hali ham bir xil qatorda keyingi harakatlarni qabul qilishi mumkin, ular `VISITED = 1` ni qayta muhrlaydi va `REJECT` ni tozalaydi (`CreateOrderAction::setVisited` `REJECT = 0` qiladi). Tartib muhim.
- **Ikkita `GPS_STATUS` ustuni.** `Visit.GPS_STATUS` (yuqoridagi ishonch hukmi) vs `Gps.GPS_STATUS` (qurilma holati). Ikkala jadvalga qo'shiladigan hisobotlar farqlashi kerak, aks holda noto'g'ri hisoblaydi.
- **Masofa darvozasi 100 m, hardcoded.** Katta savdo nuqtalari (omborlar, savdo markazlari) muntazam yolg'on ijobiylarni belgilaydi. Per-agent `radius_visit` `isRequiredRadiusVisit` orqali darvozani *toraytirishi* mumkin, lekin hech qachon kengaytira olmaydi.

## Shuningdek qarang

- [Tashrif (check-in vs)](./visit.md) — sxema va qator bo'yicha ustun ma'lumotnomasi.
- [Reys hayot sikli](./trip-lifecycle.md) — yetkazib berish tomonidagi holat mashinasi; tashriflar bu yuqorigi savdo tomonidagi ekvivalent.
- [Audit hayot sikli](./audit-lifecycle.md) — tashrif ichida audit shakli topshirilishi nima qiladi.
- [AKB](./akb.md) — "faol mijoz" nima deb hisoblanishi `VISITED` va `ORDER` ga bog'liq.
- [KPI](./kpi.md) — bonus darajasi qoidalari bu bayroqlarni o'qiydi.
- Kod: `protected/models/Visit.php`, `protected/modules/api/controllers/CronVisitController.php`, `protected/modules/api4/actions/agent/CreateOrderAction.php`, `protected/modules/api4/actions/RejectVisitAction.php`, `protected/modules/api4/actions/CreateGpsAction.php`, `protected/modules/api3/controllers/AuditorController.php`.
