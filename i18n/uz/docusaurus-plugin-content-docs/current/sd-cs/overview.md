---
sidebar_position: 1
title: sd-cs umumiy ko'rinishi
---

# sd-cs — Country Sales 3

**sd-cs** ("Country Sales 3") — bu ko'plab `sd-main` (diler)
o'rnatmalari ustida turadigan **bosh ofis** ilovasi. U brend
egasiga barcha dilerlari bo'yicha yagona oyna taqdim etish uchun mavjud.

## sd-cs nima qiladi

- **Konsolidatsiyalangan hisobotlar** — sotuvlar, qarzlar, KPI, AKB (faol mijozlar
  bazasi), bonuslar, defektlar, qaytarishlar — har bir diler bo'yicha.
- **Pivot analitika** — RFM, SKU, ekspeditor, tranzaksiyalar.
- **Bosh ofis ma'lumotnomasi** — master yozuvlar (mamlakat darajasidagi katalog, brendlar,
  segmentlar).
- **Asosan o'qish uchun** — operatsion yozuvlarning ko'pchiligi `sd-main`da sodir bo'ladi. sd-cs
  diler DBlarini o'qiydi va faqat o'ziniki ga yozadi.

## Texnologiya steki

sd-main bilan bir oilada:

| Qatlam | Texnologiya |
|-------|------|
| Framework | Yii 1.x |
| Til | PHP |
| DB | MySQL — **ikkita ulanish** (o'zining + dilerniki) |
| Kesh / sessiyalar | Redis (yagona komponent, `redis_cache`) |
| Mavzu | `themes/classic` (Yii mavzu tizimi) |
| Asset menejeri | symlink orqali (`linkAssets: true`) |

## Modullar

| Modul | Vazifasi |
|--------|---------|
| `user` | Autentifikatsiya + ruxsat |
| `directory` | Bosh ofis darajasidagi ma'lumotnoma (kataloglar, brendlar, segmentlar) |
| `report` | 30+ konsolidatsiyalangan hisobotlar |
| `pivot` | Pivot jadvallar (RFM, SKU, sotuv tafsiloti, tranzaksiyalar, defektlar, …) |
| `dashboard` | Yuqori darajadagi KPI |
| `api` | Server-server endpointlari (operator, billing, telegram-report va h.k.) |
| `api3` | Menejerlar mobil endpoint(lar)i |

## Repozitoriy

```
sd-cs/
├── index.php / cron.php / a.php
├── default_folders.php          bir martalik bootstrap
├── composer.json
├── themes/                      classic mavzu fayllari
├── fonts/
├── log/
└── protected/
    ├── config/
    │   ├── main.php
    │   ├── db.php (gitignored)  IKKI ulanish: cs_* va d0_*
    │   └── db_sample.php
    ├── components/
    ├── controllers/             SiteController, CatalogController
    ├── models/                  DbLog (qo'shimcha modellar har modulda aniqlanadi)
    ├── modules/                 (api, api3, dashboard, directory, pivot, report, user)
    └── migrations/
```

## Arxitektura (diagramma)

[FigJam doskasi](../architecture/diagrams.md)dagi
**SalesDoctor — sd-cs Architecture** ga qarang.

```mermaid
flowchart LR
  HQ[Bosh ofis foydalanuvchilari] --> APP[sd-cs]
  APP --> OWN[(MySQL cs_*)]
  APP -.-> D1[(Diler A d0_*)]
  APP -.-> D2[(Diler B d0_*)]
  APP -.-> DN[(Diler N d0_*)]
  APP --> RD[(Redis sessiyalar)]

  class HQ,APP,OWN,RD action
  class D1,D2,DN external
  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef external fill:#f3f4f6,stroke:#374151,color:#000
  classDef cron     fill:#ede9fe,stroke:#6d28d9,color:#000
```

## Shuningdek qarang

- [Bir nechta DB ulanishi](./multi-db.md)
- [Modullar](./modules.md)
- [Hisobotlar va pivotlar](./reports-pivots.md)
- [Lokal sozlash](./local-setup.md)
