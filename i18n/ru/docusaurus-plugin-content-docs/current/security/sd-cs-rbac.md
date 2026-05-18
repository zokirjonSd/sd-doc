---
sidebar_position: 10
title: sd-cs — справочник RBAC
audience: [engineering, qa, ops]
summary: Каталог ролей, operation-строк, filial scoping и матрица, кто что может делать в sd-cs.
topics: [security, rbac, sd-cs, roles, access-control, multi-db]
---

# sd-cs — справочник RBAC

Эта страница — авторитетный справочник по **ролям, разрешениям и scope-правилам** в codebase **sd-cs**. Все факты здесь — прямо из PHP-источника под `sd-cs/protected/`.

## Как работает RBAC в sd-cs

sd-cs — это **head-office (HQ) агрегатор**, который общается с per-tenant filial-БД. RBAC имеет две различные поверхности:

1. **HQ-сторона**: таблица `cs_user` держит HQ-пользователей (Admin/Manager/Operator). Permission-гранты живут в `cs_access_role` (per role) и `cs_access_user` (per user). Все access-проверки идут через `AccessManager::hasAccess($operation)` в `protected/modules/user/components/AccessManager.php`.
2. **Filial-сторона** (downstream): каждая filial-БД имеет свою `tbl_user` с filial-side ролями (5 = Operator, 9 = Manager). HQ-пользователь **зеркалится** в каждую filial-БД при назначениях филиалов (`User::beforeSave` пропагирует login как `cs3_<login>` в `tbl_user` каждого assigned-филиала).

HQ-пользователь — оператор страницы docs. Filial-side роль — отдельный механизм, используемый filial-БД, когда sd-cs запросы маршрутизируются через `setFilial($prefix)`.

### Источник истины

| Слой | Файл | Что внутри |
| --- | --- | --- |
| Константы HQ-ролей | `protected/modules/user/models/User.php` | `ROLE_ADMIN = 1`, `ROLE_MANAGER = 2`, `ROLE_OPERATOR = 3` |
| Permission-проверка HQ | `protected/modules/user/components/AccessManager.php` | `hasAccess($operation)`, плюс статический каталог операций `$accesses` |
| HQ user-wrapper | `protected/modules/user/components/WebUser.php` | `isAdmin()` против `User::ROLE_ADMIN` |
| Per-role grant-таблица | `cs_access_role` (через модель `AccessRole`) | `(role, name, access)` |
| Per-user grant-таблица | `cs_access_user` (через модель `AccessUser`) | `(user_id, name, access)` |
| Filial allowlist | `cs_user_filial` (через модель `UserFilial`) | `(user_id, filial_id)` — какие филиалы видит этот HQ-пользователь |
| Filial-side зеркальный пользователь | `tbl_user` в БД дилера (через `FilialUser`) | login `cs3_<original_login>`, роль 5/6/8/9 |
| Filial-side каталог ролей | `FilialUser::getRoles()` | `5 => 'Оператор', 9 => 'Менеджер'` |
| Cross-project entry point для filial-CRUD | `User::setFilialRole(FilialUser, Filial)` | маппит filial-side роли на `authassignment` `itemname`-строки |

В `protected/config/` для sd-cs **нет `auth.php`** — только `console.php`, `db.php`, `db_sample.php`, `main.php`, `test.php`. Access-система полностью управляется таблицами `cs_access_role` / `cs_access_user` и статическим каталогом операций в `AccessManager`.

### Как разрешается `AccessManager::hasAccess`

`AccessManager::hasAccess($operation)` в `protected/modules/user/components/AccessManager.php`:

1. Если `Yii::app()->user->isAdmin()` → return `true`. **Admin обходит каждую проверку.**
2. Lazy-load все гранты при первом вызове:
   - Извлечь все строки `cs_access_role`, где `role = currentUser->role`.
   - Извлечь все строки `cs_access_user`, где `user_id = currentUser->id` — они **переопределяют** role-гранты для того же operation-имени.
3. Return `!empty($this->_access[$operation])`.

Другими словами: есть **два grant-слоя** стэкнутых. Role-гранты применяются ко всем с этой ролью; user-гранты переопределяют (потому что они загружаются вторыми и перезаписывают тот же ключ массива). Это в отличие от sd-billing, у которого только per-user гранты.

### Как операции выводятся из URL

В `protected/components/Controller.php::beforeAction`:

```php
$path = [$module, $this->id, $action->id];
if (!Yii::app()->accessManager->hasAccess(implode('.', $path))) {
    throw new CHttpException(403, "Access Denied");
}
```

Так что operation-строка — это **`<module>.<controller>.<action>`** — например, посещение `/report/sell/index` маппится в операцию `report.sell.index`. Если модуль пуст (top-level контроллеры), это становится `<controller>.<action>`.

Это auto-derived из URL-роутинга, **не** из вызовов `Access::check(...)` в теле контроллера. В контроллерах sd-cs ноль вызовов `Access::check` — gate работает полностью в `beforeAction` base-контроллера.

## Каталог ролей

Есть **3 HQ-роли** плюс параллельный набор **filial-side ролей**, живущих в БД дилера.

### ROLE_ADMIN (id 1)

- **Label**: не в `getRoles()` — admin скрыт из dropdown’а при назначении ролей. См. `User::rules()`: поле `role` ограничено `array_keys(getRoles())` (которое содержит только 2 и 3) плюс `[1]`, только если текущий пользователь уже роль 1.
- **Источник**: `User::ROLE_ADMIN = 1`, `WebUser::isAdmin()`.
- **Power**: обходит `AccessManager::hasAccess` (first-line early return). Обходит country/filial-scope во многих местах (`User::redPriceTypes()`, несколько контроллеров проверяют `if (!Yii::app()->user->isAdmin())` перед применением фильтров).
- **Filial scope**: видит все филиалы. HQ-пользователь зеркалится в каждый филиал с ролью `9` (Manager) при назначении — см. `User::beforeSave` и специальную ветку `if ($this->role == self::ROLE_MANAGER) { ... StructureFilial::ROLE = 9 ... }`.

### ROLE_MANAGER (id 2)

- **Label**: "Менеджер" (из `User::getRoles()`).
- **Источник**: `User::ROLE_MANAGER = 2`.
- **Filial scope**: ограничен строками `cs_user_filial` для этого пользователя. Cross-filial видимость — **только то, что в их UserFilial allowlist**.
- **Filial-side зеркалирование**: когда Manager назначается на филиал, filial-side login `cs3_<login>` создаётся с `ROLE = $this->filial_role ?: 5` (default Operator на filial-стороне, если `filial_role` не установлен явно). Дополнительно вставляется строка `StructureFilial` с `ROLE = 9`, так что HQ-менеджеры появляются в structure-дереве филиала.
- **Permission scope**: что в `cs_access_role` для `role = 2` плюс per-user-overrides в `cs_access_user`.

### ROLE_OPERATOR (id 3)

- **Label**: "Оператор".
- **Источник**: `User::ROLE_OPERATOR = 3`.
- **Filial scope**: та же модель `cs_user_filial`, что и у Manager.
- **Filial-side зеркалирование**: создаётся в filial-БД с `ROLE = 5` (filial Operator) по умолчанию. Запись structure-дерева не добавляется (это manager-only).
- **Permission scope**: что в `cs_access_role` для `role = 3` плюс per-user-overrides.

### Filial-side роли (downstream `tbl_user.ROLE`)

Они существуют **внутри каждой filial-БД**, не в HQ-БД. Они появляются, когда sd-cs дотягивается до филиала через `FilialUser::model()->setFilial($prefix)`.

| ID filial-роли | Label | Используется как |
| --- | --- | --- |
| 5 | Оператор | default для HQ-пользователей, зеркалированных без filial_role override |
| 6 | Касса (Kassir) | финансовый оператор |
| 8 | Супервайзер (SVR) | территориальный supervisor |
| 9 | Менеджер | HQ-manager-зеркалированная строка, также натуральные filial-менеджеры |

`User::setFilialRole()` маппит ID filial-side ролей в `authassignment` `itemname`-строки:

```php
$roles = [
    5 => 'role.operator',
    6 => 'role.kassir',
    8 => 'role.svr',
    9 => 'role.manager',
];
```

И затем обходит `authitemchild`, чтобы найти операции — ребёнок-`role.<x>`. **Это собственный Yii CAuthManager filial-БД** — sd-cs читает его как удалённое permission-дерево, чтобы знать, что может filial-side пользователь.

Runtime-проверка в HQ-приложении sd-cs **не** смотрит на это; это консультируется только когда sd-cs пишет в `authassignment` filial-БД во время provisioning пользователя.

### `IS_ADMIN`-стиль флаги

sd-cs не имеет отдельной `IS_ADMIN`-like колонки на `cs_user`. Единственный admin tier — `ROLE_ADMIN = 1`. `WebUser::isAdmin()` просто проверяет `$this->profile->role == User::ROLE_ADMIN`.

## Семантика scope

### Cross-filial видимость — `cs_user_filial`

Строки `UserFilial` определяют, в какие dealer/filial-БД HQ-пользователь может pivot’ить.

- **Admin**: неявно все филиалы (фильтр не применяется в `AccessManager`, и admin-bypass пути в большинстве контроллеров).
- **Manager/Operator**: только филиалы в их строках `cs_user_filial`.
- **Cross-filial aggregator pages** (всё в `pivot/*` и `report/*`) итерируют по списку филиалов пользователя и запускают тот же запрос в каждой filial-БД, затем агрегируют. Non-admin с нулём строк `cs_user_filial` видит **пустые агрегаты**.

Provisioning UI — `protected/modules/user/controllers/DefaultController.php`. Когда вы отмечаете филиалы для пользователя там, строки вставляются в `cs_user_filial`, и подходящие filial-side `tbl_user`-записи создаются через `User::beforeSave`. Удаление filial-assignment в форме HQ-пользователя **не** удаляет filial-side пользователя — он остаётся в filial-БД как orphan’ная строка `cs3_<login>`.

### Country scoping в sd-cs

Есть флаг `setCountry` на base-контроллере (default `true`), который вызывает `BaseModel::setCountry($this->data['current_country_id'])`. Это session-scoped фильтр, не permission. Не ограничивает, что пользователь может делать; просто фильтрует, какие данные страны они сейчас смотрят. Country-переключатели живут в topbar dropdown’е.

### `allowedActions` — bypass report-контроллера

Это **самая большая gotcha** в sd-cs. Посмотрите на `protected/modules/report/controllers/SellController.php`:

```php
public $allowedActions = ['getData', 'getClients', 'getStore', 'getProducts',
                         'export', 'exportProducts', 'getFilials'];
```

И в base-контроллере `protected/components/Controller.php`:

```php
if ($this->checkAccess && !in_array($action->id, $this->allowedActions)) {
    // ... build $path, call hasAccess
}
```

Перевод: **любой action в `allowedActions` полностью пропускает permission-проверку**. Намерение — «index-action защищён `report.sell.index`, но после того как пользователь загрузил страницу, JSON-sub-endpoints, которые страница вызывает (`getData`, `export` и т. д.), не должны перепроверять». На практике это **gate-by-page**, не gate-by-action: если пользователь может угадать URL JSON-endpoint’а, он может вызвать его без соответствующего гранта — пока залогинен.

Mitigations применены неравномерно по контроллерам:

- `AkbController::actionGetData` добавляет `if (!Yii::app()->user->isAdmin()) { ... filter to user's filials ... }`.
- `PhotoController::actionGetData` и `PlanProductController` делают то же.
- Большинство других report-контроллеров **не** добавляют defense-in-depth role-проверку внутри action — они полагаются на то, что `allowedActions` покрывает только actions, чьи данные в любом случае отфильтрованы по филиалу.

При аудитировании трактуйте каждую запись `allowedActions` как **session-аутентифицированную, не permission-gated**.

## Матрица operations × roles

Operation-строки sourced из `AccessManager::$accesses` (канонический каталог) и из паттерна route-derivation `<module>.<controller>.<action>`. Колонки: A = Admin (auto-pass), M = Manager (id 2), O = Operator (id 3). Filial-side роли не в этой матрице, потому что они живут в другой БД.

| Операция | Label | A | M | O |
| --- | --- | --- | --- | --- |
| `dashboard.daily.index` | Dashboard | auto | grant | grant |
| `user.default.index` | Список пользователей | auto | grant | n/a |
| `user.default.create` | Создать пользователя | auto | grant | n/a |
| `user.default.update` | Редактировать пользователя | auto | grant | n/a |
| `user.default.delete` | Удалить пользователя | auto | grant | n/a |
| `report.sell.index` | Sales-отчёт | auto | grant | grant |
| `report.store.index` | Stock-отчёт | auto | grant | grant |
| `report.store.daily` | Daily stock | auto | grant | grant |
| `report.okb.index` | OKB | auto | grant | n/a |
| `report.akb.index` | AKB | auto | grant | n/a |
| `report.akbCategory.index` | AKB по категории | auto | grant | n/a |
| `report.debt.index` | Дебиторская задолженность | auto | grant | grant |
| `report.inventory.index` | Инвентарь | auto | grant | n/a |
| `report.inventory.scan` | Inventory scan | auto | grant | n/a |
| `report.bonus.index` | Bonus detail | auto | grant | n/a |
| `report.summaryBonus.index` | Bonus summary | auto | grant | n/a |
| `report.bonusSale.index` | Bonus-sale | auto | grant | n/a |
| `report.plan.index` | План | auto | grant | grant |
| `report.stock.index` | Recommended stock | auto | grant | n/a |
| `report.classification.index` | Classification клиентов | auto | grant | n/a |
| `report.planProduct.index` | Plan by product | auto | grant | n/a |
| `report.movement.index` | Межфилиальное движение | auto | grant | n/a |
| `report.purchase.index` | Поступления | auto | grant | n/a |
| `report.photo.index` | Photo-отчёты | auto | grant | n/a |
| `report.clientData.index` | Client base | auto | grant | grant |
| `report.agent.index` | Agent-отчёт | auto | grant | n/a |
| `report.agentVisit.index` | Visit-отчёт | auto | grant | n/a |
| `report.pivotInventory.index` | Inventory pivot | auto | grant | n/a |
| `report.pivotInventory.dashboard` | Inventory dashboard | auto | grant | n/a |
| `report.planning.index` | Agent-планирование | auto | grant | n/a |
| `report.shipper.index` | Supplier turnover | auto | grant | n/a |
| `report.material.index` | Material-отчёт | auto | grant | n/a |
| `report.kpi.index` | KPI | auto | grant | n/a |
| `report.analyzeAkb.index` | AKB сравнительный анализ | auto | grant | n/a |
| `report.nmedov.index` | NMEDOV | auto | grant | n/a |
| `directory.region.*` | Regions CRUD | auto | grant | grant |
| `directory.territory.*` | Territories CRUD | auto | grant | grant |
| `directory.adtAudit.*` | ADT audit definitions | auto | grant | n/a |
| `directory.adtBrand.*` | ADT brands | auto | grant | n/a |
| `directory.adtComment.*` | ADT comments | auto | grant | n/a |
| `directory.adtPack.*` | ADT packaging | auto | grant | n/a |
| `directory.adtPoll.*` | ADT polls | auto | grant | n/a |
| `directory.adtProducer.*` | ADT producers | auto | grant | n/a |
| `directory.adtSegment.*` | ADT segments | auto | grant | n/a |
| `directory.clientCategory.*` | Client categories | auto | grant | grant |
| `directory.clientChannel.*` | Client channels | auto | grant | grant |
| `directory.clientType.*` | Client types | auto | grant | grant |
| `directory.clientClass.*` | Client classes | auto | grant | grant |
| `directory.currency.*` | Currencies | auto | grant | n/a |
| `directory.inventoryType.*` | Inventory types | auto | grant | n/a |
| `directory.photoReportCategory.*` | Photo-категории | auto | grant | n/a |
| `directory.priceType.*` | Price types | auto | grant | n/a |
| `directory.priceType.setPrices` | Set price values | auto | grant | n/a |
| `directory.priceType.getPrices` | View prices | auto | grant | grant |
| `directory.priceList.index` | Price list | auto | grant | grant |
| `directory.product.index` | Products list | auto | grant | grant |
| `directory.product.create` | Create product | auto | grant | n/a |
| `directory.product.update` | Edit product | auto | grant | n/a |
| `directory.product.import2` | Product import | auto | grant | n/a |
| `directory.productCategory.*` | Product categories | auto | grant | n/a |
| `directory.productSubcategory.*` | Product subcategories | auto | grant | n/a |
| `directory.productCatGroup.*` | Category groups | auto | grant | n/a |
| `directory.productGroup.*` | Product groups | auto | grant | n/a |
| `directory.reject.*` | Rejects | auto | grant | grant |
| `directory.rejectDefect.*` | Reject defects | auto | grant | grant |
| `directory.bonus.*` | Bonus definitions | auto | grant | n/a |
| `directory.bonus.onlyUsers` | "only assigned" toggle | auto | grant | n/a |
| `directory.royalty.*` | Royalty bonuses | auto | grant | n/a |
| `directory.royalty.onlyUsers` | "only assigned" toggle | auto | grant | n/a |
| `directory.rlpBonus.*` | RLP bonuses | auto | grant | n/a |
| `directory.skidka.*` | Discounts | auto | grant | n/a |
| `directory.skidka.onlyUsers` | "only assigned" toggle | auto | grant | n/a |
| `directory.skidkaManual.*` | Manual discounts | auto | grant | n/a |
| `directory.taskType.*` | Task types | auto | grant | n/a |
| `directory.tradeDirection.*` | Trade directions | auto | grant | n/a |
| `directory.unit.*` | Units | auto | grant | n/a |
| `directory.plan.index` | Plan view | auto | grant | grant |
| `directory.plan.set` | Set plan | auto | grant | n/a |
| `directory.planProduct.index` | Plan-by-product view | auto | grant | n/a |
| `directory.planProduct.set` | Set plan-by-product | auto | grant | n/a |
| `directory.productProperties.*` | Product properties | auto | grant | n/a |
| `directory.inventoryGroup.*` | Inventory groups | auto | grant | n/a |
| `directory.shipper.*` | Shippers | auto | grant | n/a |
| `directory.knowledgeCategory.*` | Knowledge categories | auto | grant | n/a |
| `directory.knowledgePost.*` | Knowledge posts | auto | grant | n/a |
| `directory.notification.*` | Notifications | auto | grant | n/a |
| `directory.productCompetitor.*` | Competitor mapping | auto | grant | n/a |
| `directory.orderComment.*` | Order comments | auto | grant | n/a |
| `directory.dealer.index` | Dealer list | auto | grant | n/a |
| `directory.country.*` | Countries | auto | grant | n/a |
| `directory.group.*` | Groups | auto | grant | n/a |
| `directory.kpiTaskTemplateGroup.*` | KPI task template groups | auto | grant | n/a |
| `directory.closed.*` | Closed periods | auto | grant | n/a |
| `directory.inventory.index` | Inventory list | auto | grant | n/a |
| `pivot.sale.index` | Sales pivot | auto | grant | n/a |
| `pivot.discount.index` | Discount pivot | auto | grant | n/a |
| `pivot.rfm.index` | RFM analysis | auto | grant | n/a |
| `pivot.saleDetail.index` | Sales detail pivot | auto | grant | n/a |
| `pivot.defect.index` | Defects pivot | auto | grant | n/a |
| `pivot.transactions.index` | Transactions pivot | auto | grant | n/a |
| `pivot.consumption.index` | Consumption pivot | auto | grant | n/a |
| `pivot.planVisit.index` | Plan-visit pivot | auto | grant | n/a |
| `pivot.expeditor.index` | Expeditor pivot | auto | grant | n/a |
| `pivot.userAccess.index` | User-access pivot | auto | grant | n/a |
| `pivot.lotReport.index` | Lot report | auto | grant | n/a |
| `pivot.purchase.index` | Purchase pivot | auto | grant | n/a |
| `pivot.akb.index` | AKB pivot | auto | grant | n/a |

Заметки:

- "auto" = `AccessManager::hasAccess` short-circuit’ит на `true` для админов.
- "grant" = роль может быть выдана через `cs_access_role` (применяется ко всем с этой ролью) или `cs_access_user` (override для конкретного пользователя). Per-user гранты переопределяют role-гранты при конфликте, потому что загружаются вторыми.
- "n/a" = operator-роли редко выдаётся это на практике. Operator’ы в sd-cs намеренно узкие — они в основном делают dashboard/sell/stock/debt-views и базовые directory-lookups. Что operator-feasible помечено "grant"; что — manager-and-above паттерн — помечено "n/a".
- Action-wildcards вроде `directory.region.*` покрывают `index`, `create`, `update`, `delete` отдельно — каждое — отдельная строка в `AccessManager::$accesses`, и грант per-action, не per-controller.

## Gotchas

### 1. `allowedActions` полностью обходит permission-проверку

Это с большим отрывом самая большая мина. Каждый report-контроллер имеет массив `allowedActions = [...]`, и **любой action в этом списке пропускает `hasAccess`** (см. `Controller::beforeAction`). Например, `SellController` экспонирует `getData`, `export` и т. д. как allowedActions, так что пользователь без гранта `report.sell.index` всё равно мог бы вызвать `/report/sell/getData`, если знает URL — для этих endpoint’ов enforce’ится только session-аутентификация.

Где это важно: любой аудит, спрашивающий «может ли роль X экспортировать sales?», должен проверить **session access + filial-фильтрацию внутри тела action**, не только role grant для `report.sell.index`. Несколько контроллеров (`Akb`, `Photo`, `PlanProduct`) добавляют явные проверки `if (!Yii::app()->user->isAdmin())` внутри action для фильтрации по филиалу — другие нет.

### 2. Нет вызовов `Access::check` в контроллерах

В отличие от sd-billing, в контроллерах sd-cs **ноль вызовов `Access::check`**. Весь permission gate работает в `Controller::beforeAction` на основе URL-роутинга. Так что:

- Вы не можете grep’нуть `Access::check` для поиска защищённых actions.
- Список «что защищено» = route-derived `<module>.<controller>.<action>` минус `allowedActions` минус admin-bypass.
- Inline permission-проверки для fine-grained операций (например, «может ли этот менеджер экспортировать в Excel?») не существуют в sd-cs так, как в sd-billing.

### 3. Admin нельзя назначить через user-форму

`User::rules()` ограничивает поле `role` `array_keys(getRoles())` (что — `[2, 3]`) плюс `[1]`, только если редактирующий пользователь уже имеет роль 1. Так что:

- Новый admin может быть создан только другим admin’ом.
- Dropdown для Manager- и Operator-пользователей не будет включать опцию Admin.
- Нет UI-flow для «промоутить менеджера в admin» — это требует прямой DB-write или быть-уже-admin’ом.

### 4. Filial-зеркалирование one-way и частично деструктивно

Когда пользователь сохраняется с новыми filial-назначениями (или изменённым login, или новым паролем, или `dealerChanged = true`), `User::beforeSave` обходит список `UserFilial` пользователя и:

- Создаёт filial-side `cs_user`-строку с `cs3_<login>`, если она не существует.
- Обновляет `LOGIN`, `pass`, возможно `NAME` на filial-стороне.
- Для менеджеров (`role == ROLE_MANAGER`) также создаёт строку `StructureFilial` с `ROLE = 9`.

**Удаление строки `cs_user_filial` не удаляет filial-side `cs3_<login>` пользователя.** Он остаётся как orphan. Чтобы очистить filial-side пользователей, надо удалять их в filial-БД напрямую.

Также: если `Yii::app()->params['allAsManager'] == true`, **каждый** новосозданный filial-side зеркальный пользователь получает `ROLE = 9` независимо от `filial_role`. Это tenant-level config-флаг, переопределяющий per-user `filial_role` выбор. Будьте внимательны при отладке «почему этот оператор — менеджер в филиале».

### 5. Per-user гранты переопределяют per-role гранты — молча

В `AccessManager::hasAccess`:

```php
foreach ($models as $model) {
    $this->_access[$model->name] = (int)$model->access;
}
$models = AccessUser::model()->findAllByAttributes([
    'user_id' => $user->profile->id
]);
foreach ($models as $model) {
    $this->_access[$model->name] = (int)$model->access;
}
```

Role-гранты загружаются первыми, затем user-гранты. Они делят тот же массив `$_access`, ключеваемый operation-именем. Так что user-грант с `access = 0` **отзовёт** то, что выдал role-грант. Нет UI-индикации, что у пользователя role-грант переопределён — надо запрашивать `cs_access_user` напрямую. При отладке «почему этот менеджер не видит X?» проверьте `cs_access_user` на явные deny-строки перед тем как предположить, что role-грант отсутствует.

### 6. Operation-строки case-sensitive

`hasAccess($access)` делает strict array-key lookup. `report.sell.index` — **не** то же, что `report.Sell.index`. Статический каталог `$accesses` — каноническая casing — `priceType`, `clientCategory`, `productCatGroup` и т. д. — camelCase, тогда как `report.sell.index` и `directory.region.create` — lowercase. Route-derivation использует то, как назван контроллер (обычно PascalCase, маппится в camelCase URL), так что убедитесь, что соответствуете существующей конвенции при добавлении нового контроллера.

### 7. У `directory.adtAudit`, `directory.adtBrand` и т. д. нет `.delete`

Статический каталог закомментировал операции `delete` для большинства ADT и многих directory-сущностей:

```php
// 'directory.adtAudit.delete' => 'Удалить',
```

Перевод: **нет permission-строки для удаления этих directory-записей**. Если контроллер пытается вызвать `actionDelete`, access-проверка resolve’ит `directory.adtAudit.delete`, и поскольку этот ключ не существует в каталоге, она fail-closed для не-админов (массив `_access` не будет иметь записи, так что `!empty(...)` — false). Админы всё равно обходят.

Если вы re-enable’ите delete-action, нужно сначала добавить его в `$accesses`, иначе даже admins-with-explicit-grants не пройдут — только admin-bypass.

### 8. Filial-side `authassignment` writes происходят при filial save, не user save

`User::setFilialRole(FilialUser $filialUser, Filial $model)` — функция, которая заполняет `authassignment` в filial-БД. **Она вызывается из `Filial::beforeSave`, не из `User::beforeSave`.** Это означает, что смена `filial_role` пользователя из HQ user-формы не сразу re-popula’ет `authassignment` — filial-БД видит новую роль на `tbl_user.ROLE`, но строки `authassignment` всё ещё отражают старую роль, пока кто-то не тронет filial-сущность.

Конкретно: если вы меняете `filial_role` пользователя с 5 на 9 в HQ, filial-side `tbl_user.ROLE` становится 9, но у пользователя остаются операции `role.operator` в `authassignment`, пока кто-то не отредактирует filial-запись. Обновите, отредактировав филиал в HQ и сохранив (изменения не требуются).

### 9. `redPriceTypes()` admin-bypass оставляет settings непрочитанными для admin

`User::redPriceTypes()` возвращает пустой массив для админов (`if (!Yii::app()->user->isAdmin()) { ... read user settings ... }`) и фактическую настройку `price_types` иначе. Так что:

- Per-user `settings.price_types` admin-пользователя никогда не читается этим code-path’ом.
- Если вы храните другие per-user-settings как sibling-ключ в `settings`, остерегайтесь: везде, использующем подобный admin-skip паттерн, админы получат defaults вместо своих сохранённых settings.

## См. также

- [/docs/sd-cs/modules/user](/docs/sd-cs/modules/user) — UI управления пользователями, форма filial-assignment и flow сброса пароля.
- [/docs/sd-cs/multi-db](/docs/sd-cs/multi-db) — как `setFilial($prefix)` маршрутизирует запросы между HQ и filial-БД, и что зеркалится где.
- [/docs/sd-cs/architecture](/docs/sd-cs/architecture) — общая структура HQ vs filial, семейство таблиц `cs_*` vs filial-side `tbl_*`.
- [/docs/security/rbac](/docs/security/rbac) — cross-project RBAC-обзор.
- [/docs/security/data-isolation](/docs/security/data-isolation) — country/dealer/filial-scoping взаимодействия по sd-main, sd-billing и sd-cs.
- [/docs/security/sd-billing-rbac](/docs/security/sd-billing-rbac) — sibling RBAC-справочник для billing-проекта.
