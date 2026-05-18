---
sidebar_position: 1
title: Обзор sd-cs
---

# sd-cs — Country Sales 3

**sd-cs** ("Country Sales 3") — это приложение **штаб-квартиры**, которое
стоит над множеством установок `sd-main` (дилерских). Оно даёт
владельцу бренда единое окно по всем своим дилерам.

## Что делает sd-cs

- **Сводные отчёты** — продажи, долги, KPI, АКБ (активная клиентская
  база), бонусы, дефекты, возвраты — по всем дилерам.
- **Сводная аналитика** — RFM, SKU, экспедитор, транзакции.
- **Справочник штаб-квартиры** — мастер-данные (страновой каталог, бренды,
  сегменты).
- **Преимущественно чтение** — большинство операционных записей происходит в `sd-main`. sd-cs
  читает БД дилеров и пишет только в собственную.

## Стек технологий

То же семейство, что и sd-main:

| Слой | Технология |
|-------|------|
| Фреймворк | Yii 1.x |
| Язык | PHP |
| БД | MySQL — **два соединения** (собственное + дилерское) |
| Кеш / сессии | Redis (одиночный компонент, `redis_cache`) |
| Тема | `themes/classic` (система тем Yii) |
| Менеджер ассетов | через симлинки (`linkAssets: true`) |

## Модули

| Модуль | Назначение |
|--------|---------|
| `user` | Аутентификация и доступ |
| `directory` | Справочник уровня штаб-квартиры (каталоги, бренды, сегменты) |
| `report` | 30+ сводных отчётов |
| `pivot` | Сводные таблицы (RFM, SKU, детализация продаж, транзакции, дефекты, …) |
| `dashboard` | KPI верхнего уровня |
| `api` | Эндпоинты сервер-сервер (operator, billing, telegram-report и т. д.) |
| `api3` | Мобильный эндпоинт(ы) для менеджеров |

## Репозиторий

```
sd-cs/
├── index.php / cron.php / a.php
├── default_folders.php          одноразовая инициализация
├── composer.json
├── themes/                      файлы темы classic
├── fonts/
├── log/
└── protected/
    ├── config/
    │   ├── main.php
    │   ├── db.php (gitignored)  ДВА соединения: cs_* и d0_*
    │   └── db_sample.php
    ├── components/
    ├── controllers/             SiteController, CatalogController
    ├── models/                  DbLog (дополнительные модели определяются в каждом модуле)
    ├── modules/                 (api, api3, dashboard, directory, pivot, report, user)
    └── migrations/
```

## Архитектура (диаграмма)

См. **SalesDoctor — sd-cs Architecture** на
[доске FigJam](../architecture/diagrams.md).

```mermaid
flowchart LR
  HQ[Пользователи ШК] --> APP[sd-cs]
  APP --> OWN[(MySQL cs_*)]
  APP -.-> D1[(Дилер A d0_*)]
  APP -.-> D2[(Дилер B d0_*)]
  APP -.-> DN[(Дилер N d0_*)]
  APP --> RD[(Redis сессии)]

  class HQ,APP,OWN,RD action
  class D1,D2,DN external
  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef external fill:#f3f4f6,stroke:#374151,color:#000
  classDef cron     fill:#ede9fe,stroke:#6d28d9,color:#000
```

## См. также

- [Подключение к нескольким БД](./multi-db.md)
- [Модули](./modules.md)
- [Отчёты и сводные таблицы](./reports-pivots.md)
- [Локальная настройка](./local-setup.md)
