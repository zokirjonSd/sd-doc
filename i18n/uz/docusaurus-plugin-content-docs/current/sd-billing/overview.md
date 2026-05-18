---
sidebar_position: 1
title: sd-billing umumiy ko'rinishi
---

# sd-billing — obunalar, litsenziyalar, to'lovlar

**sd-billing** — bu har bir SalesDoctor dileriga (har bir `sd-main`) va
har bir bosh ofisga (har bir `sd-cs`) hisob-faktura chiqaradigan **platforma-vendor**
ilovasi.

U quyidagilarga egalik qiladi:

- **Obunalar** — qaysi diler qaysi paketlardan va qancha vaqt
  foydalanishi mumkin.
- **Litsenziyalar** — `sd-main` login paytida o'qiydigan va
  funksiyalarga ruxsatni boshqaradigan imzolangan token.
- **To'lovlar** — gateway (Click, Payme, Paynet, MBANK,
  P2P) va offline (naqd, P2P) orqali kelgan pul.
- **O'zaro hisob-kitoblar** — distribyutor ↔ diler
  balanslarining kunlik tekshiruvi.
- **Bildirishnomalar** — dilerning litsenziyasi tugashga yaqin
  qolganda yoki pul kelganda Telegram + SMS.

## Texnologiya steki

| Qatlam | Texnologiya |
|-------|------|
| Framework | **Yii 1.1.15** (`framework/` ichida vendor) |
| Til | PHP (Dockerda php-fpm 7.x) |
| Ma'lumotlar bazasi | **MySQL 8**, charset `utf8mb4`, jadval prefiksi `d0_` |
| Kesh / sessiyalar | DB asosida (Redis komponenti yo'q) |
| Cron | OS cron `cron.php` ni ishga tushiradi (`protected/commands/cronjob.txt` ga qarang) |
| Autentifikatsiya | Sessiya + cookie (`WebUser` + `UserIdentity`) |
| Bildirishnomalar | `http://10.0.0.2:3000` manzilidagi Telegram bot proksisi |
| SMS | **Eskiz** (UZ), **Mobizon** (KZ) |
| To'lovlar | Payme, Click, Paynet, P2P, MBANK, hamda 1C integratsiyasi |

## Modullar

`protected/modules/` ichida 13 ta Yii moduli:

| Modul | Vazifasi |
|--------|---------|
| `api` | Kiruvchi integratsiyalar (Click, Payme, Paynet, 1C, License, SMS, Host, Quest, Maintenance) |
| `dashboard` | Ichki admin UI — dilerlar, distribyutorlar, to'lovlar, obunalar, grafiklar |
| `operation` | Domen CRUD — paketlar, obunalar, to'lovlar, tariflar, qora ro'yxat, bildirishnomalar |
| `partner` | Sherik o'z-o'ziga xizmat ko'rsatish portali (`PartnerAccessService` orqali cheklangan) |
| `cashbox` | Kassalar, oqim turlari, o'tkazmalar, sarflar |
| `report` | Hisobot ekranlari |
| `setting` | Ilova sozlamalari + tizim log ko'ruvchi |
| `notification` | Ilova ichidagi bildirishnomalar |
| `sms` | SMS shablonlari + yuborish |
| `bonus` | Bonus / chegirma mantig'i (choraklar va h.k.) |
| `access` | Har bir foydalanuvchi uchun ruxsat panjarasi |
| `directory` | Ma'lumotnoma ma'lumotlari |
| `dbservice` | DB texnik xizmat ko'rsatish utilitalari |

## Repozitoriy tuzilmasi

```
sd-billing/
├── index.php / cron.php        Veb + konsol kirish nuqtasi
├── _index.php / _constants.php Sample / shablon kirishlari
├── docker/, docker-compose.yml Lokal + prod-like muhit
├── doc/                        Tartibsiz yozuvlar (xavfsizlik, integratsiyalar,
│                               test rejasi)
├── log/, upload/, runtime/     Runtime artefaktlar (gitignored)
├── framework/                  Vendor Yii 1.1.15 (tahrirlamang)
├── vendors/                    Mahkamlangan vendor kutubxonalar
└── protected/                  BARCHA ilova kodi
    ├── config/
    │   ├── main.php            Veb konfiguratsiya
    │   ├── console.php         Cron konfiguratsiyasi
    │   ├── db.php              MySQL ulanishi (env asosida)
    │   └── auth.php            PhpAuthManager qoidalari
    ├── components/             Ko'ndalang xizmatlar (Curl, Telegram,
    │                           Access, …)
    ├── helpers/                ArrayHelper, DateHelper, QueryBuilder,
    │                           Validator
    ├── behaviors/              AjaxCrudBehavior,
    │                           ActiveRecordLogableBehavior
    ├── actions/                Qayta foydalaniladigan action lar (ApiAction, …)
    ├── controllers/            SiteController (login / logout / error)
    ├── models/                 Yuqori darajadagi AR modellar
    │                           (Diler, Payment, Subscription, …)
    ├── modules/                Yuqoridagi modullar jadvaliga qarang
    ├── commands/               Cron / CLI buyruqlar
    ├── migrations/             m*.php (yiic migrate)
    ├── extensions/             paynetuz, …
    └── views/                  Site ko'rinishlari
```

## Arxitektura diagrammasi

```mermaid
flowchart LR
  subgraph Inbound["Pul va ma'lumot kirishi"]
    PG[("To'lov gateway lari<br/>Click · Payme · Paynet · MBANK · P2P")]
    EXT[("1C / tashqi importlar")]
    PORTAL["Sherik portali · admin UI"]
  end
  subgraph Bill["sd-billing (Yii 1.x)"]
    API["api moduli"]
    OP["operation moduli"]
    DASH["dashboard"]
    PART["partner"]
    CR["cron buyruqlari<br/>(notify, settlement, stat, cleaner, …)"]
    NOT["notification + sms"]
  end
  subgraph Out["Chiquvchi"]
    TG[("Telegram (bot proksi 10.0.0.2:3000)")]
    SMS[("SMS gateway (Eskiz / Mobizon)")]
    LIC["Litsenziya fayllari → sd-main"]
    STAT["Status pings → sd-cs"]
  end
  subgraph DB["MySQL 8 (d0_*)"]
    direction TB
  end
  PG --> API
  EXT --> API
  PORTAL --> DASH
  PORTAL --> OP
  PORTAL --> PART
  API --> DB
  OP --> DB
  DASH --> DB
  PART --> DB
  CR --> DB
  CR --> NOT
  NOT --> TG
  NOT --> SMS
  CR --> LIC
  API --> LIC
  CR --> STAT

  class PG,EXT,TG,SMS external
  class PORTAL,API,OP,DASH,PART,CR,NOT,LIC,STAT action
  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef external fill:#f3f4f6,stroke:#374151,color:#000
  classDef cron     fill:#ede9fe,stroke:#6d28d9,color:#000

  style Inbound fill:#ffffff,stroke:#cccccc
  style Bill fill:#ffffff,stroke:#cccccc
  style Out fill:#ffffff,stroke:#cccccc
  style DB fill:#ffffff,stroke:#cccccc
```

## Shuningdek qarang

- [Domen modeli](./domain-model.md)
- [Modullar](./modules.md)
- [To'lov gateway lari](./payment-gateways.md)
- [Obuna va litsenziyalash oqimi](./subscription-flow.md)
- [Cron va o'zaro hisob-kitoblar](./cron-and-settlement.md)
- [Autentifikatsiya va ruxsat](./auth-and-access.md)
- [Lokal sozlash](./local-setup.md)
- [Xavfsizlik tuzoqlari](./security-landmines.md)
- [sd-main va sd-cs bilan integratsiya](./integration.md)
