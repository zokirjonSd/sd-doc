---
title: Agent (dala savdosi) — shu yerdan boshlang
sidebar_position: 3
audience: Agent
summary: Dala sotuvchisi. Savdo nuqtalariga tashrif buyuradi, buyurtmalarni qabul qiladi, to'lovlarni yig'adi — deyarli butunlay mobil ilova orqali.
topics: [role-landing]
---

# Xush kelibsiz, Agent

Siz **4**-rolsiz — dala sotuvchisi. Kuningizni rejalashtirilgan marshrut bo'yicha savdo nuqtalariga tashrif buyurib, buyurtmalarni qabul qilib, to'lovlarni yig'ib va **sd-agents** mobil ilovasi orqali hisobot berib o'tkazasiz. Veb-admin sizning uchun asosan faqat o'qish uchun; deyarli hamma narsa telefon orqali o'tadi.

`Agent.VAN_SELLING` bayrog'ingiz sizning kichik turingizni belgilaydi: **0** odatiy dala agenti, **1** van-savdo (mahsulot bilan to'la mashinadan sotish), **2** sotuvchi (qat'iy savdo nuqtasi), **3** tizim boti. Bayroq qoldiq va qarz qanday boshqarilishini o'zgartiradi — o'zingiznikini bilishingizga ishonch hosil qiling.

## Birinchi 5 daqiqada

- [Agents moduli ma'lumotnomasi](../modules/agents) — tizim siz haqingizda nimani kuzatadi.
- [Rol — Agent (QA)](../quality/team/role-agent) — QA uchun yozilgan to'liq yuzangiz.
- [Sinxronlash oqimi](../quality/mobile/sync-flow) — *Sync* tugmasini bosganingizda nima sodir bo'ladi.

## Kundalik vazifalar

| Vazifa | Qayerda | Qo'llanma |
|------|-------|----------|
| Kun boshida agent paketini sinxronlash | Mob. ilova → Sync | [Sinxronlash oqimi](../quality/mobile/sync-flow) |
| Savdo nuqtasiga tashrif buyurish (check-in) | Mob. ilova → Marshrut → Savdo nuqtasi | [Rol — Agent](../quality/team/role-agent) |
| Savdo nuqtasida buyurtma yaratish | Mob. ilova → Savdo nuqtasi → Yangi buyurtma | [Buyurtma yaratish — mob.](../tutorials/create-order-mobile) |
| Qatorga bonus / chegirma qo'shish | Buyurtma ekrani → Qator → Tahrirlash | [Bonuslar](../quality/orders/bonuses), [Chegirmalar](../quality/orders/discounts) |
| Tartibga solinadigan SKUdagi CIS kodini skanerlash | Buyurtma ekrani → Skanerlash | [CIS kodi tekshiruvi](../quality/orders/cis-code-check) |
| Savdo nuqtasidan to'lov olish | Mob. ilova → Savdo nuqtasi → To'lov | [Mobil to'lov](../quality/orders/mobile-payment) |
| Tashrif fotosurati / auditni yuborish | Mob. ilova → Audit | [Tashrif auditi](../quality/audit/visit-audit), [Foto-hisobotlar](../quality/audit/photo-reports) |
| Marshrutni yakunlash yoki marshrutdan tashqari tashrif yaratish | Mob. ilova → Marshrut | [Rol — Agent](../quality/team/role-agent) |

## Ma'lumotnoma

- [Agents moduli](../modules/agents)
- [Orders moduli](../modules/orders) — yuborilgandan keyin buyurtmangizga nima sodir bo'ladi.
- [Mobil (sync, GPS, SMS)](../quality/mobile/index)
- [Audit moduli](../modules/audit-adt)
- [Agent paketi](../quality/team/agents-packet) — telefoningizga uzatiladigan qoidalar to'plami.

## Tez-tez uchraydigan xatolar

- **GUID bo'yicha ikki marta yuborish himoyasi.** Beqaror tarmoqda *Yuborish*ni ikki marta bosish: api4 mijoz tomonidan yaratilgan GUID bo'yicha deduplikatsiya qiladi, lekin eski api3 kanali 20-soniyalik `SyncLog` oynasiga tayanadi — bundan eski qayta yuborishlar **dublikat buyurtma yaratadi**.
- **Zona tashqarisidagi tashriflar belgilanadi.** Savdo nuqtasining geozonasi radiusidan tashqarida check-in qilsangiz, `GPS_STATUS = 1` tashrifni ko'rib chiqish uchun belgilaydi.
- **Van-sotuvchi qarz yo'li ikkiga ajraladi.** Agar dileringizning *buyurtma bo'yicha qarz* sozlamasi yoqilgan bo'lsa va siz van-sotuvchi bo'lsangiz, har bir buyurtma joriy balansga qo'shilish o'rniga *yangi qarz qatori* yaratadi. Boshqa hisobot shakli.
- **Qoldiqni tekshirishni o'chirish ombor bo'yicha.** Tugmasi o'chirilgan ombor buyurtma vaqtida *"qoldiq yetarlimi?"* tekshiruvini o'tkazib yuboradi; u yerdagi sotuvlar minusga tushishi mumkin.
- **Avto vs retro bonus.** Avto-bonus = tizim bepul mahsulotni tanlaydi; retro-bonus = telefondan *siz* tanlaysiz. Qo'llab-quvvatlash murojaatlarida ikkalasini chalkashtirish soatlar yo'qotishga olib keladi.

## Uchrashadigan glossariy atamalari

- [Savdo nuqtasi](../concepts/outlet)
- [Tashrif](../concepts/visit)
- [AKB](../concepts/akb)
- [Narx turi](../concepts/price-type)
- [Bonus vs chegirma](../concepts/bonus-vs-discount)
- [Brak vs qaytarish](../concepts/defect-vs-reject)
- [KPI](../concepts/kpi)
- [Filial](../concepts/filial)
