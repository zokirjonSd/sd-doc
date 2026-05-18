---
title: Жизненный цикл аудита (ADT)
sidebar_position: 14
audience: All
summary: У отправки аудита нет явной колонки STATUS. Её состояние закодировано в трёх строках — Visit.AUDIT (флаг), AdtAuditResult (существование) и AdtAuditResultData (качество заполнения по продукту). Путь «утверждения» — это редактирование AdtAuditResultData супервайзером через /adt/visit/updateAudit.
topics: [concept, audit, mobile, supervisor]
---

# Жизненный цикл аудита (ADT)

> **Кратко** — В отличие от Order, Trip и PaymentTransfer, у отправки ADT (ритейл-аудита) **нет** колонки `STATUS`. Её жизненный цикл неявный: аудит проходит *запланирован* → *отправлен* → *отредактирован* через *наличие и содержимое* строк `Visit`, `AdtAuditResult` и `AdtAuditResultData`. «Утверждение» супервайзером реализуется через редактирование данных аудита через `/adt/visit/updateAudit` — кнопок approve/reject нет. Не ожидайте колонку состояния; читайте строки.

## Что это

Модуль Аудит — внутренне называемый **ADT** (Audit / Аудит) — фиксирует структурированную оценку торговой точки агентом или аудитором во время визита. По каждому плановому шаблону аудита (`AdtAudit`) полевой сотрудник заполняет:

- На каждый продукт **фейсинг** (количество на полке) — `AdtAuditResultData.FACE`
- На каждый продукт **цену** — `AdtAuditResultData.PRICE`
- На каждый продукт **продано с прошлого визита** — `AdtAuditResultData.SOLD`
- На каждый продукт **склад** (запасы в подсобке) — `AdtAuditResultData.STORE`
- На каждый продукт **флаги доступен / нет в наличии** — `AdtAuditResultData.AVAILABLE`, `OUT_OF_STOCK`

Плюс опциональные фотографии, опросы (`AdtPollResult`), заметки (`AdtNoteResult`) и комментарии (`AdtCommentResult`) — каждый в своей таблице.

Отправка аудита **привязана к строке Visit**: `AdtAuditResult.VISIT_ID` не null. Один визит может нести несколько строк `AdtAuditResult` (по одной на каждый шаблон, выполненный агентом).

## Почему «нет колонки STATUS»

Состояние аудита считывается из трёх параллельных сигналов:

| Сигнал | Подразумеваемое «состояние» |
|---|---|
| Строка `Visit` существует, `AUDIT = 0` | **запланировано, ещё не выполнено** |
| `Visit.AUDIT = 1`, нет строки `AdtAuditResult` | несогласованно — не должно случаться (баг планировщика) |
| `Visit.AUDIT = 1`, строка `AdtAuditResult` есть, все `AdtAuditResultData.FACE/PRICE/SOLD/STORE` null и `AVAILABLE = 0` | **отправлено, помечено как недоступно** (агент зафиксировал «продукта нет») |
| `Visit.AUDIT = 1`, данные заполнены, `UPDATE_BY` пусто | **отправлено, ждёт проверки супервайзером** |
| `Visit.AUDIT = 1`, `AdtAuditResultData.UPDATE_BY` установлено | **отредактировано / скорректировано супервайзером** (де-факто «утверждено с правками») |
| `Visit.REJECT = 1`, нет строки `AdtAuditResult` | **отклонено** — агент посетил, но аудит не сделал |

Эта модель хрупкая, но это фактическая модель. Любой, кто позже добавит явный `STATUS`, должен мигрировать против этих сигналов.

## Две версии: v1 ритейл-аудит против v2 (AdtAudit fullReport)

Кодовая база содержит **две параллельные реализации** ритейл-аудита:

- **v1** — `modules/adt/views/retail/*`, `modules/adt/controllers/RetailController.php`. Более старый путь со статичным шаблоном.
- **v2** — `modules/adt/views/adtAudit/*`, `modules/adt/controllers/AdtAuditController.php`. Более новый путь с конструктором шаблонов, использующий конфигурационные таблицы `AdtAudit`, `AdtAuditProducts`, `AdtAuditUsers`.

`AdtReports::getItems()` показывает оба пункта меню («Ритейл аудит» и «Ритейл аудит 2»). Они пишут в *одни и те же* таблицы `AdtAuditResult` / `AdtAuditResultData`, но связывают шаблон по-разному. Описанный ниже жизненный цикл применяется к обоим — разница только в конфигурационной строке, которая определяет, *какие* продукты и *какие* проверки (`FACE_CHECK`, `PRICE_CHECK`, `SOLD_CHECK`, `STORE_CHECK`) являются обязательными.

## Диаграмма состояний

```mermaid
stateDiagram-v2
    [*] --> planned : VisitingAud cron\nили маршрут агента содержит аудит
    planned --> submitted : api3/AuditorController\nactionAuditResult
    planned --> rejected : actionCommentResult / actionNoteResult\nс POLL=0 AND AUDIT=0
    submitted --> edited : POST /adt/visit/updateAudit\n(супервайзер редактирует AdtAuditResultData)
    submitted --> [*]
    edited --> edited : дальнейшие правки супервайзера
    edited --> [*]
    rejected --> submitted : поздняя нагрузка аудита приходит\n(REJECT очищен, AUDIT=1)
    rejected --> [*]
```

## Переходы

| Из | → В | Триггер | Актор | Побочные эффекты |
|---|---|---|---|---|
| *(нет)* | **planned** | `CronVisitController` (планировщик) или строка `VisitingAud`, соответствующая сегодняшнему дню недели (роль 11, аудитор) | Система | Создаётся строка `Visit` с `PLANED = 1`, `AUDIT = 0`, `STORE_CHECK = 0`. Визиты с ролью аудитора используют `ROLE = 11`; визиты с ролью торгового агента используют `ROLE = 4`. |
| **planned** | **submitted** | `api3/AuditorController::actionAuditResult` (основной эндпоинт отправки аудита) | Агент / Аудитор (мобильный) | Для каждого отправленного аудита: `Visit.AUDIT = 1`, `Visit.STORE_CHECK = 1`, `Visit.REJECT = 0` (принудительно очищается). Новая строка `AdtAuditResult` с `TOKEN, AUDIT_ID, CLIENT_ID, VISIT_ID, POSITION_ID, USER_ID`. Для каждого продукта в шаблоне аудита пишется строка `AdtAuditResultData` — либо с предоставленными `price/face/sold/store/available` (когда продукт на полке), либо с `AVAILABLE = 0, OUT_OF_STOCK = 0/1` (когда отсутствует). Дедуплицируется по `TOKEN + AUDIT_ID + CLIENT_ID + DATE(DATE)`: повторная отправка с тем же токеном — это no-op. Также срабатывает `TelegramReport::firstVisitSvr`, если это первый визит аудитора за день. |
| **planned** | **rejected** | `api3/AuditorController::actionCommentResult` или `actionNoteResult`, вызванный на визите, где и `POLL = 0`, и `AUDIT = 0` | Аудитор / Агент | `Visit.REJECT = 1`. Аудитор записал комментарий или заметку, но не заполнил аудит. `AdtAuditResult` не создаётся. |
| **submitted** | **edited** | `POST /adt/visit/updateAudit` из web-представления детали аудита | Супервайзер / Менеджер / Админ (web RBAC на `audit.visit.updateAudit`) | Для каждого изменённого продукта `AdtAuditResultData.FACE/PRICE/SOLD/STORE` перезаписывается значениями супервайзера **ИЛИ** очищается и устанавливается `OUT_OF_STOCK`, в зависимости от переключателя `available` в payload. На каждой изменённой строке проставляется `UPDATE_BY`. Никакого перехода на родительском `AdtAuditResult` — изменяются только данные по продуктам. Флаг «утверждено» не пишется — *факт правки* сам по себе является журналом. |
| **submitted** | **resubmitted** | Дублирующий `actionAuditResult` с **тем же** `TOKEN + AUDIT_ID + CLIENT_ID + DATE` | Агент / Аудитор | No-op (ранний выход `continue` в цикле). Мобильные ретраи идемпотентны. |
| **submitted** | **resubmitted-different-token** | `actionAuditResult` с **другим** `TOKEN`, но тем же `CLIENT_ID + DATE` | Агент / Аудитор | Создаётся **вторая** строка `AdtAuditResult` — обе сосуществуют. Отчёты должны дедуплицировать по token. |
| **rejected** | **submitted** | Поздняя нагрузка `actionAuditResult` приходит на ранее отклонённый визит | Аудитор | `Visit.REJECT` перезаписывается на `0`, и `AUDIT = 1` устанавливается; создаётся `AdtAuditResult`. Отклонение тихо стирается. |
| **edited** | **edited** | Повторные вызовы `/adt/visit/updateAudit` | Супервайзер | Каждый вызов может перезаписать значения снова; `UPDATE_BY` обновляется. На `AdtAuditResultData` нет таблицы истории правок. |
| **submitted / edited** | *(любое)* | — | — | **Ни один путь кода не удаляет `AdtAuditResult`** в нормальных потоках. Жёсткое удаление — только админ через прямой доступ к БД. |

> **Кнопка Approve / reject UI: где она?** Её нет. Шаг «проверка супервайзером» — это не переключение статуса, а сам акт *редактирования* данных. Если супервайзер ничего не меняет, аудит неявно считается корректным; если меняет значения — правка является единственной отметкой.

## Где используется

| Потребитель | Читает | Зачем |
|---|---|---|
| `modules/adt/controllers/VisitController` (`actionDetail`, `actionView`, `actionUpdateAudit`) | `Visit.AUDIT`, `AdtAuditResult`, `AdtAuditResultData` | Страница детали супервайзера — также единственная поверхность для перехода в `edited`. |
| `modules/adt/controllers/RetailController` (v1) | Строки `AdtAuditResultData`, связанные шаблоном аудита | Классический отчёт ритейл-аудита. |
| `modules/adt/controllers/AdtAuditController` (v2) | Те же данные плюс конфигурация `AdtAuditUsers`/`AdtAuditProducts` | Новый отчёт ритейл-аудита («fullReport»). |
| `modules/adt/controllers/StoreCheckController`, `PriceController`, `MonthlyController`, `MixReportController` | Строки `AdtAuditResultData` | Специализированные срезы (только цена, только запас и т.д.). |
| `modules/adt/controllers/DashboardController` | `Visit.AUDIT`, `Visit.PHOTO`, `Visit.GPS_STATUS` | Ежедневная доска комплаенса супервайзера. |
| `models/Visit.php` (`dashboard`) | `Visit.AUDIT` | KPI-счётчик выполненных аудитов плана. |
| `api3/AuditorController` | Чтение + запись всего выше | Мобильная синхронизация аудитора. |

## Краевые случаи и подводные камни

- **Нет кнопки approve / reject.** Кто ищет workflow утверждения — будет искать впустую. Инструмент супервайзера — это форма редактирования, которая также является самым близким к «утверждению».
- **Правки разрушительные.** `AdtAuditResultData` перезаписывает на месте; оригинальные значения агента не сохраняются. Теневой таблицы истории нет. QA-процессы, которым нужно сравнить значения агента и супервайзера, должны экспортировать до правки.
- **`UPDATE_BY` — единственный маркер проверки.** Отчёты, которые пытаются посчитать «сколько аудитов было проверено», должны проверять `AdtAuditResultData.UPDATE_BY IS NOT NULL` — флага `reviewed` на уровне аудита нет.
- **Отклонённый аудит может тихо стать не-отклонённым.** Если агент пересинхронизируется после отметки reject, `REJECT = 1` очищается на визите. Расследования «аудит был отклонён, а потом исчез» обычно ведут сюда.
- **Две строки `AdtAuditResult` могут сосуществовать для одного client+date.** Мобильный токен дедуплицирует; разные токены — нет. Отчёты, агрегирующие по (CLIENT, DATE) без джойна `TOKEN`, удваивают подсчёт.
- **`AdtAuditResultData` для отсутствующих продуктов *тоже пишется*.** Когда продукта нет на полке, всё равно создаётся строка `AVAILABLE = 0` — отсутствие записывается, а не подразумевается. Джойны должны `WHERE AVAILABLE = 1`, чтобы считать только присутствующие продукты.
- **v1 и v2 используют одни и те же таблицы.** И `retail` (v1), и `adtAudit/fullReport` (v2) пишут/читают `AdtAuditResult`. Дилер, переключивший видимость меню с v1 на v2, видит те же данные — миграция не нужна.
- **Нет защиты по закрытию периода.** В отличие от Orders, строки аудита *не* блокируются [закрытием периода](./period-close.md). Поздняя нагрузка аудита для закрытого месяца всё равно запишется.

## См. также

- [Жизненный цикл визита](./visit-lifecycle.md) — родительская машина состояний; `Visit.AUDIT` — это вышестоящий флаг.
- [Визит (vs check-in)](./visit.md) — справочник по схеме.
- [Модуль аудита (ADT)](../modules/audit-adt) — документация на уровне модуля.
- [Аудит визита — QA-процесс](../quality/audit/visit-audit) — операторский QA-гид.
- Код: `protected/models/AdtAudit.php`, `protected/models/AdtAuditResult.php`, `protected/models/AdtAuditResultData.php`, `protected/models/AdtReports.php`, `protected/modules/api3/controllers/AuditorController.php`, `protected/modules/adt/controllers/VisitController.php`, `protected/modules/adt/controllers/AdtAuditController.php`, `protected/modules/adt/controllers/RetailController.php`.
