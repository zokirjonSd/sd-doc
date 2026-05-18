---
sidebar_position: 1
title: Обзор sd-billing
---

# sd-billing — подписки, лицензии, платежи

**sd-billing** — это приложение **вендора платформы**, которое выставляет счета
каждому дилеру SalesDoctor (каждому `sd-main`) и каждой штаб-квартире (каждому `sd-cs`).

Оно владеет:

- **Подписки** — какой дилер может использовать какие пакеты и на какой
  срок.
- **Лицензии** — подписанный токен, который `sd-main` читает при логине, чтобы
  контролировать доступ к функциям.
- **Платежи** — поступления денег через шлюзы (Click, Payme, Paynet, MBANK,
  P2P) и оффлайн (наличные, P2P).
- **Взаиморасчёты** — ежедневная сверка балансов дистрибьютор ↔ дилер.
- **Уведомления** — Telegram + SMS, когда лицензия дилера скоро истечёт
  или поступили деньги.

## Стек технологий

| Слой | Технология |
|-------|------|
| Фреймворк | **Yii 1.1.15** (vendor-копия в `framework/`) |
| Язык | PHP (php-fpm 7.x в Docker) |
| База данных | **MySQL 8**, кодировка `utf8mb4`, префикс таблиц `d0_` |
| Кеш / сессии | На основе БД (без компонента Redis) |
| Cron | OS cron запускает `cron.php` (см. `protected/commands/cronjob.txt`) |
| Авторизация | Сессия + cookie (`WebUser` + `UserIdentity`) |
| Уведомления | Прокси Telegram-бота по адресу `http://10.0.0.2:3000` |
| SMS | **Eskiz** (UZ), **Mobizon** (KZ) |
| Платежи | Payme, Click, Paynet, P2P, MBANK, плюс интеграция с 1С |

## Модули

13 модулей Yii в `protected/modules/`:

| Модуль | Назначение |
|--------|---------|
| `api` | Входящие интеграции (Click, Payme, Paynet, 1C, License, SMS, Host, Quest, Maintenance) |
| `dashboard` | Внутренний админ-UI — дилеры, дистрибьюторы, платежи, подписки, графики |
| `operation` | Доменный CRUD — пакеты, подписки, платежи, тарифы, чёрный список, уведомления |
| `partner` | Партнёрский self-service портал (ограничен через `PartnerAccessService`) |
| `cashbox` | Кассы, типы потоков, переводы, расходы |
| `report` | Экраны отчётов |
| `setting` | Настройки приложения + просмотрщик системного лога |
| `notification` | Внутренние уведомления |
| `sms` | SMS-шаблоны и отправка |
| `bonus` | Логика бонусов / скидок (кварталы и т. п.) |
| `access` | Сетка разрешений на каждого пользователя |
| `directory` | Справочные данные |
| `dbservice` | Утилиты обслуживания БД |

## Структура репозитория

```
sd-billing/
├── index.php / cron.php        Веб + консольная точка входа
├── _index.php / _constants.php Шаблонные / sample-точки входа
├── docker/, docker-compose.yml Локальная + prod-like среда
├── doc/                        Разрозненные заметки (безопасность, интеграции,
│                               план тестирования)
├── log/, upload/, runtime/     Runtime-артефакты (gitignored)
├── framework/                  Vendor Yii 1.1.15 (не редактировать)
├── vendors/                    Зафиксированные vendor-библиотеки
└── protected/                  ВЕСЬ код приложения
    ├── config/
    │   ├── main.php            Веб-конфиг
    │   ├── console.php         Cron-конфиг
    │   ├── db.php              Подключение к MySQL (управляется через env)
    │   └── auth.php            Правила PhpAuthManager
    ├── components/             Сквозные сервисы (Curl, Telegram,
    │                           Access, …)
    ├── helpers/                ArrayHelper, DateHelper, QueryBuilder,
    │                           Validator
    ├── behaviors/              AjaxCrudBehavior,
    │                           ActiveRecordLogableBehavior
    ├── actions/                Переиспользуемые action-ы (ApiAction, …)
    ├── controllers/            SiteController (login / logout / error)
    ├── models/                 Корневые AR-модели
    │                           (Diler, Payment, Subscription, …)
    ├── modules/                См. таблицу модулей выше
    ├── commands/               Cron / CLI команды
    ├── migrations/             m*.php (yiic migrate)
    ├── extensions/             paynetuz, …
    └── views/                  Виды Site
```

## Диаграмма архитектуры

```mermaid
flowchart LR
  subgraph Inbound["Деньги и данные на вход"]
    PG[("Платёжные шлюзы<br/>Click · Payme · Paynet · MBANK · P2P")]
    EXT[("1C / внешние импорты")]
    PORTAL["Портал партнёра · админ UI"]
  end
  subgraph Bill["sd-billing (Yii 1.x)"]
    API["модуль api"]
    OP["модуль operation"]
    DASH["dashboard"]
    PART["partner"]
    CR["cron-команды<br/>(notify, settlement, stat, cleaner, …)"]
    NOT["notification + sms"]
  end
  subgraph Out["Исходящие"]
    TG[("Telegram (прокси бота 10.0.0.2:3000)")]
    SMS[("SMS-шлюз (Eskiz / Mobizon)")]
    LIC["Файлы лицензий → sd-main"]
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

## См. также

- [Доменная модель](./domain-model.md)
- [Модули](./modules.md)
- [Платёжные шлюзы](./payment-gateways.md)
- [Поток подписок и лицензирования](./subscription-flow.md)
- [Cron и взаиморасчёты](./cron-and-settlement.md)
- [Авторизация и доступ](./auth-and-access.md)
- [Локальная настройка](./local-setup.md)
- [Подводные камни безопасности](./security-landmines.md)
- [Интеграция с sd-main и sd-cs](./integration.md)
