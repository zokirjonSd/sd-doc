---
sidebar_position: 12
title: "report · внутренние HQ-отчёты"
audience: Backend-инженеры, QA, HQ-аналитики, sales-admin, финансы
summary: 19 контроллеров. Внутренние отчёты SalesDoctor — здоровье подписок дилеров, churn, выручка, производительность KA, P&L, фидбек, plan-vs-fact для продаж.
topics: [sd-billing, report, hq, churn, revenue, key-account, p-and-l, internal]
---

# Модуль `report`

`sd-billing/protected/modules/report/` — **внутренняя отчётная
поверхность** для сотрудников SalesDoctor. Она отвечает на HQ-вопросы:

- *какие дилеры заплатили нам в этом месяце и какие отвалились?*
- *какие выручка и P&L по странам / по пакетам?*
- *кто на грани просрочки — тяните их в catchers-отчёт?*
- *как каждый key-account менеджер показывает себя по своей книге дилеров?*

Здесь ничто не направлено на дилера. Отчёты, которые дилер видит про
свои собственные данные, живут в [модуле `report` sd-main](/docs/modules/report); кросс-дилер ops-отчёты живут в
[модуле `report` sd-cs](/docs/sd-cs/modules/report).

## Каталог контроллеров

19 контроллеров. Топ-5 (Report, Pivot, ActiveCustomers, KeyAccount, Churn) получают детальное рассмотрение ниже.

| Контроллер | Назначение | Действия | Заметки |
|---|---|---:|---|
| `ReportController` | Дашборд-резюме — оплаченная сумма по месяцам, детали долга, разбивка безнала, долг по дилеру, детали услуг. Легаси "домашний" отчёт. | 11 | Детально ниже |
| `PivotController` | Кросс-измеренный pivot платежей — сохранить/загрузить раскладки. | 6 | Детально ниже |
| `ActiveCustomersController` | Headcount активных подписок по странам / по тарифам. | 7 | Детально ниже |
| `KeyAccountController` | Производительность KA — дилеры под каждым KA, разбивка по дистрибьюторам. | 5 | Детально ниже |
| `ChurnController` | Месяц-к-месяцу churn с комментариями. | 5 | Детально ниже |
| `PlanSalesController` | Plan-vs-fact для команды продаж (не для дилеров). | 4 | Форма фильтра + drill-down. |
| `CatchersController` | "Дилеры на грани просрочки" — питает поток добавления в Blacklist. | 3 | Устанавливает дату первой подписки, когда отвалившийся дилер возвращается. |
| `KeyAccountReriodController` | Производительность KA за окно `(from, to)` месяцев. | 2 | Сибилинг `KeyAccount`, scoped к периоду. |
| `RegionController` | Городской ролл-ап выручки. | 3 | Используется руководством продаж. |
| `RevenueController` | Дневной дашборд выручки — срез по стране. | 2 | Рендерит chart + фид данных. |
| `DilerReportController` | Месячное резюме по дилеру (дистрибьютор → дилер → месяц → SKU оплачено). | 3 | Включает `actionRun` для фоновой задачи. |
| `ClientReportController` | Ролл-ап подписок по клиенту. | 2 | Sales-admin представление. |
| `PollReportController` | NPS-стиль результаты внутреннего опроса. | 3 | Только роли 3/4/5/7/9. |
| `FeedbackController` | Лог фидбека дилеров (поведение Yii AJAX-CRUD). | 4 | Возвращает AJAX-форму. |
| `TgBotController` | Telegram-бот выручка по дилеру, по месяцам. | 2 | `actionRun` пересчитывает месячную статистику. |
| `PLController` | Оболочка страницы P&L (легаси accessRules, только role 3). | 1 | Чистый рендер. |
| `QuestController` | Тактические up-sell подсказки для KA менеджеров. | 1 суб-действие | Через `actions()` — `TacticalUpSellAction`. |
| `StatisticController` | Фид статистики потенциального churn. | 1 суб-действие | Через `actions()` — `PotentialChurnAction`. |
| `ViewController` | Лендинги для `QuestController` / `StatisticController`. | 2 | Чистый рендер. |

Источник: `protected/modules/report/controllers/*Controller.php` и `protected/modules/report/actions/*/`. Итоги действий взяты из `grep -c "public function action"` плюс ключи в картах `actions()`.

## Общие механики

В отличие от sd-cs, этот модуль **не делает fan-out по филиалам дилеров** — каждый запрос — прямой SELECT по HQ-журналу БД (`d0_payment`, `d0_subscription`, `d0_diler` и т. д.).

Рецепт:

1. `actionIndex` рендерит оболочку фильтра Vue/Twig. Dropdowns собираются `QueryBuilder::selectAll()` по `Country`, `City`, `Currency`, `Diler`, `Distributor`, `User`, `Package`.
2. Фильтры POST в `actionGetData` (или именованное действие вроде `actionDebtDetails`, `actionCashless`).
3. Каждый контроллер пишет свой SQL — нет общего билдера отчётов. Многие из них используют `QueryBuilder::params(...)`, чтобы строить `WHERE`-условия безопасно из массивов `$_REQUEST`.
4. Excel-экспорты повторно запускают тот же SQL в PHPExcel/PhpSpreadsheet (контроллеры, у которых есть export-эндпоинт).
5. Доступ проверяется `Access::check('operation.report.<key>', ...)` — обратите внимание на префикс **`operation.report.*`** (не `report.*`), исторический недочёт от того, как этот модуль жил под `operation`.

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ-пользователь
  participant W as report-контроллер
  participant DB as d0_ журнал DB

  U->>W: GET /report/<ctrl>/index
  W->>DB: данные dropdown + проверка доступа
  W-->>U: HTML-оболочка + dropdowns
  U->>W: POST /report/<ctrl>/getData (фильтры)
  W->>DB: ручной SQL через QueryBuilder
  W-->>U: JSON или отрисованная таблица
  Note over W,DB: Detail drill-down'ы попадают в именованные действия<br/>(getDetail, debtDetails, ...)<br/>каждое со своим SQL
```

## Топ-5 контроллеров в деталях

### `ReportController` (11 действий)

Легаси "домашний" отчёт — самая высокотрафиковая страница в этом модуле. Несколько типов отчётов размещены в одном контроллере по историческим причинам. Доступ: `operation.report.summa`.

| Действие | Назначение |
|---|---|
| `actionIndex` | Ролл-ап оплаченной суммы по месяцам, нарезанный по стране/городу/key-account. Фильтры по диапазону дат, валюте, KA. |
| `actionIndex2` | Альтернативная раскладка того же отчёта (хранится для пользователей, привыкших к старой сетке). |
| `actionDebtDetails` | Drill-down долга по подписке. |
| `actionDebtWithMonth` | Долг по возрасту по месяцам. |
| `actionCashless` | Срез только безналичных платежей (банковские переводы, карта). |
| `actionDetailsByDiler` | Drill-down по дилеру (заказы, платежи, подписки, долг). |
| `actionDebtByDiler` | Ролл-ап непогашенного долга по дилеру. |
| `actionDetailService` | Деталь платы за услугу (не-лицензионные типы платежей). |
| `actionAmountOfSubscribtionByMonth` | Headcount подписки × сумма по месяцам. (Да, "Subscribtion" — опечатка сохранена в URL.) |
| `actionAddComment` | Прикрепляет комментарий менеджера к строке (объяснение долга). |
| `actionReportByType` | Универсальный pivot по типу (фильтр с фронт-энда выбирает измерение). |

### `PivotController` (6 действий)

Кросс-измеренный pivot данных платежей. Сохраняет/загружает именованные раскладки на пользователя. Доступ: `operation.report.pivot`.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит представление `indexUpdate` — Vue-оболочку pivot. |
| `actionFilter` | Возвращает связку dropdown (countrysales, страны, города, валюты). |
| `actionGetData` | Агрегирует строки платежей по выбранному набору измерений. |
| `actionList` | Перечисляет сохранённые раскладки pivot пользователя. |
| `actionSave` | Сохраняет тройку `(name, filters, layout)`. |
| `actionDelete` | Удаляет сохранённую раскладку. |

### `ActiveCustomersController` (7 действий)

Headcount активных подписок. KPI, который оптимизирует команда SaaS/CS. Доступ: `operation.report.active.customers` для главного представления, `operation.report.clients.by.packages` для представления по тарифу.

| Действие | Назначение |
|---|---|
| `actionIndex` | Главная страница — счёт активных клиентов по стране + фильтр валюты. |
| `actionDetail` | Drill-down до уровня дилера (фильтруемый по типу лицензии — `Package::getSubscripTypes("all")`). |
| `actionTariff` | Представление "клиенты по пакету" (отдельный ключ доступа). |
| `actionGetData` | Ролл-ап фид для `index`. |
| `actionGetDetail` | Детальный фид для `detail`. |
| `actionGetTariff` | Фид по тарифу для `tariff`. |
| `actionGetReport` | Комбинированный отчёт — экспортирует счёт активных клиентов по `(country, tariff, month)`. |

### `KeyAccountController` (5 действий)

Производительность KA-менеджера. Показывает книгу дилеров каждого KA + разбивку по дистрибьюторам под ним. Доступ: `operation.report.key_account`.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит `indexUpdate` — оболочку лидерборда KA. |
| `actionFilter` | Возвращает список менеджеров (`User WHERE ROLE = 9 AND ACTIVE = 1`). |
| `actionGetData` | Итоги уровня KA — оплачено, подписчики, дельта churn. |
| `actionGetDataOfDisrtibutor` | (sic) Разбивка по дистрибьютору для выбранного KA. |
| `actionGetDataOfDealer` | Drill-down по дилеру внутри дистрибьютора. |

Сибилинг: `KeyAccountReriodController` (sic — опечатка сохранена в имени класса) отчитывается о тех же KPI за окно `(fromDate, toDate)` вместо "на текущий момент".

### `ChurnController` (5 действий)

Сравниватель churn месяц-к-месяцу. Для выбранного месяца перечисляет дилеров, которые платили в `prev_month`, но не в `this_month` (или выбранный тип подписки — agent / supervisor / driver / kpi). Доступ: `operation.report.churn.index`.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит таблицу churn — дилеры + счёты + причины. |
| `actionDetail` | Drill по дилеру в churn (какие подписки отвалились). |
| `actionGetData` | JSON-фид для таблицы. |
| `actionAddComment` | Прикрепить заметку менеджера к строке churn. |
| `actionGetComment` | Читать существующие комментарии. |

SQL по умолчанию соединяет `d0_payment`, `d0_subscription`, `d0_package`, `d0_diler`, отфильтровано по `pay.TYPE = 10 AND pay.IS_DELETED = 0 AND dil.IS_DEMO = 0 AND pay.AMOUNT <> 0`.

## Другие контроллеры (однострочники)

- **`PlanSalesController`** (4) — plan-vs-fact для роли продавца. Фильтры по городу, конкуренту, продавцу. Имеет drill-down (`actionGetDetail`).
- **`CatchersController`** (3) — отчёт "дилеры на грани просрочки". `actionSetFirstSubDate` обновляет `d0_diler.FIRST_SUB_DATE`, когда отвалившийся дилер возвращается.
- **`KeyAccountReriodController`** (2) — та же модель, что и `KeyAccount`, но за окно месяцев `(from_date, to_date)`.
- **`RegionController`** (3) — городской ролл-ап выручки. `actionGetData` постраничный; `actionGetDetail` drill по городу.
- **`RevenueController`** (2) — дневной дашборд выручки для среза по стране. Использует ключ доступа `operation.chart.table` (легаси).
- **`DilerReportController`** (3) — месячное резюме по дилеру. `actionRun` триггерит фоновое перестроение underlying-материализованной таблицы.
- **`ClientReportController`** (2) — ролл-ап подписок по клиенту с ключом месяц.
- **`PollReportController`** (3) — результаты внутреннего опроса. Жёстко прописанный allowlist ролей (3, 4, 5, 7, 9).
- **`FeedbackController`** (4) — лог фидбека дилеров. Использует `ajaxCrudBehavior`. `actionReturnAjaxForm` — форма inline-редактирования.
- **`TgBotController`** (2) — статистика выручки Telegram-бота. `actionRun` пересчитывает `BotStatistic` за выбранный месяц.
- **`PLController`** (1) — оболочка страницы P&L. Чистый рендер — данные грузятся клиент-сайд из tableau-стиль листа. Только role 3.
- **`QuestController`** (1 суб-действие) — класс действия `tactical-up-sell`, возвращает список upsell-предложений для залогиненного KA.
- **`StatisticController`** (1 суб-действие) — класс действия `potential-churn`. Читает из предварительно вычисленной материализованной таблицы.
- **`ViewController`** (2) — лендинги для двух `actions()`-мапленных контроллеров выше (`actionTacticalUpSell`, `actionStatistic`).

## Точки взаимодействия с другими модулями

| Читает из | Используется |
|---|---|
| `operation` (`d0_payment`, `d0_subscription`, `d0_package`) | Каждый отчёт читает эти таблицы. См. [модуль operation](/docs/sd-billing/modules/operation). |
| `directory` (`d0_diler`, `d0_distributor`, `d0_dealer_key_account`) | Маппинг KA и мастер дилеров. |
| `setting` (`d0_country`, `d0_city`, `d0_currency`) | Dropdowns фильтров. См. [модуль setting](/docs/sd-billing/modules/setting). |
| модули `partner` / `bonus` | KPI производительности KA включает бонусные начисления из `d0_kpi`. |
| `operation/Blacklist` | `CatchersController` поставляет дилеров в поток добавления в blacklist. |

Этот модуль **не пишет** ни в одну дилерскую/журнальную таблицу — только в свои собственные таблицы конфигурации `d0_report_*` (сохранённые pivot'ы, комментарии) и в `d0_diler.FIRST_SUB_DATE` (обновление одной колонки из `Catchers`).

## Подводные камни

- **Ключи доступа используют `operation.report.*`, не `report.*`.** Исторический недочёт от того, как этот модуль был вложен в `operation`. Добавление нового действия под свежим ключом `report.*` тихо вернёт 403, потому что нет RBAC-строки, указывающей на него.
- **`actionAmountOfSubscribtionByMonth` — опечатка.** URL подключён с орфографической ошибкой. Front-end ссылки должны точно совпадать.
- **`Reriod` — опечатка, не "period".** `KeyAccountReriodController` — это написание в классе контроллера и URL — не переименовывайте без миграции строк управления доступом.
- **`PollReportController` использует старостильный `accessRules()`.** Он обходит `Access::check` и доверяет списку ID ролей Yii (3, 4, 5, 7, 9). Добавление новой роли требует обновления массива вручную.
- **Нет кеширования.** Каждая загрузка страницы повторно запускает SQL. Самые большие отчёты (`ActiveCustomers` по тарифу, `Pivot`) могут занимать 5-10 секунд на загруженной HQ-БД. Настраивайте индексы, не контроллер.
- **`actionRun` в `DilerReportController` и `TgBotController` дорогой.** Они перестраивают материализованные сводные таблицы. Не экспонируйте их на публичных маршрутах; гейтьте за админом и запускайте из оператор-консоли.
- **`QuestController` и `StatisticController` имеют только одно действие каждый.** Они живут в своих собственных контроллерах (вместо того чтобы быть на `ReportController`), потому что они стоят за полноэкранными Vue-приложениями со своим JS-бандлом. Не сливайте их.
- **`PLController` — оболочка только для рендера.** Все данные грузятся клиент-сайд. Если страница пустая, смотрите в network-таб браузера — это JS fetch, не server-side проблема.
- **`CatchersController` мутирует `d0_diler`.** `actionSetFirstSubDate` — единственная запись в модуле — обновляет одну колонку в строке дилера. Другие записи (сохранённый pivot, комментарии) попадают в `d0_report_*`.

## См. также

- [модуль operation](/docs/sd-billing/modules/operation) — источник каждой строки оплаченной суммы, о которой отчитывается этот модуль
- [модуль setting](/docs/sd-billing/modules/setting) — справочные данные страны/валюты
- [subscription-flow](/docs/sd-billing/subscription-flow) — жизненный цикл, наблюдаемый этими отчётами
- [balance-and-money-math](/docs/sd-billing/balance-and-money-math) — как нормализуются суммы
- [dashboard](/docs/sd-billing/dashboard) — высокоуровневый дашборд, построенный поверх этих отчётов
- [модуль `report` sd-main](/docs/modules/report) — отчёты для дилеров на тенанта (другой scope)
- [модуль `report` sd-cs](/docs/sd-cs/modules/report) — кросс-дилер ops-отчёты в HQ
