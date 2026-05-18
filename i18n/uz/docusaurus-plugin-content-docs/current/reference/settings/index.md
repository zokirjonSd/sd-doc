---
sidebar_position: 1
title: Sozlamalar katalogi
audience: Backend muhandislari, ops, qoʻllab-quvvatlash
summary: Uchta loyihadagi barcha runtime bayroqlari, feature-flaglar va per-tenant sozlamalar — kerakli "rychag"ni grep’siz topish uchun guruhlangan.
topics: [settings, toggles, feature-flags, params, server-settings, catalog]
---

# Sozlamalar katalogi

SalesDoctor ekotizimidagi har bir loyihada runtime’da xulq-atvorni oʻzgartiruvchi bir nechta konfiguratsiya qatlami bor. Bu sahifa — indeks: kerakli yuzani tanlang.

| Sahifa | Yuza | Qachon ishlatish |
|--------|------|------------------|
| [sd-main · server sozlamalari](./sd-main-server-settings.md) | Global / per-tenant bayroqlar — `ServerSettings`, `Yii::app()->params` va dinamik `params.json` orqali oʻqiladi | Butun tenant xulqini oʻzgartirmoqchisiz — pul yaxlitlash, tashrif masofasi, davrni yopish nazorati, feature-flaglar |
| [sd-main · tenant konfiguratsiyasi](./sd-main-tenant-settings.md) | Per-tenant maʼlumotnoma jadvallari — narx turlari, bonus/skidka qoidalari, kassa, kanallar, savdo turlari | Yangi narxlar roʻyxati qoʻshmoqchisiz, aksiyani sozlamoqchisiz, kanal taʼriflarini oʻzgartirmoqchisiz |
| [sd-billing · sozlamalar](./sd-billing-settings.md) | Ilova boʻylab sozlamalar + billing platformasi ichidagi maʼlumotnoma CRUD | Vendor tomonini boshqarasiz — valyutalar, tasniflar, shaharlar, tizim jurnali |
| [sd-cs · sozlamalar](./sd-cs-settings.md) | HQ control-plane sozlamalari — saqlangan pivotlar, filial koʻrinishi, rol defaultlari | HQ foydalanuvchilari, hududlar va saqlangan hisobot layoutlarini boshqarasiz |

## Qisqacha yoʻnaltirish

**Sozlama qayerda joylashgan?**

- **Statik konfig** — `protected/config/main.php`, `params.php`, `db.php`, `auth.php`. Oʻzgartirish deploy talab qiladi.
- **Dinamik parametrlar** — `protected/config/params.json` (sd-main). Sozlamalar UI’i yoki `SaveDynamicParamAction` API orqali runtime’da tahrirlanadi. Deploy kerak emas; keyingi soʻrovda kuchga kiradi.
- **DB maʼlumotnoma jadvallari** — narx turlari, valyutalar, bonus qoidalari, kanallar. Standart CRUD UI orqali tahrirlanadi. Yangi buyurtmalar / yangi tashriflar uchun darhol kuchga kiradi.
- **Per-user afzalliklar** — datatable ustun tartibi, default filtrlar. `tableControl`’da saqlanadi. Faqat tahrirlovchi foydalanuvchiga taʼsir qiladi.

**Kim nimani oʻzgartira oladi?**

| Qatlam | Kim tahrir qila oladi |
|--------|----------------------|
| Statik konfig | Shell kirishiga ega DevOps |
| Dinamik parametrlar | `operation.settings.params` amaliyotiga ega tenant admin |
| Maʼlumotnoma jadvallari | Tenant admin / power user (jadvalga qarab farq qiladi) |
| Per-user afzalliklar | Foydalanuvchining oʻzi |

## Yana qarang

- [`settings` moduli maʼlumotnomasi](/docs/modules/settings) — quyidagi bayroqlar uchun UI yuzasi
- [Arxitektura / konfiguratsiya](/docs/project/configuration) — fayllar boʻyicha konfiguratsiya tahlili
- [Davrni yopish konsepsiyasi](/docs/concepts/period-close) — eng katta natijaga ega sozlama
- [Xavfsizlik / RBAC](/docs/security/rbac) — har bir himoyalangan sozlama tekshiriladigan amaliyot satrlari
