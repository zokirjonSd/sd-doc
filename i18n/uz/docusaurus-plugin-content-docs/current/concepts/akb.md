---
title: AKB — Active Customer Base (faol mijozlar bazasi)
sidebar_position: 3
audience: All
summary: KPI metrika — hisobot davri ichida haqiqatan biror narsa sotib olgan savdo nuqtalari soni.
topics: [concept, kpi, reports]
---

# AKB — Active Customer Base

> **Qisqacha** — **AKB** (ruscha: *Aktivnaya Klientskaya Baza*; inglizcha: Active Customer Base) — bu hisobot davri ichida kamida bitta to'langan buyurtma bergan noyob savdo nuqtalarining soni. Bu MDH mintaqasidagi distributsiya sohasida "biz mijozlarimizga haqiqatan sotyapmizmi?" degan kanonik KPI metrika.

## Bu nima

AKB — bu berilgan davr uchun "faol edi" predikatiga javob beradigan **noyob savdo nuqtasi id-larining soni** — odatda:

> *Sana oralig'i ichida kamida bitta bekor qilinmagan va musbat summali buyurtmasi bo'lgan savdo nuqtasi AKB ga kiradi.*

Metrika — Rossiya distributsiya sanoatining konventsiyasi. Juftlik metrika — **OKB** (*Obshaya Klientskaya Baza* — sotib olishidan qat'i nazar, tashrif buyurilgan yoki tayinlangan barcha mijozlar). `AKB / OKB` nisbati — bu marshrutning **konversiya darajasi**.

sd-main da:

- AKB **so'rovda hisoblanadi** — `d0_client` da saqlangan `is_active` bayrog'i yo'q.
- Kanonik SQL `report/customer` modulida yashaydi (`CustomerController` `protected/modules/report/controllers/CustomerController.php` da).

## Nima uchun muhim

O'sib borayotgan mijozlar ro'yxati, agar ularning yarmi uch oy davomida hech narsa sotib olmagan bo'lsa, deyarli hech narsani anglatmaydi. AKB — bu mintaqaviy menejer birinchi navbatda quyidagi savollarga javob berish uchun qaraydigan metrika:

- *Mening agentim marshrutini samarali qamrab olyaptimi yoki shunchaki yurib yuribdimi?*
- *Yangi bonus qoidasi konversiyani oshirdimi yoki shunchaki o'sha xaridorlarga bepul tovar tarqatdimi?*
- *Qaysi mijozlar tushib qoldi — va nima uchun?*

AKB **savdo nuqtasini** sanagani uchun (buyurtmani emas), katta va kichik xaridorlar har biri birga hissa qo'shadi. Hamroh metrikalar (tushum, o'rtacha buyurtma qiymati) yonida boradi.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Hisobot kontrolleri | `CustomerController` | `protected/modules/report/controllers/CustomerController.php` |
| Web marshrutlar | `/report/customer/index`, `/report/customer/clientListAjaxAkb`, `/report/customer/clientListAjaxAkbOld` | RBAC `operation.reports.customer` |
| Helper endpoint | `/report/customer/getAkb`, `/report/customer/getOkb` | Dashboardlar uchun raqamli chiqish |
| Manba ma'lumotlari | `d0_order` `STATUS != 5`, `SUMMA > 0`, `DATE BETWEEN ?` bo'yicha filtrlangan | `CLIENT_ID` orqali `d0_client` ga ulangan |
| sd-cs dagi pivot | `pivot-akb` | [Pivot — AKB](../sd-cs/workflows/pivot-akb) |

Metrika agentning KPI scorecardida `TASK_TYPE = AKB` bo'lgan `KpiTaskTemplate` sifatida ko'rinadi.

## Misol

Bitta filial, bitta oy uchun kontseptual SQL:

```sql
SELECT COUNT(DISTINCT o.CLIENT_ID) AS akb
FROM d0_order o
WHERE o.FILIAL_ID = :filial
  AND o.STATUS <> 5
  AND o.SUMMA > 0
  AND o.DATE BETWEEN :date_from AND :date_to;
```

`/report/customer/index` dan hisobot qatori:

| Agent | OKB | AKB | Konversiya |
|---|---|---|---|
| Akmal U. | 84 | 61 | 73% |
| Dilshod K. | 102 | 47 | 46% |

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Dilerning barcha mijozlari | Bu **mijozlar ro'yxati** (`d0_client` dagi har bir qator), har qanday davrdan mustaqil. |
| OKB | OKB *tashrif buyurilgan yoki tayinlangan* savdo nuqtalarini sanaydi; AKB faqat *sotib olganlarni* sanaydi. |
| Tashriflar soni | Buyurtmasiz tashrif AKB ga qo'shilmaydi. |
| `Client.ACTIVE` bayrog'i | Soft-delete / arxiv bayrog'i — savdo nuqtasi shu oyda sotib olganmi yoki yo'qmi bilan bog'liq emas. |

## Bog'liq tushunchalar

- [Savdo nuqtasi](./outlet.md)
- [KPI](./kpi.md)
- [RFM](./rfm.md) — recency + AKB-ga o'xshash signallarni ishlatadigan segmentatsiya.
- [Tashrif](./visit.md)
- [Pivot — AKB sd-cs da](../sd-cs/workflows/pivot-akb)
