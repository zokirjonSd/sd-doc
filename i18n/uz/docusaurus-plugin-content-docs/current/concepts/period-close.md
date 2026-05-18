---
title: Davr yopilishi
sidebar_position: 6
audience: All
summary: Hisobotlar takrorlanadigan bo'lishi uchun hisob va buyurtma tarixini muzlatib qo'yadigan oylik kesim.
topics: [concept, settings, finance]
---

# Davr yopilishi

> **Qisqacha** — **Davr yopilishi** — bu yopilish sanasidan eski barcha ma'lumotlarni qulflab qo'yadigan operatsiya, shunda hisobotlar va balanslar barqaror bo'ladi. Yopilgandan keyin buyurtmaning statusi, yakuni va qatorlari endi tahrirlanishi mumkin emas. Yopilish sanasi diler tomonidan sozlanadi va oldinga siljiydi.

## Bu nima

Har qanday hisobga asoslangan tizimda *biror narsa* "sentyabr kitoblari yakuniy" deb e'lon qilishi kerak — aks holda kechagi yopilish balansi kimdir matn xatosini tuzatganda har safar o'zgaradi. SalesDoctor da bu biror narsa **yopilish kuni** (rus tilidagi UI da: *Закрытие дня*).

Ikki bog'liq fikr:

- **Aylanma yopilish** — bugundan orqaga sozlanadigan kunlar soni (standart 21 kun). Bundan eskirog hammasi faqat o'qiladigan bo'ladi.
- **Qattiq yopilish** — admin ma'lum oyni aniq yopadi, shunda hech qanday tahrir uni qayta ochmaydi.

Yopilgandan keyin:
- Buyurtmaning **statusi**, **yakuni**, **qatorlari** o'zgartirilishi mumkin emas.
- Yopilgan davrlarga qo'lda hisob tuzatishlari maxsus admin yo'lini talab qiladi.
- Yopilgan davrlar uchun hisobotlar takrorlanishi kafolatlanadi.

## Nima uchun muhim

Davr yopilishisiz har bir hisobotchi harakatlanayotgan nishonga otish bilan shug'ullanadi. "O'tgan oy" uchun ikki marta ishga tushirilgan tushum hisoboti turli raqamlarni qaytaradi, chunki kimdir bekor qilingan buyurtmani tikladi, ekspeditor retroaktiv ravishda brak deb e'lon qildi yoki admin qarzni qo'lda tuzatdi.

Yopish quyidagilarga imkon beradigan *o'sha* mexanizm:

- Diler buxgalteri oylik hisobotga ishonishi.
- Oktyabrda to'langan KPI bonuslari sentyabr tahriri tufayli qaytarib olinmasligi.
- Audit izlari mazmunli bo'lishi (yopilgan davrdagi tahrir *urinishi* jimgina qo'llanilmaydi, balki rad etiladi).

Almashish: dala xodimlari xatolarni jimgina tuzatish imkoniyatini yo'qotadi va buning o'rniga ko'rinadigan iz bilan tuzatish topshirishi kerak.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Admin UI | Sozlamalar → Yopilish kuni | `/settings/closed` ([sahifa-modul xaritasi](../quality/page-to-module-map) ga qarang) |
| QA workflow | [Server o'zgartirgichlar va davr yopilishi](../quality/settings/server-toggles-and-period-close) | To'liq operator qo'llanmasi |
| Modul | `settings` | [Settings moduli](../modules/settings-access-staff) |
| RBAC | Faqat admin (rol 1) | Menejer (rol 2) tahrirlay olmaydi |
| Quyidagilarga ta'sir | Buyurtmalar, braklar, to'lovlar, hisob, KPI muzlatish | Modullar aro |
| O'zaro havolalar | [Settlement](../quality/finans/settlement), [Qo'lda tuzatish](../quality/finans/manual-correction) | Moliyaviy o'zaro ta'sirlar |

Yopilish kuni maydoni dilerning parametrlar to'plamida, `Filial` da emas — lekin u filial bo'yicha amalga oshiriladi, chunki har bir filial o'z kalendari bo'yicha yopiladi.

## Misol

Agar bugun 2026-05-15 va dilerning yopilish kuni sozlamasi **21 kun** bo'lsa:

| Buyurtma sanasi | Ta'sir |
|---|---|
| 2026-05-14 | Tahrirlanadi |
| 2026-04-25 | Tahrirlanadi (21 kunlik aylanma oyna ichida) |
| 2026-04-23 | **Qulflangan** — 21 kundan eski |
| 2026-03-01 | **Qulflangan** |

2026-03-01 buyurtmasidagi `STATUS` ni o'zgartirishga urinish *"Buyurtma yopilgan davrda — tahrirlanmaydi"* kabi validatsiya xatosini qaytaradi.

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Alohida ma'lumotlar bazasi snapshot | Yopilish — bu *bayroq tekshiruvi*, snapshot emas — ma'lumotlar bir xil jadvallarda qoladi. Hisobotlar jonli qatorlarni qayta o'qiydi. |
| Bekor qilish = yopilish | Buyurtmaning `STATUS=5` (Bekor qilingan) — buyurtma bo'yicha; yopilish — davr bo'yicha. Yopilgan davrdagi bekor qilingan buyurtma **ikki marta qulflangan**. |
| Yopilish yangi buyurtmalarni to'xtatadi | Yangi buyurtmalar yaxshi yoziladi — faqat **eski** qatorlar muzlaydi. |
| Qulflash filial bo'yicha | *Sozlama* diler bo'yicha; *qo'llash* filial bo'yicha — har bir filialning yopilish sanasi o'zining `DATE` qatorlariga qarshi baholanadi. |

## Bog'liq tushunchalar

- [Brak vs qaytarish](./defect-vs-reject.md) — yopilgan buyurtmalardagi braklar rad etiladi.
- [KPI](./kpi.md) — oy yopilgandan keyin KPI ballari yakuniy.
- [Server o'zgartirgichlar va davr yopilishi — QA](../quality/settings/server-toggles-and-period-close)
- [Settings moduli ma'lumotnomasi](../modules/settings-access-staff)
- [sd-main minalari](../security/sd-main-landmines)
