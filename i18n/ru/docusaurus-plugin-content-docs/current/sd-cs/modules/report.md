---
sidebar_position: 7
title: "report · HQ отчёты"
audience: Backend engineers, QA, HQ analysts, country managers
summary: 30 контроллеров, ~146 действий. Слой междилерской отчётности на HQ — открывает соединения только-для-чтения к схеме d0_* каждого дилера через соединение dealer и агрегирует на сервере. Производит HTML, постраничный JSON и Excel.
topics: [sd-cs, report, hq, aggregate, excel, pivot, dealer-loop]
---

# Модуль `report`

`sd-cs/protected/modules/report/` — это **междилерская поверхность
отчётности** HQ-контрольной плоскости. 30 контроллеров и ~146
действий следуют одной форме: берут форму фильтра, веерно расходятся
по видимым филиалам дилеров, читают из таблиц `d0_*` каждого дилера,
мерджат строки в PHP и возвращают HTML / постраничный JSON / Excel.

Между дилерами и выводом HQ-отчёта **нет слоя кеширования** —
каждая загрузка страницы заново запускает базовый SQL у каждого дилера,
которого может видеть пользователь. Тюнинг WHERE-clauses по контроллеру —
основной рычаг производительности.

## Чем этот модуль отличается от `report` в sd-main

| | `report` sd-main | `report` sd-cs (эта страница) |
|---|---|---|
| Скоуп | Один тенант — БД одного филиала | Много тенантов — один HQ-пользователь видит N дилеров сразу |
| Соединение | `Yii::app()->db` (БД тенанта) | `Yii::app()->dealer`, переключаемая на каждом филиале внутри цикла |
| Фильтры | `filial_id` отсутствует | `filial_id`-массив *всегда* верхнеуровневый фильтр |
| Персистентность | Нет | Строки saved-filter / saved-pivot в config-таблицах `cs_*` (PivotInventory, Movement, Planning) |
| Excel-конвейер | `xlsxwriter` (стриминг) + PHPExcel | `PhpSpreadsheet` (PhpOffice) — в памяти, меньшие default-потолки |

Если вам нужны семейства отчётов per-tenant (sale-detail, RFM,
defect, expeditor, visit и т. д.), вам нужен
[модуль `report` sd-main](/docs/modules/report).

## Каталог отчётов

30 контроллеров, отсортированы по количеству действий:

| Контроллер | Назначение | # действий | Workflow-страница |
|---|---|---:|---|
| `PivotInventory` | Междилерский пивот стока — самый большой контроллер. Сохранённые отчёты + дашборды. | 22 | [pivot-inventory](/docs/sd-cs/workflows/pivot-inventory) |
| `Store` | Сток по складу — стоимость, объём, количество; ежедневный и месячный. | 13 | [report-inventory](/docs/sd-cs/workflows/report-inventory) |
| `Inventory` | Снимок инвентаря — по продукту / по складу / по категории. | 9 | [report-inventory](/docs/sd-cs/workflows/report-inventory) |
| `Sell` | Консолидированный пульс продаж по каждому видимому филиалу. | 8 | [report-sell](/docs/sd-cs/workflows/report-sell), [report-sale](/docs/sd-cs/workflows/report-sale) |
| `Classification` | Свёртки классификации клиентов (A/B/C, каналы, сегменты). | 6 | — |
| `SummaryBonus` | Агрегированное начисление / выплата бонусов по дилерам. | 6 | — |
| `Movement` | Пивот движения стока — приходы, переводы, списания. | 5 | — |
| `Nmedov` | Tenant-специфичный пивот продаж «Nmedov». | 5 | — |
| `Photo` | Результаты фото-мерчандайз-аудита по дилеру. | 5 | [report-photo](/docs/sd-cs/workflows/report-photo) |
| `PlanProduct` | План-vs-факт на продукт по дилерам. | 5 | [report-plan](/docs/sd-cs/workflows/report-plan) |
| `Planning` | Настройка плана + сводка plan-vs-fact. | 5 | [report-plan](/docs/sd-cs/workflows/report-plan) |
| `Purchase` | Свёртки заказов на закупку (поставщикам). | 5 | — |
| `Stock` | Сток по SKU с флагами точки повторного заказа. | 5 | [report-inventory](/docs/sd-cs/workflows/report-inventory) |
| `Agent` | Свёртка продаж на уровне агента. | 4 | [report-agent](/docs/sd-cs/workflows/report-agent) |
| `BonusSale` | Атрибуция продаж, управляемая бонусом. | 4 | — |
| `Material` | Аудит распределения маркетинговых материалов. | 4 | — |
| `Neon` | Tenant-специфичный пивот «Neon». | 4 | — |
| `Okb` | Уровень охвата OKB (общая клиентская база). | 4 | — |
| `Akb` | Уровень охвата AKB (активная клиентская база). | 3 | — |
| `AnalyzeAkb` | Анализ тренда / динамики AKB. | 3 | — |
| `Plan` | Сводка плана (день / месяц). | 3 | [report-plan](/docs/sd-cs/workflows/report-plan) |
| `AgentVisit` | Отчёт о покрытии визитов агента. | 2 | [report-agent](/docs/sd-cs/workflows/report-agent) |
| `AkbCategory` | AKB, разрезанная по категории продукта. | 2 | — |
| `Bonus` | Вид распределения промо-бонусов. | 2 | — |
| `ClientData` | Свёртка мастера клиентов по дилерам. | 2 | — |
| `Debt` | Свёртка непогашенной задолженности. | 2 | [report-debt](/docs/sd-cs/workflows/report-debt) |
| `Kpi` | Расчёт KPI — потоковый JSON-ответ. | 2 | [report-kpi](/docs/sd-cs/workflows/report-kpi) |
| `Licence` | Использование лицензии по дилеру. | 2 | — |
| `Log` | Просмотрщик лога действий оператора. | 2 | — |
| `Shipper` | Производительность шиппера / экспедитора. | 2 | — |

Источник: `protected/modules/report/controllers/*Controller.php`. Итоги
действий — из `grep -c "public function action"` по каждому файлу.

## Общая механика отчёта

Каждый контроллер в этом модуле — это тонкая вариация на одном рецепте.
Знать его один раз — значит уметь читать любой из 30.

1. `actionIndex` рендерит форму фильтра. Он собирает выпадашки
   (регионы, территории, группы продуктов, типы цен) из
   `Yii::app()->db` (config-БД `cs_*`).
2. AJAX-вызов постит значения фильтра на `actionGetData` (или
   `actionPivotData`, `actionGetClients` и т. д.).
3. `BaseModel::getOwnModels()` возвращает строки филиалов, которые
   текущему HQ-пользователю разрешено видеть (фильтруется через
   `cs_user_filial`).
4. Контроллер итерируется по каждому филиалу, вызывая
   `Model::setFilial($prefix)->tableName()`, чтобы переписать имя
   таблицы модели на форму дилерской `d0_fN_<table>`.
5. Сырой SQL отдаётся через `Yii::app()->dealer->createCommand(...)`.
   Результирующие строки мерджатся в in-memory PHP-массив, ключёванный
   измерениями пивота.
6. Смерженный массив сериализуется как JSON (HTML-view) или пишется
   в workbook `PhpSpreadsheet` (`actionExport*`).

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ user
  participant W as sd-cs report controller
  participant CS as cs3_ (control)
  participant BD as b_ (dealer warehouse)

  U->>W: GET /report/name/index
  W->>CS: cs_user_filial → visible filials
  W->>CS: dropdowns (cs_region, cs_product_cat, ...)
  W-->>U: HTML form
  U->>W: POST /report/name/getData (filters)
  loop For each visible filial
    W->>W: Model::setFilial(prefix)
    W->>BD: SQL on d0_fN_ tables
    BD-->>W: rows
  end
  W->>W: merge rows in PHP, pivot
  W-->>U: JSON (or stream chunks)
  Note over U,W: Excel export re-runs the same loop into PhpSpreadsheet
```

`Yii::app()->dealer` — это единственное соединение, используемое внутри
цикла — `setFilial($prefix)` лишь переписывает имя таблицы на модели,
он не переключает БД. См. [Multi-DB](/docs/sd-cs/multi-db) для карты схемы.

### Потоковый JSON (только Kpi)

`KpiController::actionGetData` пишет свой ответ кусок за куском:

- отправляет `Content-Type: application/json; charset=utf-8`, затем
  `echo "["`,
- `echo`-ит JSON-фрагмент после каждого филиала,
- закрывает массив через `]`.

Это позволяет не держать всю KPI-матрицу в памяти для много-дилерского
месяца. Ни один другой контроллер сейчас не использует этот паттерн —
остальные собирают полный результат, потом `json_encode` один раз.

## Топ 5 контроллеров в деталях

### `PivotInventoryController` (22 действия)

Один из самых крупных контроллеров в модуле. Бэкэнд страницы
*Stock Pivot*: HQ-пользователь выбирает измерения (филиал, регион,
территория, категория продукта, группа, подкатегория, категория /
канал клиента), и контроллер рендерит сохраняемый пивот.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендер пивот UI-оболочки. |
| `actionCommonCatalog` | Общий каталог продуктов/дилеров для выбиратора измерений. |
| `actionDilerCatalog` | Каталог на дилера для междилерских SKU. |
| `actionPivotData` | Главный пивот — веер по дилерам и агрегация. |
| `actionReports` | Список сохранённых конфигураций пивота для текущего пользователя. |
| `actionSaveReport` | Сохранить комбо фильтра+раскладки как именованный пивот в `cs_*`. |
| `actionDeleteReport` | Удалить сохранённый пивот. |
| `actionFilials` | Выбиратор измерения филиал. |
| `actionInventoryTypes` | Источник фильтра inventory-type. |
| `actionProductCats` | Измерение product-category. |
| `actionProductGroups` | Измерение product-group. |
| `actionProductSubcats` | Измерение product-subcategory. |
| `actionClientCats` | Измерение client-category. |
| `actionClientChannels` | Измерение client-channel. |
| `actionUnits` | Измерение unit-of-measure. |
| `actionProducts` | Измерение product (большой список — постраничный). |
| `actionTerritories` | Измерение territory. |
| `actionRegions` | Измерение region. |
| `actionDashboard` | Рендерит оболочку плитки inventory-dashboard. |
| `actionDashboardData` | Фид данных плитки для дашборда. |
| `actionOkb_inv` | Кросс-пивот OKB-инвентаря (клиенты × сток-на-руках). |
| `actionCategoryData` | Свёртка уровня категории для дашборда. |

### `StoreController` (13 действий)

Отчёт «сток по складу». Три временных среза (one-shot, daily-rolling,
monthly), каждый со своим эндпойнтом данных и Excel.

| Действие | Назначение |
|---|---|
| `actionIndex` | Форма stock-per-warehouse. |
| `actionGetData` | Агрегатный сток по складу для текущего фильтра. |
| `actionGetProducts` | Drilldown: сток на SKU для выбранных складов. |
| `actionExport` | Excel свёртки по складу. |
| `actionExportProducts` | Excel SKU-drilldown. |
| `actionDaily` | Ежедневно-катящийся вид стока (последние N дней). |
| `actionGetDailyData` | Фид данных дневного вида. |
| `actionGetDailyProducts` | Per-SKU строки для дневного вида. |
| `actionExportDaily` | Excel дневного вида (стиль 1). |
| `actionExportDaily2` | Excel дневного вида (стиль 2 — альтернативная раскладка). |
| `actionExportDaily1Products` | Per-SKU Excel дневного вида (стиль 1). |
| `actionExportDaily2Products` | Per-SKU Excel дневного вида (стиль 2). |
| `actionGetMonthlyData` | Фид месячной свёртки. |

### `SellController` (8 действий)

«Консолидированный пульс продаж». Видит каждый филиал, к которому у
пользователя есть доступ; мерджит строки Order + OrderDetail из каждого.
См. [workflow report-sell](/docs/sd-cs/workflows/report-sell) для вида
конечного пользователя.

| Действие | Назначение |
|---|---|
| `actionIndex` | Форма фильтра продаж (филиал, регион, группа, бренд, период). |
| `actionGetFilials` | Источник dropdown филиалов — только видимые филиалы. |
| `actionGetData` | Агрегатные продажи по выбранному измерению. |
| `actionGetClients` | Drilldown по клиенту. |
| `actionGetStore` | Drilldown по складу. |
| `actionGetProducts` | Drilldown по SKU. |
| `actionExport` | Excel свёртки. |
| `actionExportProducts` | Excel SKU-drilldown. |

### `MovementController` (5 действий)

Пивот движения стока — приходы (закупка), переводы, списания, отток
от продаж. Сохраняет раскладки тем же способом, что и PivotInventory.

| Действие | Назначение |
|---|---|
| `actionIndex` | UI-оболочка movement-пивота. |
| `actionPivotData` | Строки движения, агрегированные по дилерам. |
| `actionReports` | Список сохранённых раскладок movement. |
| `actionSaveReport` | Сохранить раскладку movement-пивота. |
| `actionDeleteReport` | Удалить сохранённую раскладку. |

### `PhotoController` (5 действий)

Фото-мерчандайз-аудит. Каждое фото живёт в объектном хранилище дилера;
этот контроллер каталогизирует решения аудита, но не хостит бинарники.
См. [report-photo](/docs/sd-cs/workflows/report-photo).

| Действие | Назначение |
|---|---|
| `actionIndex` | Форма фильтра фото-аудита. |
| `actionGetData` | Счётчики результатов аудита, сгруппированные по измерению фильтра. |
| `actionGetClients` | Drilldown по клиенту. |
| `actionGetFilials` | Источник dropdown филиалов. |
| `actionGetPhotos` | Постраничный список фото с вердиктами аудита. |

## Точки соприкосновения с другими модулями

### Чтения (per-dealer `d0_*`)

| Семейство контроллеров | Читаемые таблицы дилера |
|---|---|
| PivotInventory, Stock, Store, Inventory, Movement | `d0_fN_store`, `d0_fN_store_remains`, `d0_fN_order_detail`, `d0_fN_order`, `d0_product` |
| Sell, Agent, AgentVisit, Plan, PlanProduct, Planning | `d0_fN_order`, `d0_fN_order_detail`, `d0_fN_client`, `d0_fN_visiting`, `d0_fN_plan`, `d0_fN_agent` |
| Akb, AkbCategory, AnalyzeAkb, Okb, ClientData, Classification | `d0_fN_client`, `d0_fN_client_transaction`, `d0_fN_visiting` |
| Debt, BonusSale, SummaryBonus, Bonus | `d0_fN_order`, `d0_fN_client_transaction`, `d0_fN_bonus`, `d0_fN_kpi` |
| Kpi | `d0_fN_kpi`, `d0_fN_kpi_task`, `d0_fN_kpi_task_template`, `d0_fN_supervayzer`, `d0_fN_user` |
| Photo, Material, Log, Shipper, Neon, Nmedov, Purchase, Licence | tenant-специфичные таблицы — см. источник контроллера |

### Записи (только HQ `cs_*`)

Модуль report никогда не пишет в БД дилеров. Единственные записи — в
HQ-config таблицы, персистирующие сохранённые раскладки фильтра / пивота:

| Контроллер | Таблица сохранения |
|---|---|
| `PivotInventoryController` | строки сохранённых отчётов, скоупом на `user_id` |
| `MovementController` | та же форма, отдельная таблица |
| `PlanningController` | сохранения шаблонов плана |

См. [Обзор отчётов и пивотов](/docs/sd-cs/reports-pivots) для схемы
сохранённого пивота и [Схемы данных](/docs/sd-cs/data-schemes) для
нижележащих config-таблиц `cs_*`.

## Подводные камни

- **N-дилерские запросы.** Каждый отчёт итерируется по видимым
  филиалам пользователя. Вид country-manager с 30 дилерами выпускает
  30 round-trip за загрузку отчёта — каждая со своим query plan.
  Добавляйте WHERE-clauses рано в SQL на филиал, не на этапе merge.
- **Нет кеширования.** Ничто в этом модуле не мемоизирует результаты.
  Нажатие *Apply* заново запускает полный веер. Если тот же фильтр
  работал 30 секунд назад — контроллер всё равно выпустит SQL.
- **Потолки размера Excel.** Экспорты идут через `PhpSpreadsheet`
  в памяти. PHP-запрос упирается в память задолго до того, как Excel
  упрётся в строки; ~50k строк — практический потолок на экспорт.
  Тяжёлые экспорты должны делиться по месяцу / региону.
- **Потоковый JSON — единичный случай.** Только `KpiController::actionGetData`
  стримит. Каждый другой large-result контроллер сначала собирает
  полный PHP-массив, потом `json_encode`-ит один раз. Не предполагайте,
  что остальные стримят, только потому что Kpi стримит.
- **Сохранённые пивоты — user-scoped.** Строки сохранённого отчёта
  живут в `cs_*` с `user_id`. Пользователь не видит сохранённые пивоты
  другого пользователя, если у них нет общей config-строки — нет
  командного / role-level шеринга. RBAC закрывает контроллер, не
  индивидуальные сохранения.
- **`allowedActions` обходит page RBAC.** Большинство контроллеров
  перечисляют data-feed действия (`getData`, `getClients`, ...) в
  `$allowedActions`. Эти действия *не* перепроверяются против
  `cs_access_role`. RBAC закрывает только `actionIndex`. Если feed-действие
  утекает данные, которые пользователь не должен видеть, RBAC это не
  остановит — должен остановить цикл по филиалу.
- **`setFilial` — на вызов.** `Model::setFilial($prefix)` переписывает
  имя таблицы модели *только для этого экземпляра модели*. Переиспользование
  той же модели между филиалами без повторного вызова `setFilial`
  молча целит в таблицу предыдущего филиала.
- **Tenant-специфичные контроллеры (`Neon`, `Nmedov`).** Они жёстко
  привязаны к схемам конкретных клиентов. Не обобщайте — если третьему
  тенанту нужен похожий отчёт, напишите новый контроллер.

## Смотрите также

Существующие deep-dive workflow:

- [report-sale](/docs/sd-cs/workflows/report-sale) — Свёртка sale
- [report-sell](/docs/sd-cs/workflows/report-sell) — Пульс sell
- [report-agent](/docs/sd-cs/workflows/report-agent) — Свёртка агента
- [report-debt](/docs/sd-cs/workflows/report-debt) — Свёртка задолженности
- [report-plan](/docs/sd-cs/workflows/report-plan) — План vs факт
- [report-inventory](/docs/sd-cs/workflows/report-inventory) — Сток
- [report-kpi](/docs/sd-cs/workflows/report-kpi) — Расчёт KPI
- [report-photo](/docs/sd-cs/workflows/report-photo) — Фото-аудит
- [pivot-inventory](/docs/sd-cs/workflows/pivot-inventory) — Пивот стока

Контроллеры, у которых пока нет workflow-страницы (TODO: per-report deep dive):

- `AkbController`, `AkbCategoryController`, `AnalyzeAkbController`,
  `OkbController`, `ClientDataController`, `ClassificationController`
- `BonusController`, `BonusSaleController`, `SummaryBonusController`
- `MovementController`, `StockController`, `StoreController` (собственный
  уровень страницы — сейчас сведено в `report-inventory`)
- `PlanProductController`, `PlanningController`, `PlanController`
- `MaterialController`, `LicenceController`, `LogController`,
  `ShipperController`, `PurchaseController`
- `NeonController`, `NmedovController` (tenant-специфичные — могут
  остаться без документации)

Связанные платформенные доки:

- [Архитектура](/docs/sd-cs/architecture) — карта соединений двух БД
- [Multi-DB](/docs/sd-cs/multi-db) — как работает `setFilial`
- [Отчёты и пивоты](/docs/sd-cs/reports-pivots) — схема сохранённого пивота
- [модуль `report` sd-main](/docs/modules/report) — per-tenant
  родственник этого модуля
