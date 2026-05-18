---
sidebar_position: 4
title: Настройки sd-billing
audience: Backend-инженеры, ops, поддержка
summary: Все статические конфигурационные файлы, динамические настройки, per-user флаги и захардкоженные переключатели, меняющие поведение внутри вендорской биллинг-платформы.
topics: [settings, toggles, billing, sd-billing, configuration, flags, catalog]
---

# sd-billing — каталог настроек

Биллинг-платформа (`sd-billing`) — это вендорское админ-приложение: оно управляет тенантами, лицензиями, платежами, подписками и межтенантными распределениями. В отличие от sd-main, она **не имеет runtime-хранилища `params.json`** и таблицы `ServerSettings`. Поведение формируется четырьмя слоями:

1. **Статические конфигурационные файлы** под `protected/config/` — их изменение требует редеплоя.
2. **Динамические настройки**, редактируемые через CRUD UI модуля `setting` — валюты, классификации, города, системный лог.
3. **Per-user флаги** на строке `User` — в первую очередь `ACCESS_CASHBOX`, глобальный override кассы.
4. **Захардкоженные type-константы** на ключевых моделях — `Payment::TYPE_*`, `NotifyCron::TYPE_*`, `Subscription::DELETED_*` — работающие как enum’ы, но также как feature-gate’ы.

Плюс один заметный runtime-«рычаг»: **`HostController` отклоняет каждый non-auth API-вызов в peak-часы (08:00–19:00 серверного времени)**, чтобы держать этот endpoint вне рабочего дня.

## Как читать эту страницу

Если вы пришли с вопросом…

| Вопрос | Идите к |
|--------|---------|
| «Где сменить курс валюты?» | [Динамические настройки — модуль `setting`](#dynamic-settings--the-setting-module) (`CurrencyController`) |
| «Почему этот пользователь видит все кассы?» | [Per-user флаги](#per-user-flags) (`ACCESS_CASHBOX`) |
| «Почему аналитический агрегатор получает 403?» | [Operational toggles — peak-hour](#peak-hour-cutoff-in-hostcontroller) |
| «В чём разница между лицензионным платежом и сервисным?» | [Захардкоженные type-константы — Payment](#payment-protectedmodelspaymentphp) |
| «Почему эта роль наследуется от той?» | [Дерево ролей](#role-tree-authphp) |
| «Откуда берётся строка подключения к БД?» | [Статический конфиг — `protected/config/`](#static-config--protectedconfig) (`db.php`) |
| «Какой cron обрабатывает удаление лицензии?» | [Захардкоженные type-константы — NotifyCron](#notifycron-protectedmodelsnotifycronphp) (`TYPE_LICENSE_DELETE`) |

## Статический конфиг — `protected/config/`

Каждый файл — Yii 1 массив, мержащийся при bootstrap’е приложения. Изменения требуют редеплоя контейнера.

| Файл | Назначение | На что влияет его изменение |
|------|------------|-----------------------------|
| `main.php` | Bootstrap web-приложения — модули, компоненты, URL-правила, log-маршруты, дефолтные params | Список регистрации модулей (`api`, `sms`, `bonus`, `access`, `report`, `partner`, `cashbox`, `setting`, `dashboard`, `operation`, `notification`, `directory`, `dbservice`). Добавление или удаление модуля из этого списка отключает все контроллеры под ним. |
| `console.php` | Bootstrap CLI — те же компоненты + маппинг `MigrateCommand` | Cron-задания и команды `yiic`. Console-приложение читает `db-console.php` вместо `db.php`. |
| `db.php` | Web-подключение к БД. Читает каждое значение из env-переменных: `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`. Fallback’и: `mysql:3306/billing`, user `root`, пустой пароль. `tablePrefix` — `d0_`. | Всё. Legacy-захардкоженные local-dev креды закомментированы в конце файла. |
| `db-console.php` | Подключение к БД для console | Доступ к БД только для cron. Обычно идентичен `db.php` в production. |
| `_db.php` | Отключённый шаблон | Ничего. Сохранён для справки. |
| `auth.php` | Полное Yii RBAC дерево ролей — роли 1–10 со своим наследованием | Кто-от-кого наследует для billing-ролей. См. таблицу ролей ниже. Используется только `PhpAuthManager`. |

### `params` в main.php

Application params в конце `main.php` минимальны:

| Ключ | Default | Где читается |
|------|---------|--------------|
| `adminEmail` | `sherzod.usmon.91@gmail.com` | уведомления об ошибках / падении cron |
| `dbPrefix` | `d0_` | хелперы, собирающие raw SQL по тенантским БД |
| `dbName` | `billing` | контекст логирования |

Они статические — нет UI для их редактирования.

### Дерево ролей (`auth.php`)

| ID роли | Название | Наследует от |
|---------|----------|--------------|
| `1` | Super Administrator | `2` |
| `2` | Administrator Filial | `3` |
| `3` | Администратор (Admin) | `4` |
| `4` | Менеджер (Manager) | guest |
| `5` | Оператор (Operator) | guest |
| `6` | API | guest |
| `7` | Продавец (Sale) | guest |
| `8` | Ментор (Mentor) | `7` |
| `9` | Ключевой менеджер (Key account) | `4` |
| `10` | Партнер (Partner) | guest |

Эти ID сопоставляются с `User.ROLE` (константы `ROLE_ADMIN = 3`, `ROLE_MANAGER = 4`, `ROLE_OPERATOR = 5`, `ROLE_API = 6`, `ROLE_SALE = 7`, `ROLE_MENTOR = 8`, `ROLE_KEY_ACCOUNT = 9`, `ROLE_PARTNER = 10` в `protected/models/User.php`).

## Динамические настройки — модуль `setting`

Модуль `setting` экспонирует CRUD-страницы для справочных данных, которые билинг-админ редактирует в runtime. Источник: `protected/modules/setting/controllers/`. Разрешения проверяются через `Access::check('operation.<name>', Access::SHOW|CREATE|UPDATE|DELETE)` — см. [Безопасность / RBAC](/docs/security/rbac).

| Контроллер | UI-метка | Базовая таблица | Чем управляет | Операция RBAC |
|------------|----------|-----------------|---------------|---------------|
| `CityController` | Города | `d0_city` | Справочный список городов, используемый тенантами при создании адресов и маршрутизации квитанций | `operation.setting.city` |
| `CountryController` | Страны | `d0_country` | Список стран, привязанный к валютам и налоговым режимам | `operation.setting.country` |
| `CurrencyController` | Валюты | `d0_currency` | Справочная таблица валют — код, символ, курс к базовой. Изменения здесь приходят на каждый тенант через directory-sync | `operation.setting.currency` |
| `ClassificationController` | Классификации | `d0_classification` | Метки классификации тенантов, используемые в отчётах партнёрской стороны | `operation.setting.classification` |
| `SystemLogController` | Системный лог | `d0_system_log` | Read-only просмотрщик аудит-лога. Без действий записи | `operation.setting.systemLog` |
| `UserController` | Пользователи (каталог) | `d0_user` | Список биллинг-пользователей — создание, обновление, удаление токенов, назначение ролей | `operation.setting.user` |
| `ViewController` | View-оболочка | — | Layout-хост для табовой навигации секции; сам по себе не настройка | — |

Модуль `setting` также имеет пять подэкшенов под `actions/user/`:
`GetUsersAction`, `GetRolesAction`, `CreateUserAction`, `UpdateUserAction`, `CreateTokenAction`. Token-экшен выдаёт API-ключ, возвращаемый билинг-пользователю — политики ротации нет, кроме как удалить и пересоздать вручную.

```mermaid
flowchart LR
    A[Billing admin] --> B[Settings → Currencies]
    B --> C[CurrencyController]
    C --> D[d0_currency row updated]
    D --> E[Read by partner / cashbox /<br/>operation modules at the next request]
    F[Billing admin] --> G[Settings → Users]
    G --> H[UserController → Create]
    H --> I[d0_user row inserted]
    I --> J{ROLE field}
    J --> K[Yii authManager loads auth.php<br/>and resolves role hierarchy]
```

## Per-user флаги

Они живут на строке `User` (`protected/models/User.php`) и работают как feature-gate’ы, которые админ переключает индивидуально.

| Поле | Тип | Эффект |
|------|-----|--------|
| `ACCESS_CASHBOX` | int 0/1 | **Глобальный override кассы.** Когда `1`, пользователь видит и оперирует каждую кассу независимо от владения. Читается в `protected/modules/operation/controllers/PaymentController.php` на строках 36 и 168 — либо пользователь владеет кассой (`$user->USER_ID == $cashbox["ownerId"]`), либо установлен этот флаг, иначе касса фильтруется. Хелпер `User::hasFullCashboxAccess()` оборачивает проверку (строка 121 в `User.php`). |
| `ROLE` | int | Указатель в ID ролей `auth.php`. Управляет наследованием Yii authManager. |
| `STATUS` | int | Активен / неактивен — неактивные пользователи не могут войти. |

Нет переключателя «заблокировать конкретные кассы» — модель работает по allow-list-by-ownership, с `ACCESS_CASHBOX = 1` как master bypass. Используйте экономно; аудиторы это помечают.

## Захардкоженные type-константы

Это константы классов на ключевых моделях. Их нельзя редактировать из UI — изменения кода требуют деплоя. Но они ведут себя как настройки, потому что несколько контроллеров обрабатывают конкретные значения как особый случай.

### `Payment` (`protected/models/Payment.php`)

| Константа | Значение | Смысл | Поведение |
|-----------|----------|-------|-----------|
| `TYPE_CASH` | `1` | Нал | Стандартная кассовая квитанция |
| `TYPE_CASHLESS` | `2` | Безнал | Стандартная безналичная квитанция |
| `TYPE_P2PCLICK` | `3` | P2P Click | Перевод карта-к-карте через Click |
| `TYPE_LICENSE` | `10` | Лицензия | Исключён из `Payment::getTypes()` для оператора — только партнёр / система могут создавать лицензионные платежи. Исключён в `Payment.php` строка 273. |
| `TYPE_DISTRIBUTE` | `11` | Распределение | Межтенантный баланс-перевод. Исключён из списка типов оператора (строка 274) и из списка касс (строка 303). |
| `TYPE_PAYMEONLINE` | `12` | Online Payme | Только провайдер-webhook |
| `TYPE_CLICKONLINE` | `13` | Online Click | Только провайдер-webhook |
| `TYPE_SERVICE` | `14` | Услуга (service fee) | Исключён из списка оператора (строка 275). Используется системой для записи поддержки / сервисных платежей. |
| `TYPE_PAYNETONLINE` | `15` | Online Paynet | Только провайдер-webhook |
| `TYPE_MBANK` | `16` | MBANK (KG) | Онлайн-провайдер, специфичный для Кыргызстана |

**Почему это важно как настройка:** типы 10, 11 и 14 защищены. Даже если UI-баг позволил бы их отправить, базовые списки типов их скрывают — добавление нового license-style платежа требует редактирования вызовов `unset()` в `Payment::getTypes()`. И наоборот: чтобы открыть существующему тенанту distribute-платежи в UI, надо удалить `unset` для `TYPE_DISTRIBUTE`.

### `NotifyCron` (`protected/models/NotifyCron.php`)

| Константа | Значение | Используется для |
|-----------|----------|------------------|
| `STATUS_DEFAULT` | `0` | Cron-строка в очереди, не выполняется |
| `STATUS_RUN` | `1` | Cron-строка сейчас выполняется — используется как lock против конкурентных запусков |
| `TYPE_TELEGRAM` | `'telegram'` | Исходящее уведомление Telegram-бота (предупреждения об истечении лицензии) |
| `TYPE_LICENSE_DELETE` | `'license_delete'` | Запланированное удаление тенанта после grace-периода после истечения лицензии |
| `TYPE_VISIT_WRITE` | `'visit_write'` | Cron, который записывает обратно агрегаты визитов из тенантских БД |

Cron-диспетчер читает строки по `type` и направляет в соответствующий обработчик. Добавление нового типа cron означает редактирование `NotifyCron` плюс диспетчера в `commands/`.

**Протокол lock’а:** диспетчер переводит `STATUS_DEFAULT` в `STATUS_RUN` перед вызовом обработчика и обратно в `STATUS_DEFAULT` (или удаляет строку) по завершении. Строка, застрявшая в `STATUS_RUN`, указывает на упавший прошлый запуск — ручной перевод обратно безопасен, если обработчик завершился внешне.

### `Subscription` (`protected/models/Subscription.php`)

| Константа | Значение | Смысл |
|-----------|----------|-------|
| `DELETED_DEFAULT` | `0` | Подписка логически удалена / неактивна |
| `DELETED_ACTIVE` | `1` | Подписка активна и считается в лицензионном использовании тенанта |

Soft-delete-паттерн: строки переключаются, никогда не удаляются. Запросы подсчёта лицензий фильтруют по `DELETED = 1`.

**Операционное замечание:** таблица `Subscription` растёт монотонно. Тенант, проциклировавший много lic-тарифов, оставляет за собой по строке на цикл с `DELETED = 0`. UI license-overview группирует по тенанту + тарифу и показывает только активную строку, но базовая таблица — полная история. Полезно для биллинговых аудитов; ожидайте, что она будет большой на долгоживущих инсталляциях.

## Operational toggles — peak-hour и захардкоженные креды

### Peak-hour cutoff в `HostController`

`protected/modules/api/controllers/HostController.php` переопределяет `beforeAction()`. Для любого экшена **кроме** `auth` он вызывает `checkPeakHours()`, который отклоняет запрос с HTTP 403 и сообщением `"This API is not available during peak hours (08:00-19:00)"`, когда серверный час между 8 и 19.

```php
protected function checkPeakHours() {
    $currentHour = (int)date('H');
    if ($currentHour >= 8 && $currentHour < 19) {
        $this->response([
            "success" => false,
            "message" => "This API is not available during peak hours (08:00-19:00)"
        ], 403);
    }
}
```

**Следствия:**

- Часовой пояс сервера имеет значение — используется PHP `date('H')`, который уважает env `TZ` контейнера. Сконфигурируйте `TZ` неверно — cutoff сдвинется.
- Экшен `auth` исключён, поэтому клиенты могут получать токены в течение дня. Они просто не могут вызвать `activeHosts`, `activities` и т. д.
- UI-переключателя нет. Чтобы отключить cutoff — закомментируйте вызов `checkPeakHours()` в `beforeAction()` и редеплойте.
- Cutoff применяется только к экшенам `api/host/*`. Другие модули (`operation`, `partner`, `cashbox` и т. д.) игнорируют. Межтенантные платежные post’ы и партнёрские distribution-синхронизации работают в течение дня.
- Затронутые экшены включают `activeHosts`, `activities`, `analyticsReport` и любой будущий HostController-экшен, явно не отказавшийся.

### Захардкоженные HTTP Basic креды в `actionActivities`

В том же контроллере `actionActivities` выполняет multi-curl fan-out по каждому активному дилеру и передаёт захардкоженный Basic auth header:

```
CURLOPT_USERPWD => "billing:F0X86tLDJ6OgD6nDZx07SLOzQf5MqgQ8"
```

Источник: строка 80 в `HostController.php`. Каждый тенантский API должен принимать именно эти креды, чтобы аналитический агрегатор работал. Ротация — это координация деплоя на каждом тенанте.

**Defence in depth здесь практически нулевая** — креды в репозитории, схема auth — Basic поверх любого транспорта, который тенант экспонирует (HTTPS в production, HTTP в lab-инсталляциях), и нет каденса ротации. Относитесь к аналитическому endpoint на каждом тенанте примерно как к «миру-читаемому» и никогда не кладите туда чувствительные сырые данные. Агрегатор должен извлекать только сводные метрики.

### Другие особенности в том же контроллере

| Что | Где | Заметки |
|-----|-----|---------|
| Таймаут `curl_multi_exec` | `CURLOPT_TIMEOUT => 300` на handle | Пять-минутный потолок per-host. Медленные тенанты стопорят агрегатор. |
| Пропуск пустого домена | в начале цикла | Хосты без значения `DOMAIN` молча пропускаются. Полезно для staging-дилеров. |
| Валидация токена | `validateToken()` вызывается на каждом non-auth экшене перед peak-hour gate | Модель токена — JWT-стиль — см. `User::getToken()`. Нет flow обновления; токены истекают, когда secret строки User ротируется. |

## Gotchas

- **Нет `params.json`** — любой вопрос «включена ли фича X?» в sd-billing отвечается либо (а) через `if` по флагу `Payment::TYPE_*` / `User::ACCESS_CASHBOX`, либо (б) наличием/отсутствием строки в справочной таблице. Центрального JSON-файла, как у sd-main, нет.
- **Модуль `setting` — только admin.** Все пять CRUD-контроллеров защищены операциями `operation.setting.<name>`. Пользователь без этих операций, назначенных через `AccessUser`, не видит пунктов меню.
- **`ACCESS_CASHBOX = 1` тихо мощный.** Это единственный флаг, позволяющий не-админу перечислить каждую кассу в биллинговой БД. Аудиторы должны периодически сэмплировать ненулевые значения.
- **Distribute-платежи (`TYPE_DISTRIBUTE = 11`) никогда не появляются в UI оператора.** Если партнёр сообщает «не могу записать распределение», подтвердите, что у него админ-права — ручной маршрут идёт через отдельный distribution-endpoint, а не через экран кассовых платежей.
- **Peak-hours ломают аналитический агрегатор.** Если HQ cron sd-main пытается вызвать `activeHosts` sd-billing между 08:00 и 19:00 серверного времени — получит HTTP 403. Планируйте его на нерабочие часы.
- **Захардкоженные Basic-креды — шаг онбординга тенанта.** Новый тенант, чей API отклоняет `billing:F0X86tLDJ6OgD6nDZx07SLOzQf5MqgQ8`, невидим для аналитического агрегатора. Проверьте, ударив по `/api/analytics` напрямую curl’ом.
- **Префикс таблицы `d0_` захардкожен в двух местах** — и в `main.php` params, и в `tablePrefix` `db.php`. Изменение одного без другого оставит raw-SQL-запросы в `Access::like()` и других местах указывающими на неверные таблицы.
- **ID ролей в `auth.php` — целые числа, но хранятся как строки в массиве.** Ключи `'1'` … `'10'`, не `1`…`10`. Слабое сравнение PHP это скрывает, но строгое расширение authManager — нет.
- **`Subscription::DELETED_*` инвертирован относительно `Payment::DELETED`** в некоторых тенантских БД — billing использует `1 = active, 0 = deleted`, а старые тенантские таблицы иногда используют обратное. Всегда сверяйтесь с константами модели, не интуицией.
- **Нет версии у курсов валют.** Редактирование `d0_currency.rate` перезаписывает на месте — истории нет. Системный лог sd-billing записывает только сам факт обновления, не значения до/после. Захватывайте до/после в side-скрипте, если изменение курса спорно.
- **Контроллер `setting/view` обслуживает layout, не данные.** Удар по его URL’ам напрямую отрендерит пустую оболочку. Всегда заходите через именованные табы (`/setting/currency`, `/setting/city` и т. д.).
- **`PhpAuthManager` читает `auth.php` на каждом запросе** — кэша нет. Изменение наследования ролей требует только правки файла (без шага clear-cache), но также означает, что мисс-правка вступает в силу немедленно и может заблокировать админов. Держите checked-in копию в version control и никогда не правьте на боевой машине.
- **`enableProfiling` и `enableParamLogging` в `db.php` — `false`.** Включение любого для диагностики безопасно, но многословно — Yii пишет каждый запрос в лог фреймворка, и время ответа становится медленнее из «DB query» или «log flush». Отключайте их перед уходом.
- **`defaultRoles` у `PhpAuthManager` — `['guest']`.** Любой пользователь, у которого `ROLE` — `null`, `0` или что-то не из `auth.php`, считается guest’ом и молча блокируется от любых защищённых действий. Диагностируйте «пользователь не видит меню», проверив сначала `User.ROLE`.

## Cross-walk: по симптому

| Симптом | Сначала смотрите | Затем |
|---------|------------------|-------|
| «Курс валюты неверный на тенанте» | Строку `d0_currency` через `CurrencyController` | Подтвердите, что directory-sync тенанта запускался после правки |
| «Список касс пуст для пользователя» | `User.ACCESS_CASHBOX` + владение хотя бы одной кассой | Затем гранты пользователя `operation.operation.payment.*` |
| «License-delete cron не сработал» | Строки `d0_notify_cron` с `type = 'license_delete'` и `status = 0` | Затем логи cron-воркера; проверьте на застрявшие `status = 1` от упавшего прошлого запуска |
| «Distribution-платёж исчез» | Был ли в UI оператора виден `TYPE_DISTRIBUTE` (не должен) | Затем лог distribution модуля партнёра |
| «Аналитический агрегатор возвращает 0 хостов» | Фильтр `Diler::STATUS = ACTIVE` | Затем ответ каждого тенанта на Basic auth `billing:F0X...` |
| «Счёт подписок неверный» | `Subscription.DELETED` — `1` для активных, не `0` | Подтвердите, что count-запрос фильтрует по `DELETED = 1` |
| «Наследование ролей ведёт себя странно» | Структура массива `auth.php` — ключи строки, не int’ы | Затем type-coercion значения `ROLE` пользователя |

## Поуровневая ментальная модель

```mermaid
flowchart TB
    subgraph STATIC["Static (deploy to change)"]
        A1[protected/config/main.php<br/>modules + components]
        A2[protected/config/db.php<br/>env-driven DSN]
        A3[protected/config/auth.php<br/>role tree]
    end
    subgraph DYNAMIC["Dynamic (UI-editable)"]
        B1[d0_currency · CurrencyController]
        B2[d0_city · CityController]
        B3[d0_country · CountryController]
        B4[d0_classification · ClassificationController]
        B5[d0_user · UserController]
    end
    subgraph FLAGS["Per-user flags (admin-edited)"]
        C1[User.ACCESS_CASHBOX]
        C2[User.ROLE]
        C3[User.STATUS]
    end
    subgraph CONST["Code constants (deploy to change)"]
        D1[Payment::TYPE_* gates]
        D2[NotifyCron::TYPE_* + STATUS_*]
        D3[Subscription::DELETED_*]
    end
    subgraph RUNTIME["Runtime gates"]
        E1[HostController peak-hour 08-19]
        E2[Hardcoded Basic creds]
    end
    STATIC --> APP[Billing app]
    DYNAMIC --> APP
    FLAGS --> APP
    CONST --> APP
    RUNTIME --> APP
```

## См. также

- [`sd-billing` модули / setting](/docs/sd-billing) — модульные описания и скриншоты
- [`sd-main` серверные настройки](./sd-main-server-settings.md) — гораздо больший слой настроек на стороне тенанта
- [Безопасность / RBAC](/docs/security/rbac) — строки операций, защищающие каждый `setting`-экшен
- [Архитектура / конфигурация](/docs/project/configuration) — полный пофайловый разбор конфигурации по трём проектам
- [Жизненный цикл лицензии → тенанта](/docs/concepts/license-lifecycle) — как `Subscription::DELETED_*` взаимодействует с license-delete cron’ом
- [Индекс каталога настроек](./index.md)
