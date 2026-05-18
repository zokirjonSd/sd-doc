---
sidebar_position: 2
title: Sahifa-modul xaritasi
audience: QA
---

# Sahifa-modul xaritasi — har bir navigatsiya elementi va kod qayerda joylashgan

> **Nima uchun bu mavjud.** sd-mainda 40+ modul bor, lekin navigatsiyada faqat ~10 ta chap menyu bo'limi va 6 ta yuqori panel elementi mavjud. Har bir navigatsiya elementi **bir nechta** kod modulini qamrab oladi. QA test rejalari doimo *"X tugmasini bossam, qaysi modulning controlleri actionni boshqaradi?"* degan savolga javob talab qiladi — bu yerda javob.
>
> **Manba.** sd-maindagi `protected/components/SideMenu2.php` va `protected/components/TopMenu2.php` dan generatsiya qilingan. Ushbu fayllar o'zgargan har safar qayta tekshirish kerak.

---

## Chap sidebar — 10 bo'lim, 80+ sahifa

### 🩺 Diagnostika (Doctor) — faqat `/upload/doctor.txt` `"OK"` qiymati bilan mavjud bo'lganda

| Ruscha yorliq | URL | RBAC | QA qo'llanmasi bormi? |
|---|---|---|---|
| Outlet T | `/doctor/forecast` | `operation.doctor.outlet` | yo'q |
| Outlet T rejasini o'rnatish | `/doctor/outletPlan` | `operation.doctor.outletPlan` | yo'q |
| Agentlar bo'yicha reja | `/doctor/doctor2` | `operation.doctor.total` | yo'q |
| Agentlar bo'yicha rejani o'rnatish | `/doctor/volume` | `operation.doctor.volumePlan` | yo'q |
| Strike Rate | `/doctor/doctor2/strikeRate` | `operation.doctor.strikeRate` | yo'q |
| SKU / AKB / Strike bo'yicha reja (sozlash + ko'rish) | turli `/doctor/*` | `operation.doctor.*` | yo'q |

Hammasi `doctor` moduli ostida.

### 📋 Rejalar (Planning)

| Yorliq | URL | Modul | RBAC |
|---|---|---|---|
| Natijalar | `/planning/monthly2` | planning | `operation.planning.results` |
| Outlet targeting | `/planning/outlet` | planning | `operation.planning.outlet` |
| Rejalarni o'rnatish | `/planning` | planning | `operation.planning.setup` |
| Tovarlar bo'yicha reja (sozlash + ko'rish) | `/stock/planProduct/*` | **stock** | `operation.planning.byproduct*` |

### 📦 Buyurtmalar (Orders) — QA qo'llanmasi bilan qamrab olingan

| Yorliq | URL | Modul |
|---|---|---|
| **Заявки** | `/orders/list` | orders |
| **Заявки (версия 1)** | `/orders/orders` | orders |
| **Создать заказ** | `/orders/view/createOrder` | orders |
| **Создать заказ (версия 1)** | `/orders/createOrder` | orders |
| **Создать возврат с полки** | `/orders/recoveryOrder/create` | orders |
| **Отказы** | `/orders/rejects` | orders |
| **Создать обмен** | `/orders/recoveryOrder/createReplace` | orders |
| **Онлайн заявки** | `/onlineOrder/order` | onlineOrder |
| **Заявки на карте** | `/orders/view/onMap` | orders |
| **Импорт статусов / Импорт заказов / Импорт возвратов** | `/orders/orders/editStatus`, `/orders/importOrder*` | orders |
| **Заявки (Van Selling), Возврат (Van Selling)** | `/vs/order`, `/vs/view/return` | vs |
| **История заказов (количество)** | `/report/ordersReport` | report |

### 🏬 Ombor (Stock) — QA qo'llanmasi bilan qamrab olingan

`warehouse`, `stock`, `store` modullarini, shuningdek `orders/supplier` dan filialga bog'liq elementlarni qamrab oladi.

Asosiy URL lar mas'uliyati bo'yicha:
- **Do'konlar CRUD**: `/warehouse/list` — `warehouse` moduli
- **Qoldiqlar ko'rinishi**: `/stock/stock/detail` — `stock` moduli
- **Kirimlar**: `/warehouse/view/listPurchase`, qoralama ro'yxati `/warehouse/view/purchaseDraft` — `warehouse`
- **Tuzatishlar**: `/warehouse/view/listAdjustment` — `warehouse`
- **Ko'chirishlar**: `/warehouse/view/exchangeList` — `warehouse`
- **Hisobdan chiqarish**: `/stock/excretion` — `stock`
- **Hisobotlar** (pivotlar, kunlik qoldiq, lot, foyda): `/stock/*` — `stock`
- **Filiallar aro ko'chirish va yetkazib beruvchidan qabul qilish** (faqat `!FilialComponent::isOnlyFilial()` bo'lganda): `/orders/supplier/receipt`, `/stock/purchase/refund?movement=1`, `/warehouse/view/filialMovement` — orders + stock + warehouse
- **Ekspeditorlarga qo'shimcha yuklash** (parametrlar ruxsat berganda): `/orders/expeditorLoadNeo` — orders

### 🏷️ Markirovka — *faqat O'zbekiston, rollar 3/5/20*

| Yorliq | URL | Modul |
|---|---|---|
| Qabul qilish (Acceptance) | `/markirovka/view/incomingInvoices` | markirovka |
| Realizatsiya (Sale) | `/markirovka/view/outgoingInvoices` | markirovka |

QA qo'llanmasi: yo'q, yozish kerak.

### 👥 Mijozlar (Clients) — QA qo'llanmasi bilan qisman qamrab olingan

| Yorliq | URL | Modul | QA bormi? |
|---|---|---|---|
| **Клиенты** *(yoki kontragent rejimida **Торговые точки**)* | `/clients/client` | clients | ha |
| **Контрагенты** *(faqat kontragent rejimi)* | `/clients/contragent` | clients | yo'q |
| **Клиенты на карте** | `/gps2` | gps2 | yo'q |
| **Визиты агентов** | `/clients/agentRoute` | clients | yo'q |
| **Клиенты на карте (new)** | `/clients/view/clientMap` | clients | yo'q |
| **Оборудования** | `/inventory/list` | inventory | yo'q |
| **Остатки в торговых точках** | `/clients/stock` | clients | yo'q |
| **Объединение клиентов** | `/clients/client/duplicate` | clients | ha |
| **Контакты** | `/onlineOrder/contact` | onlineOrder | yo'q |
| **Отчеты по тарам** | `/clients/taradoc` | clients | yo'q |
| iDokon POS | `/integration/view/idokon` | integration | yo'q |
| **СМС рассылка** *(faqat UZ)* | `/sms/view/list` | sms | yo'q |

### 👨‍💼 Jamoa (Team) — QA qo'llanmasi bilan qamrab olingan

| Yorliq | URL | Modul |
|---|---|---|
| Agentlar | `/staff/view/agent` | staff |
| Supervayzerlar | `/staff/view/supervisor` | staff |
| Ekspeditorlar | `/staff/view/expeditor` | staff |
| Savdo jamoasi | `/team/auditor` | team |
| Agentlar KPI / sozlash | `/dashboard/kpi`, `/agents/kpiNew` | dashboard + agents |
| Supervayzerlar KPI / sozlash | `/dashboard/kpi?superviser=y`, `/agents/kpiNew/superviser` | dashboard + agents |
| Ekspeditorlar KPI / sozlash | `/dashboard/kpiExpeditor/*` | dashboard |
| Kunlik KPI *(parametrlar ruxsat berganda)* | `/dashboard/kpi/daily` | dashboard |
| Tovarlarni taqsimlash | `/agents/limit` | agents |
| Vazifalar | `/agents/taskNew` | agents |

### 🔍 Audit — v1, v2 yoqilganda yashiriladi

| Yorliq | URL | Modul |
|---|---|---|
| **Дневной отчет** | `/audit/dashboard/daily` | audit |
| **Проверки** | `/audit/audits` | audit |
| **Доля полки** | `/audit/facing` | audit |
| **Присутствие** | `/audit/sku` | audit |
| **Анализ цен** | `/audit/price` | audit |
| **Мерчандайзинг / Опрос** | `/audit/pollResult` | audit |
| Storcheck | `/audit/storecheck` | audit |
| **Настройки / Рейтинг** | `/audit/settings`, `/audit/photoReport` | audit |

QA qo'llanmasi: yo'q.

### 🔍 Audit 2 — yangiroq, v1 ni almashtiradi

| Yorliq | URL | Modul |
|---|---|---|
| **Дневной отчет** | `/adt/dashboard` | adt |
| **Ритейл аудит** | `/adt/adtAudit/fullReport` | adt |
| **Контроль мерчендайзеров** | `/adt/mixReport/index` | adt |
| **Отчет по дневному посещению** | `/report/reportVisit/auditor` | report |
| **Клиенты (audit-scoped)** | `/adt/client` | adt |
| **Настройки** | `/adt/settings` | adt |
| **Отчёты** | `/adt/reports` | adt |
| **Рейтинг фото-отчётов** | `/audit/photoReport` | audit (umumiy) |
| **Отчет по визиту мерчандайзеров** | `/adt/visitReport` | adt |

QA qo'llanmasi: yo'q.

### ⚙️ Sozlamalar (Settings) — bitta kirish nuqtasi → ~20 quyi sahifa

`/settings/diler` — landing. Settings moduli 50+ controllerga egalik qiladi. Eng yuqori QA qiymatli quyi sahifalar:

- `/settings/diler` — diler global konfiguratsiyasi (NDS, valyuta, ESF operatori)
- `/settings/cashbox` — kassa CRUD (kesishish: `/clients/finans/cashbox` da ham)
- `/settings/currency`, `/settings/priceType`, `/settings/channel`, `/settings/clientCategory`, `/settings/clientType`
- `/settings/bonus`, `/settings/skidkaManual` — bonus / chegirma qoidalari
- `/settings/royalty` — royalti qoidalari
- `/settings/access` yoki `/settings/user` — RBAC + foydalanuvchilar
- `/settings/closed` — davrni yopish

---

## Yuqori navbar — 6 bo'lim

### 📊 Supervayzer / Sotuvlar / Moliya — bir sahifali dashboardlar

| Yorliq | URL | Modul |
|---|---|---|
| **Супервайзер** | `/dashboard/supervayzer` | dashboard |
| **Продажи** | `/dashboard/sales` | dashboard |
| **Финансы** | `/dashboard/finans` | dashboard |

### 📈 Hisobotlar (Reports) — `report` moduli, 35+ quyi sahifa

Eng yuqori QA qiymatli:
- Agentlar bo'yicha buyurtmalar — `/report/agent`
- Mijozlar bo'yicha sotuvlar (1/2/3) — `/report/customer/*`
- Tovarlar bo'yicha sotuvlar / SKU 2.0 bo'yicha — `/report/volumeReport`, `version2`
- Ekspeditorlar bo'yicha jo'natishlar / Qarzlar / Qaytarishlar — `/report/expeditor*`, `/report/expeditorDebt`
- Bonuslar bo'yicha / Jamlanma bonus — `/report/bonusReport`, `bonusAccumulation`
- Tashriflar bo'yicha (1.0 + 2.0) — `/report/agent/visit`, `/report/report`
- RFM, Hisobot konstruktori — `/report/rfm`, `/report/reportBuilder`
- Universal hisobotlar — `/report/saleDetail`, `/report/discountDetail`

### 💰 Kassa (Cashbox) — uchta quyi guruh

**Mijozlar bilan hisob-kitoblar** — `clients/finans` va `dashboard` moduli:
- **Оплаты клиентов** — `/clients/finans`
- **Акт сверки с клиентом** — `/clients/finans/revise2`
- **Обороты по всем клиентам** — `/clients/finans/report`
- **Долги по агентам и экспедиторам** — `/dashboard/dolg`
- **Начальные балансы** — `/clients/finans/initialBalans`
- **Отчет по поступлениям** — `/dashboard/kassaIncome`
- **Балансы клиентов** — `/clients/transactions`
- **Долги по заказам** — `/clients/computation`
- **Отчет по кассе** — `/clients/transactionPivot`
- **Задолженность клиентов (по отгрузке)** — `/clients/view/clientDebtByShipment`

**Yetkazib beruvchilar bilan hisob-kitoblar** — `clients/shipper*` moduli:
- **Поставщики** — `/clients/shipper`
- **Оплаты поставщикам** — `/clients/shipperFinans`
- **Обороты по всем поставщикам** — `/clients/shipperFinans/report`
- **Акт сверки c поставщиком** — `/clients/shipperFinans/revise`
- **Начальные балансы поставщиков** — `/clients/shipperFinans/initialBalans`

**Boshqalar** — `finans` va `payment` moduli:
- **Расходы** — `/finans/consumption`
- **Остатки денежных средств** — `/clients/finans/cashboxBalans`
- **Движения денежных средств** — `/finans/consumption/report`
- **Кассы** — `/clients/finans/cashbox`
- **Статьи и Фонды** — `/finans/consumption/category`
- **Прочие приходы в кассу** — `/finans/consumption/credit`
- **Подтверждение оплаты** — `/payment/approval`
- **Подтверждение оплаты доставщиков / агентов (версия 1)** — `/clients/finans/deliver*`
- P&L (shartli) — `/finans/pnl`
- **Перевод денежных средств между филиалами** — `/finans/paymentTransfer`

### 🛰️ GPS — `gps` va `gps2` modullari

| Yorliq | URL | Modul |
|---|---|---|
| GPS 1 | `/gps/monitoring` | gps |
| GPS 2 | `/gps2/monitoring` | gps2 |

QA qo'llanmasi: yo'q.

---

## Tezkor "qaysi modul bu URL ga egalik qiladi?" qidiruvi

| URL prefiksi | Server moduli |
|---|---|
| `/clients/...` (ko'pgina yo'llar) | clients |
| `/clients/finans/...`, `/clients/transactions`, `/clients/computation` | clients (finans quyi sohasi) |
| `/clients/shipper*` | clients (yetkazib beruvchi-buxgalteriya quyi sohasi) |
| `/finans/...` | finans (`/clients/finans` dan alohida) |
| `/orders/...` | orders |
| `/onlineOrder/...` | onlineOrder |
| `/vs/...` | vs (van-selling) |
| `/staff/...` | staff (agent / supervayzer / ekspeditor uchun CRUD) |
| `/agents/...` | agents (KPI, limitlar, taskNew) |
| `/team/...` | team |
| `/dashboard/...` | dashboard (KPI ko'rinishlar, xulosa, kassaIncome) |
| `/warehouse/...` | warehouse |
| `/stock/...` | stock |
| `/store/...` | store |
| `/inventory/...` | inventory (asosiy vositalar, tovar qoldig'i *emas*) |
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

## Bu xarita haqiqatdan farq qilganda

`SideMenu2.php` va `TopMenu2.php` ikki fayli haqiqat manbai hisoblanadi. UI da bu xaritada bo'lmagan sahifa topsangiz, avval shu ikki faylni o'qing — ularda shartli mantiq (ko'p filial, kontragent rejimi, faqat UZ, free-trial cheklovlari) ba'zi foydalanuvchilardan elementlarni yashiradi.
