---
sidebar_position: 4
title: directory · мастер-данные
audience: Backend engineers, Tenant admins, Data engineers, QA
summary: Хранилище мастер-данных и конфигурации дилеров под управлением HQ — 57 контроллеров и 144 модели, охватывающих каталог продуктов, цены, бонусы, скидки, географию, настройку дилера и справочные данные ADT.
topics: [sd-cs, directory, master-data, catalog, dealer, pricing, bonus, discount, royalty, geography, adt]
---

# Модуль `directory` (sd-cs)

`directory` — самый большой модуль в sd-cs: **57 контроллеров и 144
ActiveRecord-модели**. Это слой мастер-данных под управлением HQ —
единое место, где сотрудники головного офиса конфигурируют всё, что
склад `b_demo` каждого тенанта потом читает или что течёт обратно в
операционных дилеров (`d0_fN_*`) через пути pivot и sync.

Если `dashboard`, `report` и `pivot` — это поверхности *чтения*, то
`directory` — поверхность *записи*. Она владеет каталогом продуктов,
движком цен и скидок, правилами бонусов, реестром дилеров / филиалов,
деревом географии (страна / регион / территория), классификационными
словарями (класс клиента, канал, тип, ADT-бренд / упаковка / сегмент),
планами, контрактами роялти, базой знаний и проводкой Telegram-бота.

## Ключевые обязанности

| Область | Что HQ делает здесь | Основные затрагиваемые таблицы |
|------|-------------------|------------------------|
| **Каталог продуктов** | Определить продукты, категории, группы, бренды, сегменты, единицы, ADT-параметры | `d0_product`, `d0_product_category`, `d0_product_group`, `d0_adt_*` |
| **Настройка дилера / филиала** | Регистрировать тенанты, мапить их на территории, задавать видимость продуктов, категории фото, валюту | `d0_filial`, `cs_filial_detail`, `d0_filial_product`, `d0_filial_photo_category`, `d0_filial_currency` |
| **Ценообразование** | Управлять типами цен (продажа / закупка), прайс-листами, наценками, архивом старых цен | `d0_price`, `d0_price_type`, `d0_price_type_filial`, `d0_product_price_markup` |
| **Бонусы / скидки** | Конфигурировать промо-правила, исключения, перекрытия дилера, ручные скидки | `d0_bonus*`, `d0_skidka*`, `d0_rlp_bonus` |
| **Роялти** | Контракты роялти и журнал транзакций на филиал | `d0_royalty`, `d0_royalty_filial`, `d0_royalty_transaction` |
| **География** | Дерево страна / регион / территория, используемое для скоупа филиалов | `cs_country`, `cs_region`, `cs_territory` |
| **Классификация** | Класс / канал / тип / категория клиента, категории фото, причины отказа, типы инвентаря | `d0_client_class`, `d0_client_channel`, `d0_client_type`, `d0_reject*`, `d0_inventory_*` |
| **Планирование** | Планы агентов и продуктов (месячные таргеты, KPI-шаблоны) | `d0_plan*`, `d0_kpi*` |
| **Знания и коммс** | Посты базы знаний, in-app уведомления, конфиг Telegram-бота | `d0_knowledge_*`, `d0_notification`, `d0_telegram_bot*` |
| **Tara / упаковка** | Мастер возвратной тары + привязки продуктов | `d0_tara` |
| **ADT (Audit Doctor Team)** | Словари бренд / упаковка / производитель / сегмент / свойство / опрос, используемые аудитом | `d0_adt_*` |

## Раскладка папок

```
protected/modules/directory/
├── DirectoryModule.php          # Imports directory.models.*, directory.components.*, pivot.models.*
├── controllers/                 # 57 controllers
│   ├── Product*.php             # 6 controllers (catalog backbone)
│   ├── Adt*.php                 # 9 controllers (audit dictionaries)
│   ├── Client*.php              # 4 controllers (client classification)
│   ├── Plan*.php                # 3 controllers (planning)
│   ├── Bonus / Skidka / Rlp     # 4 controllers (promo engine)
│   ├── Price* / Royalty / Tara  # 5 controllers (pricing & royalty)
│   ├── Country / Region / …     # 3 controllers (geography)
│   ├── Knowledge* / Notification / TelegramBot   # comms
│   ├── Inventory* / Reject* / TaskType / OrderComment / PhotoReportCategory
│   ├── Group / Currency / Shipper / Unit / TradeDirection / Closed / Dealer
│   └── ApiController.php        # JSON helper endpoint
├── forms/
│   └── FilialForm.php           # Server-side filial-edit form
└── models/                      # 144 ActiveRecord classes (grouped below)
```

Модуль импортирует `pivot.models.*`, потому что большинство операций
записи должны поставить в очередь пересборку пивота для затронутого
филиала.

## Контроллеры — сгруппированы по области

57 контроллеров делятся на восемь тематических групп. 10 наиболее
насыщенных действиями контроллеров детально документированы ниже;
остальные перечислены в длинной таблице ниже.

### Топ-10 контроллеров (детально)

| Контроллер | Действия | Чем владеет |
|------------|--------:|--------------|
| `ProductController` | 10 | Редактор каталога. `index`, `getProduct`, `update`, `delete`, `preview`, `import` (XLSX), `uploadPhotos`, `saveUpdates`, `getAttributeLabels`. Грузит единицы, категории, группы, бренды, производителей, упаковки, сегменты, направления торговли, кастомные свойства — фактически каждый словарь, нужный для описания SKU. Пишет в `d0_product` + `d0_product_values` (хранилище кастомных атрибутов). |
| `DealerController` | 9 | Редактор филиала / тенанта. `index`, `list`, `update`, `delete`, `open`, `updateproduct` (whitelist SKU на филиал), `updatePhotoCategory` (маппинг фото-отчёта на филиал), `updateCurrency` (привязка филиал → валюта). Экран джойнит `Filial` + `FilialDetail` + `Territory` + `FilialProduct` + `FilialCurrency` + `FilialPhotoCategory`. |
| `SkidkaController` | 8 | Редактор правил скидок. `index`, `getSkidka`, `availableSkidka`, `availableExcSkidka`, `updateExclude`, `updateRelation`, `update`, `delete`. Управляет `Skidka` + `SkidkaFilial` (скоуп дилера) + `SkidkaExclude` (opt-out по продукту/клиенту) + `SkidkaRelation` (привязки продуктов). |
| `BonusController` | 8 | Редактор правил бонусов — зеркало `SkidkaController` для промо buy-X-get-Y. Управляет `Bonus`, `BonusFilial`, `BonusExclude`, `BonusRelation`, `BonusLimit`. Действия `availableBonus` и `availableExcBonus` возвращают списки кандидатов-продуктов для конструктора правил. |
| `PriceTypeController` | 7 | Редактор прайс-листа. `index`, `update`, `getPrices`, `setPrices`, `delete`, `getTemplate` (скачивание XLSX-шаблона), `import` (загрузка XLSX). Поддерживает sell-side и purchase-side типы цен через поле `TYPE`. |
| `TaraController` | 6 | Мастер возвратной тары. `index`, `list`, `products` (привязанные SKU), `create`, `update`, `updateProducts`. Tara — это концепция возвратной упаковки (TODO: выделенная страница концепции). |
| `PlanProductController` | 6 | Сетка месячного плана на уровне продукта. `index`, `getData`, `set`, `getProducts`, `getCategories`, `import`. |
| `NotificationController` | 6 | In-app уведомления. `index`, `getData`, `update`, `sendFilial` (рассылка на выбранные филиалы), `deleteFilial`, `delete`. |
| `InventoryController` | 6 | Инвентарь оборудования (холодильники / полки у клиентов). `index`, `pivotData`, `reports`, `saveReport`, `deleteReport`, `visitings`. |
| `PlanController` | 5 | Универсальная сетка плана (агент / категория). `index`, `getData`, `set`, `preview`, `import`. |

### Топ 11–15 контроллеров

| Контроллер | Действия | Чем владеет |
|------------|--------:|--------------|
| `RegionController` | 5 | CRUD региона + список (география). |
| `TerritoryController` | 5 | CRUD территории + список. |
| `CountryController` | 5 | CRUD страны + список. |
| `ProductCompetitorController` | 5 | Словарь продуктов-конкурентов (используется аудитом). |
| `GroupController` | 5 | Группы продуктов (верхнеуровневый узел каталога). |
| `AdtParamsController` | 5 | Кастомные ADT-параметры (Property1 / Property2). |

### Длинная таблица контроллеров (остальное)

| Контроллер | Действия | Группа | Назначение |
|------------|--------:|-------|---------|
| `ProductCategoryController` | 3 | Catalog | CRUD категории |
| `ProductSubcategoryController` | 4 | Catalog | CRUD подкатегории |
| `ProductGroupController` | 3 | Catalog | CRUD группы |
| `ProductCatGroupController` | 4 | Catalog | Мост Cat→Group |
| `ProductPropertiesController` | 2 | Catalog | Определения кастомных атрибутов |
| `AdtBrandController` | 3 | ADT | Словарь брендов |
| `AdtPackController` | 3 | ADT | Словарь упаковок |
| `AdtProducerController` | 3 | ADT | Словарь производителей |
| `AdtSegmentController` | 3 | ADT | Словарь сегментов |
| `AdtPropertyController` | 3 | ADT | Словарь свойств |
| `AdtCommentController` | 3 | ADT | Библиотека комментариев аудита |
| `AdtAuditController` | 4 | ADT | Редактор шаблона аудита |
| `AdtPollController` | 4 | ADT | Редактор опроса аудита |
| `ClientCategoryController` | 3 | Client | Словарь категорий |
| `ClientChannelController` | 3 | Client | Словарь каналов |
| `ClientClassController` | 3 | Client | Словарь классов |
| `ClientTypeController` | 3 | Client | Словарь типов |
| `PriceListController` | 3 | Pricing | Browser прайс-листа только для чтения |
| `RoyaltyController` | 3 | Pricing | Ставки роялти |
| `RlpBonusController` | 3 | Promo | Правила RLP-бонусов |
| `SkidkaManualController` | 3 | Promo | Ручные / разовые скидки |
| `RejectController` | 3 | Ops | Причины отказа |
| `RejectDefectController` | 3 | Ops | Дефект-специфичные отказы |
| `InventoryTypeController` | 3 | Ops | Типы оборудования инвентаря |
| `InventoryGroupController` | 2 | Ops | Группы оборудования инвентаря |
| `TaskTypeController` | 3 | Ops | Типы задач (для KPI / задач агента) |
| `KpiTaskTemplateGroupController` | 3 | Ops | Группировки KPI-шаблонов |
| `KnowledgePostController` | 4 | Comms | Статьи KB |
| `KnowledgeCategoryController` | 3 | Comms | Категории KB |
| `TelegramBotController` | 3 | Comms | Конфиг Telegram-бота |
| `PhotoReportCategoryController` | 3 | Ops | Категории фото-отчёта |
| `OrderCommentController` | 3 | Ops | Шаблоны комментариев уровня заказа |
| `PlanAgentController` | 3 | Planning | Сетка плана уровня агента |
| `CurrencyController` | 3 | Geo | Мастер валюты |
| `UnitController` | 3 | Catalog | Мастер единиц измерения |
| `TradeDirectionController` | 3 | Catalog | Словарь направлений торговли |
| `ShipperController` | 3 | Catalog | Мастер перевозчика / шиппера |
| `ClosedController` | 4 | Ops | Конфиг закрытия периода (period close) |
| `ApiController` | 2 | Misc | JSON-хелпер, используемый inline-AJAX |

## Модели — сгруппированы по концепции

144 класса моделей делятся примерно на 12 концептуальных групп. Каждая
группа ниже перечисляет головные сущности; остальные следуют той же
форме.

| Группа | Кол-во | Ключевые сущности | Что хранит |
|-------|------:|--------------|----------------|
| **Мастер продуктов** | ~22 | `Product`, `ProductCategory`, `ProductSubcategory`, `ProductGroup`, `ProductCatGroup`, `ProductCompetitor`, `ProductUnit`, `ProductValues`, `ProductCaseType`, `ProductPriceMarkup`, `Properties`, `Units`, `Tara` | Ядро SKU-таблицы плюс её словарный fan-out и хранилище кастомных атрибутов |
| **Справочные ADT (аудит)** | ~16 | `AdtBrand`, `AdtPack`, `AdtProducer`, `AdtSegment`, `AdtProperty`, `AdtProperty1`, `AdtProperty2`, `AdtPoll`, `AdtPollQuestion`, `AdtPollVariant`, `AdtPollResultData`, `AdtAudit`, `AdtAuditBindProducts`, `AdtComment`, `AdtParams` | Справочные данные, используемые каждым аудитным сценарием |
| **Дилер / филиал** | ~12 | `Filial`, `FilialDetail`, `FilialCurrency`, `FilialGroup`, `FilialOrder`, `FilialPhotoCategory`, `FilialProduct`, `Diler`, `UserDiler`, `UserFilial`, `ParentPhotoReport`, `WorkingDays` | Реестр тенантов + per-tenant конфиг (whitelist SKU, категории фото, валюта, рабочий календарь) |
| **География** | ~4 | `Country`, `Region`, `Territory`, `City` | Дерево страна→регион→территория→город |
| **Ценообразование** | ~8 | `Price`, `PriceType`, `PriceTypeFilial`, `OldPrice`, `OldPriceType`, `ProductPriceMarkup`, `Currency`, `Exchange`, `ExchangeDetail`, `FilialCurrency` | Sell + purchase типы цен, архивные цены, FX |
| **Бонусы / скидки** | ~14 | `Bonus`, `BonusExclude`, `BonusFilial`, `BonusLimit`, `BonusOrder`, `BonusOrderDetail`, `BonusRelation`, `Skidka`, `SkidkaBudget`, `SkidkaExclude`, `SkidkaFilial`, `SkidkaManual`, `SkidkaManualFilial`, `SkidkaOrder`, `SkidkaRelation`, `RlpBonus` | Полный промо-движок (правило, скоуп, исключения, история применения) |
| **Роялти** | ~3 | `Royalty`, `RoyaltyFilial`, `RoyaltyTransaction` | Контракты роялти на филиал + журнал |
| **Классификация клиента** | ~9 | `Client`, `ClientCategory`, `ClientChannel`, `ClientClass`, `ClientType`, `ClientFinans`, `ClientTransaction`, `CreatedStores`, `SalesCategory` | Словари классификации, которыми field-force приложения помечают клиентов |
| **Инвентарь (оборудование)** | ~6 | `Inventory`, `InventoryCheck`, `InventoryCheckPhoto`, `InventoryGroup`, `InventoryHistory`, `InventoryType`, `PhotoInventory` | Реестр активов (холодильники / полки у клиентов) и история аудита |
| **Планирование и KPI** | ~7 | `Plan`, `PlanCategory`, `PlanProduct`, `Planning`, `Kpi`, `KpiTask`, `KpiTaskTemplate`, `KpiTaskTemplateGroup`, `TaskType` | Сетки плана, KPI-шаблоны |
| **Сток и продажи (ops)** | ~16 | `Order`, `OrderDetail`, `OrderDetailHistory`, `OrderComment`, `OrderDefect`, `OrderDefectDetail`, `OrderReplace`, `OrderReplaceDetail`, `Store`, `StoreCorrector`, `StoreDetail`, `StoreLog`, `StoreReserve`, `Purchase`, `PurchaseDetail`, `PurchaseRefund`, `PurchaseRefundDetail`, `Consumption`, `ConsumptionChild`, `ConsumptionParent`, `Excretion`, `WarehouseDetail`, `Lot`, `LotDistribution`, `Reject`, `RejectClient`, `RejectDefect` | Операционные таблицы, поверхностно выставленные как модели, чтобы экраны directory могли cross-reference SKU → сток / заказы / отказы |
| **Коммс и misc** | ~10 | `Notification`, `KnowledgePost`, `KnowledgeCategory`, `KnowledgeBind`, `KnowledgeBindDealer`, `TelegramBot`, `TelegramBotConfig`, `TelegramBotUser`, `TelegramGroup`, `Shipper`, `ShipperTransaction`, `Cashbox`, `PaymentDeliver`, `Group`, `Closed`, `TradeDirection`, `TaskType`, `Visit`, `Visiting`, `PhotoReport`, `Agent`, `Supervayzer`, `Properties` | Уведомления, KB, Telegram, плюс алиасы ops-моделей, переиспользуемых на экранах directory |

> Итог чуть больше 144, потому что несколько моделей попадают в две
> группы (напр., `Properties` — и каталог, и кастомный атрибут;
> `Currency` — geo + ценообразование). Количество групп выше — это
> каноническое назначение, используемое в остальных доках.

## Заметные сценарии

### Настройка нового дилера (филиала)

```mermaid
sequenceDiagram
  autonumber
  participant A as HQ admin
  participant DC as DealerController
  participant F as Filial / FilialDetail
  participant FP as FilialProduct
  participant FC as FilialCurrency
  participant FPC as FilialPhotoCategory
  participant PIV as pivot rebuild queue

  A->>DC: POST /directory/dealer/update
  DC->>F: insert Filial (prefix=fN) + FilialDetail (territory_id)
  Note over F: Cross-DB link: filial_id is written into both<br/>b_demo.d0_filial and cs_filial_detail
  A->>DC: POST /directory/dealer/updateproduct
  DC->>FP: replace FilialProduct rows for this filial
  A->>DC: POST /directory/dealer/updateCurrency
  DC->>FC: upsert FilialCurrency
  A->>DC: POST /directory/dealer/updatePhotoCategory
  DC->>FPC: replace FilialPhotoCategory rows
  DC->>PIV: enqueue pivot rebuild for new fN
  DC-->>A: 200 ok
```

Новый филиал немедленно виден в `getOwnFilials()` для любого
HQ-пользователя, чей `cs_user_filial` обновлён, и переписывание префикса
таблиц на филиал (`setFilial('fN')`) начинает работать, как только
задача клонирования схемы заканчивает провижининг таблиц `d0_fN_*`
(обрабатывается вне `directory`).

### Управление каталогом продуктов на HQ

```mermaid
flowchart TD
  A[HQ user opens<br/>/directory/product/index] --> B[ProductController::actionIndex<br/>loads ~10 dictionaries]
  B --> C{Action?}
  C -->|edit row| D[POST /directory/product/update<br/>Product::save]
  C -->|XLSX import| E[POST /directory/product/import<br/>PhpSpreadsheet → batched insert]
  C -->|attribute change| F[POST /directory/product/saveUpdates<br/>ProductValues upsert]
  C -->|upload photo| G[POST /directory/product/uploadPhotos<br/>filesystem + Product::PHOTO]
  D --> H[d0_product]
  E --> H
  F --> I[d0_product_values]
  G --> H
  H --> J[Sync fanout: pivot rebuild +<br/>downstream d0_fN_product_filial views]

  class A,B,C,D,E,F,G action
  class H,I success
  class J approval
  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success  fill:#dcfce7,stroke:#166534,color:#000
  classDef approval fill:#fef3c7,stroke:#92400e,color:#000
```

Каталог **глобален для дилера** (живёт в `b_demo.d0_product`, не
внутри префикса филиала). Скоуп на филиал происходит через
`FilialProduct` — эта таблица выбирает, какие SKU продаёт каждый филиал.

## Точки соприкосновения с другими модулями

| Направление | Что течёт | Куда приземляется |
|-----------|------------|----------------|
| **directory → pivot** | Каждая запись каталога / цены / бонуса триггерит пересборку пивота для затронутого филиала через `pivot.models.*` (импортируется в `DirectoryModule::init`). | Строки `pivot_config` в `cs3_demo`, материализованные кубы в `b_demo` |
| **directory → report** | Отчёты читают те же мастера (`d0_product`, `d0_price`, `d0_filial`), джойня через таблицы со скоупом филиала. Прямого вызова нет — общая схема. | `b_demo.d0_*` (только для чтения из `report`) |
| **directory → api / api3** | Мобильные клиенты получают SKU / цену / инфо о дилере через публичный API; контроллеры `directory` — это канонический путь записи. | Те же глобальные для дилера таблицы |
| **directory ← sd-main** | sd-main пишет операционные данные в `b_demo.d0_fN_*` через `DealerConnection`; некоторые экраны directory (напр. `InventoryController::pivotData`) читают эти таблицы обратно. | Чтение через `setFilial('fN')` |
| **directory ↔ cs (control)** | `Country / Region / Territory` и `FilialDetail` живут в `cs3_demo`; всё остальное живёт в `b_demo`. Разделение enforced через Yii-соединения `db` vs `dealer`. | `cs_*` vs `d0_*` |

См. [Архитектура (verified)](../architecture.md) для механики
соединения и [интеграция sd-main](../sd-main-integration.md) для
междбазовой связки.

## Подводные камни

| # | Подводный камень |
|---|--------|
| 1 | **Два больших суб-движка выглядят похоже, но это не одно.** `Bonus*` (buy-X-get-Y) и `Skidka*` (процентные / суммовые скидки) разделяют одну раскладку контроллера — `index`, `getXxx`, `availableXxx`, `availableExcXxx`, `updateRelation`, `updateExclude`, `update`, `delete` — но пишут в совершенно разные таблицы. Всегда подтверждайте, какой движок редактирует экран, перед патчем кода. |
| 2 | **Легаси-дубликаты.** `OldPrice` / `OldPriceType` затеняют `Price` / `PriceType` — они держат архив цен до перехода и не должны записываться новым кодом. Тот же паттерн: `Diler` (легаси-написание) vs `Filial` — `Diler` выживает только для старых JOIN-ов отчётов. |
| 3 | **`ProductValues` — это wide-column хранилище.** Кастомные атрибуты — не колонки `Product`; это строки в `d0_product_values`, ключёванные по `MODEL_ID + PROPERTY_ID`. Чтобы вывести продукт с атрибутами, джойните `Product` + `ProductValues` + `Properties`. Пропуск `Properties` теряет имя атрибута. |
| 4 | **`FilialProduct` — это whitelist SKU на филиал.** SKU в `d0_product` не виден филиалу, пока у него нет строки `FilialProduct` для этого филиала. Импорты каталога, забывающие этот шаг, производят молча-пустые списки продуктов в мобильном приложении. |
| 5 | **География — единственная часть в `cs3_demo`.** `Country / Region / Territory` используют `Yii::app()->db` (control DB); каждая другая модель на этой странице использует `Yii::app()->dealer` (warehouse DB). Смешать их в одном JOIN невозможно — забирайте обе стороны и мерджите в PHP. |
| 6 | **Веерное распределение свойств ADT.** У ADT есть три таблицы свойств — `AdtProperty`, `AdtProperty1`, `AdtProperty2` — используются как трёхуровневая таксономия для шаблонов аудита. Цифровые имена — не суффиксы версий. |
| 7 | **Модели живут в `directory.models`, но переиспользуются везде.** `Order`, `OrderDetail`, `Store`, `Visit`, `Agent`, `Supervayzer`, `Client`, `Cashbox` — все импортируются сюда, чтобы экраны directory могли читать операционные данные. Они не принадлежат этому модулю — операционные записи идут через sd-main / api3 / agent потоки. |
| 8 | **57 контроллеров, 1 модуль — RBAC на действие.** Нет модуль-уровневой RBAC-калитки. Каждое действие делает свою `Yii::app()->user->checkAccess('operation.directory.…')` (или полагается на `allowedActions` для публичного AJAX). Добавление нового действия без явной проверки открывает его любому залогиненному HQ-пользователю. |
| 9 | **`DirectoryModule` импортирует `pivot.models.*`.** Записи каталога и цен ожидают enqueue пересборки пивота. Если обойти события модели (сырой SQL `INSERT`), вы обойдёте и веер pivot — downstream кубы становятся stale. |
| 10 | **`Closed` контролирует закрытие периода.** `ClosedController` пишет lock-строки, которые другие модули (заказы, сток) проверяют перед разрешением правок. Относитесь к нему как к write-only «прерывателю», не как к обычному CRUD-экрану. |

## Связанные страницы

- [sd-cs Архитектура (verified)](../architecture.md) — двухбазовая раскладка, механика `setFilial()`
- [Схемы данных](../data-schemes.md) — схемы `d0_*` / `cs_*` целиком
- [интеграция sd-main](../sd-main-integration.md) — как операционные записи попадают сюда
- [Состояния defect vs reject](../../concepts/defect-vs-reject.md)
- [Механика закрытия периода](../../concepts/period-close.md)
