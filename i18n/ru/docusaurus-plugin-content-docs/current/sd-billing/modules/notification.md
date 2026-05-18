---
sidebar_position: 6
title: модуль notification
audience: [engineering, operations, support]
summary: UI in-app колокольчика уведомлений и асинхронная очередь NotifyCron. Два контроллера (ApiController, ViewController) плюс девять классов действий приводят в действие CRUD таблицы `Notification` и функцию опросов ("tally"). Сторону очереди потребляет NotifyCommand и диспетчеризует побочные эффекты Telegram, license-delete и visit-write.
topics: [sd-billing, notification, queue, telegram, tally]
---

# Модуль `notification` в sd-billing

Модуль `notification` владеет in-app колокольчиком, показываемым в операционном дашборде — широковещательным каналом, который HQ использует для пуша новостей, оповещений, предупреждений и опросов каждому дилеру, залогиненному в UI оператора. Два контроллера экспонируют поверхность: `ApiController` — AJAX-бэкенд, соединённый с девятью классами действий, `ViewController` рендерит четыре легаси страницы со стороны сервера.

Этот модуль не владеет асинхронным побочным каналом, который остальная часть sd-billing использует для исходящих сообщений — он живёт в `models/NotifyCron.php` и осушается `commands/NotifyCommand.php`. Обе поверхности разделяют имя "notification" в кодовой базе, поэтому эта страница покрывает обе и объясняет, где каждая проводит границу.

## Ключевые возможности

| Возможность | Что делает | Хранилище |
|---|---|---|
| Широковещание оператора | Создать уведомление (news, alert, warning), нацеленное по ID дилеров, валютам, дистрибьюторам или ролям | строки `Notification` с `TYPE` в `{1,2,3}` |
| Доставка в in-app колокольчик | Дилеры тянут непрочитанные уведомления через read-эндпоинт; счётчик уменьшается, когда они открывают | `Notification`, соединённый по получателю |
| Кампании опросов (tally) | "Tally" — внешний URL опроса, отправленный целевой аудитории и отслеживаемый отдельно | строки `Notification` с `TYPE = TYPE_TALLY = 4` |
| Auto-fire диспетчеризация | Флаг `is_auto` позволяет уведомлению диспетчеризоваться немедленно при сохранении, вместо ожидания ручного `send-notification` | `Notification.AUTO` |
| Редактирование и удаление | Pre-send мутация через `EditNotificationAction` и `DeleteNotificationAction`; отправленные уведомления soft-удаляются через `IS_DELETED` | `Notification.IS_DELETED` |
| Асинхронная исходящая очередь | Отдельная таблица `notify_cron` несёт Telegram-сообщения, license-delete сигналы и visit-write триггеры — осушается консольной командой `notify` | таблица `notify_cron` |

## Каталог

```
protected/modules/notification/
  NotificationModule.php
  controllers/
    ApiController.php          # 9 действий зарегистрированы через actions() (нет inline action методов)
    ViewController.php         # 4 inline действия
  actions/
    notification/
      GetNotificationsAction.php
      CreateNotificationAction.php
      EditNotificationAction.php
      SendNotificationAction.php
      DeleteNotificationAction.php
      GetNotificationInfoAction.php
    tally/
      GetTallyAction.php
      CreateTallyAction.php
      UpdateTallyAction.php
  views/
    view/index.php             # список колокольчика
    view/tally.php             # список опросов
    view/send.php              # подтверждение запуска tally
    view/delete.php            # подтверждение удаления tally

# За пределами модуля, но связанные
protected/models/Notification.php       # модель строки
protected/models/NotifyCron.php         # модель асинхронной исходящей очереди
protected/commands/NotifyCommand.php    # cron-воркер, осушающий notify_cron
```

## Контроллеры

| Контроллер | Назначение | Действия | Авторизация |
|---|---|---|---|
| `ApiController` | AJAX-бэкенд. Возвращает JSON. Все эндпоинты мапятся через `actions()` на standalone классы действий, наследующие `ApiAction` | 9 маршрутов через карту `actions()` | каждое действие вызывает `$this->authorize([], ['operation.notification.index', Access::<flag>])` против сетки доступа |
| `ViewController` | Server-rendered страницы. Просто рендерит представления; мутация происходит через JS, вызывающий `ApiController` | `actionNotification`, `actionTally`, `actionSend`, `actionDelete` | `Access::check('operation.notification.index'` или `'operation.tally.index')` на действие |

### Маршруты `ApiController`

У контроллера нет методов `actionX` — каждый маршрут объявлен в `actions()` и разрешается в класс под `application.modules.notification.actions.*`. Маршруты в kebab-case, не в camelCase.

| Маршрут | Класс действия | Право | Что делает |
|---|---|---|---|
| `/notification/api/get-notifications` | `GetNotificationsAction` | `operation.notification.index` SHOW | Возвращает постраничный список уведомлений с фильтром по типу, статусу, диапазону дат |
| `/notification/api/create-notification` | `CreateNotificationAction` | `operation.notification.index` CREATE | Вставляет строку `Notification`. Тип мапится из строки `news/alert/warning` в константы 1/2/3. Цели: явные `dealer_ids`, или все дилеры в заданных `currency_ids` и `distributor_ids`. Опционально `roles` и флаг `is_auto` |
| `/notification/api/edit-notification` | `EditNotificationAction` | `operation.notification.index` UPDATE | Обновляет title, preview, content, targets до отправки |
| `/notification/api/send-notification` | `SendNotificationAction` | `operation.notification.index` UPDATE | Переключает `STATUS` в отправленное; разворачивает фильтр аудитории в строки доставки на получателя |
| `/notification/api/delete-notification` | `DeleteNotificationAction` | `operation.notification.index` DELETE | Soft-удаление через установку `IS_DELETED = 1` |
| `/notification/api/notification-info` | `GetNotificationInfoAction` | `operation.notification.index` SHOW | Детали одного уведомления включая счётчик доставки |
| `/notification/api/get-tally` | `GetTallyAction` | `operation.tally.index` SHOW | Список опросов (`Notification.TYPE = TYPE_TALLY`) |
| `/notification/api/create-tally` | `CreateTallyAction` | `operation.tally.index` CREATE | Создать опрос. Хранит URL опроса в `DETAIL`, ключ внешнего API в `PREVIEW` |
| `/notification/api/edit-tally` | `UpdateTallyAction` | `operation.tally.index` UPDATE | Редактировать опрос |

Семантика `is_auto`: при установке в 1 уведомление должно диспетчеризоваться при сохранении без явного вызова `send-notification`. Флаг персистится; фактическая авто-диспетчеризация проводится в post-save хуке на `Notification` (не в классе действия).

### Действия `ViewController`

| Действие | Что делает | Право |
|---|---|---|
| `actionNotification` | Рендерит представление списка уведомлений. JS попадает в эндпоинты `ApiController` | `operation.notification.index` SHOW |
| `actionTally` | Рендерит представление списка опросов | `operation.tally.index` SHOW |
| `actionSend` | Рендерит страницу подтверждения отправки на опрос. Валидирует, что опрос существует, имеет `TYPE = TYPE_TALLY` и не soft-удалён. Загружает stub блока прогресса (`completed: 0, total: 0`) | `operation.tally.index` SHOW |
| `actionDelete` | Рендерит страницу подтверждения удаления опроса | `operation.tally.index` DELETE |

И `actionSend`, и `actionDelete` выбрасывают `CHttpException(404)`, если строка отсутствует, не tally или уже soft-удалена.

## In-app колокольчик vs асинхронная очередь NotifyCron

```mermaid
flowchart LR
  Op[Оператор]
  Op -->|"POST create-notification"| API[ApiController]
  API --> N[(Таблица Notification)]
  Op -->|"POST send-notification"| API
  API --> N
  N -->|"опрашивается UI колокольчика"| Bell[Колокольчик дилерского дашборда]

  Bill[События лицензии,<br/>записи визитов,<br/>Telegram-оповещения]
  Bill --> NC[(очередь notify_cron)]
  Cron[cron NotifyCommand] -->|"осушает"| NC
  NC -->|"TYPE_TELEGRAM"| TG[Telegram-бот]
  NC -->|"TYPE_LICENSE_DELETE"| LD[Diler::deleteLicense<br/>fan-out]
  NC -->|"TYPE_VISIT_WRITE"| VW[Запись лога визита]

  classDef ui     fill:#dbeafe,stroke:#1e40af,color:#000
  classDef store  fill:#fef3c7,stroke:#92400e,color:#000
  classDef worker fill:#dcfce7,stroke:#166534,color:#000
  class API,Bell,Op ui
  class N,NC store
  class Cron,Bill,TG,LD,VW worker
```

Две системы не делят таблицу:

- **`Notification`** — pull-based. Дилерский дашборд её опрашивает. Создаётся и управляется контроллерами этого модуля.
- **`NotifyCron`** — push-based. Cron-воркер вызывает наружу Telegram, sd-main и т. д. Создаётся вызывающими по всей кодовой базе через `NotifyCron::create($chat_id, $text, ...)` для Telegram и выделенными методами фабрик для `TYPE_LICENSE_DELETE` и `TYPE_VISIT_WRITE`. Осушается `NotifyCommand` (консольная команда Yii).

Три типа `NotifyCron`:

| Константа типа | Значение | Производитель | Эффект потребителя |
|---|---|---|---|
| `TYPE_TELEGRAM` | `"telegram"` | `NotifyCron::create(...)` из любого модуля — предупреждения об истечении лицензии, чеки платежей, ручные оповещения оператора | Отправляет Telegram-сообщение через `Telegram::sendNow` |
| `TYPE_LICENSE_DELETE` | `"license_delete"` | События изменения лицензии из `LicenseController` и `Diler::deleteLicense` | Зовёт обратно затронутый тенант sd-main, чтобы заставить flush кеша лицензий |
| `TYPE_VISIT_WRITE` | `"visit_write"` | Триггеры, связанные с визитами, обычно из operations | Пишет запись лога визита на стороне тенанта |

`NotifyCommand` (в `protected/commands/NotifyCommand.php`) — воркер. Он опрашивает строки `notify_cron`, диспетчеризует по `type`, и при успехе помечает строку как обработанную.

## Точки взаимодействия с другими модулями

- **Модуль `access`** — бэкстоп прав. Каждый маршрут `ApiController` гейтит на `operation.notification.index` или `operation.tally.index`. См. [модуль access](./access.md).
- **Модуль `operation`** — где живёт UI оператора для управления уведомлениями — представления и JS, вызывающие эндпоинты этого модуля, — часть операционного дашборда.
- **`api/LicenseController`** — один из крупных производителей в `notify_cron` с payload'ами `TYPE_LICENSE_DELETE` и `TYPE_TELEGRAM`. См. [workflow license-push](../workflows/license-push.md).
- **Правила `operation/notification`** — сторона срабатывания, которая превращает события баланса и лицензий в строки `notify_cron`. См. [operation-notification-rules](../workflows/operation-notification-rules.md).
- **Компонент `Telegram`** (`protected/components/Telegram.php`) — фактическая HTTP-обёртка. `NotifyCron` постит `Telegram::sendNow` на каждую осушенную строку.

## Подводные камни

- **Tally — это `Notification` с другим TYPE.** Нет отдельной таблицы `tally`. `Notification.TYPE = 4` переворачивает строку из бродкаста в опрос, и колонки `PREVIEW`/`DETAIL` переиспользуются как `api_key` и `url`. Запросы к `Notification` без фильтра TYPE смешивают бродкасты и опросы.
- **`actionSend` на `ViewController` только рендерит страницу подтверждения.** Фактическая отправка — это JS POST в `/notification/api/send-notification`. Страница не выполняет действие сама.
- **`is_auto` не срабатывает из `CreateNotificationAction`.** Действие персистит флаг, но не вызывает send-пайплайн inline. Поведение авто-диспетчеризации живёт в хуках модели `Notification` — проверьте в `protected/models/Notification.php` перед тем, как полагаться на это.
- **У `ApiController` нет inline действий.** Grep по `actionGetNotifications` в контроллере ничего не возвращает. Маршруты объявлены в `actions()` и разрешаются в standalone классы — это стандартный паттерн sd-billing для AJAX модулей, но он сбивает с толку greps.
- **Две системы уведомлений используют слово "notification" взаимозаменяемо.** Когда тикет говорит "уведомление не отправлено", уточните, какое: строка in-app колокольчика (таблица `Notification`) или асинхронное исходящее сообщение (строка `notify_cron`). Страницы и хранилище независимы.
- **Строки `NotifyCron` выживают при повторе, но не имеют idempotency-ключа.** Если cron-воркер диспетчеризует строку `TYPE_TELEGRAM` и Telegram rate-limit'ит, следующий тик воркера переотправляет. Видимого cap'a `attempts` в `NotifyCron` нет — проверьте `NotifyCommand.php` перед предположением, что retry ограничен.
- **Soft-удаление через `IS_DELETED`.** Отправленные уведомления не могут быть hard-удалены из UI. Эндпоинт колокольчика должен фильтровать `IS_DELETED = 0`, иначе устаревшие строки появляются.

## См. также

- [Обзор уведомлений](../notifications.md) — сторона производителя канала колокольчика
- [Operation notification rules](../workflows/operation-notification-rules.md) — движок срабатывания правил, создающий строки `notify_cron`
- [License push workflow](../workflows/license-push.md) — крупнейший источник трафика `TYPE_LICENSE_DELETE`
- [модуль access](./access.md) — права, проверяемые каждым эндпоинтом здесь
- [Cron and settlement](../cron-and-settlement.md) — более широкий cron-ландшафт, частью которого является `NotifyCommand`
