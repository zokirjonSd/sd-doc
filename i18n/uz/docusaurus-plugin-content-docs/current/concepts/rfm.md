---
title: RFM — Recency, Frequency, Monetary
sidebar_position: 4
audience: All
summary: Har bir savdo nuqtasini ular qanchalik yaqinda, qanchalik tez-tez va qancha sotib olishi bo'yicha baholaydigan mijozlar segmentatsiya naqshi.
topics: [concept, reports, segmentation]
---

# RFM — Recency, Frequency, Monetary

> **Qisqacha** — **RFM** har bir savdo nuqtasini uchta raqam bo'yicha baholaydi — ular qanchalik *Yaqinda* (Recency) sotib oldi, qanchalik *Tez-tez* (Frequency) sotib oladi va qancha *Pul* (Monetary) sarflaydi — va har birini 1–5 segmentlarga ajratadi. Natija 555 = "eng yaxshi mijoz", 111 = "tushib qolgan va arzimas". sd-main buni `report/rfm` kontrollerida hisoblaydi.

## Bu nima

RFM — bu 1990-yillarga borib taqaladigan marketing sanoati segmentatsiya usuli. U mijozning tranzaksiya tarixini uchta butun songa (1–5 har biri) siqadi:

- **Recency (R)** — *oxirgi xariddan beri kunlar* (kichikroq — yaxshiroq).
- **Frequency (F)** — *davr ichidagi buyurtmalar soni*.
- **Monetary (M)** — *davr ichidagi umumiy sarflar*.

Har bir o'q **kvintillarga ajratiladi**: eng ko'p sarflanadigan top 20% savdo nuqtalari M=5 oladi, keyingi 20% M=4 va hokazo. Uchta raqamni birlashtiring va siz `555` (har bir o'q bo'yicha top daraja) yoki `111` (tushib qolgan, kam tez-tez, kam sarflaydigan) kabi kodlarni olasiz.

Naqsh universal — RFM da SalesDoctor ga xos hech narsa yo'q; sd-main shunchaki uni hisobot sifatida o'rab qo'yadi, shunda distributsiya menejerlari uni o'z marshrutiga qarshi aylantirishi mumkin.

## Nima uchun muhim

Mijozlarning yalang'och ro'yxati savdo menejeriga *qaysi* mijozlarni quvish kerakligi haqida hech narsa aytmaydi. RFM uchta aniq muammoni hal qiladi:

1. **Agentni qayerga itarish.** R=1, F=5, M=5 mijoz endigina sotib olishni to'xtatdi; ertaga tashrif buyuring.
2. **Nimani targ'ib qilish.** R=5, F=5, M=1 savdo nuqtalari sodiq, lekin kam sarflaydi — kattaroq SKU ni itaring.
3. **Nimani tashlash.** R=1, F=1, M=1 savdo nuqtalari — o'lik yuk; ularni marshrutdan olib tashlang.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Hisobot kontrolleri | `RfmController` | `protected/modules/report/controllers/RfmController.php` |
| Web marshrutlar | `/report/rfm/index`, `/report/rfm/getData`, `/report/rfm/setSettings`, `/report/rfm/updateReport`, `/report/rfm/deleteReport` | Jami 5 ta harakat |
| Indeks RBAC | `operation.reports.classificationRFM` | Boshqa harakatlar kirishni meros qiladi |
| Manba ma'lumotlari | Davr va filial bo'yicha filtrlangan `d0_order` ustidagi yig'indilar | `CLIENT_ID` bo'yicha guruhlangan |

Hisobot interaktiv: menejer sozlamalarni saqlashi mumkin (`setSettings`) — kovacha chegaralari, davr, kiritilgan statuslar — va yaratilgan snapshotni saqlashi mumkin (`updateReport`).

## Misol

`/report/rfm/index` dan misol qator:

| Mijoz | Oxirgi buyurtma | Buyurtmalar | Tushum | R | F | M | Kod |
|---|---|---|---|---|---|---|---|
| Korzinka Yunusabad-3 | 2 kun oldin | 18 | 24 800 000 | 5 | 5 | 5 | **555** |
| Magazin Yangiyer | 92 kun oldin | 1 | 240 000 | 1 | 1 | 1 | **111** |
| Aladdin Market | 11 kun oldin | 7 | 4 200 000 | 4 | 3 | 3 | **433** |

Kodlarni o'qish:

- **555** — yuqori qiymatli sodiq mijoz; bonus darajasi bilan himoya qiling.
- **111** — tushib qolgan va arzimas; marshrutdan olib tashlashni ko'rib chiqing.
- **155** — katta sarflovchi, lekin sotib olishni to'xtatdi — top-ustuvor qaytarish.

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| RFM kodi — mijoz reytingi | Kod — bu uchta mustaqil metrikaning *binar* tarqalishi. 543 kodli ikkita savdo nuqtasi mutlaq tushumda juda farq qilishi mumkin. |
| Yuqori F doim yaxshiroq degani | F=5 lekin R=1 bo'lgan savdo nuqtasi tarixga qaramay sovub qoldi. Doim R ni F yonida o'qing. |
| AKB ≈ RFM | AKB — bu *son* (bu davrda ha/yo'q); RFM — bu *segmentatsiya* (qanchalik kuchli / qanchalik yaqinda / qanchalik katta). |
| RFM real vaqtda yangilanadi | Bu snapshot. Yangilash uchun `updateReport` ni qayta ishga tushiring; qiymatlar real vaqt emas. |

## Bog'liq tushunchalar

- [AKB](./akb.md) — sotib olgan savdo nuqtalari soni.
- [Savdo nuqtasi](./outlet.md)
- [KPI](./kpi.md)
- [Report moduli ma'lumotnomasi](../modules/report)
