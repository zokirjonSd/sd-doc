---
sidebar_position: 5
title: Настройки sd-cs
audience: Backend-инженеры, ops, поддержка
summary: Все статические конфигурационные файлы, ACL-строки, сохранённые сводные таблицы и дефолты ролей, формирующие поведение HQ control-plane в sd-cs.
topics: [settings, toggles, sd-cs, configuration, acl, filial-visibility, role-defaults, catalog]
---

# sd-cs — каталог настроек

HQ control-plane (`sd-cs`, "Country Sales") — это multi-dealer dashboard. Одна инсталляция sd-cs может переключаться между несколькими тенантскими БД в runtime через `Yii::app()->dealer`, представлять агрегированные отчёты по всем из них и ограничивать видимость per-HQ-user через ACL области филиалов. Поведение формируется пятью слоями:

1. **Статические конфигурационные файлы** под `protected/config/` — модули, БД, redis, тема.
2. **Runtime-«рычаг» переключения дилера** — `Yii::app()->dealer` это per-tenant подключение к БД, переключаемое per-request; не сама по себе настройка, но master-«рычаг», определяющий, чьи тенантские данные вы смотрите.
3. **ACL видимости филиалов** — строки `cs_user_filial` ограничивают каждого HQ-пользователя набором филиалов.
4. **Сохранённые layout’ы сводных таблиц** — таблица `cs_pivot_config` хранит именованные JSON layout’ы per pivot-отчёт, по ключу `ReportConfigCode` на стороне контроллера.
5. **Role + per-action access строки** — `cs_access_role` (одна строка на role × operation) и `cs_access_user` (per-user overrides), с каноническим списком операций, захардкоженным в `AccessManager::$accesses`.

## Статический конфиг — `protected/config/`

| Файл | Назначение | На что влияет его изменение |
|------|------------|-----------------------------|
| `main.php` | Bootstrap web-приложения — модули, компоненты, URL-правила, asset manager, тема | Список регистрации модулей (`user`, `directory`, `report`, `dashboard`, `pivot`, `api`, `api3`). Добавление или удаление модуля отключает все контроллеры под ним. |
| `console.php` | Bootstrap CLI — пока на шаблоне Yii skeleton (sqlite test DB). Продакшн-cron использует переопределения `db.php`; этот файл активно не используется в развёрнутых инсталляциях. | Сегодня почти ничего — сохранён для shell-доступа `yiic`. |
| `db.php` | **Два** подключения к БД. `db` указывает на HQ-схему (по умолчанию `cs3_demo`, префикс `cs_`). `dealer` указывает на схему одного тенанта (по умолчанию `b_demo`, префикс `d0_`). Оба наследуют `mysql:host=db`, user `jamshid`, password `secret` в шаблоне в репо — продакшн перезаписывает этот файл при деплое. | Какую HQ-схему и какой начальный тенант читает приложение. Подключение `dealer` переназначается per-request — см. ниже. |
| `db_sample.php` | Шаблон выше | Ничего — скопировать в `db.php` при первой установке. |
| `test.php` | Конфиг PHPUnit harness | Только тестовые прогоны. |
| `params.php` | Опциональные override-параметры, мержащиеся в массив `params` в `main.php`. Файл включается только `if (file_exists(...))`. | Site-специфичные значения (legacy — большинство инсталляций без него). |

### `params` в main.php

| Ключ | Default | Где читается |
|------|---------|--------------|
| `adminEmail` | `tillayev00@gmail.com` | Yii уведомления об ошибках / падении cron. Мержится с тем, что предоставляет `params.php`. |

### `components` в main.php

Заметные компоненты, работающие как переключатели на boot’е:

| Компонент | Эффект |
|-----------|--------|
| `accessManager` (class `user.components.AccessManager`) | Загружает каноническую карту `$accesses`. Каждый вызов `hasAccess(...)` контроллера попадает в этот синглтон. |
| `themeManager` с `theme` = `classic` | Переключает, какой layout `themes/<name>/` рендерится. Смена ключа темы в `main.php` позволяет поставить tenant-специфичный скин. |
| `redis_cache` (`hostname` 10.0.0.11, port 6379) | Кэш-бекенд. IP захардкожен. Неправильный маршрут — каждый cache-lookup бросает. |
| `session` (class `CCacheHttpSession`, `cacheID` `redis_cache`, `timeout` 7200) | Хранение сессий. Двухчасовой idle-лимит. |
| `assetManager.linkAssets` = `true`, `forceCopy` = `false` | Symlink ассетов в продакшне для cache-инвалидации; копирование в dev. Переключите на `forceCopy` на shared-хостах, не разрешающих symlinks. |

## Runtime-«рычаг» переключения дилера

`Yii::app()->dealer` — это `CDbConnection`, зарегистрированный в `db.php` и переназначаемый в начале каждого запроса в зависимости от того, какого дилера выбрал HQ-пользователь. **Это не настройка** — нет UI-поля, постоянно переключающего его — но это master-«рычаг», определяющий, чьи тенантские данные вы читаете.

Он используется в десятках мест:

- `components/SideMenu.php` строка 481 — строит меню из тенантской БД.
- `components/BaseModel.php` строка 165 — грузит списки моделей из тенанта.
- `components/Report.php` строки 360 и 362 — каждый агрегированный отчёт выполняется по `dealer`.
- `commands/IsellmoreCommand.php` и `Isellmore4Command.php` — cron-агрегаторы итерируют по каждому активному дилеру, переназначая `dealer` на каждом проходе.
- Каждый `pivot/*Controller.php` и большинство `report/*Controller.php` и `directory/*Controller.php` напрямую вызывают `Yii::app()->dealer->createCommand(...)`.

```mermaid
flowchart LR
    A[HQ user logs in] --> B[Picks dealer from header dropdown]
    B --> C[Session stores selected dealer ID]
    C --> D[Each request rebinds<br/>Yii::app()->dealer to that<br/>dealer's CDbConnection]
    D --> E[Every report / pivot /<br/>directory query reads from dealer]
    F[Cron Isellmore4] --> G[Iterates active dealers]
    G --> H[Rebinds dealer per iteration]
    H --> I[Aggregates into cs_ tables]
```

Перекрёстная ссылка: см. [`/docs/sd-cs/multi-db`](/docs/sd-cs) для полной механики, включая то, как DSN дилера строится из строк `cs_diler` и как cron обходит активный список.

## ACL видимости филиалов — `cs_user_filial`

Каждый HQ-пользователь ограничен набором филиалов. Таблица маленькая:

```sql
CREATE TABLE cs_user_filial (
    id INT NOT NULL AUTO_INCREMENT,
    filial_id INT NOT NULL,
    user_id INT NOT NULL,
    create_by INT NOT NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(id),
    CONSTRAINT user_key FOREIGN KEY (user_id) REFERENCES cs_user(id) ON DELETE CASCADE
);
```

| Колонка | Смысл |
|---------|-------|
| `user_id` | FK на `cs_user.id` — каскадное удаление |
| `filial_id` | FK на строки `Filial` тенанта (живут в БД дилера, не в HQ — на уровне БД нет foreign-key constraint) |
| `create_by` | HQ-пользователь, выдавший область |
| `create_time` | Когда был выдан грант |

Модель `UserFilial` (в `protected/modules/directory/models/UserFilial.php`) экспонирует двух хелперов:

| Хелпер | Назначение |
|--------|------------|
| `UserFilial::getFilials($prefix, $pre)` | Возвращает список филиалов, видимых текущему HQ-пользователю. **Админы получают каждый активный филиал** (`Filial::getList(... 'active = "Y"')`); не-админы получают только филиалы со строкой в `cs_user_filial`. |
| `UserFilial::getBonus($prefix, $modelFilial, $id)` | Возвращает список ID бонусов / скидок / royalty, видимых пользователю. Админы видят всё; не-админы видят только те, чей `FILIAL_ID` в их области. Вызывается из `BonusController`, `SkidkaController`, `SkidkaManualController`, `RoyaltyController`. |

**Паттерн оценки ACL:**

Каждый защищённый контроллер делает примерно:

```php
$access = $this->accessManager->hasAccess('directory.bonus.update');
$user_filial_bonus = UserFilial::model()->getBonus();
if ($access || Yii::app()->user->isAdmin()
   || $bonus['create_by'] == Yii::app()->user->id
   || in_array($bonus['id'], $user_filial_bonus)) {
    // proceed
}
```

То есть не-админ может редактировать бонус, если **любое** из:

1. У него есть строка операции (`directory.bonus.update`).
2. Он сам создал бонус.
3. Бонус привязан к филиалу в его области `cs_user_filial`.

### Другие таблицы области филиалов

Они расширяют тот же паттерн для конкретных справочных данных:

| Таблица | Заметки |
|---------|---------|
| `cs_filial_detail` | Связывает филиалы с территориями (и метка `alt`) |
| `cs_filial_group` | Many-to-many между филиалами и группировками `cs_group` |

## Семантика сохранённых сводных таблиц — `cs_pivot_config`

Каждый pivot-style отчёт хранит свои именованные layout’ы (какие колонки, строки, фильтры, сортировки) в `cs_pivot_config`:

```sql
CREATE TABLE cs_pivot_config (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(100) NOT NULL,
    config TEXT NOT NULL,
    create_by INT NOT NULL,
    update_by INT NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME NULL,
    PRIMARY KEY(id)
);
```

Каждый контроллер объявляет свой `const ReportConfigCode` и использует его как фильтр `code` при листинге или сохранении. Полный набор:

| Контроллер | `ReportConfigCode` | Что хранит строка |
|------------|--------------------|-------------------|
| `pivot/UserAccessController` | `userAccess` | Layout’ы user-access pivot’а |
| `pivot/PlanVisitController` | `planVisit` (также `planVisit_detail`) | Layout’ы plan-visit summary и detail |
| `pivot/NewDiscountController` | `sale` | Делится с `NewSaleController` — layout’ы pivot’а sale-стороны |
| `pivot/NewSaleController` | `sale` | Тот же код выше — оба контроллера делят сохранённые layout’ы |
| `pivot/ExpeditorController` | `expeditor` (плюс detail-вариант) | Layout’ы pivot’а экспедитора |
| `pivot/SkuController` | `consumption` | Делится с `ConsumptionController` |
| `pivot/ConsumptionController` | `consumption` | Тот же код выше |
| `pivot/PurchaseController` | `purchase` | Layout’ы pivot’а покупок |
| `pivot/AkbController` | `akb` | Layout’ы pivot’а AKB |
| `pivot/LotReportController` | `lot_report` | Layout’ы pivot’а отслеживания лотов |
| `pivot/TransactionsController` | `transaction` | Layout’ы pivot’а транзакций |
| `pivot/SaleDetailController` | `sale_detail` | Layout’ы pivot’а sale-detail |
| `report/PivotInventoryController` | `pivot_inventory` | Layout’ы pivot’а инвентаризации |
| `report/MovementController` | `movement` | Layout’ы межфилиальных перемещений |
| `report/PlanningController` | `planning` | Layout’ы pivot’а agent-planning |
| `report/InventoryController` | `inventoryScan` | Pivot inventory-scan |
| `report/SummaryBonusController` | `bonus` | Summary-bonus pivot |
| `report/BonusSaleController` | `bonus-sale` | Bonus-sale pivot |
| `directory/InventoryController` | `inv` | Directory-inventory pivot |

**Механика save / delete** (типичная реализация, например `PivotInventoryController::actionSaveReport()` строки 507–543):

1. POST body декодируется `getData()`.
2. Если body несёт `id`, эта строка `PivotConfig` загружается и обновляется; иначе вставляется новая строка.
3. `name` ← заголовок от пользователя, `config` ← JSON-encoded layout, `code` ← `ReportConfigCode` контроллера.
4. `actionDeleteReport()` физически удаляет по primary key — soft-delete нет, проверки ownership нет дальше того, что прописано в whitelist `allowedActions` контроллера.

**Специальные строки** — несколько контроллеров используют `name` + `code` вместе как singleton config-слот, а не список:

| Строка | Используется | Назначение |
|--------|--------------|------------|
| `name = 'okb_config', code = 'okb_config'` | `report/OkbController` | Единственная конфигурация OKB (type + items) — есть только одна такая строка, редактируется на месте |
| `name = 'nmedov_categories', code = 'nmedov_categories'` | `report/NmedovController` | Whitelist категорий NMEDOV |
| `name = 'nmedov_filials', code = 'nmedov_filials'` | `report/NmedovController` | Whitelist филиалов NMEDOV |

## Дефолты ролей — `AccessManager::$accesses`

Канонический список операций **захардкожен** в `protected/modules/user/components/AccessManager.php` как static-массив. Каждая запись — `'<module>.<controller>.<action>' => '<Russian label>'`. Выдача операции — вставка строки в `cs_access_role` (per role) или `cs_access_user` (per user) с `name`, совпадающим с ключом операции, и `access` = `1`.

| User role (`User::ROLE_*`) | Значение | Доступ по умолчанию |
|----------------------------|----------|---------------------|
| `ROLE_ADMIN` | `1` | **Обходит каждую проверку** — `AccessManager::hasAccess()` short-circuit’ит на `isAdmin()` и возвращает true. Строки `cs_access_role` не консультируются. |
| `ROLE_MANAGER` | `2` | Только операции, явно перечисленные в `cs_access_role` где `role = 2` |
| `ROLE_OPERATOR` | `3` | Тот же паттерн, `role = 3` |

Полное пространство имён операций (≈ 250 записей) сгруппировано по модулям:

| Модуль | Образцы операций | Заметки |
|--------|------------------|---------|
| `report.*` | `report.sell.index`, `report.store.index`, `report.okb.index`, `report.akb.index`, `report.debt.index`, `report.inventory.index`, `report.movement.index`, `report.purchase.index`, `report.kpi.index`, `report.nmedov.index`, ... | Каждый top-level отчёт имеет как минимум `.index` операцию. Подсекции добавляют `.scan`, `.dashboard`, `.daily`. |
| `user.default.*` | `user.default.index`, `.create`, `.update`, `.delete` | CRUD HQ-пользователей |
| `dashboard.daily.index` | Одна строка | Единый daily-dashboard |
| `directory.<entity>.*` | `directory.region.{index,create,update,delete}`, `directory.territory.*`, `directory.adtAudit.*`, `directory.adtBrand.*`, ..., `directory.bonus.{index,create,update,onlyUsers}`, `directory.skidka.*`, `directory.skidkaManual.*`, `directory.royalty.*`, `directory.rlpBonus.*`, ... | Самая большая группа. Большинство сущностей имеют `.index`, `.create`, `.update`; `.delete` закомментирован для многих (намеренно — только soft-delete). `bonus`, `skidka`, `royalty`, `skidkaManual` добавляют `.onlyUsers` (показывать только элементы, привязанные к текущему пользователю). |
| `pivot.<report>.index` | `pivot.sale.index`, `pivot.discount.index`, `pivot.rfm.index`, `pivot.saleDetail.index`, `pivot.defect.index`, `pivot.transactions.index`, `pivot.consumption.index`, `pivot.planVisit.index`, `pivot.expeditor.index`, `pivot.userAccess.index`, `pivot.lotReport.index`, `pivot.purchase.index`, `pivot.akb.index` | Каждый pivot-отчёт нуждается в собственном гранте |

### Иерархия

`AccessManager::hasAccess($operation)`:

1. Если пользователь admin (`User::ROLE_ADMIN = 1`) → return true.
2. Lazy-загружает строки `cs_access_role` для роли пользователя в `$this->_access`.
3. Затем грузит строки `cs_access_user` для пользователя — они переопределяют грант роли.
4. Return `!empty($this->_access[$operation])`.

**Следствие:** per-user строки в `cs_access_user` переопределяют per-role строки в `cs_access_role`. Чтобы отозвать одну операцию у одного менеджера без влияния на других — вставьте строку `cs_access_user` с `access = 0`.

## Справка географической иерархии

Четыре таблицы образуют географическое дерево, которое HQ использует для группировки филиалов:

| Таблица | Колонки | FK | Заметки |
|---------|---------|-----|---------|
| `cs_country` | `id`, `name`, `sort`, `create_by`, `update_by`, `create_time`, `update_time` | — | Вершина иерархии. На установке сидится `('Узбекистан', 1, 1)`. |
| `cs_region` | + `country_id` (default `1`) | `country_id` → `cs_country.id` | Регион в стране. |
| `cs_territory` | + `region_id` | `region_id` → `cs_region.id` | Территория в регионе. |
| `cs_group` | `id`, `name`, `sort` | — | Свободная группировка. Many-to-many с филиалами через `cs_filial_group`. |
| `cs_filial_group` | `filial_id`, `group_id` | оба | Pivot-таблица. |
| `cs_filial_detail` | `filial_id`, `territory_id`, `alt` | `territory_id` → `cs_territory.id` | Привязывает одну территорию и display-алиас к каждому филиалу. |

Это чисто справочные таблицы — сами по себе они ничего не защищают, но отчёты фильтруют по ним, и ACL видимости филиалов выше использует `cs_filial_detail`, чтобы вывести агрегаты region / territory.

## Gotchas

- **Подключение `dealer` — не настройка, которую вы сохраняете, а runtime-«рычаг».** Их путать приводит к багрепортам «я изменил настройку, но это не сохранилось». Перекрёстная ссылка: [`/docs/sd-cs/multi-db`](/docs/sd-cs).
- **`cs_user_filial` не имеет FK на `cs_filial`** — таблица `filial` живёт в БД дилера, не в HQ. Удаление филиала в БД дилера оставляет висящие значения `filial_id` в HQ. Модель молча игнорирует их в `getFilials()`.
- **Два контроллера делят код `sale`.** `NewSaleController` и `NewDiscountController` оба используют `ReportConfigCode = 'sale'` для своих сохранённых layout’ов. Они делят один пул строк `cs_pivot_config`. Layout, сохранённый в одном, показывается в другом. Это намеренно, но недокументировано — проверьте перед «исправлением».
- **То же для `consumption`** — `SkuController` и `ConsumptionController` делят один код.
- **Строки `okb_config`, `nmedov_categories`, `nmedov_filials` — singletons только по соглашению.** Ничто на уровне схемы не препятствует созданию второй строки с той же парой `name`/`code`; контроллеры всегда `findByAttributes(['name' => ..., 'code' => ...])`, что возвращает первое совпадение. Если появятся дубликаты — рекомендуется cleanup-миграция.
- **Admin bypass тотален.** `AccessManager::hasAccess()` возвращает true для любой операции, когда `Yii::app()->user->isAdmin()`. Нет способа ограничить admin’а конкретными филиалами — админы всегда видят каждый активный филиал через `Filial::getList(... 'active = "Y"')`. Чтобы ограничить — понизьте до менеджера и выдайте индивидуальные операции.
- **`role = 1` нельзя назначить через стандартный выпадающий список ролей.** `User.php` строка 36 ограничивает диапазон `in` — только существующие админы могут оставаться админами; новые admin-гранты должны делаться через прямую правку БД или другим админом.
- **Таймаут `session` — 7200 секунд (2 часа).** Long-running cron-style HQ-пользователи (например, оставленный открытым dashboard) потеряют сессию и должны будут заново выбирать дилера. Их сохранённые pivot-layout’ы остаются, но активный выбор дилера теряется.
- **Hostname `redis_cache` `10.0.0.11` захардкожен.** На свежей установке redis-контейнер доступен только по этому IP. Изменение IP требует редеплоя `main.php` — нет env-var fallback.
- **`themeManager` по умолчанию `classic`.** Кастомные темы поставляются добавлением `themes/<name>/` и сменой верхнеуровневого ключа `'theme'`. Изменение глобальное — нет per-tenant темы.
- **`cs_access_user.access` — TINYINT(1), но в некоторых sd-billing-стиле codepath’ах используется как bitmask.** В sd-cs `AccessManager` читает его строго как `(int)$model->access` и использует `!empty(...)` — поэтому любое ненулевое значение даёт доступ. Не ставьте `2` или `4`, думая, что это значит SHOW vs UPDATE; это работает только в sd-billing.
- **У `PivotConfig.deleteByPk` нет soft-delete.** `actionDeleteReport` физически удаляет строку. Потерянные сохранённые layout’ы нельзя восстановить без бэкапов БД.

## См. также

- [`sd-cs` обзор](/docs/sd-cs) — HQ control-plane детально, включая multi-DB механику
- [`sd-cs` модули](/docs/sd-cs) — per-module deep-dives (`directory`, `pivot`, `report`, `user`, `api`, `api3`)
- [`sd-main` серверные настройки](./sd-main-server-settings.md) — настройки на стороне тенанта, которые HQ-агрегатор читает
- [`sd-billing` настройки](./sd-billing-settings.md) — настройки на стороне вендора
- [Безопасность / RBAC](/docs/security/rbac) — как `AccessManager` и `cs_access_role` / `cs_access_user` взаимодействуют между модулями
- [Индекс каталога настроек](./index.md)
