---
title: Menejer — shu yerdan boshlang
sidebar_position: 2
audience: Manager
summary: "Kundalik operatsiyalar: buyurtmalarni tasdiqlash, agentlar va ekspeditorlarni nazorat qilish, KPIni kuzatish, qarz ro'yxatini kuzatish."
topics: [role-landing]
---

# Xush kelibsiz, Menejer

Siz **2**-rolsiz — ofisdagi tasdiqlovchi va nazoratchi. Siz platformani sozlamaysiz (bu admin ishi) va mijozlarga tashrif buyurmaysiz (bu agent ishi), lekin har bir operatsion qaror sizning ekraningiz orqali o'tadi. Siz chegaradosh holatdagi buyurtmalarni tasdiqlaysiz, KPIni ko'rib chiqasiz, naqd yig'imni kuzatasiz va o'tkazib yuborilgan tashriflarni quvib yetasiz.

Sizda dilerda deyarli hamma narsani o'qish imkoniyati bor; yozish imkoniyati operatsion qatorlarga (buyurtmalar, rejalar, KPI) cheklangan. Siz RBAC, davrni yopish yoki global tugmalarni tahrirlay olmaysiz.

## Birinchi 5 daqiqada

- [Orders moduli ma'lumotnomasi](../modules/orders) — kuningizning ko'p qismini o'tkazadigan hayot tsikli.
- [Dashboard moduli](../modules/dashboard) — kunlik suratga olish.
- [QA glossariy](../quality/glossary) — har bir hisobot ishlatadigan lug'at.

## Kundalik vazifalar

| Vazifa | Adminda qayerda | Qo'llanma |
|------|-------------------|----------|
| Qo'lda yaratilgan buyurtmani tasdiqlash | `/orders` | [Vebda buyurtma yaratish](../tutorials/create-order-web) |
| Mavjud buyurtmaning qatorlari / holatini tahrirlash | `/orders/edit` | [Buyurtmani tahrirlash](../quality/orders/edit-order) |
| Savdo hisobotini ishga tushirish | `/report/sale` | [KPI hisobotini ishga tushirish](../tutorials/run-kpi-report) |
| AKB / mijoz hisobotini ishga tushirish | `/report/customer` | [Hisobot — mijoz](../quality/report/report-customer) |
| RFM segmentatsiyani ishga tushirish | `/report/rfm` | [RFM](../concepts/rfm) |
| Agent bo'yicha oylik KPI maqsadlarini o'rnatish | `/team/kpi-new` | [KPI sozlash va ko'rinishlar](../quality/team/kpi-setup-and-views) |
| Agent tashriflari va marshrutlarini ko'rib chiqish | `/adt/visit` | [Tashrif auditi](../quality/audit/visit-audit) |
| Omborlar o'rtasida qoldiqni ko'chirish | `/vs/order` | [Qoldiq o'tkazish](../quality/stock/stock-transfer) |
| Mijoz qarzini kuzatish | `/finans` | [Mijoz qarzi ko'rinishi](../quality/finans/client-debt-view) |

## Ma'lumotnoma

- [Orders moduli](../modules/orders)
- [Agents moduli](../modules/agents)
- [Reports moduli](../modules/report)
- [Dashboard moduli](../modules/dashboard)
- [Finans (reestr)](../modules/finans)
- [RBAC ruxsatlar matritsasi](../security/rbac)

## Tez-tez uchraydigan xatolar

- **Davrni yopish tahrirlashni bloklaydi.** Buyurtma yopilish sanasidan o'tib ketganidan keyin siz holat, qatorlar yoki jamlarni o'zgartira olmaysiz — tuzatish uchun adminga yuboring.
- **Buyurtmani qayta ochish kaskadli ta'sir ko'rsatadi.** Buyurtmani *Yangi* holatiga qaytarish qarzni qayta hisoblaydi, qoldiqlarni tiklaydi va tarix qatorlarini qo'shadi. Qarang [Holat o'tishlari](../quality/orders/status-transitions).
- **To'liq qaytarish va qisman brak — turli oqimlar.** 100% brak — bu *qaytarish emas*; buyurtma STATUS=4 ga o'tishi kerak. Qarang [Brak vs qaytarish](../concepts/defect-vs-reject).
- **Bonus buyurtmalari aniq bekor qilishni talab qiladi.** Asosiy buyurtmani bekor qilganingizda, bog'langan bonus buyurtma ham bekor qilinganini tekshiring — yetim bonus buyurtmalari ma'lum xato sinfidir.
- **KPI v1 va v2 birga yashaydi.** v1 ga maxsus sabab bo'lmasa, v2 ekranlaridan (`KpiNewController`) foydalaning.

## Uchrashadigan glossariy atamalari

- [AKB](../concepts/akb)
- [RFM](../concepts/rfm)
- [KPI](../concepts/kpi)
- [Brak vs qaytarish](../concepts/defect-vs-reject)
- [Bonus vs chegirma](../concepts/bonus-vs-discount)
- [Davrni yopish](../concepts/period-close)
- [Savdo nuqtasi](../concepts/outlet)
- [Tashrif](../concepts/visit)
