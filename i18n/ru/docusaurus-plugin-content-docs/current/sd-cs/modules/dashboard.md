---
sidebar_position: 5
title: модуль dashboard
audience: HQ ops, country managers, analysts onboarding to sd-cs
summary: HQ дневной дашборд — агрегирует сегодняшние продажи / визиты / охват по каждому видимому филиалу дилера на одном экране.
topics: [sd-cs, dashboard, daily, kpi, multi-tenant]
---

# sd-cs · модуль `dashboard`

HQ дневной дашборд. Один экран, по умолчанию «сегодня», с KPI по
продажам / визитам / охвату, агрегированными по каждому филиалу,
который имеет право видеть залогиненный пользователь.

> Не путать с дашбордом sd-main. У sd-main есть дашборд на одного
> дилера, ограниченный одной БД тенанта. **Дашборд sd-cs — HQ-уровня**:
> он итерируется по `BaseModel::getOwnModels()` (видимые пользователю
> филиалы) и агрегирует по ним, запуская один и тот же SQL против
> каждого набора таблиц `d0_fN_*`.

## Где он живёт

| | |
|---|---|
| URL | `/dashboard/daily` |
| Модуль | `protected/modules/dashboard/` |
| Контроллеры | `DailyController`, `SupervayzerController` |
| Соединение | `Yii::app()->dealer` (склад `b_demo`) |
| Ключи доступа | `dashboard.daily.*` в `cs_access_role` |

```
protected/modules/dashboard/
├── controllers/
│   ├── DailyController.php        — 317 LOC · 3 actions
│   └── SupervayzerController.php  —  11 LOC · 1 action (redirect)
└── views/
    └── daily/index.php            — render shell
```

## Ключевые виды

| Вид | Что показывает | Кто читает |
|------|---------------|--------------|
| Daily — Sales | Сумма / объём / блоки / AKB по филиалу, нарезано по категории продукта, категории клиента, группе продукта, подкатегории или бренду | Country manager, brand lead |
| Daily — Visits | Запланировано vs посещено, фото, отказ, GPS-подтверждено, запланировано-но-не-посещено, по филиалу | Field-sales lead, supervisor |
| Daily — Plan vs Sale | Продажи month-to-date vs план по филиалу | Country manager, KPI team |
| Daily — Working days | Всего vs отработанных дней в месяце, по филиалу | KPI team (знаменатель) |

URL supervayzer (`/dashboard/supervayzer`) сейчас делает 302-редирект
на `/dashboard/daily/` — это плейсхолдер для будущего варианта,
ограниченного супервизором.

## Контроллеры

| Контроллер | Действие | Метод | Назначение |
|------------|--------|--------|---------|
| `DailyController` | `actionIndex` | GET `/dashboard/daily` | Рендерит оболочку. Грузит выпадающие списки: валюты, категории продуктов, группы продуктов, бренды, категории клиентов, группы филиалов, подкатегории продуктов. |
| `DailyController` | `actionGetData` | GET `/dashboard/daily/getData` | Возвращает дневные `sale[]`, `visit[]`, `working[]` по филиалу. Whitelist `by` (0=cat, 1=client cat, 2=group, 4=subcat, иначе brand) управляет GROUP BY. |
| `DailyController` | `actionGetDataSale` | GET `/dashboard/daily/getDataSale` | Возвращает `sold[]` month-to-date по филиалу против `plans[]` из `Plan` (по дате начала месяца). Используется тайлом plan-vs-sale. |
| `SupervayzerController` | `actionIndex` | GET `/dashboard/supervayzer` | Редирект на `/dashboard/daily/`. |

`DailyController::$allowedActions = ['getData', 'getDataSale']`.
Оболочка `actionIndex` — за page-access-gate; два JSON-эндпойнта
обходят page-level проверку и доступны любому залогиненному пользователю
с ключом доступа модуля dashboard.

## Поток данных

```mermaid
sequenceDiagram
  autonumber
  participant U as HQ user
  participant W as sd-cs /dashboard/daily
  participant CS as cs3_demo
  participant BD as b_demo (per-filial)

  U->>W: GET /dashboard/daily
  W->>CS: cs_user_filial, cs_user_product, dropdown tables
  W-->>U: render shell + filters

  U->>W: pick date, by, group_id, brand_id
  W->>W: GET /dashboard/daily/getData
  W->>CS: BaseModel::getOwnFilials()
  W->>BD: d0_filial WHERE active='Y'
  loop for each visible filial fN
    W->>BD: SUM/COUNT FROM d0_fN_order JOIN d0_fN_order_detail<br/>JOIN d0_product, d0_fN_client
    W->>BD: SUM FROM d0_fN_visit JOIN d0_fN_agent, d0_fN_client
    W->>BD: working days from d0_fN_working_days
  end
  W-->>U: JSON { sale, visit, working } keyed by filial.id

  U->>W: GET /dashboard/daily/getDataSale
  W->>CS: cs_plan + cs_plan_category (month-start matched plan)
  loop for each visible filial fN
    W->>BD: SUM(SUMMA|VOLUME|COUNT) FROM d0_fN_order_detail<br/>JOIN d0_fN_order, d0_product · month-to-date
  end
  W-->>U: JSON { sold, plans, type }
```

«Подмена дилера» — это `setFilial($filial->prefix)`. Один класс модели
`Order` / `OrderDetail` / `Client` / `Agent` / `Visit` / `WorkingDays`
адресует N тенантов, по одному за раз, переписывая токен таблицы из
`{{order}}` в `{{f3_order}}` перед каждым запросом. См.
[архитектура](../architecture.md#setfilial-table-rewrite) для механизма.

## Sales SQL — что есть каждый KPI

Внутри `actionGetData` цикл продаж считает по филиалу:

| Поле | Формула |
|-------|---------|
| `count` | `SUM(detail.COUNT)` — или `SUM(detail.COUNT / product.PACK_QUANTITY)`, когда `on_block=1` |
| `SUMMA` | `SUM(detail.SUMMA)` — итоги строк в `order.CURRENCY` |
| `VOLUME` | `SUM(detail.VOLUME)` — физический объём |
| `block` | `SUM(detail.COUNT / product.PACK_QUANTITY)` |
| `akb` | `COUNT(DISTINCT client.CLIENT_ID)` — клиенты, заказавшие сегодня |

Цепочка фильтров (`addNotInCondition`, `compare`):

- `order.DATE BETWEEN :date 00:00:00 AND :date 23:59:59`
- `order.STATUS NOT IN (4, 5)` — исключить отменённые / отвергнутые
- опциональные `product.PRODUCT_GROUP_ID`, `product.BRAND`,
  `cat.ACTIVE='Y'`
- `product.PRODUCT_ID NOT IN UserProduct::findByUser(userId, 3)` —
  пер-пользовательский blacklist продуктов

## Visit SQL — что есть каждый KPI

| Поле | Формула |
|-------|---------|
| `planned` | `SUM(t.PLANED)` |
| `visited` | `SUM(t.VISITED)` |
| `akb` | `SUM(t.ORDER)` — визиты, породившие заказ |
| `reject` | `SUM(t.REJECT)` |
| `photo` | `SUM(t.PHOTO)` |
| `not_planned` | посещено без плана |
| `plan_visit`, `plan_order`, `plan_photo` | количество plan-slot'ов, где агент действительно посетил / заказал / сфотографировал |
| `no_plan_visit / order / photo` | эквиваленты для неплановых слотов |
| `plan_gps`, `no_plan_gps` | визиты с `t.GPS_STATUS = 10` (GPS-подтверждено) |
| `not_visited` | запланировано, но `t.VISITED = 0` |

Джойны: `INNER JOIN d0_fN_agent ON agent.AGENT_ID = t.AGENT_ID AND
agent.ACTIVE='Y'` и `INNER JOIN d0_fN_client ON ... AND
client.ACTIVE='Y'`. Фильтр `t.ROLE = 4` (sales agent).

## Точки соприкосновения с другими модулями

| Читает | Из | Зачем |
|-------|------|-----|
| `cs_user_filial` | `cs3_demo` | scope филиалов |
| `cs_user_product` | `cs3_demo` | пер-пользовательский blacklist продуктов (через `UserProduct::findByUser(uid, 3)`) |
| `cs_filial_group` | `cs3_demo` | опциональный dropdown-фильтр «группа филиалов» |
| `cs_plan`, `cs_plan_category` | `cs3_demo` | таргет plan-vs-sale |
| `d0_filial` | `b_demo` | реестр тенантов |
| `d0_product`, `d0_product_category`, `d0_product_group`, `d0_product_subcategory`, `d0_adt_brand`, `d0_client_category`, `d0_currency` | `b_demo` | глобальные для дилера измерения |
| `d0_fN_order`, `d0_fN_order_detail` | `b_demo` per filial | цифры по продажам |
| `d0_fN_client`, `d0_fN_agent`, `d0_fN_visit` | `b_demo` per filial | цифры по визитам |
| `d0_fN_working_days` | `b_demo` per filial | знаменатель для «среднего на рабочий день» |

## Подводные камни

- **`actionGetData` глотает падения по филиалу.** SQL обёрнут в
  `try / catch (\Throwable $th) { H::p($filial); }` — если таблицы
  одного филиала рассинхронизированы (schema drift после деплоя), этот
  филиал дампится через `H::p`, и остальной ответ продолжается. Если
  дашборд показывает меньше филиалов, чем ожидалось — проверьте тело
  ответа и web log на дампы `H::p`.
- **Whitelist `by` неявный.** `0`, `1`, `2`, `4` мапятся на фиксированные
  измерения; **любое другое значение** (включая `3`, undefined или
  мусорную строку) тихо проваливается в brand. Новые пользователи,
  печатающие `by=brand`, увидят правильный результат случайно;
  печатающие `by=cat` получат brand, не категорию.
- **`actionGetDataSale` полагается на то, что `cs_plan.date` —
  начало месяца.** Запрос — `findAllByAttributes(['date' => $startDate])`,
  где `$startDate = date('Y-m-01', ...)`. Планы, сохранённые с серединой
  месяца, не совпадут.
- **`type_id` для plan-vs-sale устанавливается внутри цикла.** Переменная
  `$type_id` перезаписывается на каждой строке плана, так что когда
  несколько планов за тот же месяц используют разные единицы (`SUMMA`,
  `VOLUME`, `COUNT`), выигрывает только последний. Авторинг планов
  должен использовать одну единицу на месяц на филиал.
- **Валюта не конвертируется.** Массив `sale[filial.id]` несёт одну строку
  на пару `(category, currency)`. Если филиал продаёт в двух валютах
  за один день — получите две строки для этой категории; UI отвечает
  за суммирование или разделение.
- **`SupervayzerController` — стаб.** Только редиректит. Не привязывайте
  внешние инструменты к `/dashboard/supervayzer`, ожидая другой payload.

## Смотрите также

- [архитектура sd-cs](../architecture.md) — двухбазовая модель и
  механизм переписывания таблиц `setFilial()`.
- [Подключение нескольких БД](../multi-db.md) — историческое
  представление о модели соединения между дилерами.
- [модуль `pivot`](./pivot.md) — более тяжёлые slice-and-dice отчёты,
  построенные на том же цикле по филиалам.
- [Workflow · report-sale](../workflows/report-sale.md) — отчёт продаж
  на один экран, использующий тот же цикл по филиалам с более широким
  диапазоном дат.
- [Workflow · pivot-akb](../workflows/pivot-akb.md) — клиентский
  пивот UI, построенный на стримящем JSON по филиалам.
