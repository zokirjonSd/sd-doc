---
sidebar_position: 3
title: sd-main · конфигурация тенанта
audience: [admin, integrator, devops]
summary: Каталог per-tenant справочных данных — каждая таблица в sd-main, чьи строки формируют runtime ценообразование, бонусы, скидки, филиалы, KPI и планы визитов для одного дилера (DILER).
topics: [settings, reference-data, pricing, bonuses, kpi, filial, multi-tenant]
---

# Каталог per-tenant конфигурации sd-main

Эта страница перечисляет lookup- и rule-таблицы, живущие **внутри БД тенанта** и управляющие повседневным поведением: ценообразованием, промо, layout филиала, расчётами KPI, расписаниями визитов. Каждый тенант (один `DILER`) владеет собственной копией этих таблиц — они не разделяются между дилерами.

Для platform-wide переключателей см. [Глобальные серверные переключатели](./index.md) и [Обзор модуля Settings](../../modules/settings.md).

## 1. Как организована tenant-конфигурация

sd-main хранит конфигурацию в трёх ведёрах:

1. **Lookup-таблицы** — плоские словари (`Currency`, `Cashbox`, `Channel`, `Region`). Одна строка на опцию. Редактируются через классические CRUD-экраны по per-entity путям, таким как `/settings/currency`, `/settings/channel` и так далее.
2. **Rule-таблицы** — multi-row JSON-подобные правила, оцениваемые order-engine’ом per cart (`Bonus`, `Skidka`, `KpiTaskTemplate`). Каждая строка имеет диапазон дат, фильтр product/client и значение.
3. **Hierarchy-таблицы** — что-либо привязанное к `Filial` (филиалу) наследует per-branch behaviour mixin (`BaseFilial` / `FilialBehavior`). Строка несёт колонку `FILIAL`, и запрос видит только строки для текущего филиала.

Все таблицы включают колонки `ACTIVE` (Y или N), `TIMESTAMP_X`, `CREATE_BY`, `UPDATE_BY`, `SYNC` и `TIME`, чтобы sync-pipeline sd-cs мог отправлять дельты. Soft-delete — норма — `ACTIVE=N` вместо физического удаления строки.

Типичный путь запроса: order create читает `PriceType` плюс `Price`, применяет `Skidka` и `Bonus`, снимает snapshot результата в `OrderDetail` и таблицы бонусов (`BonusOrder`, `SkidkaOrder`). После snapshot’а заказ не перечитывает rule-строки — изменения правил не переписывают прошлые заказы ретроактивно.

## 2. Типы цен и цены

Управляет каждой ценой продукта, показанной агенту, и каждой суммой строки, записанной в заказ.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `PriceType` | `{{price_type}}` | Header-строка — одна на price-лист (например, «Оптовая UZS», «Розничная UZS», «Дилерская USD»). |
| `Price` | `{{price}}` | Цена per-product под данным `PRICE_TYPE_ID`. |
| `OldPriceType` | `{{old_price_type}}` | Исторический snapshot, используемый edit-existing-order flow. |
| `OldPrice` | `{{old_price}}` | Исторические цены продуктов по `OLD_PRICE_TYPE_ID`. |
| `PriceTypeFilial` | `{{price_type_filial}}` | Маппит, какие типы цен видны в каком филиале. |

**CRUD UI:** `/settings/priceType/admin` (список), `/settings/priceType/update` (header), `/settings/prices/index` (per-product bulk grid). Контроллеры: `PriceTypeController.php`, `PricesController.php`.

**RBAC:** `operation.settings.priceType`. Per-product price grid защищён `operation.settings.price` (legacy) и `operation.settings.changePrice` для bulk-edit batch endpoint’а.

**Cross-module reads:** order create в `orders/EditController`, `vs/CreateOrderController`, `api3/CatalogController`, движок наценки `ProductPriceMarkup`, компонент `PriceService` и `Catalog::getPriceList()`.

**Gotchas:**
- `TYPE=1` — закупка (закуп), `TYPE=2` — продажа. Только sale price-типы экспонируются sales-агентам.
- `HAND_EDIT='Y'` означает, что price-тип **ручной** — таблица per-product `Price` обходится, и оператор печатает цены прямо на строке заказа. См. `PriceType::isManual()` и `PriceType::getPrices()` (возвращает пусто, когда manual).
- `FOR_CLIENT='Y'` ограничивает price-тип клиентами, явно привязанными (используется для VIP price-листов).
- `OLD_PRICE_TYPE` — foreign key в `OldPriceType` — когда цена меняется, старое значение snapshot’ится туда, так что редактирование старого заказа всё ещё видит цену, с которой он был создан.
- `DEALER_PRICE=1` помечает price-тип как закупочную цену дилера (только одна разрешена). Защищён `FilialComponent::isOnlyFilial()` — не-головные офисы не могут создавать dealer price-типы.
- `MIN_PRICE_TYPE_ID` навязывает пол: когда менеджер цены заказ, строка не может опуститься ниже цены, хранящейся под referenced price-типом.
- `VALYUTA_ID` переопределяет `CURRENCY` для отображения — полезно, когда один тенант гоняет UZS и USD price-листы на том же currency-коде.

## 3. Валюты

Определяет инструменты оплаты и FX-символы.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `Currency` | `{{currency}}` | Payment-method-flavoured валюта (cash UZS, bank UZS, cash USD, card UZS, e-wallet). |
| `FilialCurrency` | `{{filial_currency}}` | FX-курс per branch per day для multi-branch тенантов. |

**CRUD UI:** `/settings/currency/admin`. Контроллер: `CurrencyController.php`.

**RBAC:** `operation.settings.currency`.

**Cross-module reads:** каждый finance-flow (`clients/FinansController`, `clients/ComputationController`), экраны кассы, order create (чтобы заmapпить выбранный payment method в price-тип), reconciliation в sd-billing.

**Gotchas:**
- `TYPE=1` — наличные (`Наличный`), `TYPE=2` — безналичные (`Безналичный`). Управляет фильтром «valid cashboxes» и target’ом bank-statement интеграции.
- Строка `Currency` больше похожа на **payment method**, чем на настоящую ISO-валюту — обычно у вас `UZS cash`, `UZS bank`, `USD cash` как три строки, хотя только два ISO-кода вовлечены.
- `CSS_CLASS` и `TITLE` показываются прямо в UI агента на кнопках оплаты.
- **Dealer-currency match constraint:** когда создаётся дилер, система привязывает его `CURRENCY_ID` к одной из этих строк. Каждый `PriceType` для этого дилера должен ссылаться на `Currency`, чей ISO `CODE` совпадает. Микс UZS и USD price-типов под одним дилером, привязанным к UZS, бросит при сохранении заказа.
- Правки также защищены `FilialComponent::isOnlyFilial()` — только головной офис может добавлять или переименовывать валюты.

## 4. Кассы

Кассовые ящики и банковские счета, принимающие платежи.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `Cashbox` | `{{cashbox}}` | Одна строка на кассу или счёт. |
| `CashboxDisplacement` | `{{cashbox_displacement}}` | Inter-cashbox transfers (парные записи). |

**CRUD UI:** встроен в модуль finance (нет отдельного `CashboxController` в settings — управляется под `finans/cashboxDisplacement`, и модель `Cashbox` редактируется через встроенные admin-гриды в `clients/FinansController`).

**RBAC:** finance role-gates (роль `6` — kassir-роль). Нет standalone `operation.settings.cashbox` — видимость фильтруется колонкой `KASSIR`.

**Cross-module reads:** `clients/FinansController`, `clients/ShipperFinansController`, `clients/computation/*` view’ы — все они вызывают `Report::getSpravochnik('Cashbox', ['KASSIR' => ['IN' => [userId, '']]])`, чтобы отфильтровать dropdown.

**Gotchas:**
- `KASSIR` несёт `USER_ID` (или comma-list). Пустая строка означает «любой kassir». Строка, чей `KASSIR=42`, невидима каждому пользователю, кроме `USER_ID=42` — это UX cashbox-per-cashier.
- Флаг `ACCESS_CASHBOX` на строке `User` — override: пользователь с `ACCESS_CASHBOX=Y` видит каждую кассу независимо от фильтра `KASSIR`. Используйте для finance-менеджеров, сверяющих между кассирами.
- `CURRENCY` на кассе должен совпадать с валютой транзакций, записываемых в неё. Period-close блокирует mismatch’и.
- Касса — `BaseFilial` модель — каждый филиал видит только свои строки.

## 5. Правила бонусов (buy-X-get-Y promo engine)

Самый большой rule-engine в sd-main. Одна строка `Bonus` определяет промо; саттелиты описывают scope и исключения.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `Bonus` | `{{bonus}}` | Promo header — тип, trigger-значение, gift product list, диапазон дат. |
| `BonusRelation` | `{{bonus_relation}}` | «Buy X также засчитывается в bonus Y» — cross-product ссылки. |
| `BonusExclude` | `{{bonus_exclude}}` | Per-bonus client или product exclusion list. |
| `BonusLimit` | `{{bonus_limit}}` | Квота: max gift per client / per date / per agent. |
| `BonusFilial` | `{{bonus_filial}}` | Branch-scoping для multi-branch тенантов. |
| `BonusAgent` | `{{bonus_agent}}` | Ограничить промо списком агентов. |
| `BonusCity` | `{{bonus_city}}` | Ограничить промо списком городов. |
| `BonusOrder`, `BonusOrderDetail`, `BonusOrderHistory` | snapshots | Materialised per-order результаты — записываются один раз при сохранении корзины. |

**CRUD UI:** `/settings/bonus/admin`. Контроллер: `BonusController.php`.

**RBAC:** `operation.settings.bonus`.

**Cross-module reads:** order create (`orders/EditController::checkBonus`, `vs/CreateOrderController`), мобильный API `api3` и `api4` order endpoints, bonus-отчёт под `report/Bonus*Controller`.

**Справка `BONUS_TYPE` (литеральные значения в `Bonus::$bonusTypes`):**

1. quantity-based — сумма количества trigger-продуктов
2. order-sum-based — сумма sale-value
3. volume-based — сумма литры / кг
4. MML products (min per SKU)
5. MML products (max per SKU)
6. MML products (total)
7. MML category (min per SKU)
8. MML category (max per SKU)
9. MML category (total)
10. block bonus (whole block) — buy full case
11. block bonus (total) — sum across cases

**Gotchas:**
- `BONUS_PRODUCTS` — comma-list ID gift-продуктов — когда перечислено несколько, агент выбирает один на checkout (или engine авто-подбирает самый дешёвый, управляется `MANUAL`).
- `IS_PUBLIC='Y'` означает, что каждый клиент видит промо; `IS_PUBLIC='N'` ограничивает клиентами, перечисленными в `BonusExclude` с инвертированным include-флагом (семантика — «exclude-таблица действует как include-list, когда `IS_PUBLIC=N`» — историческая странность).
- `ONLY_ONE_TIME=1` ограничивает промо одним trigger’ом на заказ, даже если количеств хватает на несколько.
- `MAX_BONUS` ограничивает количество gift’ов на один заказ.
- `DATE_FROM` / `DATE_TO` инклюзивны; заказы с `DATE` вне окна не триггерятся.
- `MANUAL=Y` пропускает автоматический gift-подбор — engine выводит gift-list, и агент выбирает вручную. Используется для «купите два пива, получите бесплатный стакан — выберите цвет».
- Флаг `BogO` существует для legacy buy-one-get-one shortcut.
- `PARENT` цепочкой связывает бонусы (gift одного бонуса становится trigger’ом другого).

## 6. Правила скидок (Skidka)

Sister-движок bonus’а — та же форма, но результат — снижение цены, а не gift.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `Skidka` | `{{skidka}}` | Header скидки. |
| `SkidkaRelation` | `{{skidka_relation}}` | Cross-product trigger-карта. |
| `SkidkaExclude` | `{{skidka_exclude}}` | Исключённые продукты или клиенты. |
| `SkidkaBudget` | `{{skidka_budget}}` | Per-promo budget envelope. |
| `SkidkaFilial`, `SkidkaAgent`, `SkidkaStore` | scoping | Ограничить филиалами, агентами или складами. |
| `SkidkaManual`, `SkidkaManualAgent`, `SkidkaManualFilial` | manager-grant | Скидки, которые супервайзер выдаёт конкретному клиенту. |
| `SkidkaOrder` | snapshot | Materialised per-order строки скидок. |

**CRUD UI:** `/settings/skidka/admin` (rule-based), `/settings/skidkaManual/admin` (manual grants). Контроллеры: `SkidkaController.php`, `SkidkaManualController.php`.

**RBAC:** `operation.settings.skidka` и `operation.settings.skidkaManual`.

**Cross-module reads:** order create flows, discount-audit-отчёт, cashbox-reconciler.

**Справка `SKIDKA_TYPE` (литеральные значения в `Skidka::$skidka`):**

1. quantity-based
2. order-sum-based
3. volume-based
4 / 14 / 6. MML product (min count / min sum / total count)
7 / 9. MML category (min / total)
10. kit-discount

**Gotchas:**
- `SKIDKA` — либо абсолютная сумма, либо процент, в зависимости от `CALC_TYPE` строки.
- `BUDGET` навязывается кумулятивно — как только `SkidkaBudget.SPENT` превышает `BUDGET`, скидка перестаёт триггериться.
- `MIN_SKU` навязывает unique-SKU floor (корзина должна содержать как минимум N различных продуктов, чтобы kit-скидка сработала).
- `NUM_CATEGORIES` — counterpart category-floor для category-based MML rules.
- Семантика `IS_PUBLIC` зеркалит `Bonus` (см. выше).
- Manager-выданные manual-скидки на `SkidkaManual` полностью обходят rule-таблицу — они применяются прямо к следующим N заказам одного клиента и никогда не истекают по дате автоматически.

## 7. Типы торговли, каналы и торговые точки

Lookup’ы, классифицирующие клиентов и роутингующие продукты.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `TradeDirection` | `{{trade_direction}}` | Catalog-группировка для product-дерева (например, food, beverage, household). Используется для разбивки price-листов по line of business. |
| `ClientChannel` | `{{client_channel}}` | Channel-of-trade классификация (HoReCa, traditional, modern, B2B). Управляет MML и bonus-фильтрацией. |
| `ClientCategory` | `{{client_category}}` | Free-form category tag-стек — используется в pricing-правилах и segmentation-отчётах. |
| `ClientClass` | `{{client_class}}` | Класс (A / B / C). Используется в AKB segmentation-отчёте. |
| `ClientType` | `{{client_type}}` | Тип (юридическое, физическое). |
| `OutletPlan`, `OutletFact` | `{{outlet_plan}}`, `{{outlet_fact}}` | Per-outlet target vs. actual sales за период. |

**CRUD UI:** `/settings/tradeDirection`, `/settings/channel`, `/settings/clientCategory`, `/settings/clientClass`, `/settings/clientType`. Контроллеры: `TradeDirectionController.php`, `ChannelController.php`, `ClientCategoryController.php`, `ClientClassController.php`, `ClientTypeController.php`.

**RBAC:** `operation.settings.tradeDirection`, `operation.settings.channel`, `operation.settings.clientCategory`, `operation.settings.clientClass`, `operation.settings.clientType`.

**Cross-module reads:** каждый отчёт, сегментирующий по channel/category, matchers `Bonus` и `Skidka` правил, экраны outlet-target модуля планирования.

**Gotchas:**
- ID `TradeDirection` ссылаются из `Product.TRADE_ID` — перемещение продуктов между trade-directions молча меняет, какая catalog-страница их показывает в мобильном приложении.
- `ClientChannel` также ссылается bonus/skidka правилами как CSV-строка в `CLIENT_CHANNEL`. Переименование колонки ID — деструктивно — всегда добавляйте новую строку и пере-связывайте, а не мутируйте ID.
- `ClientCategory` и `ClientClass` независимы — единый клиент несёт оба. Отчёты часто их джойнят.

## 8. Филиал (branch) и географическая иерархия

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `Filial` | `{{filial}}` | Сама строка филиала: `id`, `domain`, `is_main`, `prefix`, `xml_id`. |
| `FilialDetail` | `{{filial_detail}}` | Address-, contact- и tax-ID поля per branch. |
| `Region` | `{{region}}` | Region-таблица — топовый географический узел. |
| `City` | `{{city}}` | Город; foreign-key в `Region`. |
| `StructureFilial` | `{{structure_filial}}` | Иерархическое дерево, привязывающее филиал к родительскому филиалу (head office, satellite). |
| `ProductFilial`, `FilialProduct` | per-branch product enable/disable | Одна строка per (branch, product), где product доступен. |
| `RoyaltyFilial` | `{{royalty_filial}}` | Inter-branch royalty share rate. |

**CRUD UI:** управление филиалами — в `staff` или `filial` admin-модуле (не settings sub-page); city и region под `/settings/city`, `/settings/region`. Контроллеры: `RegionController.php`, `CityController.php`.

**RBAC:** `operation.settings.region`, `operation.settings.city`. Редактирование `Filial` требует быть на головном филиале (`FilialComponent::isOnlyFilial()`).

**Cross-module reads:** **каждая** filial-aware модель. `FilialBehavior` инжектит `WHERE FILIAL=:current` в каждое чтение таблиц, opt-in’нувшихся. `FilialComponent::current()` разрешает активный филиал из request-domain (`sales.acme.uz` vs `tashkent.acme.uz`).

**Gotchas:**
- `is_main=1` маркирует головной офис. Многие edit-операции ограничены этим филиалом (валюты, dealer price-типы, создание дилера).
- `domain` — субдомен, используемый для дискриминации, к какому филиалу принадлежит запрос. Misconfigured DNS течёт строки между филиалами.
- `prefix` используется в генерации `XML_ID` и replication-ключах sd-cs — никогда не редактируйте префикс live-филиала.
- City и region ссылаются клиентами (`Client.REGION`, `Client.CITY`), бонусами (`BonusCity`), территориями (`Territory`) и route-planning модулем. Удаление региона с linked-клиентами молча ломает отчёты.

## 9. Подстатусы заказов

Free-form sub-state теги, дополняющие семь канонических статусов заказа.

**Хранение:** `upload/status_config.txt` (JSON файл под webroot). Читается в runtime через `ServerSettings::substatuses()`, кэширующий его для запроса:

```php
// protected/models/ServerSettings.php
public static function substatuses(): array {
    if (is_null(self::$_substatuses)) {
        $filepath = $_SERVER['DOCUMENT_ROOT'] . "/upload/status_config.txt";
        if (file_exists($filepath)) {
            self::$_substatuses = json_decode(file_get_contents($filepath), true);
        }
        if (is_null(self::$_substatuses)) self::$_substatuses = [];
    }
    return self::$_substatuses;
}
```

**CRUD UI:** `/settings/params/index` — экран dynamic-params экспонирует JSON editor, backed by `GetSubstatusesAction` и `SaveDynamicParamAction`.

**RBAC:** `operation.settings.params`.

**Cross-module reads:** `orders/EditController`, `orders/OrdersController`, layout view `order-status.php`, sale-detail отчёт.

**Gotchas:**
- Это файл, не таблица — sync sd-cs его пропускает. Каждый тенант поддерживает свою копию, и свежий тенант поставляется с пустым массивом.
- Добавление подстатуса требует существования родительского статуса — JSON-форма ключуется родительским ID `STATUS` с массивом label-строк (см. блок кода выше и литеральный sample `upload/status_config.txt`, поставляемый с каждым тенантом).
- Мобильное приложение кэширует список per session — переименование substatus вступает в силу только после re-sync’а агента.
- Изменения подстатуса не триггерят status-hooks (нет royalty-calc, нет notification fan-out). Они — чисто UI-метка.

## 10. Налоговые и VAT настройки

sd-main не поддерживает отдельную dictionary-таблицу tax-rate. Вместо этого VAT хранится **per product**, и tax-ID клиента хранится на клиенте.

| Колонка | Живёт на | Смысл |
| --- | --- | --- |
| `Product.VAT_RATE` | `{{product}}` | Процент VAT для этого SKU. NULL означает VAT-exempt. |
| `Product.EXCISE_RATE`, `Product.EXCISE_RATE_TYPE` | `{{product}}` | Excise duty rate и флаг «percent vs. absolute». |
| `Product.IKPU`, `Product.IKPU_PACK_CODE`, `Product.IKPU_UNIT_CODE` | `{{product}}` | Узбекский fiscal-классификатор (IKPU / MXIK). |
| `Product.ETTN_CODE`, `Product.GTIN` | `{{product}}` | E-waybill и global trade item number. |
| `Client.CODE_NDS` | `{{client}}` | NDS (VAT) registration ID клиента. |

**CRUD UI:** карта продукта под `/settings/product/update` — поля surface в таб «Fiscal». Controller action: `settings/SaveProductAction`.

**RBAC:** `operation.settings.product`.

**Cross-module reads:** OFD (fiscal-data operator) интеграция пишет квитанции, используя `Product.VAT_RATE`; e-waybill экспортёр читает `ETTN_CODE` и `IKPU`; `api4/PaymeGoCheckAction` и `PaymeGoPayAction` echo VAT в payload Payme.

**Gotchas:**
- `VAT_RATE` — decimal-колонка — пустая строка, записанная из UI, отклоняется (см. `application.log` errors). Всегда приводите к `null` или числу.
- Тенант, переключающийся с VAT-registered на non-registered, должен обнулить `VAT_RATE` каждого продукта; OFD-интеграция иначе эмитит tax-строку.
- `Client.CODE_NDS` — informational only — не управляет, является ли заказ VAT-bearing.

## 11. MML — Must-Match List

Per-channel mandatory-product list. sd-main не поставляет выделенную `Mml*` модель в 2026 — MML кодируется как флаг на продукте плюс category-атрибут, затем оценивается bonus и skidka типами 4–9.

| Колонка | Живёт на | Смысл |
| --- | --- | --- |
| `Product.IS_MML` | `{{product}}` | Y/N флаг — этот SKU часть MML-корзины. |
| `Product.POWER_SKU` | `{{product}}` | High-priority SKU внутри MML-корзины. |
| `Bonus.BONUS_TYPE in (4..9)` | rule | MML-evaluating bonus-формы. |
| `Skidka.SKIDKA_TYPE in (4, 6, 7, 9, 14)` | rule | MML-evaluating discount-формы. |

**CRUD UI:** флаг карты продукта (`/settings/product/update`); rule-строки под `/settings/bonus/admin` и `/settings/skidka/admin`.

**RBAC:** то же, что Раздел 5 и Раздел 6.

**Cross-module reads:** модуль store-check audit (`audit/StorecheckController` и `adt/StoreCheckController`) — он перечисляет MML SKU, которые агент должен проверить на полке. Webapp catalogue (`onlineOrder/WebappBotController`) группирует MML наверху.

**Gotchas:**
- Правило MML type 4 (min count) **блокирует бонус**, когда корзина содержит меньше `VALUE` MML-единиц. Используйте с осторожностью — это «всё или ничего».
- MML category правила (7, 9) читают категорию из `Product.PRODUCT_CAT_ID`, не из выделенного category-тега. Перекатегоризация продукта инвалидирует audit-историю.
- Mobile-app sync не пушит MML-список как отдельный dictionary; он реконструирует его на лету, фильтруя `Product.IS_MML='Y'`.

## 12. KPI-шаблоны

Reusable formula-шаблоны для расчёта бонус-пула.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `KpiTaskTemplate` | `{{kpi_task_template}}` | Одна formula-строка — metric, weight, target, payout-curve. |
| `KpiTaskTemplateGroup` | `{{kpi_task_template_group}}` | Bundle шаблонов, назначенных роли или agent-pool. |
| `KpiTask` | `{{kpi_task}}` | Per-agent per-period instance шаблона (создаётся при открытии периода). |
| `Kpi`, `KpiGroup`, `KpiGroupLink` | legacy KPI таблицы | Старые плоские KPI таблицы — выводятся из эксплуатации в пользу template-engine. |
| `ExpeditorKpiSetup`, `ExpeditorKpiJob` | expeditor-вариант | Отдельная KPI конфигурация для delivery-водителей (paid per drop). |

**CRUD UI:** admin-страницы `/settings/kpi*`. Template-designer — SPA, живущий под `modules/settings/views/kpi*`.

**RBAC:** `operation.settings.kpi`.

**Cross-module reads:** dashboard `kpi/*` контроллеры, period-close batch job (period close инстанциирует `KpiTask` из каждого active-шаблона), payroll-экспортёр.

**Gotchas:**
- Шаблоны версионируются `TIMESTAMP_X` — редактирование шаблона после открытия периода не меняет running `KpiTask` строки ретроактивно.
- Bonus-pool formula закодирована как JSON-поле `formula` на шаблоне (parsed by KPI-evaluator). Mis-quoted JSON молча обнуляет payout агента.
- Шаблон может таргетировать «role + branch + city» intersection — оставление колонки пустой означает «все значения совпадают», что часто непреднамеренно.
- Expeditor KPI — отдельный стек (`ExpeditorKpiSetup`), потому что delivery-водители не имеют per-period targets — они получают paid per drop.

## 13. План визитов

Недельные visit-расписания — какой агент посещает какого клиента в какой день недели.

| Модель | Таблица | Назначение |
| --- | --- | --- |
| `Plan` | `{{plan}}` | Header — name, month, year, completion target. |
| `PlanProduct` | `{{plan_product}}` | Product-mix target per plan (push these SKUs first). |
| `AgentPlan` | `{{agent_plan}}` | Per-agent weekly recurrence — какие клиенты в какие weekday. |
| `OutletPlan` | `{{outlet_plan}}` | Per-outlet monthly target volume (sales target). |
| `OutletFact` | `{{outlet_fact}}` | Actual sales — populated by order-processor at period close. |
| `DoPlanning` (obsolete) | — | Legacy planning-модель, сохранена только для read-only истории. |

**CRUD UI:** `/planning/plan` и `/planning/outlet`. (Legacy `/settings/plan` — `.obsolete`.) Контроллеры: `planning/OutletController`, route-planning экраны.

**RBAC:** `operation.planning.plan`, `operation.planning.outlet`.

**Cross-module reads:** GPS-модуль сравнивает фактический маршрут агента с планом; daily-report engine помечает пропущенные визиты; manager dashboard показывает fact-vs-plan дельты.

**Gotchas:**
- `Plan.PLAN` — comma-list ID клиентов, scheduled для периода. Редактирование live-плана mid-month перенумеровывает visit-sequence индексы, которые мобильное приложение кэширует.
- `AgentPlan` несёт weekday-флаги как bitfield-строку — bit 1 — понедельник, bit 7 — воскресенье. Мобильное приложение ожидает ровно семь символов; более короткие строки трактуются как «no plan», и client-list исчезает из экрана агента.
- `OutletPlan` ставится в начале месяца и замораживается на period-close. Изменение его mid-month портит fact-vs-plan ratio dashboard’а.

## 13a. Bonus vs Skidka — когда использовать что

Оба движка выглядят почти одинаково на диске. Rule of thumb, который операторы sd-main используют на практике:

- Выбирайте **Bonus**, когда trigger потребляет инвентарь: «купите 10 бутылок, получите 1 бесплатно». Бесплатная единица идёт на заказ как zero-priced строка и списывается со стока.
- Выбирайте **Skidka**, когда ничего не дарится, только деньги: «купите 10 бутылок, получите 5% скидки». Скидка применяется к существующей строке — нет extra stock movement.
- Выбирайте **Skidka type 10** (kit) над **Bonus type 10** (block), когда multi-product trigger не дарит отдельный SKU.
- Менеджер, желающий переопределить ценообразование для одного клиента (например, стратегическая сделка), должен использовать `SkidkaManual` — не редактировать `Skidka` — чтобы override не утекал на других клиентов.

Materialised таблицы `BonusOrder` и `SkidkaOrder` несут audit-trail того, какое правило сработало и что движок посчитал. Это первое место, куда смотреть, когда агент жалуется на «отсутствующий gift» или «неправильную скидку».

## 14. Советы по миграции (Excel и seed свежего тенанта)

Когда вы массово грузите эти таблицы (Excel-импорт, `Smartup` sync или `Smartup5x` из sister-тенанта), сохраняйте этот порядок:

1. **Filial first.** Создайте строку филиала и его `FilialDetail` перед всем остальным. Плохая привязка филиала портит каждую последующую вставку, потому что `FilialBehavior` фильтрует чтения по активному филиалу.
2. **Region затем City затем Territory.** Foreign-key цепочка. Cities ссылаются на regions; clients ссылаются на cities.
3. **Currency, затем PriceType, затем Price.** PriceType требует currency; Price требует price-тип и продукт.
4. **TradeDirection затем Product.** Products ссылаются на trade-direction.
5. **ClientCategory, ClientClass, ClientChannel, ClientType.** Все четыре должны существовать до импорта клиентов (клиенты ссылаются на все четыре).
6. **Cashbox перед правками Currency и перед любым finance-импортом.** Создание cashbox’а защищено currency.
7. **Bonus и Skidka последними.** Оба ссылаются на product, client, currency, channel и city — их надо импортировать после того, как каждый lookup на месте.
8. **KPI-шаблоны и Visit plans в самом конце.** Они ссылаются на агентов (users) и клиентов, которые должны уже быть загружены.

Рекомендуемые sanity-проверки после массовой загрузки:

- Запустите `Catalog::warmupAll()`, чтобы перестроить cached product-list — без этого мобильное приложение видит устаревшие price-типы.
- Запустите `FilialComponent::invalidateCache()` после любой вставки `Filial`, чтобы domain-to-branch resolver подхватил новую строку.
- Откройте `/settings/priceType/admin` и подтвердите, что каждый active price-тип имеет хотя бы одну строку в `Price` — пустые price-типы молча falls back в manual mode в мобильном UI.
- Прогоните dry-заказ из admin-панели и подтвердите, что формы `Bonus`, `Skidka` и `MML` оцениваются как ожидается. Materialised-таблицы (`BonusOrder`, `SkidkaOrder`) показывают, какие правила сработали.
- Sync’ните одно устройство агента с тенантом и подтвердите, что substatuses `status_config.txt` загружаются — missing-файл молча отключает substatus-dropdown, а не бросает.
- Откройте экран period-close и подтвердите, что одна строка `KpiTask` per agent per active-template сгенерирована.

Наконец — при **seeding нового тенанта** предпочитайте клонирование known-good template-тенанта через `Smartup5x` cross-tenant copier, а не построение этих таблиц вручную. Copier сохраняет все foreign-key references и автоматически re-prefix’ит колонки `XML_ID`. Hand-built тенанты обычно не имеют materialised-таблиц `BonusOrder` / `SkidkaOrder`, которые runtime ожидает существующими (empty fine, missing — нет).

## 15. Quick-reference — контроллеры и access-строки

| Группа | Контроллер | Admin URL | Access-строка |
| --- | --- | --- | --- |
| Price-типы | `PriceTypeController` | `/settings/priceType/admin` | `operation.settings.priceType` |
| Prices (per product) | `PricesController` | `/settings/prices/index` | `operation.settings.price`, `operation.settings.changePrice` |
| Валюты | `CurrencyController` | `/settings/currency/admin` | `operation.settings.currency` |
| Кассы | (встроены в `clients/FinansController`) | `/clients/finans/*` | role-gated by `KASSIR`, флаг `ACCESS_CASHBOX` |
| Бонусы | `BonusController` | `/settings/bonus/admin` | `operation.settings.bonus` |
| Скидки (rule) | `SkidkaController` | `/settings/skidka/admin` | `operation.settings.skidka` |
| Скидки (manual) | `SkidkaManualController` | `/settings/skidkaManual/admin` | `operation.settings.skidkaManual` |
| Trade direction | `TradeDirectionController` | `/settings/tradeDirection/admin` | `operation.settings.tradeDirection` |
| Client channel | `ChannelController` | `/settings/channel/admin` | `operation.settings.channel` |
| Client category | `ClientCategoryController` | `/settings/clientCategory/admin` | `operation.settings.clientCategory` |
| Client class | `ClientClassController` | `/settings/clientClass/admin` | `operation.settings.clientClass` |
| Client type | `ClientTypeController` | `/settings/clientType/admin` | `operation.settings.clientType` |
| Region | `RegionController` | `/settings/region/admin` | `operation.settings.region` |
| City | `CityController` | `/settings/city/admin` | `operation.settings.city` |
| Filial | filial admin (staff модуль) | `/staff/filial/*` | только головной филиал |
| Substatuses | `ParamsController` (params SPA) | `/settings/params/index` | `operation.settings.params` |
| Product (VAT, IKPU) | `ProductController` и `ViewController` | `/settings/product/update` | `operation.settings.product` |
| Bonus / Skidka (MML) | `BonusController`, `SkidkaController` | как выше | как выше |
| KPI-шаблоны | `kpi/*` контроллеры | `/settings/kpi/*` | `operation.settings.kpi` |
| Visit plan | `planning/OutletController` (и route planner) | `/planning/outlet/*` | `operation.planning.plan`, `operation.planning.outlet` |

## Связанные ссылки

- [Обзор модуля Settings](../../modules/settings.md)
- [Глобальные серверные переключатели](./index.md)
- [Концепция филиала](../../concepts/filial.md)
- [Механика закрытия периода](../../concepts/period-close.md)
- [Механика KPI period-close](../../concepts/period-close.md)
