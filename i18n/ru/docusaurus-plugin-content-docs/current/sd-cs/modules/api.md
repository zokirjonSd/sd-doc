---
sidebar_position: 1
title: модуль api
audience: [engineering, integrators]
summary: Серверные эндпойнты, которые sd-cs предоставляет вышестоящим владельцам брендов, дистрибьюторам-партнёрам, биллингу и одному клиенту Vue-app v2.
topics: [sd-cs, api, integration, isellmore, cislink, pradata, lianeks]
---

# Модуль `api` sd-cs

Модуль `api` — это поверхность исходящих интеграций sd-cs. Большинство контроллеров
не обслуживают UI — они читают из БД дилеров (через соединение `dealer`,
см. [интеграция sd-cs - sd-main](../sd-main-integration.md)), генерируют
файл в формате, специфичном для партнёра, и либо отдают его по HTTP, либо
пушат партнёру. Несколько контроллеров — это служебные утилиты оператора
или вспомогательные эндпойнты для биллинга и мобильного Vue-клиента.

Двенадцать контроллеров, около 80 вызываемых действий в сумме. Ни один из них
не использует обычную сессионно-cookie аутентификацию — они выставляют
`checkIsGuest = false` и `checkAccess = false` и полагаются на сетевые меры
(IP-whitelist, приватный VPC, учётные данные на стороне партнёра) плюс
логику токенов в каждом контроллере, где это применимо.

## Ключевые возможности

| Возможность | Что делает | Вызывающая сторона |
|---|---|---|
| Партнёрские фиды данных | Генерируют TSV/CSV/text файлы в схеме, специфичной для партнёра | Дистрибьюторские интеграторы (Isellmore, Lianeks, Cislink, Pradata) |
| Мультиверсионный Isellmore | Четыре параллельные версии конвейера экспорта Isellmore живут бок о бок ради безопасной миграции | Платформа Isellmore |
| Mobile v2 RPC | JSON-RPC-эндпойнт с HMAC-токенами для мобильного Vue-клиента | sd-mobile / Vue-приложение |
| Утилиты оператора | Разовые действия обслуживания (бэкфилл типа цены, очистка логов, исправление фото) | HQ-инженер, иногда cron |
| Рукопожатие с биллингом | Возвращает дескриптор сервера country-sale для sd-billing | sd-billing |
| Аудит междилерского доступа | Строит единый отчёт назначений авторизации по всему дилеру | HQ-админ через UI |
| Telegram-отчёты | Отправляет регулярные сводки в Telegram-группу | cron |

## Папка

```
protected/modules/api/
  controllers/
    AccessReportController.php       (1 action)
    BillingController.php            (1 action)
    CislinkController.php            (5 actions)
    IsellmoreController.php          (14 actions)
    Isellmore2Controller.php         (13 actions)
    Isellmore3Controller.php         (14 actions)
    Isellmore4Controller.php         (14 actions)
    LianeksstockController.php       (7 actions)
    OperatorController.php           (6 actions)
    PradataController.php            (4 actions)
    TelegramReportController.php     (2 actions)
    V2Controller.php                 (1 action; 5 dispatched methods)
  views/                             # only for Index/Status admin pages
```

## Контроллеры

| Контроллер | Назначение | Действий | Вызывающая сторона / триггер | Аутентификация |
|---|---|---|---|---|
| `IsellmoreController` | Оригинальный экспорт для партнёра Isellmore. Генерирует клиентов, продукты, склады, остатки, продажи, возвраты, приходы в виде файлов `*.txt` в `/uploads/isellmore/` | 14 | Cron + pull со стороны Isellmore | Нет (ACL ФС + сеть) |
| `Isellmore2Controller` | Вариант для второго тенанта Isellmore или генерации схемы. Тот же набор действий минус `salesOrigin`, плюс `receiptVtorichka` | 13 | То же | Нет |
| `Isellmore3Controller` | Третий вариант добавляет `generateCheck` (проход аудита/валидации над сгенерированными файлами) | 14 | То же | Нет |
| `Isellmore4Controller` | Четвёртый вариант — сейчас самый новый из живых, зеркало v3 | 14 | То же | Нет |
| `LianeksstockController` | Та же идея для партнёра Lianeks. Выдаёт файлы продаж/возвратов/приходов/клиентов/продуктов/складов/остатков | 7 | Cron + pull со стороны Lianeks | Нет |
| `CislinkController` | Интеграция с дистрибьютором cislinkdts.com. Генерирует файлы локально, затем `actionUpload` отправляет их POST на `dapi.cislinkdts.com` | 5 (`index`, `status`, `log`, `generate`, `upload`) | Cron + UI status-страница | API-ключ партнёра (в конфиге) |
| `PradataController` | Интеграция с партнёром Pradata. `generateReport` пишет файл отчёта; `upload` пушит его | 4 | Cron | Нет |
| `V2Controller` | Единственный `actionIndex`, диспетчеризующий через поле `method` в стиле JSON-RPC: `login`, `getFilials`, `getAgent`, `getClient`, `getVisit`. Пагинация через `limit/page/total` | 1 + 5 | Мобильный Vue-клиент | Токен HMAC-SHA256, TTL 30 дней, `userId` + `token` на каждый запрос |
| `BillingController` | `actionStatus` возвращает `{status, url, code, type: "countrysale"}`, чтобы sd-billing мог зарегистрировать HQ-инстанс | 1 | sd-billing | Неявная (флаг `app=sdmanager`) |
| `OperatorController` | Разовые обслуживания: `fixPrices` (бэкфилл `OldPriceType`), `cleaner` (очистка `cs_dblog` старше 60/120 дней), `fixPhotos`, `fixAppleIcon`, `user`, `getRaw($year)` | 6 | HQ-инженер; `cleaner` может выполняться по cron | Нет (только админ-сеть) |
| `AccessReportController` | Единый дамп авторизации по всему дилеру: джойнит `authassignment` + `authitem` по каждому филиалу и выводит таблицу для аудита. Читает через соединение `dealer` | 1 | HQ-админ через UI | Обычная сессия |
| `TelegramReportController` | `index` рендерит UI конфигурации; `cron` строит дневную сводку продаж и постит её в Telegram-чат | 2 | Cron (`cron`), HQ-админ (`index`) | Нет для `cron`; сессия для `index` |

### Канонический набор действий Isellmore

Каждый `Isellmore*Controller` выставляет одну и ту же поверхность действий
(пути различаются именем контроллера):

| Действие | Выходной файл | Содержимое |
|---|---|---|
| `actionCustomers` | `customers.txt` | Одна TSV-подобная строка на клиента по всем филиалам |
| `actionProducts` | `products.txt` | Снимок каталога |
| `actionWarehouses` | `warehouses.txt` | Сопоставление филиал → склад |
| `actionStockbalance` | `stockbalance.txt` | Остатки на филиал |
| `actionSales` | `sales.txt` | Последние 5 дней оплаченных/доставленных заказов |
| `actionSalesOrigin` (только v1) | `salesOrigin.txt` | Фид продаж до перезаписи |
| `actionReturn` | `return.txt` | Возвраты |
| `actionReceipt` | `receipt.txt` | Приходы |
| `actionReceiptVtorichka` | `receipt_vtorichka.txt` | Приходы вторичных продаж |
| `actionChecksum` | `checksum.txt` | Контрольные суммы целостности файлов |
| `actionDocuments` | `documents.txt` | Индекс документов |
| `actionUploadToISM` | - | POST сгенерированных файлов на эндпойнт Isellmore |
| `actionUpload2` | - | Вариант пути загрузки |
| `actionGenerate` | - | Одноразовый драйвер, запускающий все генераторы по порядку |
| `actionGenerateCheck` (v3, v4) | - | Перезапускает генераторы в режиме dry-run и диффит относительно последнего хорошего вывода |

Большинство действий следуют одной форме: `setFilial($prefix)` на каждой
модели, чтобы маршрутизировать запрос через соединение `dealer`, затем
`addLineToFile()` для добавления TSV-строки.

## Заметные сценарии

### Ежедневный пуш Isellmore

```mermaid
flowchart LR
  A([cron: 02:00]) --> B[actionGenerate]
  B --> C[customers.txt + products.txt + ...]
  C --> D{checksum ok?}
  D -- yes --> E[actionUploadToISM]
  D -- no --> F[alert HQ ops]
  E --> G([Isellmore inbox])

  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success  fill:#dcfce7,stroke:#166534,color:#000
  classDef reject   fill:#fee2e2,stroke:#991b1b,color:#000
  classDef external fill:#f3f4f6,stroke:#374151,color:#000
  classDef cron     fill:#ede9fe,stroke:#6d28d9,color:#000
  class A cron
  class B,C,E action
  class D action
  class F reject
  class G external
```

### Рукопожатие аутентификации V2 RPC

1. Клиент POST-ит `{method: "login", auth: {login, password}}` на `/api/v2`.
2. `V2Controller::login` ищет HQ-пользователя, проверяет `hash` (bcrypt/argon),
   затем `dealer_password` (md5/legacy) как запасной вариант.
3. При успехе: возвращает `{userId: "d0_<id>", token: "<b64u(payload).b64u(sig)>"}`.
   Токен — HMAC-SHA256 над `header.payload` с секретом, TTL 30 дней,
   KID `salesdoc-v2`.
4. Все последующие запросы передают `{auth: {userId, token}, method, params, ...}`.
   `verifyToken()` пересчитывает HMAC и сравнивает через `hash_equals`.

`needAuth()` — это ворота для каждого метода, кроме `login`.

## Точки соприкосновения с другими модулями

- **Соединение `dealer`**: каждое действие Isellmore/Lianeks/Cislink/Pradata
  итерируется по `Filial::model()->findAll()` и переключает соединение
  dealer по каждому филиалу. См. [интеграция sd-cs - sd-main](../sd-main-integration.md).
- **`cs_dblog`**: `OperatorController::cleaner` очищает эту таблицу; запись
  аудит-лога для каждого межбазового чтения живёт здесь.
- **Таблица `User`**: V2Controller аутентифицируется по cs HQ user-таблице,
  но выдаёт идентификатор стиля `d0_<id>`, чтобы мобильный клиент мог
  делить одно пространство id с sd-main.
- **sd-billing**: `BillingController::status` — это эндпойнт рукопожатия,
  на который сервис биллинга стучится при провижининге инстанса country-sale.

## Подводные камни

- **Четыре параллельных контроллера Isellmore**: специально живут бок о бок,
  пока партнёрские тенанты мигрируют. При патче схемы для одного — спросите,
  на какую версию запинан каждый тенант, прежде чем менять остальные.
- **Нет аутентификации, by design**: большинство контроллеров работают с
  `checkIsGuest = false; checkAccess = false;`. Защита — это IP-whitelist
  на обратном прокси плюс то, что эндпойнты пишут в пути ФС, которые
  партнёр забирает по отдельному каналу. Если выставить что-то из этого
  на публичный хост без файервола — утекают данные каждого дилера.
- **`actionGenerate` тяжёлый**: запускает каждое суб-действие последовательно
  по каждому филиалу. На развёртывании с 30 филиалами ожидайте 5-10 минут
  wall clock. Не триггерьте из обработчика запроса с обычным таймаутом —
  запускайте из CLI или из cron-воркера с длинным таймаутом.
- **`emulatePrepare = true`** обязателен на соединении dealer в каждом цикле;
  без него — тихие сбои, когда филиалы на старых версиях MySQL.
- **TelegramReport.cron** сам планирует себя, читая массивы `times` и
  `days` — любое изменение этих констант вступает в силу на следующем
  тике cron, деплой не нужен.
- **Ротация секрета V2-токена**: ротация `getSecret()` инвалидирует
  все непросроченные мобильные токены. Запланируйте окно принудительного
  ре-логина.

## Смотрите также

- [интеграция sd-cs - sd-main](../sd-main-integration.md)
- [Подключение нескольких БД sd-cs](../multi-db.md)
- [Безопасность - аутентификация и роли](../../security/auth-and-roles.md)
- [модуль api3](./api3.md)
