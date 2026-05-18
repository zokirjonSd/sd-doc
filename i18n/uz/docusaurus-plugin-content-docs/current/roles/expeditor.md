---
title: Ekspeditor (yetkazib berish) — shu yerdan boshlang
sidebar_position: 6
audience: Expeditor
summary: Buyurtmalarni yetkazib beradigan, naqd pul va CIS-kodli SKUlarni yig'adigan va brakni qaytarib keladigan haydovchi.
topics: [role-landing]
---

# Xush kelibsiz, Ekspeditor

Siz **10**-rolsiz — haydovchi. Siz buyurtmalar marshrutini yuklaysiz, har bir savdo nuqtasiga borasiz, mahsulotni topshirasiz, agar mijoz eshik oldida to'lasa to'lovni olasiz, biror narsa singan bo'lsa brak qatorlarini belgilaysiz va rad etilgan mahsulotni qaytarib olib kelasiz. Siz asosan **driver** mobil ilovasidan ishlaysiz (sd-agents bilan bir xil kod bazasi, ammo boshqa build).

Sizning kassangiz — bu sizning yashigingiz. Siz yig'gan har bir naqd to'lov unga tushadi; kassir uni reestr bilan solishtiradi.

## Birinchi 5 daqiqada

- [Rol — Ekspeditor (QA)](../quality/team/role-expeditor) — ma'lumot jadvallari ko'rsatilgan to'liq yuzangiz.
- [Agents moduli ma'lumotnomasi](../modules/agents) — ekspeditorlar savdo agentlari bilan `Agent` jadvalini baham ko'radi (har xil `VAN_SELLING` qiymati).
- [Brak vs qaytarish](../concepts/defect-vs-reject) — eshik oldida mollarni belgilashdan **oldin** qaysi qaysi ekanini biling.

## Kundalik vazifalar

| Vazifa | Qayerda | Qo'llanma |
|------|-------|----------|
| Ekspeditor paketini sinxronlash | Driver app → Sync | [expeditor-packet](../quality/team/expeditor-packet) |
| Marshrut uchun sizga tayinlangan buyurtmalarni ko'rish | Driver app → Today | [Rol — Ekspeditor](../quality/team/role-expeditor) |
| Buyurtmani *Yetkazildi* (3) deb belgilash | Driver app → Order → Delivered | [Holat o'tishlari](../quality/orders/status-transitions) |
| Eshik oldida qator bo'yicha brakni yozish | Driver app → Order → Line → Defect | [Qisman brak](../quality/orders/partial-defect) |
| Butun buyurtmadan voz kechishni yozish | Driver app → Order → Reject | [Butun buyurtmani qaytarish](../quality/orders/whole-return) |
| Naqd to'lovni olish | Driver app → Payment | [Mobil to'lov](../quality/orders/mobile-payment) |
| CIS kodini skanerlash | Driver app → Scan | [CIS kodi tekshiruvi](../quality/orders/cis-code-check) |
| Kassani kassirga topshirish | Veb → kassa ekrani | [Kassa balansi](../quality/finans/cashbox-balance) |

## Ma'lumotnoma

- [Agents moduli](../modules/agents)
- [Orders moduli](../modules/orders)
- [Payment moduli](../modules/payment)
- [Qoldiq — brak va van-qoldiq (QA)](../quality/stock/defect-and-van-stock)
- [Audit moduli](../modules/audit-adt)
- [RBAC ruxsatlar matritsasi](../security/rbac)

## Tez-tez uchraydigan xatolar

- **Brakni harakatlantirish uchun brak ombori kerak.** Ekspeditor yozuvingizda `DEFECT_STORE` sozlanmagan bo'lsa, brakni e'lon qilish miqdorni yozadi, ammo **qoldiq hech qayerga harakatlanmaydi**. Nomuvofiqlik keyingi oy inventarizatsiyasida ko'rinadi.
- **Qisman brak faqat STATUS 2 yoki 3 da haqiqiy.** *Bekor qilingan* yoki *Qaytarilgan* buyurtmaga brakni belgilashga urinish jim ravishda muvaffaqiyatsiz tugaydi.
- **To'liq qaytarish ≠ 100% qisman brak.** Ular boshqa kod yo'llari va boshqa audit jadvallaridan foydalanadi. Qarang [Brak vs qaytarish](../concepts/defect-vs-reject).
- **Kassa valyutasi buyurtmaga mos kelishi kerak.** Ko'p valyutali nomuvofiqliklar noto'g'ri solishtiriladi — naqd pul qabul qilishdan oldin buyurtmaning `PRICE_TYPE` valyutasini tekshiring.
- **CIS kodi nomuvofiqligi yetkazib berishni bloklaydi.** XTrace tekshiruvi *kodlar yaroqsiz* yoki *miqdor nomuvofiqligi* qaytarishi mumkin — ikkalasi ham *Yetkazildi* holat o'tishini bloklaydi.

## Uchrashadigan glossariy atamalari

- [Brak vs qaytarish](../concepts/defect-vs-reject)
- [Savdo nuqtasi](../concepts/outlet)
- [Tashrif](../concepts/visit) — har bir yetkazib berish tashrif ichida.
- [Narx turi](../concepts/price-type)
- [Davrni yopish](../concepts/period-close)
- [KPI](../concepts/kpi)
- [Filial](../concepts/filial)
