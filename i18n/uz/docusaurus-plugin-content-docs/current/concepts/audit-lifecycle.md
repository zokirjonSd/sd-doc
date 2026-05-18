---
title: Audit hayot sikli (ADT)
sidebar_position: 14
audience: All
summary: Audit jo'natmasida aniq STATUS ustuni yo'q. Uning holati uchta qator bo'ylab kodlangan — Visit.AUDIT (bayroq), AdtAuditResult (mavjudligi) va AdtAuditResultData (mahsulot bo'yicha to'ldirish sifati). "Tasdiqlash" yo'li — supervayzer tomonidan /adt/visit/updateAudit orqali AdtAuditResultData ni tahrirlash.
topics: [concept, audit, mobile, supervisor]
---

# Audit hayot sikli (ADT)

> **Qisqacha** — Order, Trip va PaymentTransfer dan farqli o'laroq, ADT (savdo nuqtasi auditi) jo'natmasida `STATUS` ustuni **yo'q**. Uning hayot sikli yashirin: audit `Visit`, `AdtAuditResult` va `AdtAuditResultData` qatorlarining *mavjudligi va mazmuni* orqali *rejalashtirilgan* → *jo'natilgan* → *tahrirlangan* bosqichlardan o'tadi. Supervayzer "tasdiqlash"i `/adt/visit/updateAudit` orqali audit ma'lumotlarini tahrirlash bilan amalga oshiriladi — approve/reject tugmasi yo'q. Holat ustunini kutmang; qatorlarni o'qing.

## Bu nima

Audit moduli — ichki nomi **ADT** (Audit / Audit) — agent yoki auditor tomonidan tashrif paytida savdo nuqtasining tuzilgan baholashini qayd qiladi. Har bir rejalashtirilgan audit shabloni (`AdtAudit`) bo'yicha dala xodimi to'ldiradi:

- Har bir mahsulot uchun **facing** (javondagi soni) — `AdtAuditResultData.FACE`
- Har bir mahsulot uchun **narx** — `AdtAuditResultData.PRICE`
- Har bir mahsulot uchun **oxirgi tashrifdan beri sotilgan** — `AdtAuditResultData.SOLD`
- Har bir mahsulot uchun **ombor** (orqa xona zaxirasi) — `AdtAuditResultData.STORE`
- Har bir mahsulot uchun **mavjud / qolmagan** bayroqlari — `AdtAuditResultData.AVAILABLE`, `OUT_OF_STOCK`

Plyus ixtiyoriy fotosuratlar, so'rovlar (`AdtPollResult`), eslatmalar (`AdtNoteResult`) va izohlar (`AdtCommentResult`) — har biri o'z jadvalida.

Audit jo'natmasi **Visit qatoriga bog'langan**: `AdtAuditResult.VISIT_ID` null emas. Bir tashrif bir nechta `AdtAuditResult` qatorini olib yurishi mumkin (agent bajargan har bir shablon uchun bittadan).

## Nima uchun "STATUS ustuni yo'q"

Audit holati uchta parallel signaldan o'qiladi:

| Signal | Anglatadigan "holat" |
|---|---|
| `Visit` qatori mavjud, `AUDIT = 0` | **rejalashtirilgan, hali bajarilmagan** |
| `Visit.AUDIT = 1`, `AdtAuditResult` qatori yo'q | nomuvofiq — bo'lmasligi kerak (rejalashtiruvchi bug) |
| `Visit.AUDIT = 1`, `AdtAuditResult` qatori bor, barcha `AdtAuditResultData.FACE/PRICE/SOLD/STORE` null va `AVAILABLE = 0` | **jo'natilgan, mavjud emas deb belgilangan** (agent "mahsulot yo'q" deb qayd qildi) |
| `Visit.AUDIT = 1`, ma'lumotlar to'ldirilgan, `UPDATE_BY` bo'sh | **jo'natilgan, supervayzer tekshiruvini kutmoqda** |
| `Visit.AUDIT = 1`, `AdtAuditResultData.UPDATE_BY` o'rnatilgan | **supervayzer tomonidan tahrirlangan / tuzatilgan** (de-fakto "tahrirlar bilan tasdiqlangan") |
| `Visit.REJECT = 1`, `AdtAuditResult` qatori yo'q | **rad etilgan** — agent tashrif buyurgan, lekin audit qilmagan |

Bu mo'rt, lekin haqiqiy model. Keyinroq aniq `STATUS` qo'shadigan har kim bu signallarga qarshi migratsiya qilishi kerak.

## Ikki versiya: v1 retail audit vs v2 (AdtAudit fullReport)

Kod bazasida retail auditning **ikkita parallel amalga oshirilishi** mavjud:

- **v1** — `modules/adt/views/retail/*`, `modules/adt/controllers/RetailController.php`. Eski statik shablon yo'li.
- **v2** — `modules/adt/views/adtAudit/*`, `modules/adt/controllers/AdtAuditController.php`. `AdtAudit`, `AdtAuditProducts`, `AdtAuditUsers` konfiguratsiya jadvallaridan foydalanadigan yangi shablon-konstruktor yo'li.

`AdtReports::getItems()` ikkala menyu yozuvini ham ko'rsatadi ("Retail audit" vs "Retail audit 2"). Ular *bir xil* `AdtAuditResult` / `AdtAuditResultData` jadvallariga yozadi, lekin shablon bog'lanishini boshqacha quradi. Quyidagi hayot sikli ikkalasiga ham tegishli — farq faqat *qaysi* mahsulotlar va *qaysi* tekshiruvlar (`FACE_CHECK`, `PRICE_CHECK`, `SOLD_CHECK`, `STORE_CHECK`) majburiy ekanligini belgilaydigan konfiguratsiya qatorida.

## Holat diagrammasi

```mermaid
stateDiagram-v2
    [*] --> planned : VisitingAud cron\nyoki agent marshrutida audit
    planned --> submitted : api3/AuditorController\nactionAuditResult
    planned --> rejected : actionCommentResult / actionNoteResult\nPOLL=0 AND AUDIT=0 bilan
    submitted --> edited : POST /adt/visit/updateAudit\n(supervayzer AdtAuditResultData ni tahrir qiladi)
    submitted --> [*]
    edited --> edited : keyingi supervayzer tahrirlari
    edited --> [*]
    rejected --> submitted : kech audit yuk keladi\n(REJECT tozalanadi, AUDIT=1)
    rejected --> [*]
```

## O'tishlar

| Dan | → Ga | Trigger | Aktor | Yon ta'sirlar |
|---|---|---|---|---|
| *(yo'q)* | **planned** | `CronVisitController` (rejalashtiruvchi) yoki bugungi hafta kuniga mos `VisitingAud` qatori (rol 11 auditor) | Tizim | `PLANED = 1`, `AUDIT = 0`, `STORE_CHECK = 0` bilan `Visit` qatori yaratiladi. Auditor-rol tashriflari `ROLE = 11` ishlatadi; savdo agenti auditlari `ROLE = 4` ishlatadi. |
| **planned** | **submitted** | `api3/AuditorController::actionAuditResult` (asosiy audit jo'natish endpointi) | Agent / Auditor (mobil) | Har bir jo'natilgan audit uchun: `Visit.AUDIT = 1`, `Visit.STORE_CHECK = 1`, `Visit.REJECT = 0` (majburiy tozalanadi). `TOKEN, AUDIT_ID, CLIENT_ID, VISIT_ID, POSITION_ID, USER_ID` bilan yangi `AdtAuditResult` qatori. Audit shablonidagi har bir mahsulot uchun `AdtAuditResultData` qatori yoziladi — yoki taqdim etilgan `price/face/sold/store/available` bilan (mahsulot javonda bo'lsa) yoki `AVAILABLE = 0, OUT_OF_STOCK = 0/1` bilan (yo'q bo'lsa). `TOKEN + AUDIT_ID + CLIENT_ID + DATE(DATE)` bo'yicha dedup qilinadi: bir xil token bilan qayta yuborish — no-op. Agar bu auditorning kunlik birinchi tashrifi bo'lsa, `TelegramReport::firstVisitSvr` ham ishga tushadi. |
| **planned** | **rejected** | `api3/AuditorController::actionCommentResult` yoki `actionNoteResult` `POLL = 0` va `AUDIT = 0` bo'lgan tashrifda chaqirilganda | Auditor / Agent | `Visit.REJECT = 1`. Auditor izoh yoki eslatma qoldirdi, lekin auditni to'ldirmadi. `AdtAuditResult` yaratilmaydi. |
| **submitted** | **edited** | Audit-tafsilot veb ko'rinishidan `POST /adt/visit/updateAudit` | Supervayzer / Menejer / Admin (`audit.visit.updateAudit` bo'yicha veb RBAC) | Har bir tegilgan mahsulot uchun `AdtAuditResultData.FACE/PRICE/SOLD/STORE` supervayzer qiymatlari bilan qayta yoziladi **YOKI** tozalanadi va payloaddagi `available` o'zgartirgichiga qarab `OUT_OF_STOCK` o'rnatiladi. Har bir tegilgan qatorda `UPDATE_BY` muhrlanadi. Ota `AdtAuditResult` da o'tish yo'q — faqat mahsulot bo'yicha ma'lumotlar qatorlari o'zgaradi. "Tasdiqlandi" bayrog'i yozilmaydi — *tahrirlash fakti* o'zi audit izi. |
| **submitted** | **resubmitted** | **Bir xil** `TOKEN + AUDIT_ID + CLIENT_ID + DATE` bilan takroriy `actionAuditResult` | Agent / Auditor | No-op (siklda erta chiqish `continue`). Mobil qayta urinishlar idempotent. |
| **submitted** | **resubmitted-different-token** | **Boshqa** `TOKEN`, lekin bir xil `CLIENT_ID + DATE` bilan `actionAuditResult` | Agent / Auditor | **Ikkinchi** `AdtAuditResult` qatori yaratiladi — ikkalasi ham birga yashaydi. Hisobotlar token bo'yicha dedup qilishi kerak. |
| **rejected** | **submitted** | Avval rad etilgan tashrifga kech `actionAuditResult` yuk keladi | Auditor | `Visit.REJECT` `0` ga qayta yoziladi va `AUDIT = 1` o'rnatiladi; `AdtAuditResult` yaratiladi. Rad etish jimgina o'chiriladi. |
| **edited** | **edited** | Takroriy `/adt/visit/updateAudit` chaqiruvlari | Supervayzer | Har bir chaqiruv qiymatlarni qayta yozishi mumkin; `UPDATE_BY` yangilanadi. `AdtAuditResultData` da tahrirlar tarixi jadvali yo'q. |
| **submitted / edited** | *(har qanday)* | — | — | **Normal oqimlarda hech qanday kod yo'li `AdtAuditResult` ni o'chirmaydi**. Qattiq o'chirish — faqat admin to'g'ridan-to'g'ri DB orqali. |

> **Approve / reject UI: qayerda?** U yo'q. "Supervayzer tekshiruvi" qadami — bu holat almashtirish emas, balki ma'lumotlarni *tahrirlash* harakati. Agar supervayzer hech narsani o'zgartirmasa, audit yashirin tarzda to'g'ri deb hisoblanadi; agar qiymatlarni o'zgartirsa — tahrir yagona belgi.

## Qayerda ishlatiladi

| Iste'molchi | O'qiydi | Nima uchun |
|---|---|---|
| `modules/adt/controllers/VisitController` (`actionDetail`, `actionView`, `actionUpdateAudit`) | `Visit.AUDIT`, `AdtAuditResult`, `AdtAuditResultData` | Supervayzer tafsilot sahifasi — `edited` uchun ham yagona holat o'tish sirti. |
| `modules/adt/controllers/RetailController` (v1) | Audit shabloni bo'yicha qo'shilgan `AdtAuditResultData` qatorlari | Klassik retail-audit hisoboti. |
| `modules/adt/controllers/AdtAuditController` (v2) | Bir xil ma'lumotlar, plus `AdtAuditUsers`/`AdtAuditProducts` konfiguratsiya | Yangi retail-audit hisoboti ("fullReport"). |
| `modules/adt/controllers/StoreCheckController`, `PriceController`, `MonthlyController`, `MixReportController` | `AdtAuditResultData` qatorlari | Maxsus kesim hisobotlari (faqat narx, faqat zaxira va h.k.). |
| `modules/adt/controllers/DashboardController` | `Visit.AUDIT`, `Visit.PHOTO`, `Visit.GPS_STATUS` | Supervayzerning kunlik muvofiqlik paneli. |
| `models/Visit.php` (`dashboard`) | `Visit.AUDIT` | Rejalashtirilgan auditlar bajarilgan KPI hisoblagichi. |
| `api3/AuditorController` | Yuqoridagi hammasini o'qish + yozish | Mobil auditor sinxronlash. |

## Cheka holatlar va tuzoqlar

- **Approve / reject tugmasi yo'q.** Tasdiqlash workflowini izlayotgan har bir kishi behuda qidiradi. Supervayzerning vositasi — tahrirlash formasi, bu "tasdiqlash" ga eng yaqin narsa.
- **Tahrirlar buzg'unchi.** `AdtAuditResultData` joyida qayta yoziladi; agentning asl qiymatlari saqlanmaydi. Soyali tarix jadvali yo'q. Agent jo'natgan vs supervayzer tahrirlagan qiymatlarni solishtirishi kerak QA workflowlari tahrirdan oldin eksport qilishi kerak.
- **`UPDATE_BY` — yagona tekshiruv belgisi.** "Necha audit tekshirildi" deb hisoblashga harakat qiladigan hisobotlar `AdtAuditResultData.UPDATE_BY IS NOT NULL` ni tekshirishi kerak — audit bo'yicha `reviewed` bayrog'i yo'q.
- **Rad etilgan audit jimgina rad etilmagan bo'lishi mumkin.** Agar agent reject belgilashidan keyin qayta sinxronlashtirsa, tashrifdagi `REJECT = 1` tozalanadi. "Audit rad etildi, keyin yo'qoldi" tekshiruvlari odatda shu yerga olib keladi.
- **Bir xil client+date uchun ikkita `AdtAuditResult` qatori birga yashashi mumkin.** Mobil token dedup qiladi; turli tokenlar dedup qilmaydi. `TOKEN` ni qo'shmasdan (CLIENT, DATE) bo'yicha jamlanadigan hisobotlar ikki marta hisoblaydi.
- **Yo'q mahsulotlar uchun `AdtAuditResultData` *ham yoziladi*.** Mahsulot javonda yo'q bo'lganda, `AVAILABLE = 0` qatori baribir yaratiladi — yo'qligi qayd qilinadi, nazarda tutilmaydi. Faqat mavjud mahsulotlarni hisoblash uchun qo'shilishlar `WHERE AVAILABLE = 1` bo'lishi kerak.
- **v1 va v2 bir xil jadvallardan foydalanadi.** Ham `retail` (v1), ham `adtAudit/fullReport` (v2) `AdtAuditResult` ga yozadi/o'qiydi. Menyu ko'rinishini v1 dan v2 ga o'tkazgan diler bir xil ma'lumotlarni ko'radi — migratsiya kerak emas.
- **Yopiq davr himoyasi yo'q.** Orders dan farqli o'laroq, audit qatorlari [davr yopilishi](./period-close.md) bilan to'silmaydi. Yopilgan oy uchun kech audit yuk baribir yoziladi.

## Shuningdek qarang

- [Tashrif hayot sikli](./visit-lifecycle.md) — ota holat mashinasi; `Visit.AUDIT` — yuqoridagi bayroq.
- [Tashrif (check-in vs)](./visit.md) — sxema ma'lumotnomasi.
- [Audit moduli (ADT)](../modules/audit-adt) — modul darajasidagi hujjatlar.
- [Tashrif auditi — QA workflow](../quality/audit/visit-audit) — operator tomonidagi QA qo'llanmasi.
- Kod: `protected/models/AdtAudit.php`, `protected/models/AdtAuditResult.php`, `protected/models/AdtAuditResultData.php`, `protected/models/AdtReports.php`, `protected/modules/api3/controllers/AuditorController.php`, `protected/modules/adt/controllers/VisitController.php`, `protected/modules/adt/controllers/AdtAuditController.php`, `protected/modules/adt/controllers/RetailController.php`.
