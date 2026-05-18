---
sidebar_position: 9
title: sd-billing — RBAC maʼlumotnomasi
audience: [engineering, qa, ops]
summary: sd-billing’dagi rollar katalogi, amaliyot satrlari, kassa/davlat doiralari va kim nima qila olishi matritsasi.
topics: [security, rbac, sd-billing, roles, access-control]
---

# sd-billing — RBAC maʼlumotnomasi

Bu sahifa **sd-billing** codebase’dagi **rollar, ruxsatlar va doira qoidalari** uchun ishonchli maʼlumotnoma. Bu yerdagi hammasi toʻgʻridan-toʻgʻri jonli PHP’dan olingan — taxmin va xayolot yoʻq.

## sd-billing’da RBAC qanday ishlaydi

sd-billing **uch qatlamli model**’dan foydalanadi:

1. **Rol konstantasi** — har bir foydalanuvchida `tbl_user`’dagi `ROLE` ustuni bor, qiymatlari `User.php`’dagi konstantalarga mos keladi (masalan, `ROLE_ADMIN = 3`).
2. **Amaliyot granti** — non-admin rollar uchun per-user grant `tbl_access_users`’da `(user_id, operations)` kalit bilan, bitmask `access` ustuni bilan (SHOW=4, CREATE=1, UPDATE=2, DELETE=8) yashaydi. Amaliyotlar — `operation.dealer.payment` kabi nuqtali satrlar.
3. **Doira bayroqlari** — rol ustidagi ortogonal boolean/relational cheklovlar: `ACCESS_CASHBOX` (kassa-hammasi-yoki-oʻzining) va `tbl_user_country` (menejerlar/sales/key-account uchun davlat allowlist).

### Haqiqat manbai

| Qatlam | Fayl | Nima ichida |
| --- | --- | --- |
| Rol konstantalari | `protected/models/User.php` | `ROLE_ADMIN = 3` … `ROLE_PARTNER = 10` |
| Rol ierarxiyasi (legacy Yii AuthManager, koʻpincha runtime’da ishlatilmaydi) | `protected/config/auth.php` | Yii `CAuthItem` daraxti, mavjud, lekin runtime tekshiruvlari uni chetlab oʻtadi |
| Ruxsat tekshiruvi | `protected/components/Access.php` | `Access::check`, `Access::has`, `Access::like`, `Access::operation` |
| Per-user grantlar jadvali | `tbl_access_users` (`AccessUser` modeli orqali) | `(user_id, operations, access)` qatorlar |
| Amaliyotlar katalogi | `tbl_access_operations` (`AccessOperation` modeli orqali) | UI’da koʻrsatiladigan amaliyot satrlari roʻyxati |
| User-side wrapper | `protected/components/WebUser.php` | `isAdmin()`, `isManager()`, `isSale()`, `isPartner()`, `accessAllCashbox()` |
| Davlat doirasi qatorlari | `tbl_user_country` (`UserCountry` modeli orqali) | `User::getCountryIds()` ishlatadigan per-user davlat allowlist |

### `Access::check` qanday hal qiladi

`protected/components/Access.php`’dagi `Access::check($operation, $type_access)`:

1. Agar `Yii::app()->user->isGuest` → `false` qaytaradi (va wrapper 403 throw qiladi).
2. Agar `Yii::app()->user->isAdmin()` → `true` qaytaradi. **Admin har doim yutadi.**
3. Aks holda `(user_id, operations)`’ni `tbl_access_users`’da qidiradi va saqlangan access bitmask’ni soʻralgan amal bilan AND qiladi.

Demak, **rol per-user grantlar jadvali umuman koʻrib chiqilishini hal qiladi**: adminlar uni butunlay oʻtkazib yuboradi; qolganlarga aniq qator kerak.

```php
const DELETE = 8;   // 1000
const SHOW   = 4;   // 0100
const UPDATE = 2;   // 0010
const CREATE = 1;   // 0001
```

Bitmask har bir `(user_id, operation)` qator uchun yagona butun son sifatida saqlanadi, shuning uchun `7` qiymati SHOW+UPDATE+CREATE’ni anglatadi.

## Rollar katalogi

**8 ta production rol** plus faqat `auth.php`’da paydo boʻladigan ikkita legacy super-admin tier bor (`1` Super Administrator, `2` Administrator Filial — bularni runtime tekshiruvlari ishlatmaydi, faqat user qatoridan `IS_ADMIN`’ni oʻqiydigan `isSuperAdmin()` ishlatadi).

### ROLE_ADMIN (id 3)

- **Label**: "Администратор"
- **Manba**: `User::ROLE_ADMIN = 3`, `User::isAdmin()`.
- **Quvvat**: har bir `Access::check`’ni chetlab oʻtadi. `Access::has`, `Access::like` va `Access::operation`’ning birinchi narsasi — `if (Yii::app()->user->isAdmin()) return true;`.
- **Kassa doirasi**: barcha kassalar (`accessAllCashbox()` tekshiruvi ham access-bypass yoʻllari orqali chetlab oʻtiladi, chunki adminlar barchasini koʻradi).
- **Davlat doirasi**: yoʻq — adminlar barcha davlatlarni koʻradi (`BlacklistListAction::getCountryIds()` va `isAdmin`’da qisqa tutashadigan `DealerListAction::getCountries()`’ga qarang).
- **Modullarga kirish**: har bir modul. UI affordancelari ham adminlar uchun ochiladi (`Yii::app()->user->isAdmin()` boʻyicha view’larda qidiring — 40+ moslik).

### ROLE_MANAGER (id 4)

- **Label**: "Менеджер"
- **Manba**: `User::ROLE_MANAGER = 4`, `User::isManager()`.
- **Kassa doirasi**: faqat oʻz kassasi, agar `ACCESS_CASHBOX = 1` bayrogʻi oʻrnatilmagan boʻlsa. `WebUser::getCashbox()`’ga qarang — agar `accessAllCashbox()` true qaytarsa, shart `USER_ID = X` filtrini tashlaydi.
- **Davlat doirasi**: `tbl_user_country`’dagi davlat ID’lari bilan cheklangan. Buni isteʼmol qiluvchi metodlar: `User::getCountryIds()`, soʻngra `DealerListAction::getCountries()`, `BlacklistListAction::getCountryIds()` va h.k.
- **Modullarga kirish**: dashboard, dealer, payment, subscription, report (qism toʻplam), bonus (qism toʻplam). Boshqa hamma narsa aniq grant talab qiladi.

### ROLE_OPERATOR (id 5)

- **Label**: "Оператор"
- **Manba**: `User::ROLE_OPERATOR = 5`.
- **Kassa doirasi**: faqat oʻz kassasi (`ACCESS_CASHBOX` bayrogʻi menejerdagidek almashtiradi).
- **Davlat doirasi**: menejer bilan bir xil davlat-cheklash modeli — `tbl_user_country` qatorlari bilan boshqariladi.
- **Modullarga kirish**: default boʻyicha kassa amallari va toʻlov. Hisobotlar aniq grantlar talab qiladi.

### ROLE_API (id 6)

- **Label**: "API"
- **Manba**: `User::ROLE_API = 6`.
- **Eslatma**: inson rol emas — bu foydalanuvchilar token orqali autentifikatsiya qiladi (`User::generateToken`, `TOKEN` ustuni) va tashqi integratsiyalarni taʼminlash uchun mavjud. Ular `Access` tekshirish yoʻlidan tashqarida yashaydi, chunki aksariyat API endpointlari rolni emas, tokenni tekshiradi.
- **Diqqatga sazovor foydalanish**: `DealerController` `ROLE_API` foydalanuvchilarini salesman roʻyxatlardan filtrlaydi; `FixController` fix amallarini himoyalash uchun raw SQL’da `ROLE_API` va `ROLE_ADMIN` konstantalarini ishlatadi.

### ROLE_SALE (id 7)

- **Label**: "Продавец"
- **Manba**: `User::ROLE_SALE = 7`, `User::isSale()`.
- **Kassa doirasi**: faqat oʻz kassasi.
- **Davlat doirasi**: `tbl_user_country` orqali cheklangan.
- **Modullarga kirish**: oʻzlarining dilerlari (`salesman` SQL patterni, `DilerController` va `DealerController::actionIndex`’ga qarang). Sale foydalanuvchi diler yaratganda, diler ularga avtomatik biriktiriladi (`DilerController:287`: `if (Yii::app()->user->isSale() && $model->isNewRecord) ...`).
- **Salesman roʻyxatlarda koʻrinish qoidasi**: soʻrovlar aniq `ROLE = :role_sale`’ni kiritadi, shunda sales "assign salesman" dropdownida paydo boʻladi.

### ROLE_MENTOR (id 8)

- **Label**: "Ментор"
- **Manba**: `User::ROLE_MENTOR = 8`.
- **Kimdan meros**: `auth.php`’da rol `8` rol `7` (Sale)’ning bolasi. Amalda: mentor-maxsus gatelar `MentorController::actionIndex`, `actionView`, `actionUpdate`’da `ROLE != User::ROLE_MENTOR`’ni tekshiradi (`/protected/modules/bonus/controllers/MentorController.php:140,196,250`).
- **Modullarga kirish**: bonus (mentor KPI views), ularga berilgan hisobotlar.
- **Kassa doirasi**: `ACCESS_CASHBOX` boʻlmasa oʻz kassasi.
- **Davlat doirasi**: `tbl_user_country` qatorlari.

### ROLE_KEY_ACCOUNT (id 9)

- **Label**: "Ключевой менеджер"
- **Manba**: `User::ROLE_KEY_ACCOUNT = 9`.
- **Kimdan meros**: `auth.php`’da rol `9` rol `4` (Manager)’ning bolasi.
- **Kassa doirasi**: `ACCESS_CASHBOX` boʻlmasa oʻz kassasi.
- **Davlat doirasi**: `tbl_user_country` orqali filtrlanadi; salesman dropdown’larini quradigan soʻrovlar `ROLE = :role_key_account`’ni kiritadi, shunda key accounts sales bilan birga koʻrinadi (`DealerController:97`’ga qarang).
- **Modullarga kirish**: dealer (ularga biriktirilgan dilerlar), `report.key_account` aniq, plus ularga berilgan standart manager darajasidagi hisobotlar.

### ROLE_PARTNER (id 10)

- **Label**: "Партнер"
- **Manba**: `User::ROLE_PARTNER = 10`, `User::isPartner()`.
- **Kassa doirasi**: faqat oʻz kassasi.
- **Davlat doirasi**: `tbl_user_country` orqali cheklangan.
- **Modullarga kirish**: faqat `partner/*` moduli (diler roʻyxati, obuna hisoboti, toʻlov roʻyxati).
- **Partner modulidagi qattiq gatelar**: `DealerCreateAction`, `DealerUpdateAction`, `DealerGetAction` barchasi `if (!$this->user->isPartner()) { throw new CHttpException(403); }`’dan boshlanadi — bu endpointlar amaliyot grantini tekshirmasdan aniq partner rolini **talab qiladi**. `PartnerAccessService::filter()` qoʻshimcha ravishda partner soʻrovlarini ularning oʻz diler biriktirishlariga cheklaydi.

### Legacy super-admin tier’lari (IS_ADMIN ustuni)

- User qatoridagi `IS_ADMIN = 1` `User::isSuperAdmin()`’ni triggerlaydi. Bu **alohida ROLE qiymati emas** — bu ortogonal bayroq va bir nechta joylar `isAdmin() || isSuperAdmin()`’ni birga tekshiradi (masalan, `BlacklistListAction:87`, `DealerListAction:30`, `DealerCreateAction:214`, `DealerUpdateAction:237`, `SubscriptionListAction:126`).
- `auth.php`’dagi Yii AuthManager daraxti hali ham `1` (Super Administrator) va `2` (Administrator Filial) rollarini nomlaydi, lekin bu ID’lar runtime `ROLE` qiymatlariga mos kelmaydi; ular `CAuthManager` ishlatilganida legacy va orphan boʻlib qoldi.

## Doira semantikasi

### Kassa doirasi — `ACCESS_CASHBOX` bayrogʻi

`User.php:119`:

```php
public function accessAllCashbox()
{
    return $this->ACCESS_CASHBOX == 1;
}
```

`WebUser::getCashbox()` (`components/WebUser.php:91`) kassa roʻyxatini quradi:

- Default shart: `IS_DELETED = 0 AND USER_ID = <currentUserId>` (faqat oʻz kassasi).
- Agar `accessAllCashbox()` true boʻlsa: shart `USER_ID = X` filtrini tashlaydi, shuning uchun foydalanuvchi har bir non-deleted kassani koʻradi.

**Bayroq rol asosidagi kassa izolyatsiyasini butunlay chetlab oʻtadi.** Bu rolni oʻzgartirmasdan bitta operatorga toʻliq kassa koʻrinishini berishga imkon beradigan per-user override. Per-kassa grant yoʻq — bu ikkilik.

Kassa CRUD kontrollerlari (`Cashbox`, `CashDesk`, `Transfer`, `FlowType`, `ComingType`, `Consumption`) `accessRules() { roles => array(3) }`’ga oʻralgan — yaʼni faqat rol 3 (admin) kassa taʼriflarini boshqarishi mumkin. `ACCESS_CASHBOX` bayrogʻi konfiguratsiyani emas, **operating** doirasini boshqaradi.

### Davlat doirasi — `tbl_user_country`

`User::getCountryIds()` `tbl_user_country`’dan joriy foydalanuvchi uchun davlat ID’larini qaytaradi. Actionlar boʻyicha pattern:

```php
private function getCountryIds()
{
    if (Yii::app()->user->isAdmin() || Yii::app()->user->isSuperAdmin()) {
        return null; // means "no filter"
    }
    return $user->getCountryIds();
}
```

`BlacklistListAction.php:87`, `DealerCreateAction.php:214`, `DealerUpdateAction.php:237`, `SubscriptionListAction.php:159`’da soʻzma-soʻz topiladi. **Yangi manager/sale/key-account-koʻrinadigan hisobot qoʻshsangiz, bu patternni nusxalang.**

Amaliy natijalar:

- `tbl_user_country`’da qatorsiz menejer **hech qanday dilerni** koʻradi, hammasini emas. Boʻsh massiv "doirangiz boʻsh" deb koʻriladi, "cheklash yoʻq" emas.
- Admin/super-admin har doim barcha davlatlarni koʻradi (filtr qoʻllanilmaydi).
- Partnerlar `PartnerAccessService` orqali filtrlanadi — ular faqat oʻzlari yaratgan dilerlarni koʻradi.

### Soʻrovlarda per-kassa izolyatsiya patterni

Operator/manager/sale kassa soʻrovlari odatda `accessAllCashbox()` true qaytarmasa `USER_ID = :currentUserId`’da join qiladi. **`cashbox.id IN (allowed list)` mexanizmi yoʻq** — bu hammasi yoki oʻzining.

## Amaliyotlar × rollar matritsasi

Amaliyot satrlari `grep -roE 'Access::(check|has|like)\([^,)]+' protected/modules/`’dan olingan. Har qator codebase’da ishlatiladigan haqiqiy satr. "grant" deb belgilangan ustunlar rol mos bitmask bilan `tbl_access_users`’da aniq qatorga ega boʻlishi kerakligini bildiradi. "auto" amal grantsiz erishilishini bildiradi (admin-bypass yoki kontroller boshqa joyda rol tekshiruvini qattiq kodlaydi).

Belgilash: A = Admin (auto), M = Manager, O = Operator, S = Sale, KA = Key Account, ME = Mentor, P = Partner, API = API.

| Amaliyot | A | M | O | S | KA | ME | P | API | Modul |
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

Matritsa boʻyicha eslatmalar:

- "auto" = `Access::has` `isAdmin()` erta qaytishi tufayli `true`’ga qisqa tutashadi.
- "grant" = rol amaliyotni bajarish uchun texnik jihatdan ruxsat etilgan **agar va faqat agar** `tbl_access_users`’dagi per-user grant qatori toʻgʻri bit’ni olib yursa. Boshqacha qilib aytganda: rol — yuqoridan gating qatlami; grant — pastdan gating qatlami.
- "hard-role" = controller/action amaliyot grantini chetlab oʻtadi va rolni toʻgʻridan-toʻgʻri tekshiradi (masalan, partner actionlarda `if (!$this->user->isPartner()) throw 403`; `MentorController`’da `ROLE != User::ROLE_MENTOR`).
- "n/a" = rol odatda buni UI menyusida koʻrmaydi va u uchun yozilgan grant patterni yoʻq.
- Operator (rol 5) koʻpincha "n/a" koʻrsatadi, chunki operatorlar kassa/toʻlov ishi uchun cheklangan va boshqa amaliyotlar amalda ularga berilmaydi. Agar admin access UI’da katakchani belgilasa, ular **berilishi mumkin**.

## Gotcha’lar

### 1. Admin chetlab oʻtish toʻliq va juda erta

`Access::has`, `Access::like`, `Access::operation` va `Access::check` barchasi bir xil tekshiruv bilan boshlanadi:

```php
if (Yii::app()->user->isAdmin()) {
    return true;
}
```

Bu adminlar uchun `tbl_access_users`’dagi **hech qanday amaliyot qatori hech qachon koʻrib chiqilmasligini** anglatadi. Agar kirish nazoratiga regressiya test yozsangiz, non-admin foydalanuvchini ishlating — admin bilan testlash grantlardan qatʼi nazar hammasini oʻtkazadi.

### 2. `ACCESS_CASHBOX` — bir-bitli override

`ROLE = ROLE_OPERATOR` va `ACCESS_CASHBOX = 1` boʻlgan foydalanuvchi barcha kassalarni koʻradi, lekin uning hisobotlari, diler roʻyxatlari va boshqa soʻrovlari hali ham rolini hurmat qiladi. Bayroq faqat `WebUser::getCashbox()`’ga taʼsir qiladi. "Kassa-hammasi bilan operator"ni "admin-lite" bilan adashtirmang.

### 3. Davlat whitelist non-admin uchun default boʻyicha yopiq

`User::getCountryIds()` foydalanuvchida `tbl_user_country` qatorlari boʻlmasa boʻsh massivni qaytaradi. Koʻp actionlar bu massivni `IN (...)` bandida toʻgʻridan-toʻgʻri ishlatadi. Davlat-filtr patternining baʼzi amalga oshirishlari massiv boʻsh boʻlganda SQL sintaksis xatosi yoki `WHERE ... IN ()` (har doim yolgʻon) ishlab chiqaradi — bu davlatlar tayinlanmagan non-admin foydalanuvchi "hammasi"ni emas, **hech narsani** koʻrishini anglatadi. Manager/sale/key-account taʼminlashda har doim kamida bitta davlat qatorini oʻrnating.

### 4. `auth.php` chalgituvchi

`protected/config/auth.php`’dagi Yii `CAuthManager` daraxti toʻgʻri meros bilan toza rol ierarxiyasiga oʻxshaydi. **U runtime kirish tekshiruvlari tomonidan koʻrib chiqilmaydi.** Haqiqiy gate `tbl_access_users`’ni oʻqiydigan `Access::operation()`. Daraxt legacy `CWebUser::checkAccess()` mexanizmi va eski kontrollerlarda bir nechta accessRules uchun mavjud.

### 5. `IS_ADMIN` `ROLE`’dan mustaqil

Foydalanuvchida `ROLE = ROLE_MANAGER` va `IS_ADMIN = 1` boʻlishi mumkin. Bu holda `isAdmin()` false qaytaradi (u `ROLE`’ni tekshiradi), `isSuperAdmin()` esa true qaytaradi. `isAdmin() || isSuperAdmin()` qoʻshma tekshiruvi oʻndan ortiq joyda ishlatiladi — "har qanday admin variant" istasangiz, faqat `isAdmin()` emas, shu patternni ishlatishni unutmang.

### 6. Kassa kontrollerlaridagi accessRules `array(3)`ni qattiq kodlaydi

`protected/modules/cashbox/controllers/` ostidagi kontrollerlar (`Cashbox`, `CashDesk`, `Transfer`, `FlowType`, `ComingType`, `Consumption`) `Access::check` oʻrniga `'roles' => array(3)` bilan legacy Yii `accessRules()`’ni ishlatadi. Bu shuni anglatadi:

- Faqat `ROLE = 3` (admin) bu kontrollerlarga yetishi mumkin; bu yerda amaliyot grant jadvali ahamiyatsiz.
- Bu tekshiruvlar `Access::has`’ni butunlay chetlab oʻtadi, shuning uchun siz non-adminga kassa-config kirishini per-user grant UI orqali bera olmaysiz.

### 7. Operator + `ACCESS_CASHBOX = 1` kassa amallar uchun admin’ga **teng emas**

Operatorda `ACCESS_CASHBOX = 1` boʻlsa ham, ular `cashbox/cashbox/create`, `cashbox/transfer/*` yoki `cashbox/flowType/*`’ga yeta olmaydi — ular `accessRules() roles => array(3)` (faqat admin) bilan himoyalangan. Bayroq faqat selektorlarda va hisobotlarda qaysi kassalar koʻrinishiga taʼsir qiladi.

### 8. Partner actionlari amaliyot grantlarini chetlab oʻtadi

Partner moduli `Access::check`’ni chaqirish oʻrniga action metodlari yuqorisida `if (!$this->user->isPartner()) throw 403`’ni tekshiradi. Bu shuni anglatadi:

- Non-partner foydalanuvchiga `operation.partner.dealer` grant **hech narsa qilmaydi** — ular hali ham birinchi navbatda rol tekshiruviga uradi.
- Adminlar hammasini chetlab oʻtadi, shuning uchun adminlar hali ham partner endpointlarini chaqira oladi (bu qoʻllab-quvvatlash uchun qasddan).

### 9. Mentor roli ikki yoʻnalishda enforce qilinadi

`MentorController` `if ($mentor->ROLE != User::ROLE_MENTOR)`’ni acting foydalanuvchida emas, koʻrilgan/yangilangan **target** foydalanuvchida tekshiradi. Shunday qilib menejer mentorning mentor-koʻrinishini koʻra oladi, lekin non-mentor’nikini koʻra olmaydi. Acting-foydalanuvchi tekshiruvi — `Access::check('operation.month.mentor', Access::SHOW)`.

### 10. `Access::like` SQL `LIKE` bilan prefix moslashtirish qiladi

`Access::like('operation.report')` agar foydalanuvchida `operations LIKE 'operation.report%'` boʻlgan biror grant boʻlsa, true qaytaradi. "Foydalanuvchida biror hisobot boʻlsa Reports menyusini koʻrsatish" uchun foydali, lekin u xom satr interpolyatsiyasini qiladi (`'{$operation}%'`) — unga hech qachon foydalanuvchi inputini uzatmang. Codebase faqat statik prefikslarni uzatadi.

## Yana qarang

- [/docs/sd-billing/modules/access](/docs/sd-billing/modules/access) — kirish boshqaruv UI va grantlar qanday tahrirlanishi.
- [/docs/sd-billing/auth-and-access](/docs/sd-billing/auth-and-access) — kirish flowi, sessiyalar, token asosida API auth.
- [/docs/sd-billing/workflows/operation-payment](/docs/sd-billing/workflows/operation-payment) — `Access::check('operation.dealer.payment', Access::*)` bitta kontrollerda toʻrtta CRUD feʼlni qanday himoyalashining aniq misoli.
- [/docs/security/rbac](/docs/security/rbac) — loyihalararo RBAC umumiy maʼlumoti.
- [/docs/security/data-isolation](/docs/security/data-isolation) — davlat/diler/filial doirasi uchta loyiha boʻylab rol asosidagi kirish bilan qanday oʻzaro taʼsir qilishi.
