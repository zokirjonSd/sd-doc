---
sidebar_position: 2
title: модуль api3
audience: [engineering, integrators, mobile]
summary: JSON-RPC эндпойнт для мобильного приложения sd-manager. Один ManagerController, десять диспетчируемых методов, телефонная аутентификация за IP-whitelist.
topics: [sd-cs, api3, manager-app, json-rpc, mobile]
---

# Модуль `api3` sd-cs

`api3` — это JSON-RPC бэкенд для мобильного приложения `sdmanager`,
которым пользуются менеджеры владельцев брендов, чтобы инспектировать
продажи, балансы, склады и KPI по каждому дилеру в стране. У него ровно
один контроллер с одним HTTP-вызываемым действием; всё остальное
диспетчеризуется внутри процесса через поле `method` JSON-RPC конверта.

Модуль сидит за IP-whitelist — только прокси sdmanager.salesdoc.uz
(сейчас `37.143.15.206` и `178.218.201.191`) могут аутентифицироваться.
Аутентификация на запрос — по номеру телефона против HQ-таблицы `User`,
ограничено ролями `ROLE_ADMIN` и `ROLE_MANAGER`.

## Ключевые возможности

| Возможность | Что делает | Роли владельцев |
|---|---|---|
| Логин по телефону | Проверяет, что телефон звонящего существует, активен и имеет роль менеджера; логинит его в Yii-сессию | admin, manager |
| Дневная сводка | По-дневные продажи, возвраты и трекинг плана для выбранных дилеров | admin, manager |
| Drilldown по продажам | Продажи по периоду и измерению (филиал, агент, клиент, продукт) | admin, manager |
| Складской вид | Остатки агрегированы по выбранным дилерам | admin, manager |
| Информация по клиенту | Деталь по одному клиенту в БД дилера | admin, manager |
| Чтение CS-пивотов | `dataCS`, `saleReportCS`, `getProductsCS` читают предварительно собранные HQ-пивоты (`cs_*`), без циклов по дилерам | admin, manager |
| Открытый CORS | `Access-Control-Allow-Origin: *`, чтобы мобильная оболочка могла вызвать с любого origin | - |

## Папка

```
protected/modules/api3/
  controllers/
    ManagerController.php   (1 action, 10 dispatched RPC methods)
```

## Контроллеры

| Контроллер | Назначение | Действий | Аутентификация |
|---|---|---|---|
| `ManagerController` | Единая точка входа JSON-RPC. Наследует `JsonRPCController` (крошечный диспетчер платформы). Валидирует запрос, проверяет IP-whitelist + телефон, затем вызывает названный приватный метод | 1 | Совпадение телефона в `cs_user` + IP-whitelist + токен `JsonRPCController::checkAuth` |

## Единственное действие

| | |
|---|---|
| Маршрут | `POST /api3/manager` (`actionIndex` в `ManagerController`) |
| Content-Type | `application/json` |
| CORS | Полностью открыт (`*`), `GET, POST, OPTIONS`, заголовки `Content-Type, Authorization` |
| Тело | В стиле JSON-RPC 2.0: `{"id": <n>, "method": "<name>", "params": { ... }}` |
| Диспетч | `actionIndex` -> validate -> `checkAuth(method)` -> `$this->{$method}($data)` |
| Конверт ошибок | `{code: <int>, message: <string>}` через `JsonRPCController::fail()` |

Если `method` не в allowlist (приватный метод `methods()`):

```json
{"code": -32601, "message": "Method not found"}
```

### Таблица методов

| `method` | Назначение | Требует логин | Заметки |
|---|---|---|---|
| `authByPhone` | Bootstrap-логин по номеру телефона. Настраивает `UserIdentity` и логинит в Yii-сессию на время запроса | нет | Только для allowlisted REMOTE_ADDR |
| `daily` | Дневные продажи / возвраты / план для выбранных дилеров и диапазона дат | да | Использует кеш `dataCS`, когда доступен |
| `sales` | Drilldown по продажам (период + филиал + агент + клиент + продукт) | да | Самый тяжёлый метод |
| `warehouse` | Остатки на складе по выбранным дилерам | да | |
| `balance` | Итоги дебиторской / кредиторской | да | |
| `clientInfo` | Страница детали по одному клиенту | да | |
| `dataCS` | Читает напрямую преднастроенные sd-cs пивоты (`cs_*`) | да | Избегает циклов по дилерам |
| `saleReportCS` | Отчёт по продажам из пивотных таблиц `cs_*` | да | |
| `getProductsCS` | Проекция каталога из `cs_*` | да | Автосворачивается в категорийный вид, когда количество продуктов больше `productCount` (по умолчанию 60) |
| `checking` | Метод health/diag для мобильного приложения | да | |

### Поток аутентификации

```mermaid
sequenceDiagram
  participant App as sdmanager app
  participant Proxy as sdmanager.salesdoc.uz
  participant CS as sd-cs /api3/manager
  participant DB as cs_user

  App->>Proxy: POST { method: "authByPhone", params: { phone } }
  Proxy->>CS: forward (REMOTE_ADDR = allowlisted proxy)
  CS->>CS: actionIndex - validData - checkAuth("authByPhone")
  CS->>CS: IP in [37.143.15.206, 178.218.201.191] ?
  CS->>DB: User.findByAttributes({phone})
  DB-->>CS: user row
  CS->>CS: user.active and role in [ADMIN, MANAGER]
  CS->>CS: UserIdentity.authenticate + Yii session login
  CS-->>App: { result: { ok: true, token: ... } }

  App->>CS: POST { method: "sales", params: { ... }, token }
  CS->>CS: parent.checkAuth - phone match - role check
  CS->>CS: dispatch sales()
  CS-->>App: { result: { ... } }
```

### Коды ошибок

| Код | Смысл |
|---|---|
| `-32601` | Метод не найден |
| `-40100` | Пользователь не найден (нет строки `cs_user` с этим телефоном) |
| `-40102` | Пользователь неактивен |
| `-40103` | У пользователя нет роли ADMIN/MANAGER |
| `-40104` | Удалённый IP не в allowlist (`<ip>: this server does not have access`) |

## Точки соприкосновения с другими модулями

- **HQ-таблица `User`**: идентификация — это поле `phone` пользователя, не его
  логин. Телефон — это ключ join'а и с базой мобильного приложения. См.
  [модуль user](./user.md).
- **Пивоты `cs_*`**: `dataCS`, `saleReportCS` и `getProductsCS` полностью
  пропускают цикл по дилерам и читают из пивотных таблиц, подготовленных
  модулем `pivot`. Быстрее, но настолько свежие, насколько свежа последняя
  пересборка пивота.
- **Соединение `dealer`**: `daily`, `sales`, `warehouse`, `balance`,
  `clientInfo` используют канонический цикл по дилерам (см.
  [интеграция sd-cs - sd-main](../sd-main-integration.md)). Могут быть
  медленными на больших страновых развёртываниях.
- **`api/V2Controller`**: связанный, но отдельный RPC-стилевой эндпойнт
  для другого мобильного приложения. Кода они не разделяют. См.
  [модуль api](./api.md).

## Подводные камни

- **IP-whitelist захардкоден.** Два IP менеджер-прокси живут как
  литеральный массив в `authByPhone()`. Перемещение прокси означает
  изменение кода и деплой.
- **`getProductsCS` сворачивается по размеру.** Когда результат был бы
  больше `productCount` (по умолчанию 60) продуктов, контроллер молча
  переключается на агрегацию по уровню категории. Мобильное приложение
  это ожидает — не меняйте порог без согласования.
- **Диспетчер доверяет имени метода.** `$this->{$method}($data)`
  вызывается через динамический диспетч после единственной проверки
  `in_array` против `methods()`. Добавление нового приватного метода,
  которого нет в `methods()`, безопасно; переименование существующего
  приватного метода без обновления `methods()` — это тихая поломка.
- **Уникальность телефона не enforced** на уровне БД. Если две строки
  `cs_user` имеют один телефон, `findByAttributes` вернёт первую —
  которая может быть не тем оператором, кто фактически отправил запрос.
- **CORS полностью открыт.** Любой origin может POST'ить на этот эндпойнт
  и зондировать валидные телефоны. IP-whitelist — единственное, что это
  останавливает.

## Смотрите также

- [модуль api](./api.md) - сестринский модуль с V2Controller (другой
  мобильный клиент, другая схема аутентификации)
- [модуль user](./user.md) - таблица `cs_user`, к которой обращается `authByPhone`
- [интеграция sd-cs - sd-main](../sd-main-integration.md) - паттерн
  междилерского чтения, используемый тяжёлыми RPC-методами
- [Безопасность - аутентификация и роли](../../security/auth-and-roles.md)
