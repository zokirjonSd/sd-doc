---
sidebar_position: 8
title: "bonus · Ichki savdo komissiyalari"
audience: Backend muhandislari, SalesDoctor moliya / HR operatsiyalari
summary: 10 kontroller, 32 amal. SalesDoctor'ning o'z savdo xodimlari uchun choraklik bonus daraja tizimi — Bonus5 / Bonus6 darajalari, mentor bonuslari, KPI maqsadlari, liderlar jadvali, jamoa yig'malari va to'lov hisoboti.
topics: [sd-billing, bonus, internal, quarterly, kpi, mentor, leaderboard, plan-sales]
---

# `bonus` moduli

`sd-billing/protected/modules/bonus/` — SalesDoctor'ning o'z savdo
xodimlari uchun **ichki komissiya defteri**. Bu mijozga yo'naltirilgan
xususiyat emas — dilerlar bu modulni ko'rmaydi. U HR va moliyaga
har chorakda bu dilerlarga litsenziya sotgan odamlarga to'lovni
hisoblash imkonini berish uchun mavjud.

Ikkita parallel daraja sxemasi (`Bonus5` va `Bonus6`) yonma-yon ishlaydi,
chunki formula bir marta o'zgargan va eski daraja eski choraklar uchun
orqaga moslik uchun saqlanib qolgan. Kichik xodimlarni nazorat qiluvchi
katta xodimlar uchun mentor bonusi yuqoridan boradi. KPI jadvali har
chorakda maqsadni belgilaydi. Liderlar jadvali sotuvchilarni
reytinglaydi. Jamoa yig'masi menejerlar uchun hammasini birlashtiradi.
Alohida `Quarters` jadvali davr ta'riflarini saqlaydi va `PlanSales`
yuqoridagilarning barchasi ishlatadigan sotuvchi bo'yicha maqsadlarni
saqlaydi.

## Nima uchun ikkita daraja kontrolleri (Bonus5 + Bonus6)

| | `Bonus5Controller` | `Bonus6Controller` |
|---|---|---|
| Kelib chiqishi | Asl daraja sxemasi (5-bosqichli) | Qayta ko'rilgan daraja sxemasi (6-bosqichli) |
| Faollashtirish oynasi | 2024 dan oldingi choraklar | 2024 dan keyingi choraklar |
| Amal shakli | `actionIndex` + `actionGetDetail` | `actionIndex` + `actionGetDetail` |
| Kirish konstantasi | `operation.bonus.index3` | `operation.bonus.index4` |
| Tafsilot renderi | `2022-08` dan boshlab 9 oylik aylanma oyna | Keyinroqdan boshlab 9 oylik aylanma oyna |

Ikkala kontroller atayin deyarli bir xil — ular `actionGetDetail`
ichida daraja formulasi konstantasi bo'yicha shoxlanadi. Eski choraklar
`Bonus5` orqali ishlashda davom etadi, shuning uchun tarixiy to'lovlar
o'sha paytda to'langan formula bilan solishtiriladi.

## Kontroller katalogi

Jami 10 ta kontroller, 32 ta amal. Amallar soni bo'yicha tartiblangan:

| Kontroller | Maqsadi | # amal |
|---|---|---:|
| `MentorController` | Mentor-bonus admin — kichik sotuvchilarni mentorga biriktirish/ajratish, mentor bo'yicha har chorakda override hisoblash. | 6 |
| `PlanSalesController` | Maqsadni belgilash — sotuvchi va chorak bo'yicha plan qatorlari (`amount`, `country`). To'liq CRUD. | 5 |
| `QuartersController` | Davr jadvali — chorak qatorlarini (start, end, status) belgilaydi. Ajax formalar orqali to'liq CRUD. | 5 |
| `TeamController` | Jamoa darajasidagi yig'ma — menejerning bir chorakdagi barcha qo'l ostidagilarni ko'rish. Jamoa a'zoligi bo'yicha CRUD. | 4 |
| `KpiController` | Chorak bo'yicha har bir sotuvchi uchun KPI maqsadlari — daraja formulalari o'qiydigan maqsad ustuni. | 3 |
| `Bonus5Controller` | Legacy 5-darajali bonus narvon — eski choraklar to'lovlari. | 2 |
| `Bonus6Controller` | Joriy 6-darajali bonus narvon — joriy chorak to'lovlari. | 2 |
| `KpiLeaderController` | KPI liderlar jadvali — sotuvchilarni KPI bajarish foizi bo'yicha reytinglash. | 2 |
| `MentorKpiController` | Mentor KPI liderlar jadvali — bir xil shakl, faqat mentorlar uchun. | 2 |
| `ReportController` | Chorak oxirida to'lov hisoboti — yagona `actionCustomerSalesReport` Excel eksport. | 1 |

Manba: `protected/modules/bonus/controllers/*Controller.php`. Amallar
yig'indisi `grep -c "public function action"` dan.

## Ma'lumot qayerga oqadi

```mermaid
sequenceDiagram
  autonumber
  participant HR as Moliya / HR
  participant Q as QuartersController
  participant P as PlanSalesController
  participant K as KpiController
  participant B as Bonus5/Bonus6Controller
  participant M as MentorController
  participant T as TeamController
  participant R as ReportController

  HR->>Q: Joriy chorak qatorini aniqlash (start, end)
  HR->>P: Sotuvchi bo'yicha plan maqsadini belgilash
  HR->>K: Sotuvchi bo'yicha KPI maqsadini belgilash
  Note over B,T: Chorak davomida — faqat o'qish uchun ko'rinishlar
  HR->>B: Sotuvchi bo'yicha daraja taraqqiyotini tekshirish
  HR->>M: Kichik sotuvchilarni mentorga biriktirish
  HR->>T: Jamoa yig'masini ko'rish
  Note over R: Chorak oxiri
  HR->>R: Moliya jamoasi uchun to'lov Excel ni eksport qilish
```

Har bir ko'rinish uchun ma'lumotlar manbai — `SALE_ID` (dilerga
egalik qiluvchi sotuvchi) bo'yicha filtrlangan `d0_payment` defteri.
`Bonus5Controller::actionGetDetail` va `Bonus6Controller::actionGetDetail`
dagi daraja formulasi `Payment` ni `Diler.SALE_ID` bilan birlashtiradi
va summalarni UI ko'rsatadigan 9 aylanma oyga ajratadi.

## Top 3 kontroller tafsilotda

### `MentorController` (6 amal)

Mentor-bonus admin'ni qo'llab-quvvatlaydi. Mentor (`User.ROLE = 8`)
har chorakda unga biriktirilgan har bir kichik sotuvchi tomonidan
qozonilgan bonusda foizli override oladi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Mentor admin Vue qobig'ini render qiladi (`indexUpdate` ko'rinishi). |
| `actionFilter` | Mentor dropdown ni qaytaradi — `ROLE = 8 AND ACTIVE = 1` bo'lgan `User` qatorlari. |
| `actionGetData` | Asosiy ma'lumotlar feedi — tanlangan mentor + oy oralig'i uchun `Payment`, `Diler`, `MonthMentor` ni birlashtiradi. |
| `actionAttach` | Bir kichik sotuvchini mentorga berilgan oy uchun biriktirish. |
| `actionDetach` | Aksincha — kichik sotuvchini mentor ro'yxatidan bir oy uchun olib tashlash. |
| `actionMultiAttach` | Ommaviy biriktirish — bir round-tripda ko'p kichik sotuvchilarni bir mentorga. |

Kirish konstantasi: `operation.month.mentor`. Mapping ga egalik
qiladigan model `MonthMentor` — `(MENTOR_ID, SALESMAN_ID, MONTH)` ga
kalitlangan.

### `PlanSalesController` (5 amal)

Maqsadni belgilash ekrani. Moliya har bir sotuvchining berilgan
chorakda buyurtma qilishi kerak bo'lgan kutilgan savdo hajmini kiritadi.
`Bonus5/Bonus6` dagi daraja formulalari bajarish foizini hisoblash
uchun bu qatorlarni o'qiydi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Vue qobig'i. |
| `actionGetData` | Tanlangan chorak / davlat filtri uchun plan qatorlarini ro'yxatlash. |
| `actionGetDataForForm` | Tahrirlash formasi uchun dropdown manbalari (sotuvchi, valyuta, davlat). |
| `actionCreateOrUpdate` | Bir plan qatorini upsert — `(salesman, quarter, country)` ga kalitlangan. |
| `actionDelete` | Plan qatorini yumshoq o'chirish. |

`PlanSales` model qatorlari `(SALESMAN_ID, QUARTER_ID, COUNTRY_ID,
AMOUNT)` dir. Oy bo'yicha plan yo'q — chorak eng kichik plan birligi.
Oy bo'yicha bajarish daraja formulasidagi chiziqli interpolatsiya
orqali olinadi.

### `QuartersController` (5 amal)

Davr jadvali. Bu moduldagi har bir boshqa kontroller "bu chorak" nima
ekanini bilish uchun `Quarters` ni o'qiydi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Barcha chorak qatorlarini ro'yxatlash. |
| `actionReturnAjaxForm` | Yaratish / tahrirlash modal partial ni render qilish. |
| `actionCreateAjax` | Yangi chorak qatorini yaratish. |
| `actionUpdateAjax` | Mavjud chorakni tahrirlash — start, end, status. |
| `actionDelete` | Chorakni o'chirish (faqat agar unga `PlanSales` yoki `Payment` murojaat qilmasa). |

Model — `Quarter` (jadval `d0_quarter`). Maydonlar: `ID`, `NAME`,
`DATE_START`, `DATE_END`, `STATUS`. Status liderlar jadvali / daraja
ko'rinishlari dropdownda bu qatorni ko'rsatishini boshqaradi.

## Boshqa modullar bilan aloqa nuqtalari

### O'qishlar (sd-billing standart DB)

| Kontroller oilasi | O'qiladigan jadvallar |
|---|---|
| `Bonus5`, `Bonus6`, `KpiLeader`, `MentorKpi` | `d0_payment`, `d0_diler`, `d0_user`, `d0_quarter`, `d0_plan_sales`, `d0_kpi` |
| `Mentor` | `d0_month_mentor`, `d0_payment`, `d0_diler`, `d0_user` |
| `Team` | `d0_team`, `d0_user`, `d0_payment` |
| `Kpi`, `PlanSales`, `Quarters` | faqat o'z master jadvallari |
| `Report` | `d0_payment`, `d0_diler`, `d0_user`, `d0_quarter`, `d0_plan_sales` — Excel writer ga birlashtirilgan |

### Yozishlar

| Kontroller | Qayerga yozadi |
|---|---|
| `PlanSalesController` | `d0_plan_sales` |
| `QuartersController` | `d0_quarter` |
| `TeamController` | `d0_team` |
| `MentorController` | `d0_month_mentor` |
| `KpiController` | `d0_kpi` |

Bu kontrollerlarning hech biri `d0_payment` ga yozmaydi — to'lovlar
`operation.payment` oqimidan keladi. Bonus moduli to'lov defteriga
nisbatan asosan o'qiydi va o'zining konfiguratsiya jadvallariga nisbatan
faqat yozadi.

### Boshqa joydagi aloqa nuqtalari

- `dashboard` dagi `DilerController::actionGetBonus` / `actionSaveBonus`
  diler bo'yicha bonus overrideni (masalan, ma'lum bir chorakda 5%
  chegirma) biriktiradi, uni daraja formulasi hurmat qiladi.
- `dashboard` dagi `DealerController::actionBonus` / `actionSaveBonus`
  Vue asosidagi diler admin uchun ekvivalent ekran.
- `sd-cs` o'zining `Bonus`, `BonusSale` va `SummaryBonus` hisobot
  kontrollerlariga ega — bular dilerlar bo'ylab HQ yig'malari va bu
  ichki to'lov modulidan ajralgan. [sd-cs report moduli](/docs/sd-cs/modules/report) ga qarang.

## Tuzoqlar

- **Ikkita daraja kontrolleri, bitta URL oilasi.** 2024 dan oldingi
  choraklar `Bonus5Controller` (URL `/bonus/bonus5/*`) orqali,
  joriy choraklar `Bonus6Controller` (URL `/bonus/bonus6/*`) orqali
  hal qilinadi. UI chorak dropdown asosida faol bo'lmaganini yashiradi.
  Tanlangan chorak uchun noto'g'ri kontrollerga to'g'ridan-to'g'ri
  chuqur havolalar nollarni render qiladi.
- **Daraja formulalari `Diler.SALE_ID` ni o'qiydi, `Payment.SALE_ID`
  emas.** To'lovning sotuvchiga atributsiyasi u kreditlanadigan
  dilerdan keladi. Dilerni yangi sotuvchiga qayta tayinlash retroaktiv
  ravishda har bir o'tgan to'lovning bonus atributsiyasini siljitadi —
  yopiq choraklar bilan birga. Moliya ilova tashqarisida `SALE_ID`
  o'zgarishlarining qo'lda jurnalini saqlaydi.
- **`MonthMentor` — oy bo'yicha, chorak bo'yicha emas.** Mentor mapping
  oy bo'yicha kalitlangan, shuning uchun kichik sotuvchi yanvarda
  mentor A ga va fevralda mentor B ga bir chorak ichida biriktirilishi
  mumkin. Liderlar jadvali chorak bo'ylab yig'adi — ikkala mentor ham
  ulush oladi.
- **`PlanSales.AMOUNT` sotuvchining mahalliy valyutasida.** Bir davlat
  filtrida USD va UZS planlarini aralashtirish ma'nosiz jami beradi.
  UI ogohlantirmaydi — filtr dropdown ularni jim ravishda birlashtiradi.
- **`ReportController::actionCustomerSalesReport` bu moduldagi yagona
  Excel eksport.** U har bir so'rovda daraja narvonini PHP da noldan
  qayta hisoblaydi — keshlangan qiymatlar yo'q. Yopiq chorak uchun
  asl to'lov amalga oshirilgandan keyin orqaga sanali to'lov kelsa
  raqamlar siljishi mumkin. Eksport har doim `d0_payment` ning joriy
  holatini aks ettiradi, chorak yopilishidagi holatini emas.
- **`KpiLeader` va `MentorKpi` bir xil ko'rinadi, lekin emas.**
  `KpiLeader` har bir sotuvchini reytinglaydi; `MentorKpi` faqat
  `ROLE = 8` mentorlarni reytinglaydi. Marshrut xaritasida ularni
  chalkashtirib yubormang.
- **Kirish konstantalari kontrollerlar bo'ylab nomuvofiq.** Bonus5
  `operation.bonus.index3` ni ishlatadi, Bonus6 `operation.bonus.index4`
  ni, Mentor `operation.month.mentor` ni. Butun modulni ochadigan bitta
  `operation.bonus.*` grant yo'q. Har bir darajaga `d0_access_operation`
  da o'z qatori kerak.

## Shuningdek qarang

- [`operation.payment` workflow](../workflows/operation-payment.md) —
  daraja formulalari o'qiydigan defter.
- [Domain model](../domain-model.md) — `Quarter`, `PlanSales`, `Kpi`,
  `MonthMentor`, `Team` sxemalari.
- [Balance & money math](../balance-and-money-math.md) — `Diler.BALANS`
  (daraja formulalariga kirish) qanday saqlanadi.
- Manba: `protected/modules/bonus/controllers/`.
