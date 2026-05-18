---
sidebar_position: 2
title: sd-main · серверные настройки
audience: Backend-инженеры, DevOps, поддержка, integration-партнёры
summary: Исчерпывающий каталог каждого runtime-«рычага» в sd-main за пределами справочных таблиц — API-читалка `ServerSettings`, динамический `params.json`, статический `params.php`, top-level переопределения `main.php` и небольшой набор захардкоженных констант, ведущих себя как конфигурация.
topics: [sd-main, settings, server-settings, params, params-json, feature-flags, toggles, configuration, runtime, ServerSettings]
---

# sd-main · серверные настройки

Это engineering-grade каталог каждого runtime-«рычага» в `sd-main`, который **не** является строкой таблицы справочных данных. Если вы пришли с вопросом «где изменить дистанцию визита / округление денег / поведение debt-on-order-create», — это та страница.

Для per-tenant справочных данных (типы цен, каналы, бонусные правила) см. [sd-main · конфигурация тенанта](./sd-main-tenant-settings.md). Для operator-facing UI-flow см. [Модуль настроек](/docs/modules/settings).

## 1. Как работают слои конфигурации sd-main

sd-main на boot’е разрешает единый плоский массив `Yii::app()->params[...]`. Этот массив — мерж четырёх слоёв в порядке возрастания приоритета:

```mermaid
flowchart LR
  A[main_static.php<br/>shared scaffold] --> M[array_replace_recursive]
  B[main.php<br/>tenant overrides] --> M
  C[params.php<br/>static defaults + secrets] --> P[CMap::mergeArray]
  D[params.json<br/>dynamic UI-editable] --> P
  P --> M
  M --> R[Yii::app()-&gt;params]
```

Слой 1 — **`protected/config/main_static.php`** — Yii scaffolding: модули, компоненты (db, redis, session, authManager, urlManager, log), `onBeginRequest` language router. Одинаковый на каждом тенанте. Редактировать только на релизе.

Слой 2 — **`protected/config/main.php`** — per-tenant переопределения для `name`, `timeZone`, кред БД и подмассива `params`. Включает такие вещи, как `team`, `vsAvailableStatus`, `excelFormat`, demo-блок `simulate_host`.

Слой 3 — **`protected/config/params.php`** — статические PHP-массивные параметры: `phone_numbers` per timezone, `billing` и `param_user` HTTP-basic креды, `kaspi_kz_ip_address`, `trusted_proxies`. Редактируется инженерами, не ops.

Слой 4 — **`protected/config/params.json`** — динамический, редактируемый в runtime из `/settings/view/general`. Это тот файл, в который пишет UI **Settings → General params**. Любой ключ в этом файле выигрывает над `main.php` для пересекающихся ключей.

Кроме того есть **`upload/status_config.txt`** — соседний JSON-файл (не под `protected/`), хранящий определения подстатусов заказов, читается `ServerSettings::substatuses()`. Также **`upload/isContragent.txt`** — однострочный boolean-кэш, используемый `ServerSettings::isContragent()` после первой пробы `INFORMATION_SCHEMA.TABLES`.

И наконец — горстка **констант классов** (`Visit::MIN_GPS_DISTANCE`, лимиты размера страницы API, таймауты traceIQ, TTL кэша FilialComponent) ведут себя как конфигурация, но их нельзя изменить в runtime; вы меняете их в коде на релизе.

Также есть tenant-overlay файл, **`protected/config/main_local.php`** — gitignored, загружается последним с `array_replace_recursive`. Это место, где deployment тенанта переопределяет креды БД, `name`, `timeZone` и любой другой ключ слоя 2 без правки `main.php` в репо. Если установка docker-compose «игнорирует» ваши правки `main.php`, проверьте, не затеняет ли их `main_local.php`.

```mermaid
flowchart TD
  Code[PHP code] -->|reads| SS[ServerSettings::xMethod()]
  SS -->|isset?| YP[Yii::app()-&gt;params key]
  YP -->|merged from| PJ[params.json dynamic]
  YP -->|merged from| PP[params.php static]
  YP -->|merged from| MP[main.php params block]
  SS -.->|file_get_contents| FS[upload/status_config.txt<br/>upload/isContragent.txt]
  SS -.->|reflection| CACHE[static prop cache<br/>per-request]
```

Кэширование: большинство методов `ServerSettings::xxx()` мемоизирует в private static property на время жизни запроса. Кэш substatus — единственный, который явно сбрасывается вызывающими — `ParamStoreService::saveSubstatuses` использует `ReflectionClass`, чтобы обнулить `ServerSettings::$_substatuses` после перезаписи `status_config.txt`.

## 2. Каталог reader’ов `ServerSettings`

Каждый public static метод в `protected/models/ServerSettings.php`. Источник истины живёт по этому пути; тело метода — спецификация. Методы в алфавитном порядке.

Обозначения в колонке "Reads from":
- `params['key']` означает `Yii::app()->params['key']`
- Пути файлов относительно webroot

| Метод | Reads from | Default | Scope | Чем управляет | Ключевые потребители |
|-------|-----------|---------|-------|---------------|----------------------|
| `allowDisablingStockCheck` | `params['allowDisablingStockCheck']` (boolean, строго `=== true`) | `false` | tenant | Могут ли страницы заказов обойти проверку «есть ли сток» | Order create flow, vansell stock checks |
| `allowManualPriceForAgent` | `params['allowManualPriceForAgent']` (boolval) | `false` | tenant | Мобильное приложение роли agent может вводить ручные типы цен | api3, api4 order creation |
| `allowManualPriceForVansell` | `params['appAllowPriceTypes']` (boolval) | `false` | tenant | Мобильное приложение vansell может переключать типы цен в дороге | api4 vansell actions |
| `appConfig` | `params['appConfig']` | `true` | tenant | Master-переключатель, экспонируемый на mobile config endpoint; falsy отключает app-side feature flags | `api3/AppConfigController` family |
| `countryCode` | производное от `params['formalCurrency']` | `'UZ'` | tenant | Маппит формальную валюту в ISO-страну (`сум`→UZ, `тенге`→KZ, `сом`→KG) для юридических форм, фактур, ESF | EsfService, factura generators, SMS templates |
| `enableDeleteConsumptionOfClientTransaction` | `params['enableDeleteConsumptionOfClientTransaction']` (boolval) | `false` | tenant | Разрешить удаление строки `consumption` платежа, являющейся обратной стороной клиентской транзакции | clients/FinansController |
| `enableDeleteConsumptionOfShipperPayment` | `params['enableDeleteConsumptionOfShipperPayment']` (boolval) | `false` | tenant | Разрешить удаление строки `consumption` платежа, привязанной к платежу со стороны shipper’а | finans payment deletion |
| `enableInventoryDeletion` | `params['enableInventoryDeletion']` (=== true) | `false` | tenant | Inventory-документы могут удаляться (не только аннулироваться) | inventory module |
| `enableLotManagement` | `params['enableLotManagement']` (=== true) | `false` | tenant | Lot/series/expiry tracking на Order, Purchase, Exchange, StoreCorrector, defects, refunds — переключает набор колонок и join-логику в 12+ моделях | Order.php, Purchase.php, OrderDetail.php, OrderDefectDetail.php, Exchange.php, StoreCorrector.php (47 call sites) |
| `enableOnWebExpeditorDefectStore` | `params['enableOnWebExpeditorDefectStore']` (boolval) | `false` | tenant | Показать UI «expeditor defect store» в web (обычно только mobile) | web defect handling |
| `enableVisitOrdering` | `params['enableVisitOrdering']` (boolval) | `false` | tenant | Ввод заказа обязательно внутри визита (vs. ad-hoc) | api4 CreateOrderAction |
| `enableWriteExpToTransaction` | `params['enableWriteExpToTransaction']` (=== true) | `false` | tenant | Когда shipper/expeditor закрывает расчёт, записать expeditor-side сумму в отдельную строку ClientTransaction | shipper finance flow |
| `forKamilka` | `params['forKamilka']` | `false` | tenant | Vendor-специфичный флаг поведения (legacy-клиент «Kamilka») — защищает горстку веток форматирования отчётов | Telegram report, custom reports |
| `hasAccessToDeleteOrders` | `params['enableDeleteOrders']` (=== true) | `false` | tenant | Оператор может удалять заказы (не только отменять) | orders module |
| `hasAccessToDeletePurchase` | `params['enableDeletePurchase']` (=== true) | читает param напрямую, fallback на falsy | tenant | Оператор может удалять purchase-документы | purchase module |
| `hasNotAccessToEditPurchase` | `params['disableEditPurchase']` (=== true) | читает param напрямую | tenant | Инверс-именованный guard — когда true, формы purchase read-only | purchase module |
| `integration($type)` | `params['integration-' + type]` (=== true) | `false` | tenant | Generic per-integration переключатель. Используется как `integration('idokon')`, `integration('1c')` и т. д. | order detail page, integration UI |
| `isBonusEvaluationEnabled` | `params['enableBonusEvaluation']` (=== true) | `false` | tenant | Запускать bonus-evaluation engine при сохранении заказа | bonus module |
| `isContragent` | флаг файла `upload/isContragent.txt`, с авто-детектом, пробующим `INFORMATION_SCHEMA.TABLES` на таблицу `contragent` и пишущим файл | auto-detected, `false` если ни файла, ни таблицы | tenant | Counterparty-стиль бухгалтерской модели — у каждого клиента есть parent contragent, владеющий балансом. Переключает весь финансовый + transaction-codepath. **464 call sites** — единственный самый последствительный переключатель в codebase | ClientTransaction.php, Client.php, Order.php, ClientFinans.php, OnlineOrder.php, Cache.php |
| `isDemo` | `params['isDemo']` (=== true) | `false` | tenant | Demo-tenant guards (подавление реальных SMS, биллинга, интеграций) | top of various controllers |
| `isMarkupPerProductEnabled` | `params['enableMarkupPerProduct']` (=== true) | `false` | tenant | Показать отчёт «markup per product» в меню и считать его данные | report module, SideMenu2 |
| `liteVersion` | `params['liteVersion']` (=== true) | `false` | tenant | Скрыть advanced menu items / отчёты для low-tier тенантов | SideMenu2 |
| `maxDaysBetweenDateAndDateLoad` | `params['limitDayChangeDateload']` (intval, должен быть больше 0) | `21` | tenant | Максимум дней, на которые `date_load` заказа может отличаться от `date`. Формы отклоняют изменения вне этого окна | order date pickers |
| `maxSecondsBetweenDateAndDateLoad` | производное: `maxDaysBetweenDateAndDateLoad() * 86400` | derived | tenant | Тот же guard, выраженный в секундах для валидации API-запросов | api3/api4 order create/update |
| `rateAndFirm` | `params['rateAndFirm']` (=== true) | `false` | tenant | Рендерить «rate and firm» (exchange-rate + legal-entity) селекторы на finans-страницах | clients/finans views (21 sites) |
| `receptionByOrder` | `params['receptionByOrder']` | `false` | tenant | Reception-документ строится по ссылке на заказ, а не свободной формой | warehouse reception |
| `roundingDecimalsMoney($default = 2)` | `params['roundingDecimalsMoney']`, fallback `params['numberFormat']` | `2` | tenant | Количество знаков после запятой в `Formatter::asMoney()`, `Formatter::asMoneyDown()`, каждом денежном выводе | Formatter.php (88 sites по отчётам, заказам, финансам) |
| `roundingDecimalsQuantity` | `params['roundingDecimalsQuantity']`, fallback `params['numberFormat']` | `2` | tenant | Десятичные знаки для количеств (`Formatter::asNumber`) | Formatter, order/purchase detail views (38 sites) |
| `roundingDecimalsVolume` | `params['roundingDecimalsVolume']`, fallback `params['numberFormat']` | `2` | tenant | Десятичные знаки для объёмов/весов | Formatter, report exports (22 sites) |
| `scheduledReporterBySvr` | `params['scheduledReporterBySvr']` | `false` | tenant | Telegram-репортер запускается на уровне супервайзера, а не per-agent. Меняет, кто получает Telegram-дайджесты | TelegramReport.php (25 sites) |
| `setAutoDateLoad` | `params['setAutoDateLoad']` (numeric, или legacy boolean true → 0) | `null` (= «не auto-set») | tenant | Количество дней, добавляемых к текущей дате при инициализации `date_load` для нового заказа. `0`=сегодня, `1`=завтра, `null`=не делать ничего | order create forms, api4 create actions |
| `setEnableLotManagement($enabled)` | только setter — пишет в static cache | — | request | Test/CLI-хелпер для принудительного переключения lot-management для текущего запроса без касания `params.json` | unit-test helpers, batch jobs |
| `setLimitDublicateClients` | `params['setLimitDublicateClients']` | `null` | tenant | Макс число дубликат-клиент-совпадений per import batch — null отключает limiter | client import |
| `stateSave` | `params['stateSave']` (=== true) | `false` | tenant | Сохранять состояние DataGrid/sort/filter в сессии пользователя — используется в гридах orders/clients (28 sites) | views/widgets across modules |
| `stockModel` | `params['stockModel']` (должен быть `'FEFO'` или `'FIFO'`) | `'FEFO'` | tenant | Порядок выдачи стока — First-Expiry-First-Out vs. First-In-First-Out. Управляет lot-pick логикой | stock allocation, vansell loading |
| `substatuses` | `upload/status_config.txt` (JSON) | `[]` | tenant | Кастомные метки подстатусов по основному статусу (1..5) и ID подстатуса (`status * 10 + n`) | order list, order detail, mobile API substatus picker |
| `updatePaymentDeliver` | `params['updatePaymentDeliver']` (=== true) | `false` | tenant | Когда shipper закрывает маршрут, регенерировать (перезаписать) deliver-side платёжные строки | clients/finans payment_deliver.php |
| `useLocalCode1C` | `params['useLocalCode1C']` (=== true) | `false` | tenant | При синке с 1C ключевать сущности по `local_code`, а не по `code` 1C | sync module |
| `visitDistance` | `params['visitDistance']` (intval, должен быть `>50` и `<=250`) | `50` | tenant | Радиус (метры), в пределах которого визит считается «on-site» для GPS-пин-тика. Замечание: реализация отклоняет значения `<=50`, поэтому effective floor — 51 | dashboard supervayzer, GPS reports |

Formatter — самый высокий-leverage потребитель: переключение `roundingDecimalsMoney` с 0 на 2 меняет каждую напечатанную цену в каждом отчёте, каждом Excel-экспорте и каждой mobile API payload tenant-wide.

### Топ потребителей по частоте вызовов

Grep по `protected/` для `ServerSettings::<method>` возвращает примерно такое распределение. Форма списка сама по себе полезна — она говорит, какие переключатели тестировать тщательнее всего перед переключением.

| Метод | Call sites (примерно) | Комментарий |
|-------|-----------------------|-------------|
| `isContragent` | 464 | Самый pervasive флаг — затрагивает клиентский, order, online-order, transaction, finance, cache слои |
| `roundingDecimalsMoney` | 88 | Отчёты, экспорты, money-print форматтеры |
| `enableLotManagement` | 47 | Ветвит каждую detail-модель (Order, Purchase, Exchange, Defect, Refund, Replace, StoreCorrector) |
| `roundingDecimalsQuantity` | 38 | Вывод количества |
| `countryCode` | 33 | Юридические формы (фактура, ESF), SMS-шаблоны |
| `stateSave` | 28 | Сохранение состояния гридов по orders/clients/finans/reports |
| `scheduledReporterBySvr` | 25 | Маршрутизация Telegram-дайджестов |
| `roundingDecimalsVolume` | 22 | Вывод объёмов |
| `rateAndFirm` | 21 | Finans-страницы — picker rate/firm |
| `setAutoDateLoad` | 7 | Order create flow |
| `maxDaysBetweenDateAndDateLoad` | 6 | Валидация даты заказа |
| `stockModel` | 5 | Stock-pick логика |
| `hasAccessToDeleteOrders` | 4 | Guards кнопки Delete |
| `enableInventoryDeletion` | 4 | Inventory delete guards |
| `enableDeleteConsumptionOfClientTransaction` | 3 | Finans payment deletion |
| `updatePaymentDeliver` | 3 | Shipper closeout |
| Прочие | 1–2 каждый | Niche-фичи (forKamilka, liteVersion, isDemo и т. д.) |

## 3. `params.json` — динамические, UI-редактируемые params

Источник истины: `protected/modules/settings/components/ParamStoreService.php::DEFAULT_PARAMS`. Страница настроек читает этот массив для рендера формы; при сохранении пишет выбор пользователя в `protected/config/params.json`.

| Ключ | Тип | Default | Чем управляет | Кто редактирует | Риск |
|------|-----|---------|---------------|-----------------|------|
| `team` | integer (1..10) | `3` | Агенты, которые могут быть привязаны к визиту | Settings admin | low |
| `roundingDecimalsMoney` | integer (0..6) | `2` | Десятичные знаки в денежных выводах (Formatter) | Settings admin | **high** — затрагивает каждый price-bearing вывод |
| `roundingDecimalsQuantity` | integer (0..6) | `2` | Десятичные знаки в выводах количества | Settings admin | medium |
| `roundingDecimalsVolume` | integer (0..6) | `2` | Десятичные знаки в выводах объёма/веса | Settings admin | medium |
| `startFinans` | datetime (`Y-m-d H:i:s`) | unset | Финансы считаются только с этой даты вперёд. Используется как жёсткий пол для P&L, балансов, долгов | Backend engineer | **high** — сдвиг меняет все исторические итоги |
| `formalCurrency` | string | `сум` | Символическое имя валюты, показываемое в формах и отчётах; также управляет `ServerSettings::countryCode()` | Settings admin | medium — country code управляет фактурами |
| `disableOrderListV1` | boolean | `true` | Скрыть legacy order list v1 из меню | Settings admin | low |
| `enableMarkupPerProduct` | boolean | `true` | Показать отчёт «markup per product» в меню | Settings admin | low |
| `dailyKPI` | boolean | `true` | Показать daily KPI в меню | Settings admin | low |
| `enableDeleteOrders` | boolean | `true` | Операторы могут удалять заказы | Settings admin | medium — необратимые удаления |
| `enableDeletePurchase` | boolean | `true` | Операторы могут удалять покупки | Settings admin | medium |
| `visitDistance` | integer (50..250) | `50` | Визит GPS-tick distance threshold (метры). Reader отклоняет `<= 50`, поэтому effective floor — 51 | Settings admin | low |
| `vsAvailableStatus` | selection (`1..4`) | `'3'` | На каком статусе заказа vansell mobile stock становится виден (`1`=new, `2`=to-ship, `3`=released, `4`=done) | Settings admin | medium — меняет, когда агенты видят сток |
| `newAddOrder` | boolean | `true` | Принудить новую страницу создания заказа; редиректит legacy add-order URL | Settings admin | medium |
| `selectableShipper` | boolean | `true` | Shipper-picker показан на межфилиальных movement-документах | Settings admin | low |
| `integration-idokon` | boolean | `false` | Включить idokon-интеграционный блок на странице заказа | Backend engineer | low |
| `setAutoDateLoad` | integer (0..365) | `1` | Дни, добавляемые к сегодня при инициализации `date_load` нового заказа. Установите 0 для «сегодня» | Settings admin | low |
| `leavePrice` | boolean | `false` | Когда пользователь переключается на ручной price-type, сохранить оригинальную цену продукта (не сбрасывать) | Settings admin | low |
| `debtNewOrder` | boolean | `false` | Если `true`, создать клиентскую debt-транзакцию при создании заказа (status 1); если `false`, только при delivery (status 3) — и vansell/seller заказы автопереходят в delivered. **Меняет всю AR/cash-flow временную модель** | Backend engineer | **high** |
| `salesdoc` | array | unset | SD-интеграция — второй сервер (set-order). Подключи: `username`, `password`, `server`, `chat_id`, `prefix` | Integrations engineer | medium |
| `salesdoc_status` | array | unset | SD-интеграция — главный сервер (set-status). Подключи: `username`, `password`, `server`, `chat_id`, `multi_server` | Integrations engineer | medium |
| `excelFormatCount` | selection (0/1/2) | `2` | Excel cell format для count-колонок: 0=plain float, 1=space-separated, 2=currency-style | Settings admin | low |
| `excelFormatVolume` | selection (0/1/2) | `2` | Excel cell format для volume-колонок | Settings admin | low |
| `excelFormatSum` | selection (0/1/2) | `2` | Excel cell format для sum-колонок | Settings admin | low |
| `enableInventoryDeletion` | boolean | `true` | Inventory-документы можно удалять | Settings admin | medium |
| `disableEditPurchase` | boolean | `true` | Purchase-формы read-only | Settings admin | medium |
| `allowDisablingStockCheck` | boolean | `true` | Stock check можно обойти при заказе | Settings admin | medium |
| `enablePurchaseDraft` | boolean | `false` | Purchase имеет «draft» pre-state перед финализацией | Settings admin | low |

При сохранении `ParamStoreService::save()` делает три вещи в этом порядке:
1. Разбивает плоские поля формы `excelFormatCount` / `excelFormatVolume` / `excelFormatSum` в вложенный блок `excelFormat.count|volume|summa`.
2. Вызывает `updateMainConfig()` — см. [Gotchas](#7-gotchas).
3. `json_encode` и `file_put_contents` в `params.json`.

Валидация идёт по типу — integer min/max, string regex, datetime format, boolean strict — и возвращает массив ошибок per-key. UI настроек показывает каждую ошибку inline.

### Ключи, существующие в `Yii::app()->params`, но не в `DEFAULT_PARAMS`

Некоторые params читаются `ServerSettings`, но не перечислены в `ParamStoreService::DEFAULT_PARAMS`, поэтому их нельзя редактировать через UI настроек. Их нужно ставить редактированием `main.php` (или `main_local.php`) на сервере.

| Ключ | Где читается | Заметки |
|------|--------------|---------|
| `limitDayChangeDateload` | `ServerSettings::maxDaysBetweenDateAndDateLoad` | Окно дней для валидации `date_load` |
| `enableBonusEvaluation` | `ServerSettings::isBonusEvaluationEnabled` | Запускает bonus-engine при сохранении заказа |
| `enableDeleteConsumptionOfShipperPayment` | `ServerSettings::enableDeleteConsumptionOfShipperPayment` | Разрешить удаление shipper-payment consumption строк |
| `enableDeleteConsumptionOfClientTransaction` | `ServerSettings::enableDeleteConsumptionOfClientTransaction` | То же для client-транзакций |
| `enableOnWebExpeditorDefectStore` | `ServerSettings::enableOnWebExpeditorDefectStore` | Показать expeditor defect store в web |
| `enableVisitOrdering` | `ServerSettings::enableVisitOrdering` | Требовать визит перед вводом заказа |
| `enableWriteExpToTransaction` | `ServerSettings::enableWriteExpToTransaction` | Сплит expeditor amount в отдельный ClientTransaction |
| `appAllowPriceTypes` | `ServerSettings::allowManualPriceForVansell` | Vansell может переключать типы цен |
| `allowManualPriceForAgent` | `ServerSettings::allowManualPriceForAgent` | Agent может вводить ручные цены |
| `scheduledReporterBySvr` | `ServerSettings::scheduledReporterBySvr` | Telegram-дайджест на супервайзера |
| `stockModel` | `ServerSettings::stockModel` | `'FEFO'` или `'FIFO'` |
| `numberFormat` | Все `roundingDecimals*` reader’ы | Universal fallback для трёх явных ключей |
| `updatePaymentDeliver` | `ServerSettings::updatePaymentDeliver` | Регенерировать deliver-платежи на shipper close |
| `useLocalCode1C` | `ServerSettings::useLocalCode1C` | 1C sync по local_code |
| `rateAndFirm` | `ServerSettings::rateAndFirm` | Показать rate/firm pickers на finans |
| `liteVersion` | `ServerSettings::liteVersion` | Скрыть advanced menu items |
| `isDemo` | `ServerSettings::isDemo` | Demo-tenant suppression flag |
| `appConfig` | `ServerSettings::appConfig` | Master config для mobile clients |
| `forKamilka` | `ServerSettings::forKamilka` | Vendor-специфичный switch |
| `largosir` | прямые чтения `params['largosir']` в `ZagruzGroupOverhead2.php` | Vendor-специфичный export layout |
| `telFormat` | `params['telFormat']` в `SupplierInoutReportHandler.php` | Phone-number format, используемый supplier-отчётом |
| `dolgPoAgentam` | `params['dolgPoAgentam']` в `TopMenu.php` | Показать ссылку «Debt by agents» в top menu |
| `pnlStartDate`, `pnlUseMinusCorrectionPrice` | `Finans.php` | Floor-дата P&L и correction-price toggle |
| `simulate_host.enable` | `Telegram.php` | В режиме simulator маршрутизировать Telegram-сообщения в no-op |

## 4. Ключи статического `params.php`

Эти ключи мержатся при boot’е и предназначены для редактирования инженерами, не UI.

| Ключ | Default value | Чем управляет |
|------|---------------|---------------|
| `phone_numbers` | per-timezone карта (`Asia/Tashkent`, `Asia/Almaty`, `Asia/Yekaterinburg`, `Asia/Dushanbe`, `Asia/Bishkek`) | Support-телефоны в footer’е help; каждый блок таймзоны имеет `sales`, `support`, `billing`, `tg_support` |
| `billing` | `username: billing`, password hash | HTTP-basic креды для billing-side webhook endpoints |
| `param_user` | `login: params`, password hash | Креды для legacy params endpoint, используемого внешними sync-инструментами |
| `kaspi_kz_ip_address` | `194.187.247.152` | Source IP allowlist для входящих Kaspi (KZ) колбэков |
| `trusted_proxies` | `[]` | Список IP, чей `X-Forwarded-For` уважается |
| `kaspi_basic_auth` | `null` | Когда установлен — используется как basic-auth header для исходящих Kaspi-вызовов |
| `internal_sms_token` | `null` | Bearer-токен для internal SMS gateway; null отключает канал |

Дополнительное поведение: `params.php` сам по себе — тонкий shim — читает `params.json` сначала, затем мержит его под статическими defaults с `CMap::mergeArray`. Динамические ключи выигрывают.

### Top-level params `main.php`

`protected/config/main.php` определяет другой блок `params` (per-tenant override layer). Ключи, наблюдаемые в in-repo sample:

| Ключ | Sample value | Заметки |
|------|--------------|---------|
| `limitDayChangeDateload` | `9999` | Читается `ServerSettings::maxDaysBetweenDateAndDateLoad()` |
| `disableOrderListV1` | `true` | Тот же ключ, что и UI пишет — main.php значение проигрывает, если params.json его ставит |
| `enableMarkupPerProduct` | `true` | То же |
| `integration` | `true` | Master-интеграционный переключатель (generic версия, не `integration-<type>`) |
| `vsAvailableStatus` | `3` | Vansell stock visibility threshold |
| `V21CstoreRezerv` | `24` | Legacy reservation window (часы) для V2 1C интеграции |
| `enableProductBox` | `true` | Показать UI product-box (multi-unit packaging) |
| `enableDeleteOrders` | `true` | Тот же ключ, что и UI пишет |
| `enableNewCreateOrder2` | `true` | Использовать v2 create-order страницу |
| `enableOrderList2` | `true` | Использовать v2 order-list страницу |
| `enableImportOrders` | `true` | Показать виджет импорта заказов |
| `allowDisablingStockCheck` | `true` | То же, что UI key |
| `numberFormat` | `2` | Global fallback для всех reader’ов десятичных знаков |
| `team` | `7` | То же, что UI key |
| `warehouse.by.currency` | `['d0_2','d0_3']` | Таблицы, в которых хранится курс валют, когда rate-by-warehouse используется |
| `adminEmail` | `a.bozorov@gmail.com` | Получатель писем системных ошибок |
| `dbPrefix` | `d0_` | Требуется несколькими legacy-компонентами, хотя connection уже несёт его |
| `dbName` | `test200` | Иногда используется в raw `INFORMATION_SCHEMA` пробах (напр. `ServerSettings::isContragent`) |
| `newAddOrder` | `true` | То же, что UI key |
| `enableFakturaUZ` | `true` | Показать UI UZ faktura legal-form |
| `excelFormat` | `{count: 1, volume: 0, summa: 2}` | Merged sub-array, собранный `ParamStoreService::save` |
| `simulate_host` | блок | Demo/simulator stand-in для billing API — `enable`, `host`, `id`, `status`, `left_days`, `active_to`, `free_to`, `balans`, `credit_limit`, `credit_date` плюс матрица `subcription` per role |

`main.php` также поставляет блок `components.db` с дефолтной строкой подключения `mysql:host=db;dbname=sd_main`, `username`/`password`/`tablePrefix`. В продакшне это переопределяется `main_local.php` (gitignored), который загружается последним с `array_replace_recursive`.

`main_static.php` перечисляет загружаемые модули (`rating`, `access`, `audit`, `finans`, `planning`, `doctor`, `dashboard`, `stock`, `settings`, `orders`, `clients`, `agents`, `partners`, `api`, `api2`, `api3`, `api4`, `sync`, `inventory`, `report`, `gps`, `store`, `gps2`, `gps3`, `adt`, `team`, `pay`, `vs`, `onlineOrder`, `staff`, `sms`, `warehouse`, `markirovka`, `integration`, `payment`), Redis-layout (`redis_session` на DB 0, `queueRedis` на DB 1, `redis_app` на DB 2), session timeout (`7200` секунд через `CCacheHttpSession`), кэширование auth-manager (`600` секунд), разрешённые UI-языки (`ru`, `en`, `uz`, `tr`) и язык куки по умолчанию (`ru`). Это не «настройки» в обыденном смысле — менять только на code release.

## 5. Захардкоженные константы, используемые как переключатели

Константы в codebase, действующие как конфигурация (т. е. числовой/булевый порог, который вы захотели бы изменить намеренно), не state-значения вроде `STATUS_NEW`.

| Константа | Value | Файл | Чем управляет |
|-----------|-------|------|---------------|
| `Visit::MIN_GPS_DISTANCE` | `100` | `protected/models/Visit.php` | Метры, в пределах которых точка визита считается «on-site» dashboard’ом и API. Отличается от `ServerSettings::visitDistance()` — последняя для рендера тика, эта — для очков/scoring (api3/api4 reject/replace/defect/create actions все проверяют `distance <= MIN_GPS_DISTANCE` для назначения `gps = 10` vs `5`) |
| `FilialComponent::CACHE_TTL` | `3600` | `protected/components/FilialComponent.php` | Per-filial cache lifetime (секунды) |
| `SaleDetailNewController::CACHE_TTL_SECONDS` | `300` | `protected/modules/report/controllers/SaleDetailNewController.php` | Sale-detail report cache window |
| `MustBuyRuleService::DEFAULT_CONFLICT_MODE` | `'sum'` | `protected/components/MustBuyRuleService.php` | Conflict resolution mode при пересечении двух must-buy правил (`sum` суммирует, другие заменяют) |
| `MustBuyRuleService::DEFAULT_PRIORITY` | `100` | то же | Дефолтный приоритет для новых must-buy правил |
| `TraceIqProductService::TIMEOUT_CONNECT` | `10` | `protected/modules/integration/actions/traceiq/TraceIqProductService.php` | TraceIQ HTTP connect timeout (секунды) |
| `TraceIqProductService::TIMEOUT_REQUEST` | `30` | то же | TraceIQ HTTP request timeout (секунды) |
| `V2Controller::DEFAULT_RES_LIMIT` | `1000` | `protected/modules/api/controllers/V2Controller.php` | Max records returned per v2 API response |
| `V2Controller::DEFAULT_REQ_LIMIT` | `250` | то же | Max records accepted per v2 API request |
| `SdController::DEFAULT_RES_LIMIT` | `1000` | `protected/modules/api/controllers/SdController.php` | То же для sd-prefixed legacy endpoints |
| `SdController::DEFAULT_REQ_LIMIT` | `100` | то же | — |
| `V4Controller::DEFAULT_RES_LIMIT` | `1000` | `protected/modules/api/controllers/V4Controller.php` | То же для v4 |
| `V4Controller::DEFAULT_REQ_LIMIT` | `100` | то же | — |
| `AdtAudit::ADT_REQUIRED` `/` `ADT_NO_REQUIRED` | `1` `/` `0` | `protected/models/AdtAudit.php` | Должны ли ответы ADT-аудита быть обязательными или опциональными — упоминается как feature gate в audit save logic |
| `Integration::SERVICE_*` | string keys | `protected/models/Integration.php` | Идентификаторы для `smartupx`, `iiko`, `traceiq`, `ibox` — используются как суффиксы параметра `integration-<service>` |

Status-code константы (`Order::STATUS_*`, `OnlineOrder::STATUS_NEW`, `VsReturn::STATUS_NEW`, `VsExchange::STATUS_DELIVERED`, `FilialMovementRequest::STATUS_DRAFT`) — это state-значения, не конфигурация, и намеренно не перечислены здесь.

## 6. Как изменить динамический param

Ожидаемый flow для tenant ops:

1. Войдите как пользователь с разрешением `params` (обычно tenant admin роль).
2. Перейдите в **Settings → General params** (URL pattern: `/settings/view/general`).
3. Форма рендерится из `ParamStoreService::DEFAULT_PARAMS`. Каждая строка показывает `name`, `description`, текущее значение и constraints (min/max, enum options, format).
4. Отредактируйте значения, сабмитните. Серверная валидация идёт из `ParamStoreService::validate`. Ошибки возвращаются per-key и рендерятся inline.
5. При успехе `params.json` атомарно переписывается с `json_encode` + `file_put_contents`. Следующий запрос подхватывает новые значения, потому что `params.php` перечитывает `params.json` на каждом boot’е.

Operator-side документация: см. [Модуль настроек](/docs/modules/settings).

Для substatuses конкретно — тот же контроллер экспонирует `saveSubstatuses`, который пишет в `upload/status_config.txt` и сбрасывает static-кэш `ServerSettings::$_substatuses` через reflection. Без этого сброса кэша долгоживущие PHP-FPM воркеры продолжали бы обслуживать старую substatus-карту до конца их процесса.

Чтобы добавить совершенно новый динамический param (engineering задача):
1. Добавить запись в `ParamStoreService::DEFAULT_PARAMS`.
2. Если нужен reader, добавить static-метод в `ServerSettings`, оборачивающий `Yii::app()->params['<key>']` с мемоизированной static property.
3. Задокументировать в этом каталоге и в operator guide.
4. Деплой. Страница настроек подхватит новый ключ автоматически.

## 7. Gotchas

**`array_merge_recursive` vs `array_replace_recursive`.** Сохранение любого динамического param’а триггерит `ParamStoreService::updateMainConfig()` (и `checkMainConfigMergeRecursive()`), который использует `token_get_all`, чтобы переписать каждое вхождение `array_merge_recursive` в `protected/config/main.php` в `array_replace_recursive`. Причина: `array_merge_recursive` *аппендит* значения для одного ключа (так что toggling boolean-ключа оставил бы вас с `[true, false]` вместо `false`), тогда как `array_replace_recursive` перезаписывает — что и нужно. **Побочный эффект:** каждое сохранение динамического param’а мутирует `main.php` на диске. Если `main.php` коммитен в git или version-pinned, ожидайте dirty working tree после использования UI настроек. Patched-форма — корректная.

**Сброс static-cache при сохранении подстатуса.** `ParamStoreService::saveSubstatuses` заканчивается:

```php
$reflection = new ReflectionClass('ServerSettings');
$property = $reflection->getProperty('_substatuses');
$property->setAccessible(true);
$property->setValue(null, null);
```

Это единственное место в codebase, сбрасывающее static-кэш `ServerSettings` mid-request. Все остальные reader’ы держат своё первое прочитанное значение на время запроса (и под PHP-FPM это время одного HTTP-запроса — между запросами static fresh). Если добавляете новый file-backed reader, добавьте эквивалентный cache-flush там, где файл пишется.

**`isContragent` пишет файл при первой пробе.** Первый вызов `ServerSettings::isContragent()` на свежем тенанте запрашивает `INFORMATION_SCHEMA.TABLES` проверить, существует ли таблица `contragent`, и записывает boolean-ответ в `upload/isContragent.txt`. Последующие вызовы читают файл. Чтобы принудительно re-probe (напр. после миграции в или из contragent-модели), удалите тот файл. **Caveat:** проба имени таблицы интерполирует имя БД в raw SQL — безопасно только потому, что имя БД server-controlled, не user input.

**Хранилище substatus живёт вне `protected/`.** `upload/status_config.txt` — в `webroot/upload/`, той же директории, что и user uploads, photos, exports. Загружается `ServerSettings::substatuses()` через `$_SERVER['DOCUMENT_ROOT'] . "/upload/status_config.txt"`. Если копируете БД тенанта в другое окружение без копирования директории `upload/`, substatus-метки сбрасываются в пустые и каждый заказ показывает сырые числовые подстатусы. Backup-скрипты должны включать `upload/` рядом с SQL dump’ом.

**`debtNewOrder` — behaviour-changer, не флаг.** Переключение `debtNewOrder` не просто toggle UI-элемента — при `false` vansell/seller заказы авто-промоутятся в delivered status (3) на создании, чтобы debt-транзакция генерилась в тот же момент. Тот же заказ иначе сидит в status 1 без долга, пока deliver-шаг не запустится. Переключение этого флага mid-period оставляет вас с mixed-shape order set’ом и значительно другими debt-балансами на последующих отчётах. Меняйте только на границе периода.

**`visitDistance` игнорирует значения `<=50`.** Reader — `if ($t > 50 && $t <= 250) ... self::$_visitStatusDistance = $t;`. Поставьте 50 — default (тоже 50) сохраняется. Поставьте 30 — default (50) сохраняется. Минимальное эффективное значение — 51. Это намеренно — sub-50м радиусы дают слишком много false negatives при urban tower accuracy — но не очевидно из UI настроек.

**`stockModel` принимает только две строки.** Что угодно кроме `'FEFO'` или `'FIFO'` reverts к `'FEFO'`. UI настроек не экспонирует этот knob, поэтому он engineer-edited.

**`numberFormat` — legacy fallback.** Каждый `roundingDecimals*` reader падает обратно на `numberFormat` перед своим default. Если у тенанта `numberFormat: 0` и нет явных rounding-overrides, каждое money/quantity/volume поле округляется до целого. Это редко то, что вам нужно — ставьте три явных ключа.

**Чтение `params.json` filesystem-bound.** `params.json` читается на каждом boot’е `params.php`. Он маленький (несколько KB), так что это не реальная проблема performance, но если файл *отсутствует*, статические defaults из `main.php` тихо берут верх — предупреждения не получаете. После деплоя проверьте, что файл существует и не пустой.

**`largosir` и другие vendor-флаги обходят каталог.** Горстка исторических client-специфичных переключателей читается напрямую из `Yii::app()->params[...]` без `ServerSettings`. Они добавлены под deadline pressure и никогда не свернуты в абстракцию. Grep `protected/` по `params['<key>']` перед предположением, что поведение config-driven через этот каталог.

**`integration` — два разных ключа.** `params['integration']` (голый bool, установлен в `main.php`) — legacy master switch. `params['integration-<service>']` — per-service modern switch, читаемый `ServerSettings::integration($type)`. Обе формы сосуществуют в некоторых codepath’ах; в новом коде предпочитайте typed-форму.

**Redis cache prefix conventions.** `tenantContext` производит scoped cache instances с префиксами `t:{db}:...` (tenant-wide, shared across filials) и `t:{db}:f:{id}:...` (per-filial). Компонент `redis_session` дополнительно префиксует `HTTP_HOST:` к своим ключам для subdomain-изоляции. Если когда-либо нужно сбросить кэш тенанта вручную, сканируйте `t:{db}:*` на redis_app DB (database 2). Не сбрасывайте database 0, если не намерены разлогинить каждого пользователя.

**Auth cache TTL.** `DbAuthManager.cachingDuration = 600` (10 минут). Изменения разрешений не вступают в силу сразу для пользователей с открытой сессией — они должны ждать до 10 минут, или кэш должен быть очищен. Самая частая operator confusion («я дал ему permission и он всё ещё не видит страницу») трассируется к этому.

**Session timeout.** `CCacheHttpSession.timeout = 7200` (2 часа). Mobile API токены имеют собственный lifetime, независимо от этого.

**Cookie language defaults в русский.** `onBeginRequest` в `main_static.php` дефолтит `lang` в `ru`, когда ни `$_GET['lang']`, ни `$_COOKIE['lang']` не присутствуют. Разрешённые значения: `ru`, `en`, `uz`, `tr`. Что-то иное coerce’ится в `ru`. Cookie `httponly`, `samesite=Lax`, 30-day lifetime, secure при HTTPS.

## 8. См. также

- [Индекс каталога настроек](./index.md) — picker для других settings-поверхностей (tenant config, sd-billing, sd-cs)
- [sd-main · конфигурация тенанта](./sd-main-tenant-settings.md) — справочные таблицы (типы цен, каналы, бонус/скидка правила)
- [Гайд модуля настроек](/docs/modules/settings) — operator-facing UI walkthrough
- [Глоссарий](/docs/quality/glossary) — определения `contragent`, `vansell`, `FEFO`, `filial`, `substatus`
- Файлы-источники (все под `/Users/jamshid/projects/salesdoctor/sd-main/protected/`):
  - `models/ServerSettings.php`
  - `modules/settings/components/ParamStoreService.php`
  - `controllers/ServerSettingsController.php`
  - `config/main.php`, `config/main_static.php`, `config/main_local.php`, `config/params.php`, `config/params.json`
  - `models/Visit.php` (`MIN_GPS_DISTANCE`)
  - `components/Formatter.php` (primary потребитель rounding-decimals reader’ов)
