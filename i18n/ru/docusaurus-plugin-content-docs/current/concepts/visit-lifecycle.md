---
title: Жизненный цикл визита (GPS машина состояний)
sidebar_position: 12
audience: All
summary: Строка Visit проходит через planned → visited / not-visited / rejected. GPS_STATUS — отдельная ось (10 = пин рядом с торговой точкой, 5 = пин далеко, 0–4 = проблема на устройстве), которая решает, засчитывается ли визит для KPI.
topics: [concept, mobile, audit, kpi]
---

# Жизненный цикл визита

> **Кратко** — **Визит** создаётся либо планировщиком (`PLANED = 1`), либо тем, что агент пришёл вне плана (`PLANED = 0`). Затем агент совершает какое-то действие (заказ / аудит / опрос / платёж / store-check / отказ). Это действие проставляет `VISITED = 1` и соответствующий флаг исхода, плюс вычисляет `GPS_STATUS` из расстояния между пином агента и пином клиента. KPI джойнит **и** на `VISITED = 1`, *и* на `GPS_STATUS = 10`, чтобы засчитать визит как доверенный.

## Что это

Жизненный цикл визита имеет **две независимые оси**, которые код обрабатывает отдельно:

1. **Ось активности** — `PLANED`, `VISITED`, `REJECT`, плюс флаги исходов `ORDER / AUDIT / POLL / PHOTO / STORE_CHECK / PAYMENT / DELIVERY / ORDER_REPLACE / ORDER_DEFECT`. Они отслеживают, *что произошло* во время звонка.
2. **Ось GPS-доверия** — `GPS_STATUS`. Она отслеживает, *был ли агент действительно в торговой точке*, когда было залогировано первое действие визита.

Обе движутся вперёд, когда мобильное приложение постит payload'ы. Обе пишутся горсткой API-действий и cron-задачей; ничто другое в sd-main их не переключает.

См. также: [Визит (vs check-in)](./visit.md) для интро на уровне схемы.

## Значения GPS_STATUS (строка Visit — не строка Gps)

| Значение | Значение | Когда пишется |
|---|---|---|
| `0` | unset / default | Новая строка до первого действия. |
| `1` | координаты клиента отсутствуют | `client_latitude` или `client_longitude` был null в payload API. |
| `2` | координаты агента отсутствуют | У строки визита ещё не было `LON`/`LAT` (устройство не предоставило пин). |
| `5` | **не посещено** — пин слишком далеко от точки | `distance(client, visit) > Visit::MIN_GPS_DISTANCE` (100 метров). |
| `10` | **посещено** — пин рядом с точкой | `distance(client, visit) ≤ 100 м`. |

Константа `MIN_GPS_DISTANCE` находится в `Visit.php` (строка 38) и **не** настраивается дилером. Per-агент override приходит из конфига приложения агента (`radius_visit`) через `GpsService::isRequiredRadiusVisit`, который может понизить `VISITED` визита до `0`, даже если distance-gate прошёл.

> **Заметка о строках Gps.** Отдельная таблица `Gps` тоже имеет колонку `GPS_STATUS` с совершенно другим набором значений — `0 off / 1 on / 2 denied / 3 bad_network / 4 unknown/cancelled / 5 not_accurate` — produced by `CreateGpsAction::getGpsStatus()`. Это *device-side* GPS-состояние, не визит-доверие выше. Не путайте их при чтении отчётов.

## Диаграмма состояний

```mermaid
stateDiagram-v2
    [*] --> planned : CronVisitController\nночной планировщик
    [*] --> unplanned : return_model\nпри первом действии агента
    planned --> visited : мобильное действие\n(заказ/аудит/опрос/фото/платёж)
    unplanned --> visited : те же действия
    planned --> not_visited : день заканчивается без действия
    visited --> not_visited : VISITED=0 понижение\n(склад/дефект/перефото/радиус)
    visited --> rejected : RejectController / order-cancel\n(POLL=0 AND AUDIT=0)
    not_visited --> visited : позже приходит действие
    visited --> [*]
    not_visited --> [*]
    rejected --> [*]
```

`planned` и `unplanned` на самом деле не отдельные значения состояния — это просто `PLANED = 1` vs `PLANED = 0`. Под ними жизненный цикл — это `VISITED + REJECT + GPS_STATUS`.

## Переходы

| Из | → В | Триггер | Актор | Побочные эффекты |
|---|---|---|---|---|
| *(нет)* | **planned (`PLANED=1`)** | `api/CronVisitController` ночью | Система (cron) | Новая строка Visit на агент × запланированный клиент × день, джойн `Visiting` (план маршрута) и день недели. `VISITED = 0`, `GPS_STATUS = 0`. Визиты роли аудитора 11 генерируются так же из `VisitingAud`. |
| *(нет)* | **unplanned (`PLANED=0`)** | `Visit::return_model($agent, $client, $date)` при первом payload агента для торговой точки, которой не было в плане | Агент (через api3/api4 мобильный) | Новая строка Visit с `PLANED = 0`, `ROLE = 4`. Впоследствии, если cron планировщика видит существующую неплановую строку для теперь-планового клиента, он переключает `PLANED` на `1`. |
| **planned (`PLANED=0`)** | **planned (`PLANED=1`)** | `CronVisitController` повторно запускается в день, когда агент уже подал неплановый визит для клиента, теперь в плане | Система | `PLANED = 1` (`$model->PLANED = 1; $model->save()`). |
| любое | **visited (`VISITED=1`)** | `setVisited()` в `CreateOrderAction` / `CreateReplaceAction` / `CreateDefectAction` (api4); также `api3/AuditorController` при отправке audit/poll; также `api3/OrderController` при создании заказа | Агент | `VISITED = 1`; устанавливает соответствующий флаг исхода (`ORDER = 1`, `AUDIT = 1` и т.д.); проставляет `CHECK_IN_TIME` (раннее событие) и `CHECK_OUT_TIME` (позднее событие); пишет `LON`/`LAT` от устройства; вычисляет `DISTANCE` и `GPS_STATUS` по таблице выше. Идемпотентно — `setVisited` пересчитывает `DISTANCE`/`GPS_STATUS` только если `DISTANCE` всё ещё пуст. |
| **visited** | **not_visited (`VISITED=0`)** | `DefectController`, `StockController`, `FinansController`, `PhotoController` в api3 на определённых failure-путях; также `OrderController` на путях stock-rollback; также `CreateOrderAction`, когда `GpsService::isRequiredRadiusVisit` возвращает false | Агент / Система | `VISITED = 0` с сохранением флага исхода, который *был* установлен. По сути — мягкое отзыв. |
| **visited** | **rejected (`REJECT=1`)** | `api3/RejectController` (отказ от всего заказа), путь cancel в `api3/OrderController`, `AuditorController::actionCommentResult` / `actionNoteResult`, когда и `POLL = 0`, и `AUDIT = 0` | Агент / Аудитор | `REJECT = 1`. Визит всё ещё засчитывается как «агент был там», но не дал продуктивного результата. |
| **planned** | **GPS_STATUS=10** | Действие агента приходит, расстояние ≤ 100 м | Агент | Доверенный: визит засчитается для KPI и `plan_gps_visited`. |
| **planned** | **GPS_STATUS=5** | Действие агента приходит, расстояние > 100 м | Агент | Недоверенный: визит засчитается как `plan_gps_no_visited`. Супервайзер может override-нуть (см. ниже). |
| **planned** | **GPS_STATUS=1 или 2** | Координаты отсутствуют в payload | Агент (mobile-баг / нет фикса) | KPI засчитывает как `plan_gps_unknown`. |
| **unplanned (любой GPS)** | **planned, `PLANED=1`** | Супервайзерный поток `api3/AuditorController` (`$visit->PLANED = 0` — сторона супервайзера; админ/аудитор может пере-отметить) | Супервайзер / Аудитор | Путь override — переключает `PLANED`, чтобы ретроактивно включить вне-маршрутный звонок в знаменатель плана. |

## Где используется

| Потребитель | Читает | Зачем |
|---|---|---|
| `Visit::dashboard()` (модель) | `PLANED`, `VISITED`, `ORDER`, `PHOTO` | KPI / тайлы покрытия. |
| `adt/DashboardController` | `PLANED`, `GPS_STATUS`, `AUDIT`, `PHOTO`, `REJECT` | Ежедневная доска супервайзера. |
| `api3/AuditorController` (`actionVisitsDashboard`) | `GPS_STATUS = 10` / `5` / иначе | Вид супервайзера на per-agent качество визитов. |
| `models/TelegramReport.php` (`firstVisit`) | `CHECK_IN_TIME` | Пушит Telegram-сообщение на первой остановке дня агента. |
| `api/V2Controller` и экраны agent-detail `api/V4Controller` | `GPS_STATUS = 10` → флаг "gps_visit" | Мобильный рендеринг. |
| Модуль KPI | счёты, отфильтрованные по `VISITED = 1 AND GPS_STATUS = 10` | % выполнения визитов плана, OKB-with-GPS. |
| Отчёты АКБ / ОКБ | `VISITED = 1`, джойн к `{{order}}` | Вычисление [АКБ](./akb.md) шлюзуется через флаг `ORDER = 1` визита. |
| QA-процесс `quality/audit/visit-audit` | Все флаги | Путь верификации со стороны оператора. |

## Краевые случаи и подводные камни

- **`VISITED = 1` и `GPS_STATUS = 5` — легально.** Агент был на *какой-то* точке — просто не в пределах 100 м от той, что в `{{client}}`. Считайте их подозрительными, не недействительными; аудиторы их проверяют.
- **`CHECK_IN_TIME` и `CHECK_OUT_TIME` обновляются, не устанавливаются один раз.** `setVisited` расширяет скобку: раннее событие становится check-in, позднее — check-out. Поздний payload аудита может сдвинуть `CHECK_OUT_TIME` вперёд на часы.
- **Расстояние "липкое".** Как только `DISTANCE` непустое, никакое позднее действие не пересчитывает `GPS_STATUS`. Первое действие, давшее оба пина, решает вердикт доверия для всего визита.
- **Супервайзер может переключить `PLANED`, но не `GPS_STATUS`.** Нет пути в коде, позволяющего супервайзеру override-нуть `GPS_STATUS = 5` на `10`. Споры решаются корректировкой lat/lon клиента и ожиданием следующего визита.
- **`REJECT` — не настоящее терминальное состояние.** Пути кода, делающие `REJECT = 1`, могут получить последующие действия на той же строке, которые пере-проставят `VISITED = 1` и очистят `REJECT` (`CreateOrderAction::setVisited` ставит `REJECT = 0`). Порядок имеет значение.
- **Две колонки `GPS_STATUS`.** `Visit.GPS_STATUS` (вердикт доверия выше) vs `Gps.GPS_STATUS` (состояние устройства). Отчёты, джойнящие две таблицы, должны разрешить неоднозначность или они посчитают неправильно.
- **Distance gate — 100 м, хардкод.** Большие торговые точки (склады, торговые центры) routinely помечают false positive. Per-agent `radius_visit` может *сузить* шлюз через `isRequiredRadiusVisit`, но никогда не расширить.

## См. также

- [Визит (vs check-in)](./visit.md) — схема и справочник по колонкам построчно.
- [Жизненный цикл рейса](./trip-lifecycle.md) — машина состояний стороны доставки; визиты — это апстрим-эквивалент со стороны продаж.
- [Жизненный цикл аудита](./audit-lifecycle.md) — что делает отправка формы аудита внутри визита.
- [АКБ](./akb.md) — что считается «активным клиентом», зависит от `VISITED` и `ORDER`.
- [KPI](./kpi.md) — правила уровней бонусов читают эти флаги.
- Код: `protected/models/Visit.php`, `protected/modules/api/controllers/CronVisitController.php`, `protected/modules/api4/actions/agent/CreateOrderAction.php`, `protected/modules/api4/actions/RejectVisitAction.php`, `protected/modules/api4/actions/CreateGpsAction.php`, `protected/modules/api3/controllers/AuditorController.php`.
