---
sidebar_position: 9
title: sd-billing — справочник RBAC
audience: [engineering, qa, ops]
summary: Полный каталог ролей, operation-строк, scope-правил cashbox/country и матрица, кто что может делать в sd-billing.
topics: [security, rbac, sd-billing, roles, access-control]
---

# sd-billing — справочник RBAC

Эта страница — авторитетный справочник по **ролям, разрешениям и scope-правилам** в codebase **sd-billing**. Всё здесь — прямо из живого PHP — без догадок и предположений.

## Как работает RBAC в sd-billing

sd-billing использует **трёхслойную модель**:

1. **Константа роли** — у каждого пользователя есть одна колонка `ROLE` на `tbl_user` со значениями, совпадающими с константами на `User.php` (напр. `ROLE_ADMIN = 3`).
2. **Operation-грант** — для не-admin ролей per-user грант живёт в `tbl_access_users`, ключеваемой `(user_id, operations)` с bitmask-колонкой `access` (SHOW=4, CREATE=1, UPDATE=2, DELETE=8). Операции — дотированные строки вроде `operation.dealer.payment`.
3. **Scope-флаги** — ортогональные boolean/relational ограничения поверх роли: `ACCESS_CASHBOX` (cashbox-all-or-own) и `tbl_user_country` (country-whitelist для менеджеров/sales/key-account).

### Источник истины

| Слой | Файл | Что внутри |
| --- | --- | --- |
| Константы ролей | `protected/models/User.php` | `ROLE_ADMIN = 3` … `ROLE_PARTNER = 10` |
| Иерархия ролей (legacy Yii AuthManager, в основном не используется в runtime) | `protected/config/auth.php` | Дерево Yii `CAuthItem`, присутствует, но runtime-проверки его обходят |
| Permission-проверка | `protected/components/Access.php` | `Access::check`, `Access::has`, `Access::like`, `Access::operation` |
| Таблица per-user грантов | `tbl_access_users` (через модель `AccessUser`) | Строки `(user_id, operations, access)` |
| Каталог операций | `tbl_access_operations` (через модель `AccessOperation`) | Список operation-строк, показываемых в UI |
| User-side wrapper | `protected/components/WebUser.php` | `isAdmin()`, `isManager()`, `isSale()`, `isPartner()`, `accessAllCashbox()` |
| Строки country-scope | `tbl_user_country` (через модель `UserCountry`) | Per-user country allowlist, используемый `User::getCountryIds()` |

### Как разрешается `Access::check`

`Access::check($operation, $type_access)` в `protected/components/Access.php`:

1. Если `Yii::app()->user->isGuest` → return `false` (и wrapper бросает 403).
2. Если `Yii::app()->user->isAdmin()` → return `true`. **Admin всегда выигрывает.**
3. Иначе ищет `(user_id, operations)` в `tbl_access_users` и AND-ит сохранённый access bitmask с запрошенным action.

То есть **роль определяет, консультируется ли вообще таблица per-user грантов**: админы полностью её пропускают; всем остальным нужна явная строка.

```php
const DELETE = 8;   // 1000
const SHOW   = 4;   // 0100
const UPDATE = 2;   // 0010
const CREATE = 1;   // 0001
```

Bitmask хранится как одно целое per `(user_id, operation)` строка, так что значение `7` означает SHOW+UPDATE+CREATE.

## Каталог ролей

Есть **8 production-ролей** плюс два legacy super-admin tier’а, которые появляются только в `auth.php` (`1` Super Administrator, `2` Administrator Filial — они не используются runtime-проверками, только `isSuperAdmin()`, который читает `IS_ADMIN` из строки user).

### ROLE_ADMIN (id 3)

- **Label**: "Администратор"
- **Источник**: `User::ROLE_ADMIN = 3`, `User::isAdmin()`.
- **Power**: обходит каждый `Access::check`. Первое, что делают `Access::has`, `Access::like` и `Access::operation` — `if (Yii::app()->user->isAdmin()) return true;`.
- **Cashbox scope**: все кассы (проверка `accessAllCashbox()` также обходится, потому что admin видит всё через access-bypass пути).
- **Country scope**: нет — админы видят все страны (см. `BlacklistListAction::getCountryIds()` и `DealerListAction::getCountries()`, которые short-circuit на `isAdmin`).
- **Доступ к модулям**: каждый модуль. UI-affordances также раскрываются для админов (поиск во view’ах по `Yii::app()->user->isAdmin()` — более 40 совпадений).

### ROLE_MANAGER (id 4)

- **Label**: "Менеджер"
- **Источник**: `User::ROLE_MANAGER = 4`, `User::isManager()`.
- **Cashbox scope**: только собственная касса, если не установлен флаг `ACCESS_CASHBOX = 1`. См. `WebUser::getCashbox()` — если `accessAllCashbox()` возвращает true, условие сбрасывает фильтр `USER_ID = X`.
- **Country scope**: ограничен country-ID в `tbl_user_country`. Методы, которые это потребляют: `User::getCountryIds()`, затем `DealerListAction::getCountries()`, `BlacklistListAction::getCountryIds()` и т. д.
- **Доступ к модулям**: dashboard, dealer, payment, subscription, report (подмножество), bonus (подмножество). Всё остальное требует явного гранта.

### ROLE_OPERATOR (id 5)

- **Label**: "Оператор"
- **Источник**: `User::ROLE_OPERATOR = 5`.
- **Cashbox scope**: только собственная касса (флаг `ACCESS_CASHBOX` переключает то же, что и для менеджера).
- **Country scope**: та же модель country-ограничения, что и у менеджера — управляется строками `tbl_user_country`.
- **Доступ к модулям**: cashbox operations и payment по умолчанию. Отчёты требуют явных грантов.

### ROLE_API (id 6)

- **Label**: "API"
- **Источник**: `User::ROLE_API = 6`.
- **Заметка**: не human-роль — эти пользователи аутентифицируются через token (`User::generateToken`, колонка `TOKEN`) и существуют для подпитки внешних интеграций. Они живут вне `Access`-проверки, потому что большинство API-endpoint’ов проверяют токен, не роль.
- **Заметное использование**: `DealerController` фильтрует `ROLE_API` пользователей из salesman-списков; `FixController` использует константы `ROLE_API` и `ROLE_ADMIN` в raw SQL для защиты fix-операций.

### ROLE_SALE (id 7)

- **Label**: "Продавец"
- **Источник**: `User::ROLE_SALE = 7`, `User::isSale()`.
- **Cashbox scope**: только собственная касса.
- **Country scope**: ограничен через `tbl_user_country`.
- **Доступ к модулям**: их собственные дилеры (паттерн `salesman` SQL, см. `DilerController` и `DealerController::actionIndex`). Когда sale-пользователь создаёт дилера, дилер auto-assignится на них (`DilerController:287`: `if (Yii::app()->user->isSale() && $model->isNewRecord) ...`).
- **Правило видимости в salesman-списках**: запросы явно включают `ROLE = :role_sale`, чтобы sales появлялись в dropdown «assign salesman».

### ROLE_MENTOR (id 8)

- **Label**: "Ментор"
- **Источник**: `User::ROLE_MENTOR = 8`.
- **Наследует от**: в `auth.php` роль `8` — ребёнок роли `7` (Sale). Практически: mentor-специфичные gates проверяют `ROLE != User::ROLE_MENTOR` в `MentorController::actionIndex`, `actionView`, `actionUpdate` (`/protected/modules/bonus/controllers/MentorController.php:140,196,250`).
- **Доступ к модулям**: bonus (mentor KPI views), отчёты, которые им выданы.
- **Cashbox scope**: собственная касса, если не `ACCESS_CASHBOX`.
- **Country scope**: строки `tbl_user_country`.

### ROLE_KEY_ACCOUNT (id 9)

- **Label**: "Ключевой менеджер"
- **Источник**: `User::ROLE_KEY_ACCOUNT = 9`.
- **Наследует от**: в `auth.php` роль `9` — ребёнок роли `4` (Manager).
- **Cashbox scope**: собственная касса, если не `ACCESS_CASHBOX`.
- **Country scope**: фильтруется через `tbl_user_country`; запросы, которые строят salesman-dropdown’ы, включают `ROLE = :role_key_account`, так что key-accounts появляются рядом с sales (см. `DealerController:97`).
- **Доступ к модулям**: dealer (их assigned-дилеры), `report.key_account` конкретно, плюс стандартные manager-level отчёты, которые им выданы.

### ROLE_PARTNER (id 10)

- **Label**: "Партнер"
- **Источник**: `User::ROLE_PARTNER = 10`, `User::isPartner()`.
- **Cashbox scope**: только собственная касса.
- **Country scope**: ограничен через `tbl_user_country`.
- **Доступ к модулям**: только модуль `partner/*` (dealer list, subscription report, payment list).
- **Жёсткие gates в partner-модуле**: `DealerCreateAction`, `DealerUpdateAction`, `DealerGetAction` все начинаются с `if (!$this->user->isPartner()) { throw new CHttpException(403); }` — эти endpoints явно **требуют** partner-роль, а не проверяют operation-грант. `PartnerAccessService::filter()` дополнительно ограничивает partner-запросы их собственными dealer-assignments.

### Legacy super-admin tier’ы (колонка IS_ADMIN)

- `IS_ADMIN = 1` на user-строке триггерит `User::isSuperAdmin()`. Это **не отдельное значение ROLE** — это ортогональный флаг, и несколько мест проверяют `isAdmin() || isSuperAdmin()` вместе (напр. `BlacklistListAction:87`, `DealerListAction:30`, `DealerCreateAction:214`, `DealerUpdateAction:237`, `SubscriptionListAction:126`).
- Yii AuthManager-дерево в `auth.php` всё ещё именует роли `1` (Super Administrator) и `2` (Administrator Filial), но эти ID не соответствуют runtime значениям `ROLE`; они — legacy с тех времён, когда использовался `CAuthManager`, и остались orphan’ами.

## Семантика scope

### Cashbox scope — флаг `ACCESS_CASHBOX`

`User.php:119`:

```php
public function accessAllCashbox()
{
    return $this->ACCESS_CASHBOX == 1;
}
```

`WebUser::getCashbox()` (`components/WebUser.php:91`) строит cashbox-список:

- Дефолтное условие: `IS_DELETED = 0 AND USER_ID = <currentUserId>` (только собственная касса).
- Если `accessAllCashbox()` true: условие сбрасывает фильтр `USER_ID = X`, так что пользователь видит **каждую** не-удалённую кассу.

**Флаг полностью обходит role-based cashbox-изоляцию.** Это per-user override, позволяющий дать одному оператору полную cashbox-видимость без смены роли. Нет per-cashbox-гранта — он бинарный.

Cashbox-CRUD-контроллеры (`Cashbox`, `CashDesk`, `Transfer`, `FlowType`, `ComingType`, `Consumption`) обёрнуты в `accessRules() { roles => array(3) }` — то есть только роль 3 (admin) может управлять cashbox-определениями. Флаг `ACCESS_CASHBOX` управляет **operating**-scope, не конфигурацией.

### Country scope — `tbl_user_country`

`User::getCountryIds()` возвращает country-ID для текущего пользователя из `tbl_user_country`. Паттерн по actions:

```php
private function getCountryIds()
{
    if (Yii::app()->user->isAdmin() || Yii::app()->user->isSuperAdmin()) {
        return null; // means "no filter"
    }
    return $user->getCountryIds();
}
```

Найден verbatim в `BlacklistListAction.php:87`, `DealerCreateAction.php:214`, `DealerUpdateAction.php:237`, `SubscriptionListAction.php:159`. **Если добавляете новый manager/sale/key-account-видимый отчёт, копируйте этот паттерн.**

Практические следствия:

- Менеджер без строк в `tbl_user_country` видит **никаких дилеров**, не все. Пустой массив трактуется как «ваш scope пуст», не «нет ограничения».
- Admin/super-admin всегда видит все страны (фильтр не применяется).
- Партнёры фильтруются через `PartnerAccessService` — они видят только дилеров, которых сами создали.

### Паттерн per-cashbox-изоляции в запросах

Operator/manager/sale cashbox-запросы обычно join’ятся на `USER_ID = :currentUserId`, если `accessAllCashbox()` не возвращает true. **Нет механизма `cashbox.id IN (allowed list)`** — это всё-или-собственное.

## Матрица operations × roles

Operation-строки извлечены `grep -roE 'Access::(check|has|like)\([^,)]+' protected/modules/`. Каждая строка — реальная строка, используемая в codebase. Колонки, помеченные "grant", означают, что роль должна иметь явную строку в `tbl_access_users` с подходящим bitmask’ом. "auto" означает, что action достижим без гранта (admin-bypass, либо контроллер hardcode’ит role-проверку где-то ещё).

Легенда: A = Admin (auto), M = Manager, O = Operator, S = Sale, KA = Key Account, ME = Mentor, P = Partner, API = API.

| Операция | A | M | O | S | KA | ME | P | API | Модуль |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `operation.access.index` | auto | grant | grant | grant | grant | grant | n/a | n/a | access |
| `operation.dealer.index` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.payment` | auto | grant | grant | grant | grant | grant | n/a | n/a | operation/payment |
| `operation.dealer.subscription` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard/subscrip |
| `operation.dealer.settlement` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.package.index` | auto | grant | grant | grant | grant | grant | n/a | n/a | operation/relation |
| `operation.dealer.blacklist` | auto | grant | grant | grant | grant | grant | n/a | n/a | operation/view |
| `operation.dealer.change.creditdate` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.change.sales` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.contact` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.creditdate` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.creditsumma` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.min.license` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.min.summa` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.dealer.monthly` | auto | grant | grant | grant | grant | grant | n/a | n/a | dashboard |
| `operation.package.index` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | operation/package |
| `operation.package.smpro` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | operation |
| `operation.subscription.smpro` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | operation |
| `operation.tariff.index` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | operation/view |
| `operation.partner.dealer` | auto | n/a | n/a | n/a | n/a | n/a | hard-role | n/a | partner |
| `operation.partner.report.subscription` | auto | n/a | n/a | n/a | n/a | n/a | hard-role | n/a | partner |
| `operation.notification.index` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | notification |
| `operation.tally.index` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | notification |
| `operation.bonus.index3` | auto | grant | n/a | grant | grant | grant | n/a | n/a | bonus |
| `operation.bonus.plansales` | auto | grant | n/a | grant | grant | grant | n/a | n/a | bonus/plansales |
| `operation.bonus.quarters` | auto | grant | n/a | grant | grant | grant | n/a | n/a | bonus/quarters |
| `operation.bonus.team` | auto | grant | n/a | grant | grant | grant | n/a | n/a | bonus/team |
| `operation.month.mentor` | auto | grant | n/a | n/a | n/a | hard-role | n/a | n/a | bonus/mentor |
| `operation.kpi.leader` | auto | grant | n/a | grant | grant | n/a | n/a | n/a | bonus/kpileader |
| `operation.report.active.customers` | auto | grant | n/a | grant | grant | grant | n/a | n/a | report |
| `operation.report.churn.index` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.churn.detail` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.client.report` | auto | grant | n/a | grant | grant | grant | n/a | n/a | report |
| `operation.report.clients.by.packages` | auto | grant | n/a | grant | grant | n/a | n/a | n/a | report |
| `operation.report.count` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.dealer.report` | auto | grant | n/a | grant | grant | grant | n/a | n/a | report |
| `operation.report.debt.detail` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.debt.month` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.debt.cashlasss` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.detail.bydiler` | auto | grant | n/a | grant | grant | n/a | n/a | n/a | report |
| `operation.report.key_account` | auto | grant | n/a | n/a | hard-role | n/a | n/a | n/a | report |
| `operation.report.pivot` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.plan.sales` | auto | grant | n/a | grant | grant | n/a | n/a | n/a | report |
| `operation.report.region` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.summa` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.report.statistic.potential-churn` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `opreation.report.tactical-up-sell` (sic) | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `report.tgBot.index` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | report |
| `operation.chart.index` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | dashboard/chart |
| `operation.chart.table` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | dashboard/chart |
| `operation.revenue.index` | auto | grant | n/a | n/a | grant | n/a | n/a | n/a | dashboard/revenue |
| `operation.dashboard.fixBalance` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard |
| `operation.dashboard.fixBalances` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard |
| `operation.distributor.distribute` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/distr |
| `operation.distributor.revise` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/distr |
| `operation.distr.payment` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/distr |
| `operation.fix.index` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.run` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.run.action` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.add.operation` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.add.types` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.check.server` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.check.server.status` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.give.discount` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.remove.billing.access` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.write.server` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.fix.write.visit` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/fix |
| `operation.server.index` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | dashboard/server |
| `operation.setting.city` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | setting |
| `operation.setting.classification` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | setting |
| `operation.setting.country` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | setting |
| `operation.setting.currency` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | setting |
| `operation.setting.cause` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | setting |
| `operation.setting.systemlog` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | setting |
| `operation.setting.user` | auto | grant | n/a | n/a | n/a | n/a | n/a | n/a | setting |

Заметки по матрице:

- "auto" = `Access::has` short-circuit’ит на `true` из-за early-return `isAdmin()`.
- "grant" = роль технически имеет право выполнить операцию **тогда и только тогда**, когда per-user grant-строка в `tbl_access_users` несёт правильный bit. Другими словами: роль — это gating-слой сверху; грант — gating-слой снизу.
- "hard-role" = controller/action обходит operation-грант и проверяет роль напрямую (напр. `if (!$this->user->isPartner()) throw 403` в partner-actions; `ROLE != User::ROLE_MENTOR` в `MentorController`).
- "n/a" = роль обычно не имеет этого в UI-меню, и нет записанного grant-паттерна для неё.
- Operator (роль 5) показывает в основном "n/a", потому что операторы scoped в cashbox/payment-работу, и большинство других операций им не выдаются на практике. Они **могут** быть выданы, если admin поставит чекбокс в access UI.

## Gotchas

### 1. Admin-bypass тотален и очень рано

`Access::has`, `Access::like`, `Access::operation` и `Access::check` все начинаются с одной и той же проверки:

```php
if (Yii::app()->user->isAdmin()) {
    return true;
}
```

Это означает, что **ни одна operation-строка в `tbl_access_users` никогда не консультируется для админов**. Если пишете regression-тест на access-контроль, используйте не-admin пользователя — тестирование с админом пройдёт всё независимо от грантов.

### 2. `ACCESS_CASHBOX` — single-bit override

Пользователь с `ROLE = ROLE_OPERATOR` и `ACCESS_CASHBOX = 1` увидит все кассы, но его отчёты, dealer-листы и другие запросы всё ещё уважают его роль. Флаг влияет только на `WebUser::getCashbox()`. Не путайте «оператор с cashbox-all» с «admin-lite».

### 3. Country-whitelist — closed-by-default для не-админов

`User::getCountryIds()` возвращает пустой массив, если у пользователя нет строк `tbl_user_country`. Многие actions затем используют этот массив напрямую в `IN (...)`-предложении. Некоторые реализации country-filter паттерна производят SQL-синтаксис-ошибку или `WHERE ... IN ()` (всегда false), когда массив пуст — это означает, что не-admin пользователь без assigned-стран увидит **ничего**, не «всё». Всегда устанавливайте хотя бы одну country-строку при provisioning менеджера/sale/key-account.

### 4. `auth.php` — обманчивый

Yii `CAuthManager`-дерево в `protected/config/auth.php` выглядит как чистая иерархия ролей с правильным наследованием. **Оно не консультируется runtime access-проверками.** Фактический gate — `Access::operation()`, читающий `tbl_access_users`. Дерево существует для legacy-механизма `CWebUser::checkAccess()` и нескольких accessRules в старых контроллерах.

### 5. `IS_ADMIN` независим от `ROLE`

У пользователя может быть `ROLE = ROLE_MANAGER` и `IS_ADMIN = 1`. В этом случае `isAdmin()` возвращает false (он проверяет `ROLE`), а `isSuperAdmin()` возвращает true. Составная проверка `isAdmin() || isSuperAdmin()` используется в более чем десятке мест — убедитесь, что используете этот паттерн, когда хотите «любой admin-вариант», а не просто `isAdmin()`.

### 6. accessRules на cashbox-контроллерах hardcode `array(3)`

Контроллеры под `protected/modules/cashbox/controllers/` (`Cashbox`, `CashDesk`, `Transfer`, `FlowType`, `ComingType`, `Consumption`) используют legacy Yii `accessRules()` с `'roles' => array(3)`, а не `Access::check`. Это означает:

- Только `ROLE = 3` (admin) может достичь этих контроллеров; таблица operation-грантов здесь не имеет значения.
- Эти проверки полностью обходят `Access::has`, так что вы не можете выдать не-admin cashbox-config доступ через per-user grant UI.

### 7. Operator + `ACCESS_CASHBOX = 1` **не** равен admin для cashbox-ops

Даже если у оператора `ACCESS_CASHBOX = 1`, он не может достичь `cashbox/cashbox/create`, `cashbox/transfer/*` или `cashbox/flowType/*` — они защищены `accessRules() roles => array(3)` (только admin). Флаг влияет только на то, какие кассы появляются в селекторах и отчётах.

### 8. Partner-actions обходят operation-гранты

Partner-модуль проверяет `if (!$this->user->isPartner()) throw 403` наверху методов action, а не вызывает `Access::check`. Это означает:

- Грант `operation.partner.dealer` не-partner пользователю **ничего не делает** — они всё равно сначала натыкаются на role-проверку.
- Админы обходят всё, так что админы всё ещё могут вызывать partner-endpoints (это намеренно для поддержки).

### 9. Mentor-роль enforce’ится в обе стороны

`MentorController` проверяет `if ($mentor->ROLE != User::ROLE_MENTOR)` на **target**-пользователе, которого просматривают/обновляют, а не на acting-пользователе. Так что менеджер может видеть mentor-view ментора, но не может видеть его не-ментора. Проверка acting-пользователя — `Access::check('operation.month.mentor', Access::SHOW)`.

### 10. `Access::like` делает prefix-matching с SQL `LIKE`

`Access::like('operation.report')` возвращает true, если у пользователя есть любой грант, чьи `operations LIKE 'operation.report%'`. Полезно для «показать Reports-меню, если у пользователя есть любой отчёт вообще», но он делает raw-string-интерполяцию (`'{$operation}%'`) — никогда не передавайте user input. Codebase всегда передаёт только статические префиксы.

## См. также

- [/docs/sd-billing/modules/access](/docs/sd-billing/modules/access) — UI управления доступом и как редактируются гранты.
- [/docs/sd-billing/auth-and-access](/docs/sd-billing/auth-and-access) — login flow, сессии, token-based API auth.
- [/docs/sd-billing/workflows/operation-payment](/docs/sd-billing/workflows/operation-payment) — конкретный пример того, как `Access::check('operation.dealer.payment', Access::*)` защищает четыре CRUD-глагола в одном контроллере.
- [/docs/security/rbac](/docs/security/rbac) — cross-project RBAC-обзор.
- [/docs/security/data-isolation](/docs/security/data-isolation) — как country/dealer/filial-scoping взаимодействует с role-based-access по трём проектам.
