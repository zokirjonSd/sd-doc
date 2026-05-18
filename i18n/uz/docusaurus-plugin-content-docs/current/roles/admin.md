---
title: Administrator (super-admin) — shu yerdan boshlang
sidebar_position: 1
audience: Admin
summary: Dilerning super-admini. Platformani sozlaydi, foydalanuvchilar va RBACni boshqaradi, davrni yopadi va integratsiyalarni boshqaradi.
topics: [role-landing]
---

# Xush kelibsiz, Administrator

Siz ushbu diler ma'lumotlar bazasidagi **1**-rolsiz — eng yuqori imtiyozli foydalanuvchi. Siz buyurtma qabul qilmaysiz va mijozlarga tashrif buyurmaysiz. Siz tizim qanday ishlashini sozlaysiz: kim tizimga kira oladi, ular nimani ko'ra oladi, kitoblar qachon yopiladi, qaysi tashqi tizimlarga so'rov yuboriladi va mobil ilovada qaysi tugmalar yoqilgan.

Siz global server parametrlarini tahrirlash va davrni yopishni amalga oshira oladigan yagona rolsiz. Bu imtiyoz bilan birga, oddiy kunlik oqimdan tashqarida qilgan har qanday o'zgarishingiz uchun toza audit izini saqlash mas'uliyati keladi.

## Birinchi 5 daqiqada

- [Autentifikatsiya va rollar](../security/auth-and-roles) — 1–11 rollarning har biri nima qila oladi.
- [RBAC](../security/rbac) — operatsiyalar ruxsatlarga qanday taqsimlanadi.
- [sd-main xavfli joylari](../security/sd-main-landmines) — bilishingiz kerak bo'lgan har bir jim ishlamay qolish rejimi.

## Kundalik vazifalar

| Vazifa | Adminda qayerda | Qo'llanma |
|------|-------------------|----------|
| Foydalanuvchi yaratish yoki tahrirlash / rolni o'zgartirish | `/settings/access-staff` | [Agentni sozlash](../tutorials/setup-agent) |
| Davrni yopish sanasini o'rnatish yoki yangilash | `/settings/closed` | [Server tugmalari va davrni yopish](../quality/settings/server-toggles-and-period-close) |
| Global server parametrlarini tahrirlash | `/settings/params` | [Server tugmalari](../quality/settings/server-toggles-and-period-close) |
| RBAC ruxsatlarini sozlash | `/settings/rbac` | [RBAC va foydalanuvchilar](../quality/settings/rbac-and-users) |
| Kassalarni boshqarish | `/settings/cashbox` | [Kassa boshqaruvi](../quality/settings/cashbox-management) |
| Narx turlarini sozlash | `/settings/price-type` | [Narx turlari](../quality/settings/price-types) |
| Integratsiyani ulash (1C / Faktura.uz / Telegram) | `/integration` | [Integratsiyalar haqida umumiy ma'lumot](../integrations/overview) |
| Yangi filialni ulash | `/settings/filial` | [Multi-tenancy](../architecture/multi-tenancy) |

## Ma'lumotnoma

- [Settings moduli](../modules/settings-access-staff) — admin yuzasi
- [Autentifikatsiya va rollar](../security/auth-and-roles)
- [Ma'lumotlarni izolyatsiya qilish](../security/data-isolation)
- [Multi-tenancy](../architecture/multi-tenancy)
- [RBAC](../security/rbac) — ruxsatlar matritsasi
- [Integration moduli](../modules/integration)

## Tez-tez uchraydigan xatolar

- **`FILIAL_ID` — tenantlar orasidagi chegara.** `FILIAL_ID` siz xom SQL yoki saqlangan protsedura filiallar o'rtasida ma'lumot sizib chiqaradi — qarang [sd-main xavfli joylari](../security/sd-main-landmines).
- **Davrni yopish — diler darajasidagi sozlama, filial darajasida qo'llaniladi.** Har bir filial o'z kalendariga qarab yopiladi; bitta global kesish sanasini taxmin qilmang.
- **Agent paketini tahrirlash read-modify-write tartibida.** Bir agentning bir xil `SETTINGS` blokining turli kalitlarini tahrirlayotgan ikki administrator bir-birini jim ravishda qoplab tashlashi mumkin. Qarang [agents-packet](../quality/team/agents-packet#conflict-landmine--the-read-modify-write-hazard).
- **Hamma noldagi KPI qatorni o'chiradi.** KPIdagi barcha maqsadli qiymatlarni tozalash o'sha oy uchun `Kpi` + `KpiTask` qatorlarini o'chiradi — tasodifan qilish oson.
- **Obuna chegarasi agent yaratish vaqtida qo'llaniladi.** Litsenziya chegarasidan oshib ketgan diler jim ravishda yangi aktiv agentlarni qabul qilmaydi.

## Uchrashadigan glossariy atamalari

- [Filial](../concepts/filial)
- [Davrni yopish](../concepts/period-close)
- [Narx turi](../concepts/price-type)
- [KPI](../concepts/kpi)
- [Savdo nuqtasi](../concepts/outlet)
- [Bonus vs chegirma](../concepts/bonus-vs-discount)
- [Brak vs qaytarish](../concepts/defect-vs-reject)
