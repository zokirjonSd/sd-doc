---
sidebar_position: 3
title: модуль user
audience: [engineering, hq-admin, security]
summary: Управление HQ-пользователями, логин, редактор ролей/разрешений RBAC и write-through из cs_user в d0_user, синхронизирующий дилерские логины с HQ.
topics: [sd-cs, user, auth, rbac, access-control]
---

# Модуль `user` sd-cs

Модуль `user` владеет идентификацией и контролем доступа на HQ-стороне.
Он управляет таблицей `cs_user`, обрабатывает логин, выставляет редактор
ролей-и-разрешений, проводимый к `AccessManager`, и — критически — держит
строку `d0_user` каждого дилера в синхронизации с записью HQ-пользователя,
чтобы тот же оператор мог логиниться в обе поверхности одним credential.

Четыре контроллера, четырнадцать действий в сумме. Путь логина — это
обычная Yii cookie-session аутентификация; всё остальное закрыто
строками разрешений `AccessManager`.

## Ключевые возможности

| Возможность | Что делает | Роли владельцев |
|---|---|---|
| Cookie-session логин | LoginForm + UserIdentity; поддерживает remember-me до 60 дней | любой |
| HQ-user CRUD | Список, создание, обновление, удаление пользователей (`cs_user`) плюс зеркальный write-through на дилерскую сторону | admin |
| Веер по дилерам | Каждое обновление пропагирует name/phone/active в строку `d0_user` каждого дилера (по `cs3_<login>`) | admin |
| Назначение филиала | Many-to-many user-to-filial через `cs_user_filial`; per-user product allow-list через `cs_user_product` | admin |
| Per-user override разрешения | Записи `AccessUser` могут давать или отнимать конкретные разрешения поверх дефолта роли | admin |
| Редактор разрешений роли | UI-управляемая матрица роли + ключа разрешения; персистится в `cs_access_role` | admin |
| Self-edit профиля | Любой залогиненный пользователь может обновить своё имя, телефон и пароль | любой |
| V2 / Vue 3 layout entry | Опциональная точка входа Vue 3 SPA рядом с легаси server-rendered списком | admin |
| Cron view stub | `CroneController::index` рендерит view, используемый запланированной диагностической задачей | system |

## Папка

```
protected/modules/user/
  controllers/
    CroneController.php       (1 action)
    DefaultController.php     (8 actions)
    LoginController.php       (2 actions)
    RoleController.php        (3 actions)
  models/
    User.php                  # cs_user
    UserFilial.php            # cs_user_filial
    UserProduct.php           # cs_user_product
    AccessUser.php            # cs_access_user (per-user overrides)
    AccessRole.php            # cs_access_role (role defaults)
    UserIdentity.php          # Yii identity class
    LoginForm.php
  components/
    AccessManager.php         # central permission map, Yii application component
  views/
    default/                  # legacy server-rendered list, create, update
    login/
    role/
    crone/
```

## Контроллеры

| Контроллер | Назначение | Действия | Аутентификация |
|---|---|---|---|
| `LoginController` | Форма логина + test-стаб | `index` (обрабатывает GET/POST формы логина), `actionTest` (дамп `Yii::app()->user`) | гость разрешён (`checkIsGuest = false`); POST логина редиректит, когда уже аутентифицирован |
| `DefaultController` | HQ user CRUD + управление разрешениями | `v2`, `list`, `index`, `update`, `getAccess`, `setAccess`, `delete`, `profile` | `AccessManager::hasAccess('user.default.*')`, кроме `profile` (любая сессия) и `delete`/`setAccess` (только admin через `Yii::app()->user->isAdmin()`); `$allowedActions = ['profile', 'v2', 'list', 'update']` разрешает анонимно-фреймворочный доступ к маршруту для AJAX |
| `RoleController` | Редактор матрицы разрешений ролей | `index` (рендер view), `list` (AJAX payload), `update` (персист строк `AccessRole`) | `$allowedActions = ['list']`; `update` обычно закрыт выше до admin |
| `CroneController` | Рендерит view, используемый повторяющейся диагностической страницей | `index` | Нет (предназначен для вызова внутренним планировщиком, запускающим аутентифицированный curl) |

### Действия `LoginController`

| Действие | Метод | Что делает |
|---|---|---|
| `actionIndex` | GET, POST | GET рендерит форму логина. POST валидирует `LoginForm`, запускает `UserIdentity::authenticate`, ставит длительность remember-me (60 дней если `rememberMe`), редиректит на `/site/index`. Возвращает `Yii::app()->ajax->success/failure` для XHR-клиентов |
| `actionTest` | GET | Печатает `Yii::app()->user` для диагностики. Не должно быть включено в продакшен |

Заметки:
- `checkIsGuest = false` удерживает фреймворк от форсирования редиректа
  на логин для гостей на этом контроллере.
- `checkAccess = false` пропускает `AccessManager` для всего контроллера.
- Длительность remember-me — `3600 * 24 * 60` секунд.

### Действия `DefaultController`

| Действие | Метод | Калитка разрешения | Что делает |
|---|---|---|---|
| `actionV2` | GET | `user.default.index` | Рендерит оболочку Vue 3 SPA (`//frontend/pages/user/index`) под `vue3-layout` |
| `actionList` | XHR (POST/GET) | `user.default.index` | Возвращает JSON payload для SPA — пользователи, джойнятся с филиалом, ролью, продуктами, настройками |
| `actionIndex` | GET | (не enforced — доступно через `allowedActions`) | Легаси server-rendered list view |
| `actionUpdate` | POST | `user.default.create`, если нет `id`, иначе `user.default.update` | Insert или update одного пользователя. Пишет `cs_user`, замещает `cs_user_filial`, синкает дельты `cs_user_product`, затем пропагирует `name`, `phone`, `active` в строку `d0_user` каждого дилера по `cs3_<login>`. Завёрнуто в транзакцию |
| `actionGetAccess` | XHR | (не явно; полагается на сессию) | Вычисляет эффективный набор разрешений пользователя как `role_defaults UNION user_grants MINUS user_revokes` |
| `actionSetAccess` | XHR | `Yii::app()->user->isAdmin()` | Персистит per-user override в `cs_access_user`. Итерируется по `AccessManager::$accesses`, чтобы каждый ключ разрешения имел строку |
| `actionDelete` | XHR | `Yii::app()->user->isAdmin()` | Удаляет пользователя. Отказывается удалять аккаунты `ROLE_ADMIN` |
| `actionProfile` | XHR | (любой залогиненный пользователь) | Обновляет собственный `name`, `phone`, `password` через `Yii::app()->user->profile` |

### Действия `RoleController`

| Действие | Метод | Что делает |
|---|---|---|
| `actionIndex` | GET | Рендерит view матрицы роль × разрешение |
| `actionList` | XHR | Возвращает данные матрицы: роли, полное дерево разрешений (сгруппировано по `module.controller`) и текущие per-role granty. Отфильтровывает tenant-специфичные ключи (напр., `report.nmedov.index` скрыт, пока хост не совпадает с tenant-whitelist) |
| `actionUpdate` | XHR | Персистит матрицу. Для каждой роли ставит `cs_access_role.access` в 1 или 0 для каждого известного ключа разрешения |

### Действия `CroneController`

| Действие | Что делает |
|---|---|
| `actionIndex` | Рендерит `crone/index` — view-стаб, используемый запланированной задачей, чтобы отрендерить системный статус в забираемую страницу |

## Заметные сценарии

### Сохранение HQ-пользователя, пропагирующее каждому дилеру

```mermaid
sequenceDiagram
  participant UI as Vue 3 SPA
  participant CS as DefaultController.update
  participant CS_DB as cs_user (HQ)
  participant Dealer as Yii::app()->dealer
  participant D0 as d0_user (each filial)

  UI->>CS: POST { id, name, login, phone, active, role, dealer_id[], product[] }
  CS->>CS: hasAccess(user.default.update) ?
  CS->>CS_DB: begin transaction
  CS->>CS_DB: User.save(name, phone, active, role, password, settings)
  loop every Filial
    CS->>Dealer: setFilial(prefix)
    CS->>D0: UPDATE d0_user SET TEL, NAME, ACTIVE WHERE LOGIN = cs3_<login>
  end
  CS->>CS_DB: replace cs_user_filial rows
  CS->>CS_DB: diff and reconcile cs_user_product rows
  CS->>CS_DB: commit
  CS-->>UI: { id, name, login, dealer_id, ... }
```

Ключ совпадения на дилерской стороне — `LOGIN = "cs3_<login>"` — любой
HQ-пользователь, которому нужен доступ на дилерской стороне, должен
уже иметь строку `d0_user` с этим префиксированным логином, созданную
во время онбординга.

### Разрешение прав на момент запроса

```mermaid
flowchart LR
  R[Role defaults<br/>cs_access_role] --> M{merge}
  U[Per-user grants/revokes<br/>cs_access_user] --> M
  M --> E[Effective permissions]
  E --> H[AccessManager.hasAccess]
  H --> A{allowed?}
  A -- yes --> Ok([action runs])
  A -- no --> X([CHttpException 403])

  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success  fill:#dcfce7,stroke:#166534,color:#000
  classDef reject   fill:#fee2e2,stroke:#991b1b,color:#000
  class R,U,M,E,H action
  class A action
  class Ok success
  class X reject
```

## Точки соприкосновения с другими модулями

- **Каждый другой модуль sd-cs** вызывает
  `Yii::app()->accessManager->hasAccess('<module>.<controller>.<action>')`
  в своих обработчиках действий. Строки разрешений, которыми манипулирует
  редактор — это именно ключи, которые проверяют эти модули.
- **`api3/ManagerController`** аутентифицирует мобильных вызывающих
  против `cs_user.phone` и переиспользует `UserIdentity`, чтобы открыть
  Yii-сессию от имени менеджера — см. [модуль api3](./api3.md).
- **`api/V2Controller`** делает свою bcrypt/md5 верификацию против
  `cs_user.hash` + `cs_user.dealer_password`, минуя `UserIdentity`.
  Оба потока документированы в [модуль api](./api.md).
- **Таблица dealer `d0_user`** пишется из `actionUpdate`. Запись
  использует канонический паттерн `setFilial(prefix)` + `Yii::app()->dealer`.
  См. [интеграция sd-cs - sd-main](../sd-main-integration.md).
- **`cs_user_product`** ограничивает, какие продукты каталога пользователь
  видит в отчётах — реферируется из модуля `report`.

## Подводные камни

- **`actionUpdate` пишет каждому дилеру**, даже когда меняется только
  поле `password` — UPDATE на дилерской стороне синкает только `TEL`,
  `NAME`, `ACTIVE`. Поэтому смены пароля приземляются только на HQ-стороне,
  пока дилерский логин не ротирован через скрипты онбординга.
- **`actionTest` — это debug-дамп.** `LoginController::actionTest`
  печатает весь объект `Yii::app()->user`. Удалите или закройте перед
  деплоем на публичный хост.
- **Нет throttling на логине.** `LoginController::actionIndex` принимает
  неограниченные POST. Защита от brute-force живёт на обратном прокси.
- **`allowedActions` — это не проверка разрешения.** Это говорит цепочке
  фильтров родительского `Controller`, что действие не требует сессии,
  а не что действие безопасно вызывать анонимно. `actionList` и
  `actionUpdate` перечислены там для AJAX-маршрутизации, но каждое
  enforce-ит разрешения в теле действия.
- **`isAdmin()` — единственная калитка на `delete` и `setAccess`.**
  Редактор разрешений не может отозвать их у админа — они захардкожены
  на роль admin.
- **Tenant-специфичные ключи разрешений** (напр., `report.nmedov.index`)
  скрыты от редактора ролей, пока хост не совпадает с whitelist внутри
  `RoleController::buildIndexData`. Добавление нового тенанта означает
  патч этого whitelist.
- **Обновление пароля через профиль пишет через `Yii::app()->user->profile`**
  и сохраняет полную модель `User`. Если `User::beforeSave()` перехеширует
  пароль, вы получите хеш; если нет — получите plaintext. Проверьте,
  прежде чем полагаться на любой из них.

## Смотрите также

- [модуль api](./api.md) - мобильная аутентификация V2Controller против `cs_user`
- [модуль api3](./api3.md) - логин manager-app на основе телефона
- [интеграция sd-cs - sd-main](../sd-main-integration.md) - детали write-through
  на `d0_user`
- [Безопасность - аутентификация и роли](../../security/auth-and-roles.md)
- [Безопасность - RBAC](../../security/rbac.md)
- [Безопасность - сессии](../../security/sessions.md)
