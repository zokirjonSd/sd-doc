---
sidebar_position: 6
title: модуль pivot
audience: HQ analysts, country managers, engineers extending pivot screens
summary: 16 контроллеров пивот-таблиц — тонкий сервер, NDJSON-стилем стриминг по филиалу, клиентский пивот UI, сохранённые конфигурации в cs_pivot_config.
topics: [sd-cs, pivot, reports, saved-views, ndjson]
---

# sd-cs · модуль `pivot`

Модуль `pivot` содержит 16 экранов пивот-таблиц. Каждый — тонкий
сервер: он принимает параметры фильтра, итерируется по
`BaseModel::getOwnModels()`, запускает один тяжёлый SQL на филиал и
**стримит строки обратно как один JSON-массив**, собранный инкрементально.
Пивот UI (drag-drop строк / столбцов / мер) — на клиенте.

Сохранённые конфигурации пивота живут в `cs3_demo.cs_pivot_config`,
ключёванные константой `ReportConfigCode`, объявленной на каждом
контроллере.

```
protected/modules/pivot/controllers/        — 16 controllers
protected/modules/pivot/views/<feature>/    — thin index views + JS
```

## Как работает экран пивота

```mermaid
sequenceDiagram
  autonumber
  participant U as Analyst
  participant W as sd-cs /pivot/<feature>
  participant CS as cs3_demo
  participant BD as b_demo

  U->>W: GET /pivot/<feature>
  W-->>U: shell + filters + saved-reports dropdown
  U->>W: POST /pivot/<feature>/pivotData (JSON body)
  W->>CS: cs_user_filial, cs_user_product, cs_pivot_config
  W->>BD: d0_filial WHERE active='Y'
  W-->>U: write "[" + header row
  loop for each visible filial fN
    W->>BD: SELECT ... FROM d0_fN_<entity> JOIN d0_<global>
    W-->>U: append ",row" per result
  end
  W-->>U: write "]"  (response is one JSON array)
  U->>W: POST /pivot/<feature>/saveReport (name + template)
  W->>CS: INSERT cs_pivot_config(code, name, template)
```

Три свойства универсальны:

1. **Тонкая оболочка + стримящий JSON-эндпойнт.** `actionIndex`
   рендерит пустую страницу; `actionPivotData` (или `actionGetData`)
   делает работу.
2. **Цикл по филиалу с переписыванием `setFilial()`.** Один класс
   модели адресует N тенантов, переписывая `{{order}}` в `{{fN_order}}`.
3. **Сохранённые виды в `cs_pivot_config`.** `actionReports` /
   `actionSaveReport` / `actionDeleteReport` образуют CRUD-троицу.

## Контроллеры

| Контроллер | Действия | `ReportConfigCode` | Назначение в одну строку |
|------------|--------:|--------------------|------------------|
| `AkbController` | 5 | `akb` | Соотношение AKB и OKB, разрезанное по любому разрешённому измерению. **[Workflow](../workflows/pivot-akb.md).** |
| `ConsumptionController` | 4 | `consumption` | Потребление продукта на клиента за период. Фильтр по валюте. |
| `DefectController` | 4 | (нет константы; используется `'defect'`) | Возвраты дефектных продуктов, разрезанные по территории / категории / группе. |
| `DiscountController` | 4 | `sale` | Использование скидок на клиента / продукт (легаси-движок скидок). |
| `ExpeditorController` | 5 | `expeditor` | Производительность экспедитора (водителя): доставки, возвраты, своевременность. |
| `LotReportController` | 5 | `lot_report` | По-партионная трассировка P&L. **С временным гейтом**: возвращает 404 между 10:00 и 19:00, чтобы защитить склад в рабочие часы. |
| `NewDiscountController` | 5 | `sale` | Пивот нового движка скидок (заменяет `DiscountController`). |
| `NewSaleController` | 5 | `sale` | Пивот нового движка продаж (использует `order.DATE_LOAD` вместо `DATE`; только статусы 2 + 3). |
| `PlanVisitController` | 7 | `planVisit`, `planVisitDetail` | План визитов vs факт. Имеет второй tab `detail` / `pivotDataDetail`. |
| `PurchaseController` | 5 | `purchase` | Заказы на закупку поставщикам, разрезанные по продукту / шипперу / типу. |
| `RfmController` | 6 | (используется `'rfm'`) | RFM-сегментация клиентов (Recency, Frequency, Monetary). Per-user настройки порогов. |
| `SaleController` | 5 | (используется `'sale'`) | Главный пивот продаж — самый используемый экран пивота. Имеет компанионный эндпойнт `getDataCount` и механизм `getJoins` / `getJoin` для ad-hoc джойнов колонок. |
| `SaleDetailController` | 9 | `sale_detail` | Пивот продаж на уровне строки заказа. Самый тяжёлый эндпойнт — имеет хелперы `commonCatalog` / `dilerCatalog` / `filials` / `eachFilialData`, которые предзагружают измерения на клиент. |
| `SkuController` | 4 | `consumption` | Продажи на уровне SKU по агенту / городу / категории клиента / дилеру / типу клиента. |
| `TransactionsController` | 7 | `transaction` | Транзакции клиента — наличные / безналичные. Фильтр по валюте, типу трансакции, направлению торговли. |
| `UserAccessController` | 8 | `userAccess` | Пивот доступа на пользователя / филиал — кто может видеть какой филиал. Возвращает метку роли из захардкоженной русскоязычной карты. |

Каждый контроллер выставляет `actionIndex` плюс набор действий,
объявленный в `$allowedActions` (JSON-only эндпойнты, которые обходят
page-level проверку доступа). См. файл каждого контроллера для точного
списка.

## Модель сохранённых видов

```mermaid
flowchart LR
  C[Controller<br/>::ReportConfigCode = 'akb'] -->|reads / writes| P
  P[(cs3_demo.cs_pivot_config<br/>code, name, template, user_id)]
  U[User] -->|Save report| C
  U -->|Load report| C
  U -->|Delete report| C

  class C,U action
  class P approval
  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef approval fill:#fef3c7,stroke:#92400e,color:#000
```

`template` — это полная конфигурация пивота как JSON (строки /
столбцы / меры / фильтры в том виде, в котором JS-библиотека пивота
их сериализовала). `PivotConfig::getReports(code)` перечисляет
сохранённые виды для текущего пользователя; `actionSaveReport`
делает upsert; `actionDeleteReport` удаляет.

Заметьте, что несколько контроллеров разделяют `ReportConfigCode`
(`SaleController`, `NewSaleController`, `DiscountController`,
`NewDiscountController` все используют `'sale'`). Сохранённые виды
с одного экрана появятся в dropdown сохранённых видов других — это
намеренно, поскольку нижележащие колонки пересекаются, но будьте
осторожны при миграции сохранённого вида между экранами.

## Страницы Workflow

Три контроллера сейчас имеют выделенные workflow-страницы:

| Контроллер | Workflow |
|------------|----------|
| `AkbController` | [pivot-akb](../workflows/pivot-akb.md) |
| (пивоты инвентаря, межмодульно) | [pivot-inventory](../workflows/pivot-inventory.md) |
| `RfmController` | [pivot-rfm](../workflows/pivot-rfm.md) |

Остальные 13 контроллеров — **стабы** — SQL живёт в коде, но workflow-страница
для конечного пользователя ещё не существует. Будущая работа:

| Контроллер | Статус |
|------------|--------|
| `ConsumptionController` | stub |
| `DefectController` | stub |
| `DiscountController` | stub |
| `ExpeditorController` | stub |
| `LotReportController` | stub (заметьте временной гейт!) |
| `NewDiscountController` | stub |
| `NewSaleController` | stub |
| `PlanVisitController` | stub (имеет drill-down) |
| `PurchaseController` | stub |
| `SaleController` | stub (страница с наибольшей ценностью для следующей записи) |
| `SaleDetailController` | stub (самый тяжёлый; 9 действий) |
| `SkuController` | stub |
| `TransactionsController` | stub |
| `UserAccessController` | stub |

Используйте навык `sd-cs-workflow-author`
(`sd-docs/skills/sd-cs-workflow-author/SKILL.md`) при черновании каждого
стаба.

## Точки соприкосновения с другими модулями

| Читает | Из | Зачем |
|-------|------|-----|
| `cs_pivot_config` | `cs3_demo` | сохранённые виды (CRUD каждым контроллером пивота) |
| `cs_user_filial` | `cs3_demo` | scope филиалов (`BaseModel::getOwnFilials`) |
| `cs_user_product` | `cs3_demo` | пер-пользовательский blacklist продукта / категории / группы (`UserProduct::getUserRestrictions`) |
| `cs_plan*` | `cs3_demo` | таргеты для `PlanVisitController`, боковые тайлы sale-vs-plan |
| `d0_filial` | `b_demo` | реестр тенантов |
| `d0_product`, `d0_product_category`, `d0_product_group`, `d0_adt_brand`, `d0_currency`, `d0_client_category` | `b_demo` | глобальные для дилера измерения, джойнятся в каждый запрос на филиал |
| `d0_fN_order`, `d0_fN_order_detail` | `b_demo` per filial | числители sales-side (большинство контроллеров) |
| `d0_fN_visit`, `d0_fN_visiting`, `d0_fN_client`, `d0_fN_agent` | `b_demo` per filial | числители coverage-side (AKB, PlanVisit, Sku) |
| `d0_fN_consumption`, `d0_fN_defect`, `d0_fN_purchase`, `d0_fN_lot`, `d0_fN_client_trans` | `b_demo` per filial | feature-специфичные таблицы |

## Подводные камни

- **Ответы — это стримящие JSON-массивы, не NDJSON.** Эндпойнт пишет
  `[`, затем JSON-строки с запятой-префиксом, затем `]`. Падение в
  середине стрима усекает документ, и клиент получает невалидный JSON.
  Если сетка пивота пустая — откройте network-таб и осмотрите сырое
  тело ответа на незакрытую `[`.
- **`actionPivotData` читает JSON из `php://input`** в большинстве
  контроллеров, но несколько (`SaleController`, `PurchaseController`,
  `DefectController`, `RfmController`, `DiscountController`,
  `AkbController`) читают из `$_GET`. Не предполагайте, что форма
  запроса с одного контроллера переносится на другой.
- **У некоторых контроллеров несвязанные проверки `$period`.** Несколько
  контроллеров содержат `if ($period < 0) { ... die(); }`, где
  `$period` не был назначен в этой ветке — наследие рефакторов. Безвредно
  (всегда falsy), но легко неверно прочитать при копипасте между
  контроллерами.
- **`LotReportController` с временным гейтом.** Между 10:00 и 19:00
  локального серверного времени `actionIndex` рендерит `unavailable`
  view, а `actionPivotData` возвращает `404`. Это guard нагрузки на
  склад; планирование тестов имеет значение.
- **`UserAccessController` имеет захардкоженную русскую карту меток
  ролей.** Перевод зависит от UI-стороны — server-side payload
  RU-only.
- **`NewSaleController` фильтрует `order.STATUS IN (2, 3)`**, в то время
  как `SaleController` не ограничивает статус. Сравнение двух экранов
  на тот же диапазон дат даст разные итоги; это ожидаемо.
- **У `SaleController` есть `getJoins` / `getJoin`.** Эти два действия
  возвращают SQL-clauses джойнов на основе сохранённых выборов колонок
  пользователя — они существуют, потому что пивот продаж поддерживает
  произвольные джойны измерений, которые другие экраны не поддерживают.
  Рассматривайте их как внутренние.
- **Временной гейт, `php://input` vs `$_GET`, фильтры статусов и
  захардкоженные метки ролей** — четыре самых частых сюрприза при
  переключении между контроллерами пивота — держите этот список под
  рукой при чтении кода.

## Смотрите также

- [архитектура sd-cs](../architecture.md) — двухбазовая модель и
  механизм `setFilial()`.
- [модуль `dashboard`](./dashboard.md) — тот же цикл по филиалу, но на
  однодневном окне без клиентского пивота.
- [`reports-pivots`](../reports-pivots.md) — взгляд с птичьего полёта
  на разделение report vs pivot.
- [Workflow · pivot-akb](../workflows/pivot-akb.md) — каноническая
  ссылка на «как выглядит workflow-страница пивота».
- [Workflow · pivot-inventory](../workflows/pivot-inventory.md),
  [pivot-rfm](../workflows/pivot-rfm.md) — две другие написанные
  workflow-страницы.
- [Гайд по стилю](../workflows/style.md) — голос / структура для
  черновика оставшихся 13 стабов.
