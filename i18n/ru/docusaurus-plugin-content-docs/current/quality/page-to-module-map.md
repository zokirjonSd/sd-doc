---
sidebar_position: 2
title: Карта страниц по модулям
audience: QA
---

# Карта страниц по модулям — каждый пункт навигации и где живёт код

> **Зачем этот документ.** В sd-main 40+ модулей, но в навигации всего ~10 разделов левого меню и 6 пунктов верхней панели. Каждый пункт навигации охватывает **несколько** модулей кода. План тестирования QA постоянно требует ответа на вопрос *"если я кликаю X, контроллер какого модуля обрабатывает action?"* — здесь ответ.
>
> **Источник.** Сгенерировано из `protected/components/SideMenu2.php` и `protected/components/TopMenu2.php` в sd-main. Перепроверять каждый раз, когда меняются эти файлы.

---

## Левая боковая панель — 10 разделов, 80+ страниц

### 🩺 Диагностика (Doctor) — только когда существует `/upload/doctor.txt` со значением `"OK"`

| Русская подпись | URL | RBAC | Есть QA-гайд? |
|---|---|---|---|
| Outlet T | `/doctor/forecast` | `operation.doctor.outlet` | нет |
| Установка плана Outlet T | `/doctor/outletPlan` | `operation.doctor.outletPlan` | нет |
| План по агентам | `/doctor/doctor2` | `operation.doctor.total` | нет |
| Установка плана по агентам | `/doctor/volume` | `operation.doctor.volumePlan` | нет |
| Strike Rate | `/doctor/doctor2/strikeRate` | `operation.doctor.strikeRate` | нет |
| План по SKU / АКБ / Strike (настройка + просмотр) | разные `/doctor/*` | `operation.doctor.*` | нет |

Все — под модулем `doctor`.

### 📋 Планы (Planning)

| Подпись | URL | Модуль | RBAC |
|---|---|---|---|
| Результаты | `/planning/monthly2` | planning | `operation.planning.results` |
| Outlet targeting | `/planning/outlet` | planning | `operation.planning.outlet` |
| Установка планов | `/planning` | planning | `operation.planning.setup` |
| План по товарам (настройка + просмотр) | `/stock/planProduct/*` | **stock** | `operation.planning.byproduct*` |

### 📦 Заявки (Orders) — покрыто QA-гайдом

| Подпись | URL | Модуль |
|---|---|---|
| Заявки | `/orders/list` | orders |
| Заявки (версия 1) | `/orders/orders` | orders |
| Создать заказ | `/orders/view/createOrder` | orders |
| Создать заказ (версия 1) | `/orders/createOrder` | orders |
| Создать возврат с полки | `/orders/recoveryOrder/create` | orders |
| Отказы | `/orders/rejects` | orders |
| Создать обмен | `/orders/recoveryOrder/createReplace` | orders |
| Онлайн заявки | `/onlineOrder/order` | onlineOrder |
| Заявки на карте | `/orders/view/onMap` | orders |
| Импорт статусов / Импорт заказов / Импорт возвратов | `/orders/orders/editStatus`, `/orders/importOrder*` | orders |
| Заявки (Van Selling), Возврат (Van Selling) | `/vs/order`, `/vs/view/return` | vs |
| История заказов (количество) | `/report/ordersReport` | report |

### 🏬 Склад (Stock) — покрыто QA-гайдом

Охватывает `warehouse`, `stock`, `store`, плюс пункты, зависящие от филиала, из `orders/supplier`.

Ключевые URL по ответственности:
- **CRUD магазинов**: `/warehouse/list` — модуль `warehouse`
- **Просмотр остатков**: `/stock/stock/detail` — модуль `stock`
- **Поступления**: `/warehouse/view/listPurchase`, список черновиков `/warehouse/view/purchaseDraft` — `warehouse`
- **Корректировки**: `/warehouse/view/listAdjustment` — `warehouse`
- **Перемещения**: `/warehouse/view/exchangeList` — `warehouse`
- **Списания**: `/stock/excretion` — `stock`
- **Отчёты** (сводные, ежедневный остаток, лот, прибыль): `/stock/*` — `stock`
- **Межфилиальные перемещения и приёмка от поставщика** (только когда `!FilialComponent::isOnlyFilial()`): `/orders/supplier/receipt`, `/stock/purchase/refund?movement=1`, `/warehouse/view/filialMovement` — orders + stock + warehouse
- **Догруз экспедиторам** (когда включено параметрами): `/orders/expeditorLoadNeo` — orders

### 🏷️ Маркировка (Marking) — *только Узбекистан, роли 3/5/20*

| Подпись | URL | Модуль |
|---|---|---|
| Приёмка (Acceptance) | `/markirovka/view/incomingInvoices` | markirovka |
| Реализация (Sale) | `/markirovka/view/outgoingInvoices` | markirovka |

QA-гайд: нет, к написанию.

### 👥 Клиенты (Clients) — частично покрыто QA-гайдом

| Подпись | URL | Модуль | Есть QA? |
|---|---|---|---|
| Клиенты *(или Торговые точки в режиме контрагентов)* | `/clients/client` | clients | да |
| Контрагенты *(только режим контрагентов)* | `/clients/contragent` | clients | нет |
| Клиенты на карте | `/gps2` | gps2 | нет |
| Визиты агентов | `/clients/agentRoute` | clients | нет |
| Клиенты на карте (новое) | `/clients/view/clientMap` | clients | нет |
| Оборудования | `/inventory/list` | inventory | нет |
| Остатки в торговых точках | `/clients/stock` | clients | нет |
| Объединение клиентов | `/clients/client/duplicate` | clients | да |
| Контакты | `/onlineOrder/contact` | onlineOrder | нет |
| Отчеты по тарам | `/clients/taradoc` | clients | нет |
| iDokon POS | `/integration/view/idokon` | integration | нет |
| СМС рассылка *(только UZ)* | `/sms/view/list` | sms | нет |

### 👨‍💼 Команда (Team) — покрыто QA-гайдом

| Подпись | URL | Модуль |
|---|---|---|
| Агенты | `/staff/view/agent` | staff |
| Супервайзеры | `/staff/view/supervisor` | staff |
| Экспедиторы | `/staff/view/expeditor` | staff |
| Торговая команда | `/team/auditor` | team |
| KPI агентов / настройка | `/dashboard/kpi`, `/agents/kpiNew` | dashboard + agents |
| KPI супервайзеров / настройка | `/dashboard/kpi?superviser=y`, `/agents/kpiNew/superviser` | dashboard + agents |
| KPI экспедиторов / настройка | `/dashboard/kpiExpeditor/*` | dashboard |
| Дневной KPI *(когда включено параметрами)* | `/dashboard/kpi/daily` | dashboard |
| Распределение товаров | `/agents/limit` | agents |
| Задачи | `/agents/taskNew` | agents |

### 🔍 Аудит (Audit) — v1, скрыт, когда включён v2

| Подпись | URL | Модуль |
|---|---|---|
| Дневной отчет | `/audit/dashboard/daily` | audit |
| Проверки | `/audit/audits` | audit |
| Доля полки | `/audit/facing` | audit |
| Присутствие | `/audit/sku` | audit |
| Анализ цен | `/audit/price` | audit |
| Мерчандайзинг / Опрос | `/audit/pollResult` | audit |
| Сторчек | `/audit/storecheck` | audit |
| Настройки / Рейтинг | `/audit/settings`, `/audit/photoReport` | audit |

QA-гайд: нет.

### 🔍 Аудит 2 — новее, заменяет v1

| Подпись | URL | Модуль |
|---|---|---|
| Дневной отчет | `/adt/dashboard` | adt |
| Ритейл аудит | `/adt/adtAudit/fullReport` | adt |
| Контроль мерчендайзеров | `/adt/mixReport/index` | adt |
| Отчет по дневному посещению | `/report/reportVisit/auditor` | report |
| Клиенты (в области аудита) | `/adt/client` | adt |
| Настройки | `/adt/settings` | adt |
| Отчёты | `/adt/reports` | adt |
| Рейтинг фото-отчётов | `/audit/photoReport` | audit (общий) |
| Отчет по визиту мерчандайзеров | `/adt/visitReport` | adt |

QA-гайд: нет.

### ⚙️ Настройки (Settings) — одна точка входа → ~20 подстраниц

`/settings/diler` — лендинг. Модуль settings владеет 50+ контроллерами. Подстраницы с наибольшей QA-ценностью:

- `/settings/diler` — глобальная конфигурация дилера (НДС, валюта, оператор ЭСФ)
- `/settings/cashbox` — CRUD касс (пересечение: также по `/clients/finans/cashbox`)
- `/settings/currency`, `/settings/priceType`, `/settings/channel`, `/settings/clientCategory`, `/settings/clientType`
- `/settings/bonus`, `/settings/skidkaManual` — правила бонусов / скидок
- `/settings/royalty` — правила роялти
- `/settings/access` или `/settings/user` — RBAC + пользователи
- `/settings/closed` — закрытие периода

---

## Верхняя панель — 6 разделов

### 📊 Супервайзер / Продажи / Финансы — одностраничные дашборды

| Подпись | URL | Модуль |
|---|---|---|
| Супервайзер | `/dashboard/supervayzer` | dashboard |
| Продажи | `/dashboard/sales` | dashboard |
| Финансы | `/dashboard/finans` | dashboard |

### 📈 Отчёты (Reports) — модуль `report`, 35+ подстраниц

С наибольшей QA-ценностью:
- Заказы по агентам — `/report/agent`
- Продажи по клиентам (1/2/3) — `/report/customer/*`
- Продажи по товарам / По Sku 2.0 — `/report/volumeReport`, `version2`
- Отгрузки / Долги / Возвраты по экспедиторам — `/report/expeditor*`, `/report/expeditorDebt`
- По бонусам / Накопительный бонус — `/report/bonusReport`, `bonusAccumulation`
- По визитам (1.0 + 2.0) — `/report/agent/visit`, `/report/report`
- RFM, Конструктор отчётов — `/report/rfm`, `/report/reportBuilder`
- Универсальные отчёты — `/report/saleDetail`, `/report/discountDetail`

### 💰 Касса (Cashbox) — три подгруппы

**Расчеты с клиентами** — модуль `clients/finans` и `dashboard`:
- Оплаты клиентов — `/clients/finans`
- Акт сверки с клиентом — `/clients/finans/revise2`
- Обороты по всем клиентам — `/clients/finans/report`
- Долги по агентам и экспедиторам — `/dashboard/dolg`
- Начальные балансы — `/clients/finans/initialBalans`
- Отчет по поступлениям — `/dashboard/kassaIncome`
- Балансы клиентов — `/clients/transactions`
- Долги по заказам — `/clients/computation`
- Отчет по кассе — `/clients/transactionPivot`
- Задолженность клиентов (по отгрузке) — `/clients/view/clientDebtByShipment`

**Расчеты с поставщиками** — модуль `clients/shipper*`:
- Поставщики — `/clients/shipper`
- Оплаты поставщикам — `/clients/shipperFinans`
- Обороты по всем поставщикам — `/clients/shipperFinans/report`
- Акт сверки c поставщиком — `/clients/shipperFinans/revise`
- Начальные балансы поставщиков — `/clients/shipperFinans/initialBalans`

**Прочие** — модуль `finans` и `payment`:
- Расходы — `/finans/consumption`
- Остатки денежных средств — `/clients/finans/cashboxBalans`
- Движения денежных средств — `/finans/consumption/report`
- Кассы — `/clients/finans/cashbox`
- Статьи и Фонды — `/finans/consumption/category`
- Прочие приходы в кассу — `/finans/consumption/credit`
- Подтверждение оплаты — `/payment/approval`
- Подтверждение оплаты доставщиков / агентов (версия 1) — `/clients/finans/deliver*`
- P&L (условно) — `/finans/pnl`
- Перевод денежных средств между филиалами — `/finans/paymentTransfer`

### 🛰️ GPS — модули `gps` и `gps2`

| Подпись | URL | Модуль |
|---|---|---|
| GPS 1 | `/gps/monitoring` | gps |
| GPS 2 | `/gps2/monitoring` | gps2 |

QA-гайд: нет.

---

## Быстрый поиск "какой модуль владеет этим URL?"

| Префикс URL | Серверный модуль |
|---|---|
| `/clients/...` (большинство путей) | clients |
| `/clients/finans/...`, `/clients/transactions`, `/clients/computation` | clients (подобласть finans) |
| `/clients/shipper*` | clients (подобласть учёта поставщиков) |
| `/finans/...` | finans (отдельно от `/clients/finans`) |
| `/orders/...` | orders |
| `/onlineOrder/...` | onlineOrder |
| `/vs/...` | vs (van-selling) |
| `/staff/...` | staff (CRUD для агента / супервайзера / экспедитора) |
| `/agents/...` | agents (KPI, лимиты, taskNew) |
| `/team/...` | team |
| `/dashboard/...` | dashboard (KPI-виды, сводки, kassaIncome) |
| `/warehouse/...` | warehouse |
| `/stock/...` | stock |
| `/store/...` | store |
| `/inventory/...` | inventory (основные средства, *не* остатки товара) |
| `/markirovka/...` | markirovka |
| `/audit/...` | audit (v1) |
| `/adt/...` | adt (audit v2) |
| `/report/...` | report |
| `/payment/...` | payment |
| `/settings/...` | settings |
| `/integration/...` | integration |
| `/gps/...` | gps |
| `/gps2/...` | gps2 |
| `/planning/...` | planning |
| `/doctor/...` | doctor |
| `/sms/...` | sms |

## Когда эта карта расходится с реальностью

Источник истины — два файла `SideMenu2.php` и `TopMenu2.php`. Если вы нашли страницу в UI, которой нет на этой карте, сначала прочитайте эти два файла — в них есть условная логика (мультифилиал, режим контрагентов, только-UZ, ограничения free-trial), которая скрывает пункты у некоторых пользователей.
