---
sidebar_position: 10
title: "dashboard · Внутренний UI админки"
audience: Backend-инженеры, ops-инженеры
summary: 17 контроллеров, 116 действий. Внутренняя поверхность админки для сотрудников SalesDoctor — дилеры, дистрибьюторы, платежи, подписки, графики и куча fix/reset скриптов, которые могут навсегда уничтожить данные при неправильном использовании.
topics: [sd-billing, dashboard, admin, internal, fix, reset, dealer-admin]
---

# Модуль `dashboard`

`sd-billing/protected/modules/dashboard/` — это **внутренний UI
админки** для сотрудников SalesDoctor. Операторы, страновые менеджеры
и админы используют его для инспекции каждого дилера в системе,
регистрации платежей, прикрепления тарифов, пуша лицензий, управления
дистрибьюторами и запуска ad-hoc одноразовых fix-скриптов, когда
продакшен дрейфует.

Это самый большой модуль в sd-billing как по количеству контроллеров,
так и по количеству действий. Три суб-семейства требуют особой
осторожности перед тем, как их трогать:

1. **`DealerController`** — Vue-админка дилеров (17 действий). Главный
   экран для всего, связанного с дилерами.
2. **`FixController`** — ad-hoc одноразовые скрипты (12 действий).
   Это инструменты восстановления, не функциональные эндпоинты. Каждое
   действие решает свою историческую проблему.
3. **`ResetController`** — деструктивные операции (5 действий). Стирает
   данные. **Никогда не запускать в продакшене без проверенного бэкапа.**

## Каталог контроллеров

17 контроллеров, 116 действий в сумме. Отсортированы по количеству:

| Контроллер | Назначение | # действий |
|---|---|---:|
| `DealerController` | Vue-админка дилеров — главный внутренний экран. Список, поиск, редактирование строк дилеров, прикрепление тарифов, смена подписок, импорт контактов, синхронизация на сервер. | 17 |
| `FixController` | Ad-hoc одноразовые скрипты. Каждое действие — исторический инструмент восстановления. | 12 |
| `DistrController` | Админка дистрибьюторов — дистрибьюторы, distribute-платежи, импорт через Excel, сверка. | 11 |
| `DilerController` | Легаси (не-Vue) админка дилеров — полный CRUD на строках `Diler`, прикрепление бонуса, история, импорт Excel. | 10 |
| `NotificationController` | Админка in-app уведомлений. | 8 |
| `ComputationController` | Запуски вычислений — compute-задачи на стороне дилера. | 6 |
| `DashboardController` | Верхнеуровневый дашборд — статистика лицензий, обновления бота, удаление, триггеры fix-баланса. | 6 |
| `DistrComputationController` | Запуски вычислений по дистрибьюторам. | 6 |
| `SettingController` | Настройки уровня модуля. | 6 |
| `SubscripController` | Админка подписок. | 6 |
| `PaymentController` | Внутренняя админка платежей — патчи дат, потоки создания/обновления. | 5 |
| `ResetController` | Деструктивные стирания — удаление истории дилера, сброс балансов, fix или удаление серверов. | 5 |
| `ServiceController` | Админка платы за услуги. | 5 |
| `CountrysaleController` | Админка ролл-апа страновых продаж. | 4 |
| `DistrPaymentController` | Админка платежей дистрибьюторам. | 4 |
| `ChartController` | Фид графиков для дашборда. | 3 |
| `ServerController` | Триггеры серверного пуша (быстрые команды админа). | 2 |

Источник: `protected/modules/dashboard/controllers/*Controller.php`.
Итоги действий из `grep -c "public function action"`.

## Как загружается админка дилеров

```mermaid
sequenceDiagram
  autonumber
  participant U as Оператор
  participant D as DealerController
  participant DB as MySQL
  participant SD as sd-app дилера
  participant CRON as notify cron

  U->>D: GET /dashboard/dealer/index
  D->>DB: Загрузка дистрибьюторов, дилеров, countrysales, стран
  D-->>U: Рендер Vue-оболочки с bootstrap-данными
  U->>D: POST /dashboard/dealer/getData (фильтры)
  D->>DB: Запрос дилеров с фильтрами
  D-->>U: JSON строки сетки
  U->>D: POST /dashboard/dealer/createOrUpdate
  D->>DB: Сохранить строку Diler
  alt Прикрепление сервера
    D->>SD: actionSaveServer → пуш тарифа / пакета
  else Нужен пуш лицензии
    D->>DB: Строка NotifyCron в очереди
    CRON-->>SD: GET /api/billing/license (в течение 1 мин)
  end
  D-->>U: {"success": true}
```

Большинство write-действий разрешается через `actionCreateOrUpdate`,
который и вставляет, и обновляет строки дилеров. Серверная синхронизация
(кнопка Vue *Push to server*) проходит через `actionServer` /
`actionSaveServer`, которая разговаривает прямо с sd-app дилера по
HTTP — не через очередь `notify` cron. Изменения, связанные с
лицензиями, идут через очередь.

## Топ-3 контроллера в деталях

### `DealerController` (17 действий)

Самый большой контроллер в модуле. Vue-админка дилеров для всего,
что можно сделать с дилером.

| Действие | Назначение |
|---|---|
| `actionIndex` | Рендерит Vue-оболочку с дистрибьюторами, дилерами, countrysales, странами. |
| `actionGetData` | Главный фид сетки — пагинированные строки дилеров с применённым фильтром. |
| `actionGetOne` | Загрузка одного дилера — фид данных формы редактирования. |
| `actionCreateOrUpdate` | Вставка / обновление строки `Diler`. |
| `actionServer` | Чтение текущего состояния тарифа/пакета, прикреплённого к серверу. |
| `actionBonus` | Чтение строки override бонуса дилера. |
| `actionSaveBonus` | Запись строки override бонуса дилера. |
| `actionSaveServer` | Пуш тарифа/пакета на сервер sd-app дилера. |
| `actionDbUsers` | Список пользовательских аккаунтов sd-app дилера (read-through). |
| `actionMonthly` | Ежемесячное биллинговое резюме для дилера. |
| `actionContacts` | Список контактных строк дилера. |
| `actionMigrate` | Триггер одноразовой миграции на сервере дилера. |
| `actionImportContacts` | Массовый импорт контактов из Excel. |
| `actionExportContactTemplate` | Скачать Excel-шаблон импорта контактов. |
| `actionChangeTariff` | Переключить активный тариф дилера в середине подписки. |
| `actionAttachTariff` | Первичное прикрепление тарифа для нового дилера. |
| `actionUpdateMinLicense` | Патч floor минимального количества лицензий. |

Авторизация: `accessRules` разрешает `@` (аутентифицированных) для
основных действий; фильтрация по стране внутри каждого действия через
`getUserCountryIds()` сужает результат для не-админов.

### `FixController` (12 действий)

Ad-hoc одноразовые инструменты восстановления. Каждый `action*` здесь
существует, потому что в какой-то момент в продакшене что-то пошло
не так. Это **не** эндпоинты общего назначения — читайте исходник
действия, которое вы собираетесь вызвать, перед тем как нажать.

| Действие | Назначение | Заметки |
|---|---|---|
| `actionIndex` | Список доступных fix-команд. | Доступ: `operation.fix.index` SHOW |
| `actionGiveDiscount` | Массово применить скидку многим дилерам за многие месяцы. | Постранично 5 дилеров за запрос через `actionGdProgress`. |
| `actionGdProgress` | Фактический цикл для `actionGiveDiscount`. | Offset/limit. |
| `actionWriteServer` | Пере-пушить прикрепления к серверу для пакета дилеров. | |
| `actionCheckServer` | Диагностика — достижимость сервера для пакета. | |
| `actionCheckStatusServer` | Диагностика — статус сервера для пакета. | |
| `actionWriteVisit` | Одноразово — запись записей визитов обратно. | |
| `actionRunAction` | Выполнить действие Yii по имени на сервере дилера. | Фактически eval-by-route. |
| `actionAddOperation` | Вставить отсутствующую строку `Operation`. | |
| `actionAddTypes` | Вставить отсутствующие типы. | |
| `actionRemoveAccessBillingAllUsers` | Снять доступ к биллингу у каждого пользователя. | Деструктивно — админы тоже теряют доступ, если не переназначить. |
| `actionRun` | Общий runner — вызывается из других fix-потоков. | |

Все действия гейтятся на константах доступа `operation.fix.*`.
Большинство на практике только для админа по ACL.

### `ResetController` (5 действий)

**Деструктивно.** Каждое действие здесь удаляет строки из продакшен-
таблиц. Контроллер защищает себя гейтом дата-как-пароль
(`$_GET["pass"] == date("md")`) — но этот гейт намеренно слабый.
Настоящая защита — проверка роли админа в `accessRules` и тот факт,
что URL'ы не связаны ни с одного нормального экрана.

| Действие | Назначение | Что удаляет |
|---|---|---|
| `actionIndex` | Стереть историю дилера — оставляет строку `Diler`, удаляет всё прикреплённое. | `d0_log_balans`, `d0_payment`, `d0_services`, `d0_subscription`, `d0_diler_bonus`, `d0_diler_package`, `d0_distr_payment` (type 11), `d0_report_comment`, `d0_active_record_log` (model=Diler), `d0_bot_statistic`, `d0_comp_details`. Затем сбрасывает `BALANS = 0` и вызывает `deleteLicense()`. |
| `actionDelete` | Полное удаление дилера — также удаляет саму строку `Diler`. | Всё из `actionIndex` плюс строка дилера. |
| `actionFixServer` | Сбросить состояние прикрепления сервера в известно-хорошую форму. | Касается строк `d0_server`. |
| `actionDeleteServer` | Удалить строки сервера из `d0_server` для дилера. | `d0_server`. |
| `actionDoneServer` | Отметить строки сервера как done / неактивные. | Патч `d0_server.STATUS`. |

Гейт `pass` — это `date("md")` — цифры сегодняшнего месяца-дня.
4-символьный ротирующийся "пароль" с **365 различными значениями за
год**. Он намеренно тривиален; настоящий замок — проверка роли админа
и неочевидность URL.

## Точки взаимодействия с другими модулями

### Чтения

| Семейство контроллеров | Читаемые таблицы |
|---|---|
| `Dealer`, `Diler`, `DistrController` | `d0_diler`, `d0_distributor`, `d0_country`, `d0_countrysale`, `d0_currency`, `d0_user` |
| `Payment`, `DistrPayment` | `d0_payment`, `d0_distr_payment`, `d0_cashbox` |
| `Subscrip`, `Computation`, `Service` | `d0_subscription`, `d0_diler_package`, `d0_services`, `d0_tariff` |
| `Fix`, `Reset` | Всё вышеперечисленное плюс `d0_log_balans`, `d0_server`, `d0_report_comment`, `d0_active_record_log`, `d0_bot_statistic`, `d0_comp_details`, `d0_notify_cron` |
| `Chart`, `Dashboard` | Агрегированные чтения по `d0_payment` и `d0_diler` |
| `Notification`, `Setting` | Их собственные мастер-таблицы |

### Записи

| Контроллер | Записи / деструктивные операции |
|---|---|
| `DealerController` | `d0_diler` (CRUD), `d0_diler_bonus` (saveBonus), `d0_contact` (importContacts), пуш на сервер через HTTP |
| `DilerController` | `d0_diler` (CRUD), `d0_diler_bonus`, импорт Excel |
| `DistrController` | `d0_distributor`, `d0_distr_payment` (distribute) |
| `PaymentController` | `d0_payment` (createAjax / updateAjax / updateDate) |
| `SubscripController` | `d0_subscription` |
| `FixController` | Много таблиц — зависит от действия |
| `ResetController` | **Деструктивные удаления** — см. таблицу действий выше |
| `DashboardController` | `d0_notify_cron` (deleteLicense), `d0_diler.BALANS` (fixBalance) |

### Кросс-модуль

- `operation/PaymentController` делит большую часть своей read-схемы с
  `dashboard/PaymentController`. Дашбордный предназначен для админских
  потоков сопровождения (патчи дат, пакетные операции), а operation —
  поверхность повседневного ввода данных.
- `bonus/MentorController` читает строки `Payment`, атрибутированные
  дилерам через `Diler.SALE_ID`. Массовая смена SALE_ID через
  `DealerController` сдвигает прошлую атрибуцию бонусов — см. подводные
  камни модуля бонусов.
- `cashbox/ConsumptionController` потребляет тот же журнал, который
  помогает поддерживать этот модуль.

## Подводные камни

- **`ResetController` в одном CSRF от потери данных.** "Пароль"
  `date("md")` ежедневный и тривиально угадывается. Роль админа —
  настоящий гейт. Если учётные данные админа утекут,
  `/dashboard/reset/index` с `pass=` сегодняшним `md` навсегда удалит
  историю дилера. **Никогда не запускайте в продакшене без проверенного
  бэкапа, сделанного за последний час.**
- **Действия `FixController` — одноразовые, не функции.** Не
  ссылайтесь на них из меню. Не добавляйте новые fix-действия для
  повторяющихся нужд — правильное место — `operation` или cron-команда.
- **`actionRunAction` в `FixController` — eval-by-route.** Он вызывает
  действие Yii по имени на сервере дилера. Считайте его примитивом
  удалённого выполнения кода и гейтьте соответствующим образом.
- **`DealerController` и `DilerController` пересекаются.**
  `DealerController` — более новый Vue-экран; `DilerController` —
  легаси не-Vue экран. Оба пишут в `d0_diler`. Некоторые поля
  (`HOST`, `NAME`, `IS_DEMO`) редактируемы в обоих — конкурентные
  правки приводят к "последняя запись побеждает".
- **`actionSaveServer` — синхронный HTTP к sd-app дилера.** В отличие
  от `deleteLicense()`, которая ставится в очередь в `d0_notify_cron`,
  `saveServer` вызывает хост дилера напрямую. Если сервер дилера
  недоступен, оператор видит таймаут в UI.
- **`actionImportContacts` работает без батчинга.** Большие Excel-файлы
  (>1k строк) могут превысить PHP `max_execution_time`. Разбейте на
  меньшие файлы перед импортом.
- **`actionMigrate` запускает миграцию на стороне сервера.** Она не
  реверсируется из этого UI. Подтвердите имя миграции перед нажатием —
  она выполняет то, что зарегистрировано под этим именем в sd-app
  дилера.
- **`actionRemoveAccessBillingAllUsers` в `FixController` снимает
  права у каждого пользователя, включая админов.** Восстановление
  требует прямого доступа к БД. Никогда не нажимайте без плана
  восстановления.
- **Формы `accessRules` различаются между контроллерами.** Некоторые
  возвращают `roles => array(3)` (только админ); некоторые возвращают
  `users => array('@')` (любой аутентифицированный). Не предполагайте
  гейтинг одного контроллера по другому.

## См. также

- [workflow `operation.payment`](../workflows/operation-payment.md) —
  клиентский экран платежей; `PaymentController` дашборда — админский
  аналог.
- [модуль `bonus`](./bonus.md) — `DealerController` и `DilerController`
  несут действия `*Bonus`, которые приводят в действие формулу
  бонусных уровней.
- [модуль `cashbox`](./cashbox.md) — назначение журнала для строк
  платежей, регистрируемых здесь.
- [Cron & settlement](../cron-and-settlement.md) — крон `notify`,
  обрабатывающий строки `d0_notify_cron`, поставленные в очередь
  вызовами `deleteLicense()` этого модуля.
- [Security landmines](../security-landmines.md) — недостатки
  авторизации, на которых построены деструктивные эндпоинты этого модуля.
- Источник: `protected/modules/dashboard/controllers/`.
