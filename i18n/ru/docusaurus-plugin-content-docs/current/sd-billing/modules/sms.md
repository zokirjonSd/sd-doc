---
sidebar_position: 4
title: модуль sms
audience: [engineering, billing-ops, integrations]
summary: Каталог SMS-пакетов плюс журнал купленных пакетов, поддерживающий систему квот SMS для дилеров. Оборачивает интеграции с Eskiz (UZ) и Mobizon (KZ) и сверяет квитанции доставки обратно в счётчик использования на пакет.
topics: [sd-billing, sms, eskiz, mobizon, dlr, quota]
---

# Модуль `sms` в sd-billing

Модуль `sms` — это UI управления системой SMS-квот sd-billing. Дилеры покупают бандлы SMS-кредитов из каталога строк `SmsPackage`, покупка производит строку `SmsBoughtPackage`, которая фиксирует цену и лимит на момент покупки, и по мере того, как SD-app отправляет сообщения, счётчики `USED_LIMIT` этих строк инкрементируются на основе квитанций доставки (DLR) от вышестоящего провайдера.

Этот модуль владеет каталогом и CRUD журнала покупок. Фактический путь отправки и DLR живёт в `api/SmsController` (входящие вебхуки от Eskiz/Mobizon) и `protected/components/Sms.php` (исходящий клиент провайдера). Оба ссылаются ниже.

## Ключевые возможности

| Возможность | Что делает | Роль(и) владельца |
|---|---|---|
| CRUD каталога пакетов | Создать, редактировать, удалить строки `SmsPackage` (имя, валюта, лимит SMS, цена) | role 3 admin |
| Журнал купленных пакетов | Перечислить и soft-удалить строки `SmsBoughtPackage` (одна на покупку дилера) | role 3 admin |
| Отображение баланса Eskiz | Страница index каталога вызывает `Sms::userInfo()` и рендерит живой баланс аккаунта Eskiz в шапке страницы | role 3 admin |
| Кеширование токена Eskiz | Компонент `Sms` кеширует bearer-токен в `upload/sms_token.txt` на 30 дней; крон ротатирует его в 08:00 ежедневно | system |
| Маршрутизация провайдера | Трафик UZ → Eskiz (`notify.eskiz.uz`); трафик KZ → Mobizon (`api.mobizon.kz`) — выбирается на вызов на основе страны дилера, не самим дилером | engineering |
| Сверка DLR | `api/sms/callback` потребляет колбэки статуса DELIVERED, декрементирует `SmsBoughtPackage.USED_LIMIT` против совпадения `LIKE %dealer_id%` | system |

## Каталог

```
protected/modules/sms/
  SmsModule.php
  controllers/
    PackageController.php       (5 действий: index, returnAjaxForm, createAjax, updateAjax, delete)
    BoughtController.php        (2 действия: index, delete)
  models/
    SmsPackage.php              # каталог d0_sms_packages
    SmsBoughtPackage.php        # купленный журнал d0_sms_bought_packages
    BoughtPackage.php           # легаси алиас
  views/
    package/                    # UI каталога (_form.php + index.php)
    bought/                     # UI купленного журнала

# в другом месте, но упомянуто:
protected/components/
  Sms.php                       # клиент провайдера Eskiz / Mobizon + кеш токена
protected/modules/api/controllers/
  SmsController.php             # входящий DLR-вебхук (actionCallback) + исходящие прокси отправки
```

## Контроллеры

| Контроллер | Назначение | Действия | Авторизация |
|---|---|---|---|
| `PackageController` | CRUD каталога `SmsPackage` | `index`, `returnAjaxForm`, `createAjax`, `updateAjax`, `delete` | Yii фильтр `accessControl`; `roles => [3]` (admin) только на `index`. Другие действия наследуют то же allow-правило через `accessRules()` |
| `BoughtController` | Управление купленным журналом | `index`, `delete` | То же — `accessControl` с `roles => [3]` на `index` |

### Действия `PackageController`

| Действие | Метод | Что делает |
|---|---|---|
| `actionIndex` | GET, POST | GET рендерит `views/package/index.php` со списком пакетов, фильтром валют и живым балансом Eskiz из `Sms::userInfo()`. POST с `name=delete` и `delete_id` soft-удаляет один `SmsPackage` |
| `actionReturnAjaxForm` | XHR | Возвращает partial `_form.php` для создания или обновления. С заданным `update_id` загружает существующую строку; иначе сервит пустую новую модель |
| `actionCreateAjax` | POST/XHR | Валидирует новый `SmsPackage`, штампует `CREATED_BY`, сохраняет. Возвращает `{success: true, id}` или `{success: false, errors}` |
| `actionUpdateAjax` | POST/XHR | Загружает через `loadModel`, устанавливает `UPDATED_BY`, сохраняет. Та же форма ответа |
| `actionDelete` | POST | Массовое soft-удаление: разбирает CSV `ids`, вызывает `SmsPackage::deletePackage()` на каждом, перенаправляет |

`init()` контроллера вызывает `$this->ajaxCrudBehavior->register_Js_Css()`, а карта `behaviors()` регистрирует стандартный sd-billing `AjaxCrudBehavior` против `SmsPackage` с form-alias `_form` и 10 строками на страницу.

### Действия `BoughtController`

| Действие | Метод | Что делает |
|---|---|---|
| `actionIndex` | GET, POST | GET рендерит купленный журнал, отфильтрованный по валюте. POST с `name=delete` и `delete_id` soft-удаляет один `SmsBoughtPackage` через `model->deletePackage()` |
| `actionDelete` | POST | Массовое soft-удаление из CSV `ids`, перенаправление на POST-поле `redirect` |

## Интеграция провайдера

`protected/components/Sms.php` — исходящий клиент. Он экспонирует:

| Метод | Провайдер | Эндпоинт | Авторизация |
|---|---|---|---|
| `userInfo()` | Eskiz | `GET notify.eskiz.uz/api/auth/user` | `Authorization: Bearer :token:` |
| `send($phone, $txt)` | Eskiz | `POST notify.eskiz.uz/api/message/sms/send` (с `4546`) | Bearer-токен |
| `sendKz($phone, $txt)` | Mobizon | `POST api.mobizon.kz/service/Message/SendSmsMessage` | API-ключ в URL |
| `multy($messages, $host)` | Eskiz | `POST notify.eskiz.uz/api/message/sms/send-batch` (мульти-получатель) | Bearer-токен |
| `deleteToken()` | n/a | Удаляет кешированный файл токена | n/a |

Токен Eskiz живёт в `upload/sms_token.txt` и обновляется при конструировании, если отсутствует. Cron-задача в 08:00 ежедневно вызывает `deleteToken()`, чтобы форсировать ротацию перед истечением 30 дней. Учётные данные — захардкоженные константы в `Sms.php`:

```
const EMAIL    = "a.bozorov@gmail.com"
const PASSWORD = ":redacted-eskiz-password:"
```

API-ключ Mobizon захардкожен в теле метода `sendKz`. Оба отмечены в [Security landmines](../security-landmines.md).

## Покупка, отправка и сверка DLR

```mermaid
sequenceDiagram
  participant Ops as sd-billing admin
  participant Pkg as PackageController
  participant Bought as SmsBoughtPackage
  participant SD as SD-app
  participant Eskiz as Eskiz / Mobizon
  participant Cb as api/sms/callback

  Ops->>Pkg: createAjax (определить строку каталога)
  Pkg-->>Ops: SmsPackage сохранён

  Note over SD,Eskiz: дилер покупает пакет
  SD->>Bought: вставить SmsBoughtPackage<br/>PACKAGE_ID, DEALERS, AMOUNT, SMS_LIMIT, USED_LIMIT=0

  Note over SD,Eskiz: дилер отправляет SMS
  SD->>Eskiz: Sms.send phone txt
  Eskiz-->>SD: { status: 'waiting', id }

  Eskiz->>Cb: POST host, status:DELIVERED, sms_count
  Cb->>Bought: WHERE DEALERS LIKE %dealer_id% AND USED_LIMIT < SMS_LIMIT
  loop осушать sms_count по открытым пакетам
    Cb->>Bought: bought.USED_LIMIT += min sms_count, getLimit
  end
  Cb->>SD: POST domain /sms/callback/item (переслать DLR)
```

Путь колбэка DLR:

1. `api/sms/callback` пишет сырой payload в `log/sms-callback-all.json` для аудита.
2. Сопоставляет `host` со строкой `Diler`.
3. На `status: DELIVERED` находит все не-полностью-потреблённые строки `SmsBoughtPackage` дилера и осушает `sms_count` по ним от старых.
4. На `DELIVERED` или `REJECTED` пересылает колбэк в SD-app дилера по `{DOMAIN}/sms/callback/item` для downstream обработки.

## Точки взаимодействия с другими модулями

- **`api/sms/callback`** пишет `SmsBoughtPackage.USED_LIMIT`. Модуль `sms` владеет моделью, но записи происходят в модуле `api`.
- **`d0_diler.HOST`** — ключ поиска для сопоставления DLR с дилерами. Переименование host'а без обновления исходящего URL колбэка SD-app тихо ломает сверку.
- **`Currency`** — источник dropdown как на странице каталога, так и на странице журнала — пакеты ценятся в конкретной валюте, и только покупки в той валюте уменьшают пакет.
- **Модуль `operation`** — покупки происходят через operation/dealer-поток, который вставляет строку `SmsBoughtPackage`. Этот модуль — сторона чтения и очистки.

## Подводные камни

- **Колонка DEALERS — это строка через запятую, сопоставляется через `LIKE %dealer_id%`.** Дилер с id `12` будет совпадать с купленным пакетом, у которого `DEALERS = "1,123,5"` (id 12 не в нём, но `12` — подстрока `123`). Это известный soft-баг — оборачивайте id в запятые (`,12,`) перед сопоставлением для митигации.
- **Учётные данные Eskiz захардкожены.** `protected/components/Sms.php` поставляется с литеральными константами EMAIL/PASSWORD. Ротация требует переразвёртывания. См. [Security landmines](../security-landmines.md).
- **API-ключ Mobizon в URL.** `Sms::sendKz` строит URL с `apiKey=...` inline. Ключ утекает в любой HTTP-debug лог, который записывает полные URL.
- **`Sms::send` всегда отправляет `from: '4546'`.** Нет per-tenant nickname пока — каждая узбекская SMS появляется от `4546`. Подгоните при регистрации кастомных nickname в Eskiz.
- **`actionIndex` `PackageController` бьёт Eskiz на каждом рендере.** Медленные ответы Eskiz задерживают страницу. Есть fallback `deleteToken()`, если токен истёк, но нет кеширования самого payload `userInfo`.
- **`accessControl` `roles => [3]`** — единственная авторизация. Нет интеграции `Access::check('sms.package.index')` с сеткой operation — добавление sms-прав не-админ ролям требует расширения `accessRules()` контроллера, не UI доступа.
- **`deletePackage()` — soft-удаление.** Обе модели устанавливают `IS_DELETED = 1` вместо удаления строки. Запросы списка включают `IS_DELETED = 0`; ad-hoc SQL должен фильтровать явно.
- **Пересылка DLR — fire-and-forget.** Пересылка в `{DOMAIN}/sms/callback/item` — синхронный `Curl::run`, ответ которого отбрасывается. Простой SD-app сбрасывает DLR для стороны дилера; счётчик sd-billing всё равно инкрементируется.

## См. также

- [модуль api](./api.md) — входящий DLR `SmsController::actionCallback`
- [Cron and settlement](../cron-and-settlement.md) — ротация токена Eskiz в 08:00
- [Security landmines](../security-landmines.md) — захардкоженные учётные данные Eskiz и Mobizon
- Источник: `protected/modules/sms/controllers/PackageController.php`, `protected/modules/sms/controllers/BoughtController.php`, `protected/components/Sms.php`
