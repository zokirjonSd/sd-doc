---
sidebar_position: 5
title: модуль api
audience: [engineering, integrations, payments]
summary: Входная HTTP-точка для sd-billing. Размещает вебхуки платёжных шлюзов (Click, Payme, Paynet), загрузки расчётов от 1С, авторизацию мобильного приложения, потребителей license-push в sd-main, колбэки SMS-шлюза, сбор heartbeat'ов хостов и реле Telegram-ботов.
topics: [sd-billing, api, integrations, webhooks, license, payments]
---

# Модуль `api` в sd-billing

Модуль `api` — внешняя точка входа sd-billing. Каждая система, которой нужно пушить данные в биллинг — платёжные шлюзы, 1С, мобильный клиент sd-app, SMS-провайдер, сборщик heartbeat хостов и Telegram-боты — попадает сюда. Каждый контроллер выбирает свою схему авторизации, поэтому модуль лучше читать как одиннадцать независимых семейств эндпоинтов, которые случайно живут под `/api/`.

Одиннадцать контроллеров, сорок три действия. Авторизация варьируется по контроллеру: захардкоженная константа `TOKEN` для license-эндпоинтов, проверка подписи шлюза для платежей, фиксированный пользователь `UserIdentity("sd","sd")` для SMS-шлюза, HTTP Basic для панели Quest и bearer-токен для операций с хостами.

## Ключевые возможности

| Возможность | Что делает | Вызывающий |
|---|---|---|
| Запросы и мутации лицензий | 15 read/write эндпоинтов, используемых каждым тенантом sd-main для синхронизации лицензий, покупки пакетов, смены пакета, списка платежей, ревизии дистрибьютора | sd-main `LicenseService` |
| Авторизация мобильного приложения и выполнение SQL | Вход по `LOGIN`/`PASSWORD` (md5), выдача TOKEN, выполнение свободного SQL по БД биллинга | desktop-клиент sd-app |
| Загрузка безналичных расчётов от 1С | Массовая вставка строк `Payment` по ИНН, валидация валюты и даты, возврат ошибок по строкам | ночная задача 1С |
| Экспорт подписок для 1С | Возвращает все подписки за диапазон дат, используется бухгалтерами для сверки с банковскими выписками | отчётность 1С |
| Вебхук Click | Пара Prepare/Confirm, `checkSign` против секрета шлюза, постит `Payment` и вызывает `Diler::deleteLicense` | шлюз Click |
| Вебхук Payme | JSON-RPC, диспетчеризованный в `PaymeHelper::run()` из пространства имён `api.helpers` | шлюз Payme |
| Вебхук Paynet | SOAP-сервер, привязанный к `paynetuz/services/PaynetService`, WSDL по `PAYNET_WSDL_URL` | шлюз Paynet |
| Адаптер SMS-шлюза | Мост к Eskiz/Mobizon — CRUD шаблонов, пакетная отправка, колбэк доставки (DLR) | дашборд SMS + Eskiz |
| Heartbeat хостов | API с bearer-токеном. Авторизация, список активных хостов, fan-out коллектор активности по всем тенантам, детали по хосту | внутренний планировщик |
| Панель Quest | HTTP Basic авторизация, считает KPI-панели (price, idokon, ibox, NP, churn, net-sale, golden) для exec-дашборда | внешний дашборд-инструмент |
| Эндпоинт Info | Поиск дилера по ID или хосту, плюс два долгоживущих обработчика Telegram-бота (выдача SD-токена, сброс пароля) | тенанты sd-main + Telegram |

## Каталог

```
protected/modules/api/
  controllers/
    AppController.php          (3 действия)  - авторизация sd-app + SQL exec
    Api1CController.php        (4 действия)  - безналичные 1С + подписки
    LicenseController.php      (15 действий) - синхронизация лицензий с sd-main
    ClickController.php        (1 действие)  - Click prepare/confirm
    PaymeController.php        (1 действие)  - Payme JSON-RPC
    PaynetController.php       (1 действие)  - Paynet SOAP
    SmsController.php          (9 действий)  - шаблоны SMS + доставка
    HostController.php         (4 действия)  - heartbeat хостов
    QuestController.php        (2 действия)  - KPI-панели
    InfoController.php         (3 действия)  - инфо о дилере + Telegram-боты
    MaintenanceController.php.absolute        - отключён / архивирован
  helpers/
    PaymeHelper.php                          - диспетчер Payme JSON-RPC
  components/
    sendSuccessResponse / sendFailResponse helpers
```

Суффикс `.absolute` в `MaintenanceController.php.absolute` означает, что файл исключён из автозагрузки классов Yii — он архивирован, не активен.

## Контроллеры

| Контроллер | Назначение | Действия | Авторизация |
|---|---|---|---|
| `AppController` | Desktop-клиент sd-app | `actionAuth`, `actionGetPrinters`, `actionExecute` | md5-пароль для выдачи TOKEN, затем TOKEN на каждый вызов |
| `Api1CController` | Интеграция с 1С | `actionIndex`, `actionAddCashless`, `actionGetSubscriptionsOld`, `actionGetSubscriptions` | Basic-подобный login+password, проверенный через `UserIdentity` |
| `LicenseController` | Синхронизация лицензий, распределённая по всем тенантам sd-main | 15 действий — см. [workflow license-push](../workflows/license-push.md) | захардкоженная `const TOKEN = "2Mhoba9PjqmBBY7srSrRciAvdbAB3ALG"` |
| `ClickController` | Вебхук шлюза Click | `actionIndex` (обрабатывает и `ACTION_PREPARE`, и confirm) | `ClickTransaction::checkSign` плюс фиксированный `UserIdentity("click")` |
| `PaymeController` | Вебхук JSON-RPC Payme | `actionIndex` (делегирует `PaymeHelper::run`) | HMAC Payme, проверяемый внутри хелпера |
| `PaynetController` | Вебхук SOAP Paynet | `actionIndex` (привязывает `PaynetService` к SoapServer) | фиксированный `UserIdentity("paynet")`; подпись внутри тела SOAP |
| `SmsController` | Control plane SMS-шлюза | 9 действий для шаблонов, пакетов, отправки, колбэка | `init()` логинит как фиксированного `UserIdentity("sd","sd")` |
| `HostController` | Кросс-тенантная телеметрия хостов | `actionAuth`, `actionActiveHosts`, `actionActivities`, `actionActivityByHost` | bearer-токен, выданный `actionAuth`, проверенный `validateToken()` |
| `QuestController` | Фид KPI-панели | `actionIndex`, `actionDetail` | HTTP Basic, username + `User.TOKEN` |
| `InfoController` | Инфо о дилере + Telegram-боты | `actionIndex`, `actionSdToken`, `actionChangePassword` | без авторизации; Telegram-боты гейтят по членству в чате и `User.PHONE_NUMBER` |

### Действия `LicenseController`

15 действий, каждое защищено одной общей `const TOKEN`. Это рабочая лошадка модуля — каждый тенант в парке sd-main вызывает эти эндпоинты для синхронизации состояния лицензий. Полные схемы payload, порядок и побочные эффекты живут на отдельной странице workflow; эта таблица — только индекс.

| Действие | Метод | Используется для |
|---|---|---|
| `actionIndex` | POST | Возвращает строки лицензий для одного дилера |
| `actionIndexBatch` | POST | Возвращает строки лицензий для многих дилеров одним вызовом |
| `actionPackages` | POST | Список пакетов, доступных дилеру |
| `actionBotPackages` | POST | Список пакетов только для бота (подмножество пакетов, купленных через Telegram) |
| `actionHalfPackages` | POST | Пакеты обновления за полцены |
| `actionBuyPackages` | POST | Применяет покупку пакета. Логинит как `UserIdentity("sd","sd")` для записи Subscription |
| `actionChangePackage` | POST | Сменить текущий пакет на существующей подписке |
| `actionRevise` | POST | Сверка баланса после ручного вмешательства |
| `actionPayments` | POST | Список платежей для дилера |
| `actionCheckMin` | POST | Проверка соответствия минимальному балансу |
| `actionBonusPackages` | POST | Список бонусных пакетов |
| `actionExchangeable` | POST | Список обменных пар подписок |
| `actionExchange` | POST | Применить обмен подпиской. Логинит как `UserIdentity("sd","sd")` |
| `actionDistrRevise` | POST | Сверка по дистрибьютору |
| `actionDeleteOne` | POST | Удалить одну строку лицензии |

См. [workflow license-push](../workflows/license-push.md) для полной последовательности вызовов, семантики ретраев и роли константы `TOKEN`.

### Действия `HostController`

Поверхность телеметрии хостов. Bearer-токен авторизация плюс жёсткое отсечение, которое блокирует каждое действие, кроме `actionAuth` в пиковые часы (08:00 — 19:00 по серверному времени). Отсечение реализовано в `beforeAction`, вызывающем `checkPeakHours()`, который возвращает HTTP 403, если текущий час внутри окна.

| Действие | Метод | Что делает |
|---|---|---|
| `actionAuth` | POST | Вход по `LOGIN`/`PASSWORD` (md5), генерация свежего токена через `User::generateToken`, возврат его. Обходит гейт пиковых часов |
| `actionActiveHosts` | GET | Список всех `Diler` со `STATUS = STATUS_ACTIVE`. Возвращает `[id, host, domain]` на строку |
| `actionActivities` | GET | Fan-out коллектор. Для каждого активного хоста с доменом вызывает `{$host->DOMAIN}/api/analytics?date_from&date_to` через `curl_multi_*`, HTTP Basic с `billing:F0X86tLD...`. Собирает результаты и ошибки по хостам |
| `actionActivityByHost` | GET | Детали по хосту. Маршрутизирует в `/api/analytics/ordersByDay` или `/api/analytics/ordersByCategory` в зависимости от параметра `by` |

Детали авторизации: токен — это `User.TOKEN`, извлечённый из `Authorization: Bearer <token>`. Эта же колонка переиспользуется в `AppController::actionExecute`, `QuestController::validateCredentials` и других местах — поверните один и сломаете остальные.

### Действия `AppController`

Три действия, используемые легаси desktop-клиентом sd-app.

| Действие | Метод | Что делает |
|---|---|---|
| `actionAuth` | POST | Вход по `LOGIN`/`PASSWORD` (md5 сравнивается с `User.PASSWORD`). При успехе генерирует свежий токен через `User.generateToken`. Только POST |
| `actionGetPrinters` | GET | Возвращает всю таблицу `d0_printers` в JSON — id, model, dpi, width, char_per_line, char_encoding, charset_id. Без авторизации. Сохранено "потому что приложение агента всё ещё это использует" по inline-комментарию |
| `actionExecute` | POST | Принимает свободный `sql` и `token`. Валидирует токен по `User.TOKEN`, затем запускает SQL через `Yii::app()->db->createCommand`. Возвращает строки или сообщение об исключении. Минное поле безопасности — см. ниже |

### Действия `Api1CController`

| Действие | Метод | Что делает |
|---|---|---|
| `actionIndex` | POST | Проба здоровья. Вызывает `checkAuth`, затем возвращает успех |
| `actionAddCashless` | POST | Массовая вставка безналичных платежей. Тело — массив `{inn, payment_1c, amount, currency, date, comment}`. Валидация по строкам (inn непустой, amount > 0, валидная дата). Вставляет `Payment` на строку с `TYPE = TYPE_CASHLESS`. Возвращает ошибки по строкам |
| `actionGetSubscriptionsOld` | POST | Легаси-экспорт подписок по дате |
| `actionGetSubscriptions` | POST | Текущий экспорт подписок по дате. Возвращает плоские строки `Subscription`, используемые для сверки бухгалтером |

`checkAuth` читает `login`/`password` из заголовков или тела, ищет пользователя, вызывает `UserIdentity` для запуска сессии, и `_sendFailResponse(401, ...)` при промахе.

### Действия `ClickController`, `PaymeController`, `PaynetController`

Каждый шлюз экспонирует один `actionIndex` и диспетчеризует внутри. Глубокие потоки живут в [payment-gateways](../payment-gateways.md). Резюме:

| Контроллер | Что делает `actionIndex` |
|---|---|
| `ClickController` | Читает `$_REQUEST`. Вызывает `ClickTransaction::checkSign` против ключа мерчанта. Ветвится по `data['action']` — prepare создаёт `ClickTransaction(STATUS=PREPARE)`, confirm переключает его в `COMPLETE`, постит `Payment(TYPE=CLICKONLINE)`, вызывает `Diler::deleteLicense()`. Отправляет коды ошибок -1, -2, -4, -5, -6, -8, -9 по соглашению JSON-RPC |
| `PaymeController` | Импортирует `api.helpers.PaymeHelper` и вызывает `(new PaymeHelper())->run()`. Хелпер парсит JSON-RPC, диспетчеризует `CheckPerformTransaction`, `CreateTransaction`, `PerformTransaction`, `CancelTransaction` и т. д. HMAC проверяется внутри хелпера |
| `PaynetController` | Устанавливает `Content-Type: text/xml`, логинит как `UserIdentity("paynet")`, создаёт `SoapServer(PAYNET_WSDL_URL)` и привязывает `PaynetService` из `extensions/paynetuz` |

### Действия `SmsController`

`init()` запускается перед каждым действием — он логинит как фиксированного пользователя `sd`. Поэтому каждое действие эффективно работает с правами админа, и нет авторизации по вызывающему. Кто может достичь URL — тот может вызывать эти действия.

| Действие | Метод | Что делает |
|---|---|---|
| `actionPackages` | POST | Список строк `SmsPackage`, объединённых с валютой. Фильтр по `currency` |
| `actionCreateTemplate` | POST | Создать `SmsTemplate` для дилера |
| `actionCheckingTemplates` | POST | Проверить шаблоны против каталога провайдера |
| `actionBuySmsPackage` | POST | Продать SMS-пакет — уменьшить баланс, увеличить `Diler.SMS_COUNT` |
| `actionOne` | POST | Отправить одну SMS прямо сейчас |
| `actionSend` | POST | Запланировать пакетную отправку |
| `actionSendingForward` | POST | Переслать уже отправленные записи SMS провайдеру для повторной отправки |
| `actionBoughtSmsPackages` | POST | Список купленных дилером пакетов |
| `actionCallback` | POST | Вебхук DLR — провайдер вызывает это со статусом доставки по SMS |

### Действия `QuestController`

| Действие | Метод | Что делает |
|---|---|---|
| `actionIndex` | GET | Возвращает связку KPI `{price, idokon, ibox, np, churn, up-sall, net-sale, golden}`. Каждый калькулятор — приватный метод контроллера |
| `actionDetail` | POST | Drill-down для конкретного типа KPI. Сейчас реализован только `type=net-sale` |

Авторизация — HTTP Basic: заголовок `Authorization: Basic <base64>` декодируется в `username:token`. `username` совпадает с `User.LOGIN`, `token` совпадает с `User.TOKEN` точно (без хеширования). Пользователь должен быть активен.

### Действия `InfoController`

| Действие | Метод | Что делает |
|---|---|---|
| `actionIndex` | POST | Поиск дилера. Тело `{dealer_id, host}`. Откатывается к host'у, если `dealer_id` пустой. Возвращает `{id, host, domain, is_demo, status, db_name, db_status}` плюс `{max_id, min_id}` по всем дилерам |
| `actionSdToken` | POST | Вебхук Telegram-бота для бота "Get Token". Читает `php://input` как обновление Telegram, диспетчеризует `/start`, `/mychatid`, `Get Token`, поделиться контактом и команды названия дилера. При успехе выдаёт одночасовой SD-токен через `Distr::getSdToken` и отвечает deep-link'ом |
| `actionChangePassword` | POST | Вебхук Telegram-бота для бота сброса пароля. Идентифицирует пользователя по contact-share, генерирует свежий 10-символьный пароль, пишет его в `User.PASSWORD` (md5), отвечает паролем в открытом виде в спойлере. Логирует payload ответа в `/log/password/<USER_ID>.txt` |

Оба обработчика Telegram несут захардкоженные токены ботов в теле контроллера — см. [security landmines](../security-landmines.md).

## Точки взаимодействия с другими модулями

```mermaid
flowchart LR
  A[Тенанты sd-main] -->|константа TOKEN| L[LicenseController]
  A -->|md5 + token| App[AppController]
  C[Шлюз Click] -->|checkSign| Cl[ClickController]
  Pm[Шлюз Payme] -->|HMAC| Py[PaymeController]
  Pn[Шлюз Paynet] -->|SOAP| Pa[PaynetController]
  C1[Ночная задача 1С] -->|user+pass| C1c[Api1CController]
  Eskiz[Eskiz/Mobizon] -->|DLR| Sm[SmsController]
  Tg[Telegram-боты] -->|chat_id| In[InfoController]
  Sch[Внутренний планировщик] -->|Bearer token| Hc[HostController]
  Hc -->|HTTP Basic billing user| Tn[Все тенанты sd-main /api/analytics]
  Qd[Внешний дашборд KPI] -->|Basic auth| Q[QuestController]

  classDef api  fill:#dbeafe,stroke:#1e40af,color:#000
  classDef ext  fill:#fef3c7,stroke:#92400e,color:#000
  class L,App,Cl,Py,Pa,C1c,Sm,In,Hc,Q api
  class A,C,Pm,Pn,C1,Eskiz,Tg,Sch,Tn,Qd ext
```

- **Модуль `operation`** — писатель данных за большинством license-вызовов. `LicenseController::actionBuyPackages` открывает Yii-сессию как `sd` и затем диспетчеризует через модели `Subscription`, `Payment`, `Tariff`. См. [operation-payment](../workflows/operation-payment.md).
- **`Diler::deleteLicense`** вызывается из обработчиков Click, Payme и Paynet при confirm — это заставляет sd-main подобрать новый баланс при следующей проверке лицензии.
- **`NotifyCron` модуля `notification`** потребляет таблицу `notification`, в которую этот модуль напрямую не пишет — но `LicenseController::actionBuyPackages` отправляет мгновенные уведомления.
- **`Logger::writeLog2`** — стандартный лог запросов/ответов, используемый `ClickController`, `PaymeController` (косвенно) и `Api1CController` для аудитов соответствия.

## Подводные камни

- **`AppController::actionExecute` выполняет произвольный SQL.** Принимает `sql` и `token` как POST-поля и выполняет в БД биллинга. Валидность токена — единственный гейт. Любой, кто украл `User.TOKEN`, может слить или изменить всю БД биллинга. См. [security landmines](../security-landmines.md).
- **У `actionGetPrinters` вообще нет авторизации.** Возвращает всю таблицу `d0_printers` любому, кто может попасть на URL. Считайте URL публичным.
- **`LicenseController::TOKEN` — публично-доменная константа.** Она встроена в исходник `LicenseController.php` в открытом виде. Любая утечка репо утекает токен. Поворот требует обновления конфига `LicenseService` каждого тенанта sd-main.
- **Отсечение пиковых часов в `HostController`.** Каждое действие, кроме `actionAuth`, возвращает HTTP 403 между 08:00 и 19:00 по серверному времени. Вызовы, запланированные вне этого окна, успешны; внутри — тихо упадут с `"This API is not available during peak hours"`.
- **`HostController::actionActivities` несёт захардкоженный HTTP Basic credential** `billing:F0X86tLDJ6OgD6nDZx07SLOzQf5MqgQ8`, используемый для вызова `/api/analytics` на каждом тенанте. Поворот означает обновление авторизации контроллера `analytics` в sd-main.
- **`SmsController::init` логинит запрос как `sd`.** Каждое действие работает с правами админа. Авторизации на действие нет. Единственный гейт — доступность URL.
- **`InfoController::actionChangePassword` пишет производные от открытого текста пароли на диск** в `/log/password/<USER_ID>.txt`. Любой с shell-доступом может прочитать недавние события сброса пароля.
- **`MaintenanceController.php.absolute` намеренно инертен.** Суффикс `.absolute` исключает его из автозагрузки. Переименование в `.php` активирует любую логику очистки, которую он содержит — проверьте исходник перед этим.
- **Контроллеры платёжных шлюзов не выбрасывают исключения.** Они проглатывают ошибки и возвращают специфичные для шлюза JSON-коды. Сбои показываются в выводе `Logger::writeLog2`, не в логе приложения.

## См. также

- [Workflow license push](../workflows/license-push.md) — полный поток `LicenseController`
- [Платёжные шлюзы](../payment-gateways.md) — глубокие потоки Click, Payme, Paynet
- [Workflow платежа operation](../workflows/operation-payment.md) — жизненный цикл платежа за записями `Payment`
- [Auth and access](../auth-and-access.md) — как выдаются `UserIdentity` и `User.TOKEN`
- [Security landmines](../security-landmines.md) — эндпоинт SQL exec, захардкоженные токены, лог паролей в открытом виде
- [Notifications](../notifications.md) — система in-app и очередных уведомлений
- [модуль access](./access.md) — сетка прав, гейтящая немногие операции, вызываемые из этих обработчиков
