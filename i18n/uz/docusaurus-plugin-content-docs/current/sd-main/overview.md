---
sidebar_position: 1
title: sd-main · Diler CRM
slug: /sd-main
audience: Barcha sd-main dasturchilari, PM, QA
summary: sd-main loyihasining bosh sahifasi — diler CRM (Yii 1.x PHP, multi-tenant, mobil + web + B2B online). Quyi daraxtlar tizim arxitekturasi, ish jarayonlari (modullar + API + integratsiyalar + frontend + UI) va ma'lumotlar sxemalarini qamrab oladi.
topics: [sd-main, dealer-crm, yii, distribution]
---

# sd-main — Diler CRM

**sd-main** (ichki nomi *Novus Distribution*) — bu SalesDoctor platformasining yuragi bo'lgan har bir diler uchun alohida ishlaydigan CRM. Har bir diler o'zining MySQL sxemasi (`d0_` prefiksi) bilan o'zining `sd-main` nusxasini ishga tushiradi. U buyurtmalarni qayd etadi, dala jamoasini boshqaradi, qoldiqlar va omborlarni yuritadi, to'lovlarni qayd qiladi, 1C / Didox / Faktura.uz bilan integratsiyalanadi hamda mobil va B2B online kanallarini taqdim etadi.

Quyidagi quyi daraxtlar sd-main hujjatlarini uchta yo'nalishga ajratadi. Vazifangizga mos keladiganini tanlang.

## Uchta quyi daraxt

| Quyi daraxt | Tarkibi | Qachon shu yerdan boshlash kerak… |
|----------|---------------|------------------|
| **[Tizim arxitekturasi](../architecture/overview.md)** | Texnologiya steki, multi-tenancy, keshlash, fon vazifalari va rejalashtirgich, loyiha tuzilmasi, xavfsizlik, deploy | Loyiha bilan tanishayotganingizda, ko'ndalang xatti-harakatlarni debug qilayotganingizda yoki platformani ekspluatatsiya qilayotganingizda |
| **[Ish jarayonlari](../modules/overview.md)** | Barcha modullar + API yuzasi + integratsiyalar + frontend + UI naqshlari | Funksionallikni yaratayotgan yoki o'zgartirayotganingizda |
| **[Ma'lumotlar sxemalari](../data/overview.md)** | ERD, asosiy entitetlar, sxema kelishuvlari, migratsiyalar | Ma'lumotlar bazasiga tegayotgan yoki hisobot yozayotganingizda |

## Bir qarashda

| Xususiyat | Qiymat |
|----------|-------|
| Stek | PHP 7.3 · Yii 1.x · Nginx + php-fpm · MySQL 8 · Redis 7 |
| Tenancy | Har bir mijoz uchun alohida DB, `TenantContext` orqali subdomen marshrutlash |
| Mobil | api3 yuzasi (Bearer-token autentifikatsiya) agent ilovasi uchun |
| B2B online | api4 yuzasi (token + Telegram-signed init) |
| Modullar | `protected/modules/` ichida 40+ Yii moduli |
| Diagrammalar | Manba hujjatlarda Inline Mermaid; kanonik FigJam [diagrammalar galereyasi](../diagrams/index.md)da |

## sd-main qolgan ikkita loyiha bilan qanday bog'langan

- **`sd-billing`** yuqori oqimda — u har bir sd-mainga litsenziya fayllari va telefon ma'lumotnomasi yangilanishlarini yuboradi va dilerlarga platforma uchun hisob-faktura chiqaradi. [Loyihalararo integratsiya xaritasi](../ecosystem.md#inter-project-integration-map)ga qarang.
- **`sd-cs`** quyi oqimda — u har bir sd-main DBsiga faqat o'qish uchun ulanish ochib, bosh ofis darajasidagi konsolidatsiyalangan hisobotlarni tuzadi. [sd-cs ↔ sd-main integratsiyasi](../sd-cs/sd-main-integration.md)ga qarang.

Loyihalararo yuza tor va bir tomonlama: sd-main `api/billing` va `api/license` endpointlarining cheklangan to'plamini taqdim etadi; qolgan hammasi bitta diler doirasi bilan cheklangan.
