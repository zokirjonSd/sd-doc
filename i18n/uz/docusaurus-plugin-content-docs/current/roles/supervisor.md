---
title: Supervayzer — shu yerdan boshlang
sidebar_position: 4
audience: Supervisor
summary: Agentlar jamoasining veb-menejeri. Ularning KPIsi, marshrutga rioya etilishi va buyurtma sifatini kuzatadi.
topics: [role-landing]
---

# Xush kelibsiz, Supervayzer

Siz **8**-rolsiz (shuningdek *supervayzer* deb ataladi). Siz dala agentlari jamoasini boshqarasiz, ularning KPI ko'rsatkichlarini kuzatasiz, tashriflarini ko'rib chiqasiz va ular faqat menejer uchun mavjud bo'lgan amalning chegarasida o'tirganda buyurtmalarini tasdiqlaysiz. Siz to'liq veb-admin orqali ishlaysiz — sizda telefon ilovasi yo'q.

Sizning sohangiz — sizning **jamoangiz**, butun filial emas. Siz sizga tayinlangan agentlarni, ularning mijozlarini, buyurtmalarini va KPI qatorlarini ko'rasiz. Siz RBAC, davrni yopish yoki har qanday global sozlamani tahrirlay olmaysiz.

## Birinchi 5 daqiqada

- [QA glossariy — Odamlar va rollar](../quality/glossary) — rol bo'yicha ma'lumotnoma, jumladan supervayzer (rol 8).
- [Agents moduli ma'lumotnomasi](../modules/agents) — jamoangiz uchun ma'lumot qatlami.
- [KPI sozlash va ko'rinishlar](../quality/team/kpi-setup-and-views) — siz har kuni kuzatadigan ekranlar.

## Kundalik vazifalar

| Vazifa | Adminda qayerda | Qo'llanma |
|------|-------------------|----------|
| Jamoangizning bugungi tashriflarini ko'rib chiqish | `/adt/visit` | [Tashrif auditi](../quality/audit/visit-audit) |
| Agentlaringiz tomonidan bugungi buyurtmalarni tekshirish | `/orders` (agentlaringiz bo'yicha filtr) | [Buyurtmalar ro'yxati va tarixi](../quality/orders/order-list-and-history) |
| Agentingiz e'tibor qaratgan qo'lda buyurtma tahriri tasdiqlash | `/orders/edit` | [Buyurtmani tahrirlash](../quality/orders/edit-order) |
| Jamoaning bu oydagi KPI rivojini kuzatish | `/team/kpi-new` | [KPI sozlash va ko'rinishlar](../quality/team/kpi-setup-and-views) |
| Agent darajasidagi savdo hisobotini ishga tushirish | `/report/agent` | [Hisobot — agent](../quality/report/report-agent) |
| Agentning marshrut tayinlovlarini moslashtirish | `/team/agent-route` | [Rol — Agent](../quality/team/role-agent) |
| Agentning telefoniga konfiguratsiya o'zgarishini yuborish | `/team/agents-packet` | [agents-packet](../quality/team/agents-packet) |
| Mijoz qarzi va to'lov tarixini tekshirish | `/finans` | [Mijoz qarzi ko'rinishi](../quality/finans/client-debt-view) |

## Ma'lumotnoma

- [Agents moduli](../modules/agents)
- [Team moduli](../modules/team)
- [Reports moduli](../modules/report)
- [Audit moduli (ADT)](../modules/audit-adt)
- [RBAC ruxsatlar matritsasi](../security/rbac)

## Tez-tez uchraydigan xatolar

- **Zona tashqarisidagi tashriflar avtomatik rad etilmaydi.** `GPS_STATUS = 1` deb belgilangan tashrif **hali ham tashrif** — uni qo'lda ko'rib chiqing; tizim buyurtmani bekor qilmaydi.
- **Agent paketida read-modify-write xavfi.** Ikkingiz bir vaqtning o'zida bir xil agentning paketini tahrirlasangiz, biri ikkinchisini jim ravishda qoplab tashlaydi. Qarang [agents-packet](../quality/team/agents-packet#conflict-landmine--the-read-modify-write-hazard).
- **Hamma noldagi KPI qatorni o'chiradi.** "Qayta tiklash" uchun barcha maqsadlarni tozalamang — bu oylik agent KPI qatorini o'chiradi.
- **Follow-sequence tugmasi agent oqimini o'zgartiradi.** Paketda *Follow sequence*ni yoqish tashriflarni `SORT` tartibida majburiy qiladi; agentlar tanlash erkinligini yo'qotadi. O'chirishdan oldin o'zgarish haqida xabar bering.
- **Buyurtmani qayta ochish qarzni tiklaydi.** Agar siz agentning buyurtmasini *Yangi*ga qayta ochsangiz, qarz va qoldiq kaskadli ravishda qayta hisoblanadi — boshqa hech narsa buzilmaganini tekshiring.

## Uchrashadigan glossariy atamalari

- [Tashrif](../concepts/visit)
- [AKB](../concepts/akb)
- [KPI](../concepts/kpi)
- [Savdo nuqtasi](../concepts/outlet)
- [Brak vs qaytarish](../concepts/defect-vs-reject)
- [Bonus vs chegirma](../concepts/bonus-vs-discount)
- [Davrni yopish](../concepts/period-close)
