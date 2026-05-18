---
title: Жизненный цикл платежа (sd-main)
sidebar_position: 13
audience: All
summary: В sd-main живут два различных жизненных цикла платежей — PaymentDeliver (платёж, собранный агентом, простой 3-state флаг CONFIRM) и PaymentTransfer (межфилиальный перевод кэша, полная машина из 5 состояний). Разные акторы, разные эффекты в учёте.
topics: [concept, finance, payment]
---

# Жизненный цикл платежа (sd-main)

> **Кратко** — sd-main запускает **две независимые машины состояний платежей**:
>
> 1. **PaymentDeliver** — что собрал полевой агент / экспедитор у клиента. `CONFIRM = 0 (pending) → 1 (accepted) → 2 (declined)`. Решает бухгалтер в офисе.
> 2. **PaymentTransfer** — кэш, движущийся между филиалами. `1 (NEW) → 2 (PENDING) → 3 (ACCEPTED) | 4 (REJECTED) | 5 (CANCELLED)`. Два филиала должны согласиться.
>
> Эта страница документирует оба. **Ни один из них не является биллинговой / online-payment подсистемой** — те живут в `modules/pay/*` (Click, Payme) и имеют свои состояния на стороне провайдера; они в конечном итоге материализуются как строки ClientTransaction, а не как Payment-что-то.

## PaymentDeliver — платёж, собранный агентом

### Определение

Строка `PaymentDeliver` создаётся, когда агент (фургонный продавец, экспедитор или пресейл-агент) собирает наличные или подтверждение перевода от клиента в торговой точке. Она лежит в `{{payment_deliver}}` и ждёт, пока офисный бухгалтер её *подтвердит* (превратит в реальную `ClientTransaction`) или *отклонит*.

Таблица: `{{payment_deliver}}`. Модель: `PaymentDeliver.php`.

Ключевые колонки: `ID, CLIENT_ID, ORDER_ID, SUMMA, CURRENCY, DATE, USER_ID, AGENT_ID, TRADE_ID, TERM, CONFIRM, COMMENT, CREATE_AT, UPDATE_AT`.

Для `CONFIRM` **нет enum-класса** — значения подразумеваются кодом:

| `CONFIRM` | Значение |
|---|---|
| `0` | pending — агент отправил, бухгалтер не действовал |
| `1` | accepted — бухгалтер одобрил, ClientTransaction записана |
| `2` | declined — бухгалтер отклонил |

### Диаграмма состояний

```mermaid
stateDiagram-v2
    [*] --> pending : агент отправляет\n(API v3/v4, или web-форма)
    pending --> accepted : actionConfirm\n(бухгалтер принимает)
    pending --> declined : actionDeletePaymentDeliver\n(бухгалтер отклоняет)
    declined --> pending : actionRevert\n(отменить отклонение)
    accepted --> [*]
    declined --> [*]
```

### Переходы

| Из | → В | Триггер | Актор | Побочные эффекты |
|---|---|---|---|---|
| *(нет)* | **pending (`CONFIRM=0`)** | Агент постит платёж с мобильного (api3 / api4) или web-форма new-payment | Агент / фургонный продавец / экспедитор / пресейлер (role 4 / TYPE_VANSEL / TYPE_SELLER / TYPE_EXPEDITOR) | Новая строка `PaymentDeliver`. Стампится `CREATE_AT`. Опциональная Telegram-нотификация клиенту (`PaymentDeliver::notifyClient` в `afterSave`). Пока нет `ClientTransaction` — деньги *заявлены*, но не *проведены*. |
| **pending** | **accepted (`CONFIRM=1`)** | Действие `clients/finans/Confirm` (стиль `actionPayConfirm`) — см. `FinansController.php` ~ строка 4236 | Кассир / бухгалтер (RBAC `operation.clients.finansCreate`) | `CONFIRM = 1`, `SUMMA` и `CURRENCY` потенциально перезаписываются скорректированным значением бухгалтера, стампится `UPDATE_BY`. **Создаёт `ClientTransaction`** с `TRANS_TYPE = 3` (платёж), `CONFIRM_ID = payment.ID`, `CONFIRM_USER = 1` (vansel) или `2` (seller). Мульти-валюта: если платёж в иностранной валюте, соответствующий курс USD захватывается в момент подтверждения. Частичное подтверждение: если бухгалтер вводит `summa` меньше, чем заявил агент, строка перезаписывается — разница не отслеживается. |
| **pending** | **declined (`CONFIRM=2`)** | `actionDeletePaymentDeliver` (`/clients/finans/deletePaymentDeliver`) | Кассир / бухгалтер | `CONFIRM = 2`. Триггерит `PaymentDeliver::paymentDeclinedNotification` из `beforeSave` — Telegram-нотификация летит в чат клиента. `ClientTransaction` не создаётся и не откатывается. |
| **declined** | **pending (`CONFIRM=0`)** | `actionRevertPaymentDeliver` | Кассир / бухгалтер | `CONFIRM = 0`. Позволяет офису пересмотреть отклонённый платёж без потери оригинальной отправки. |
| **accepted** | *(любое)* | — | — | **Терминал.** `ClientTransaction` уже на учёте; откат платежа потребовал бы ручной финансовой коррекции (см. [Settlement](../quality/finans/settlement)). |

### Заметки по мульти-валюте / частичной / split

- Одна строка `PaymentDeliver` = одна валюта. Мульти-валютный сбор записывается как **несколько строк**.
- Подтверждающий может прикрепить платёж к конкретному `ORDER_ID` (чтобы он зачёл известный счёт) или оставить без привязки (общий кредит на счёт клиента).
- Если заказ уже был частично оплачен, новая `ClientTransaction` расширяет существующую транзакцию по заказу (`oldModel`), устанавливая `COMPUTATION` — split partial-vs-full, который правильно прокатывает долг.
- `TRADE_ID` (по умолчанию `1`) направляет платёж в конкретное *trade direction* (sub-business-line). Неправильный `TRADE_ID` отправит деньги не в ту кассу.

---

## PaymentTransfer — межфилиальное движение кэша

### Определение

Строка `PaymentTransfer` — это один филиал, отправляющий кэш другому филиалу (или одна касса другой кассе). Она **двусторонняя**: отправляющий филиал её создаёт; принимающий филиал принимает или отклоняет.

Таблица: `{{payment_transfer}}`. Модель: `PaymentTransfer.php`.

Enum статуса документирован прямо на модели:

```php
public static $status = [
    '1' => 'NEW',
    '2' => 'PENDING',
    '3' => 'ACCEPTED',
    '4' => 'REJECTED',
    '5' => 'CANCELLED',
];

public static $operation = [
    '1' => 'SENDING',
    '2' => 'RECEIVING',
];
```

Роли разделены по `OPERATION_ID`: *отправляющий филиал* видит `OPERATION_ID = 1`, а *принимающий филиал* видит `OPERATION_ID = 2` на зеркальной строке.

### Диаграмма состояний

```mermaid
stateDiagram-v2
    [*] --> NEW : зеркало стороны получателя\n(видно филиалу-получателю)
    [*] --> PENDING : отправитель создаёт\n(actionCreate)
    NEW --> ACCEPTED : получатель подтверждает\n(actionChangeStatus, OP=2)
    NEW --> REJECTED : получатель отклоняет
    PENDING --> ACCEPTED : (редко) отправитель сам принимает
    PENDING --> CANCELLED : отправитель отменяет
    ACCEPTED --> [*]
    REJECTED --> [*]
    CANCELLED --> [*]
```

### Переходы

Матрица разрешённых переходов закодирована в `PaymentTransferController::allowedStatus($role, $newStatus, $filialStatus)`:

```
$data = [
    1 /* SENDER */ => [ 2 /* PENDING */ => [3, 4, 5] ],
    2 /* RECEIVER */ => [ 1 /* NEW */     => [3, 4, 5] ],
];
```

| Из (`filialStatus`) | Сторона актора | → В | Триггер | Побочные эффекты |
|---|---|---|---|---|
| *(нет)* | отправитель | **PENDING (2)** | `actionCreate` | Строка `PaymentTransfer` отправителя создаётся с `STATUS = 2`. Зеркальная строка на филиале-получателе появляется (через cross-filial запись `BaseFilial::setFilial`) с `OPERATION_ID = 2` и `STATUS = 1` (`NEW`). Строка `Consumption` (`TRANS_TYPE = 4`) пишется на стороне отправителя как *исходящее требование*. |
| **PENDING (2)** | отправитель | **ACCEPTED (3)** | `actionChangeStatus` с `status: 3` и массивом `payments[]` строк касс | STATUS отправителя → 3. Каждый элемент `payments[]` либо создаёт `ClientTransaction` (если `trans = 1`), либо `Consumption` (иначе). Общая `summa` массива `payments[]` должна точно равняться `paymentTransfer.SUMMA` — иначе транзакция откатывается. Валюта должна по-прежнему быть `ACTIVE = 'Y'`. |
| **PENDING (2)** | отправитель | **REJECTED (4)** | `actionChangeStatus` со `status: 4` | STATUS отправителя → 4. Все связанные строки `Consumption` с `IDEN = documentId AND TRANS_TYPE = 4` удаляются. |
| **PENDING (2)** | отправитель | **CANCELLED (5)** | `actionChangeStatus` со `status: 5` | Аналогично REJECTED: STATUS → 5, строки `Consumption` удалены. Семантически — само-отмена до того, как получатель действует. |
| **NEW (1)** | получатель | **ACCEPTED (3)** | `actionChangeStatus` с `status: 3` и `payments[]` | STATUS получателя → 3. Те же правила `payments[]`: каждая строка пишет `ClientTransaction` (доход) или строку `Consumption`, суммируясь точно к итогу перевода. Касса должна быть `ACTIVE = 'Y'`. |
| **NEW (1)** | получатель | **REJECTED (4)** | `actionChangeStatus` со `status: 4` | STATUS получателя → 4; строки `Consumption` со стороны получателя удалены. |
| **NEW (1)** | получатель | **CANCELLED (5)** | `actionChangeStatus` со `status: 5` | Аналогично REJECTED со стороны получателя. |
| что-то ещё | любая | *отклонено `allowedStatus`* | — | HTTP 400 с подсказкой `"reload_page"` — UI говорят обновиться, потому что состояние разошлось. |

### Две дополнительные защиты в `actionChangeStatus`

Помимо `allowedStatus`, контроллер перечитывает строку на стороне филиала после переключения тенантов (`BaseFilial::setFilial`) и запускает `statusCheck($role, $status)`:

| Роль | Разрешённый `$status` для записи |
|---|---|
| 1 (SENDER) | PENDING (2), ACCEPTED (3), CANCELLED (5) |
| 2 (RECEIVER) | NEW (1), ACCEPTED (3), REJECTED (4) |

Эти две проверки вместе предотвращают: отправителя, отклоняющего от имени получателя; получателя, отменяющего от имени отправителя; или любую роль, записывающую статус, который не соответствует текущему `filialStatus` зеркальной строки.

### Где используется

| Модуль | Что делает |
|---|---|
| `modules/finans/controllers/PaymentTransferController.php` | Вся поверхность записи — create, change-status, list, get. |
| `modules/finans/views/paymentTransfer/main-table.php` | Listing UI; читает enum `$status` напрямую для бейджей. |
| `Consumption` (модель) | Получает строки исходящего/входящего требования, связанные с переводом через `TRANS_TYPE = 4` и `IDEN = paymentTransfer.DOCUMENT_ID`. |
| `ClientTransaction` | Реальное движение в учёте, когда перевод принимается с `trans = 1` (т.е. напрямую затрагивает счёт клиента). |
| `Cashbox` | Принимающая касса должна быть `ACTIVE = 'Y'` во время принятия, иначе `"reload_page"`. |

### Краевые случаи и подводные камни

- **Три защиты.** `statusCheck` + `allowedStatus` + перечитывание после переключения. Переход, который проходит первые две, но проваливает третью, возвращает `"reload_page"` вместо жёсткой ошибки — UI должен обновиться и показать новое серверное состояние.
- **Безопасность cross-filial транзакций.** Действие начинает одну DB-транзакцию, но в полёте переключает контекст филиала (`FilialComponent::setApi(true); BaseFilial::setFilial(...)`). Семантика отката для строки получателя зависит от того, что нижележащая БД — одна и та же инстанция (cross-database транзакции *не* атомарны).
- **Получатель никогда не видит PENDING.** PENDING — только для отправителя; получатель видит NEW, пока не действует.
- **Сумма должна точно совпасть.** `floatval($totalSum) !== floatval($paymentTransfer->SUMMA)` бросает. Нет частичного принятия.
- **Удаление строк Consumption при отклонении не откатывает ClientTransaction.** Если что-то уже создало `ClientTransaction` вне стандартного потока, отклонение перевода *не* очистит её.
- **Нет re-open из терминала.** Как только перевод ACCEPTED, REJECTED или CANCELLED, нет пути обратно к NEW / PENDING. Ошибки требуют нового перевода + ручную коррекцию финансов.

---

## Заметка: это не `modules/pay/*`

`modules/pay/` (интеграции онлайн-платежей Click + Payme) — это *отдельная* подсистема. Эти контроллеры принимают вебхуки провайдеров и в конечном итоге пишут строки `ClientTransaction` напрямую — они **не** проходят через `PaymentDeliver` или `PaymentTransfer`. Состояние онлайн-платежа живёт в коде ответа провайдера, не в какой-либо колонке жизненного цикла sd-main. См. `modules/pay/controllers/PaymeController.php` и `ClickController.php` для этого потока.

## См. также

- [Закрытие периода](./period-close.md) — подтверждённые платежи в закрытых периодах не могут быть отменены через обычные потоки.
- [Дефект vs возврат](./defect-vs-reject.md) — как статус дефекта/возврата заказа влияет на то, что агенту разрешено собрать.
- [Жизненный цикл рейса](./trip-lifecycle.md) — рейс доставки экспедитора — это то, что генерирует большинство строк `PaymentDeliver`.
- [Settlement (QA)](../quality/finans/settlement) — операторский гид по подтверждению платежей.
- [Ручная коррекция (QA)](../quality/finans/manual-correction) — когда жизненный цикл блокирует строку и вам нужна финансовая правка.
- Код: `protected/models/PaymentDeliver.php`, `protected/models/PaymentTransfer.php`, `protected/modules/finans/controllers/PaymentTransferController.php`, `protected/modules/clients/controllers/FinansController.php`, `protected/modules/payment/controllers/ApprovalController.php`.
