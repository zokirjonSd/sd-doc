---
title: KPI (savdo / ekspeditor)
sidebar_position: 9
audience: All
summary: Agent / ekspeditor / supervayzer bo'yicha reja-fakt maqsadlari — bonus darajalari, oylik baholash.
topics: [concept, kpi, team]
---

# KPI — Key Performance Indicators

> **Qisqacha** — SalesDoctor da **KPI** — bu bir kishining bitta o'lchanadigan narsa bo'yicha oylik maqsadi (buyurtmalar soni, AKB, tushum, tashrif %, brak %, …). Har bir maqsad yetti **bonus darajasiga** ega: 5-darajaga erishish 100% to'lashi mumkin, 7-daraja 120% to'lashi mumkin. KPI mexanizmining v2 si (`KpiNewController`) joriy; v1 eskirgan.

## Bu nima

Bu tizimdagi KPI uchta qatlamga ega:

1. **`KpiTaskTemplate`** — bir o'lchanadigan narsaning *ta'rifi*. *"UZS dagi savdo summasi"*, *"AKB"*, *"Tashriflar soni"*. U `TASK_TYPE`, ixtiyoriy filtrlar (mahsulot, kategoriya, shahar, narx turi) va juftlangan foizlar bilan yetti chegara qiymatini (`MARK`, `MARK2`, …, `MARK7`) olib yuradi.
2. **`Kpi`** — bir oy uchun bitta *odamning* KPI si. `TEAM_TYPE` (agent / supervayzer / ekspeditor), `TEAM` (odamning id si), `DATE_FROM`, `DATE_TO` va `FIX_SALARY` asosini olib yuradi.
3. **`KpiTask`** — `Kpi` ning farzandi, bitta shablon uchun *maqsad qiymatini* saqlaydi (masalan, *"Agent X may oyida savdoda 50 000 000 UZS qilishi kerak"*).

Bir agent uchun oylik KPI shu sababli bitta `Kpi` qator plyus bir nechta `KpiTask` qatorlardir — har bir o'lchanadigan narsa uchun bittadan.

## Nima uchun muhim

KPI — bu diler o'zgaruvchan kompensatsiyani qanday to'laydi. Har oyda:

- Tizim faktlarni ishlatadi (qilingan tashriflar, erishilgan AKB, tushum, brak %).
- Faktlarni `KpiTask.VALUE` dagi maqsadlar bilan solishtiradi.
- Mos `KpiTaskTemplate` da bonus darajasini ko'rib chiqadi (fakt qaysi `MARK` dan oshib ketdi?).
- O'zgaruvchan to'lovni hisoblaydi.

KPI ham dala xulq-atvori uchun *majburlash funksiyasi*: tashrif % maqsadi 80% bo'lgan agent marshrutga rioya qilishga undaladi.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Shablon | `KpiTaskTemplate` (`d0_kpi_task_template`, 56 ustun) | Bitta metrika ta'rifi |
| Odam bo'yicha reja | `Kpi` (`d0_kpi`, 31 ustun) | Oyda har bir odam uchun bitta qator |
| Vazifa bo'yicha maqsad | `KpiTask` (`d0_kpi_task`, 42 ustun) | O'sha rejadagi har bir metrika uchun bitta qator |
| v2 kontroller | `KpiNewController` | Joriy amalga oshirilishi |
| v1 kontroller | (eskirgan) | Test rejalari v2 ga qaratilishi kerak |
| QA workflow | [KPI sozlash va ko'rinishlar](../quality/team/kpi-setup-and-views) | Operator qo'llanmasi |

`Kpi` dagi asosiy ustunlar: `KPI_ID, DILER_ID, NAME, KPI_TYPE, TEAM_TYPE, FIX_SALARY, TEAM, DATE_FROM, DATE_TO, MARK, MARK2..MARK7, ...`.

## Misol

Quticha tashqarisidan paydo bo'ladigan kanonik KPI metrikalari:

| TASK_TYPE | Nima o'lchaydi |
|---|---|
| Buyurtmalar soni | Agent olgan bekor qilinmagan buyurtmalar soni |
| Tushum (SUMMA) | Davr ichida `Order.SUMMA` yig'indisi |
| AKB | Kamida bitta to'langan buyurtmali noyob savdo nuqtalari |
| Tashrif % | Qilingan tashriflar / rejalashtirilgan tashriflar |
| Brak % | Brak deb belgilangan qatorlar / yetkazilgan qatorlar |
| Yig'ilgan naqd | Yig'ilgan to'lovlar yig'indisi (ekspeditorlar uchun) |

Bitta `KpiTaskTemplate` da daraja jadvali namunasi:

| Chegara | Qiymat | To'lov |
|---|---|---|
| MARK | 30 000 000 | 50% |
| MARK2 | 40 000 000 | 75% |
| MARK3 | 50 000 000 | 100% |
| MARK4 | 55 000 000 | 105% |
| MARK5 | 60 000 000 | 110% |
| MARK6 | 70 000 000 | 115% |
| MARK7 | 80 000 000 | 120% |

Agar agent may oyida 52 000 000 UZS qilsa, u MARK3 dan o'tadi → bu vazifa bo'yicha bonusning 100%.

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Bir Kpi = bir metrika | Bir `Kpi` qator — bu bir odam-oy; metrikalar bola `KpiTask` qatorlarda yashaydi. |
| Shablonlar hammaga tegishli | Shablonlar — *katalog yozuvlari*; faqat odamning `KpiTask` qatoriga ko'chirilganda ular maqsadga aylanadi. |
| Maqsadlarni tozalash zararsiz | Agar oyda *barcha* maqsadlar tozalansa, tizim `Kpi` qatorini va uning bolalarini **o'chiradi**. Glossariydagi *all-zero deletion* ga qarang. |
| KPI v1 va v2 almashtirib bo'ladi | Faqat v1 ga oid regressiyani izlamasangiz, **v2** (`KpiNewController`) ga qarshi sinab ko'ring. |

## Bog'liq tushunchalar

- [AKB](./akb.md) — kanonik KPI metrika.
- [Tashrif](./visit.md)
- [Savdo nuqtasi](./outlet.md)
- [KPI sozlash va ko'rinishlar — QA workflow](../quality/team/kpi-setup-and-views)
- [Dashboard moduli](../modules/dashboard)
- [Agentlar moduli](../modules/agents)
