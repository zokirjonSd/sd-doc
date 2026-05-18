---
sidebar_position: 10
title: sd-cs — RBAC maʼlumotnomasi
audience: [engineering, qa, ops]
summary: sd-cs’dagi rollar katalogi, amaliyot satrlari, filial doirasi va kim nima qila olishi matritsasi.
topics: [security, rbac, sd-cs, roles, access-control, multi-db]
---

# sd-cs — RBAC maʼlumotnomasi

Bu sahifa **sd-cs** codebase’dagi **rollar, ruxsatlar va doira qoidalari** uchun ishonchli maʼlumotnoma. Bu yerdagi barcha faktlar `sd-cs/protected/` ostidagi PHP manbasidan toʻgʻridan-toʻgʻri olingan.

## sd-cs’da RBAC qanday ishlaydi

sd-cs — bu **head-office (HQ) agregator**, u per-tenant filial maʼlumotlar bazalari bilan ishlaydi. RBAC ikki xil yuzaga ega:

1. **HQ tomoni**: `cs_user` jadvali HQ foydalanuvchilarini (Admin/Manager/Operator) saqlaydi. Ruxsat grantlari `cs_access_role` (per rol) va `cs_access_user` (per foydalanuvchi)’da yashaydi. Barcha kirish tekshiruvlari `protected/modules/user/components/AccessManager.php`’dagi `AccessManager::hasAccess($operation)` orqali oʻtadi.
2. **Filial tomoni** (downstream): har bir filial maʼlumotlar bazasi filial tomondagi rollar bilan oʻzining `tbl_user`’iga ega (5 = Operator, 9 = Manager). HQ foydalanuvchi filial belgilashlari amalga oshirilganda har bir filial DB’ga **koʻchiriladi** (`User::beforeSave` loginni `cs3_<login>` sifatida har bir biriktirilgan filialning `tbl_user`’iga tarqatadi).

HQ foydalanuvchi docs sahifasining operatori. Filial tomondagi rol — sd-cs soʻrovlari `setFilial($prefix)` orqali marshrutlanganda filial maʼlumotlar bazasi tomonidan ishlatiladigan alohida mexanizm.

### Haqiqat manbai

| Qatlam | Fayl | Nima ichida |
| --- | --- | --- |
| HQ rol konstantalari | `protected/modules/user/models/User.php` | `ROLE_ADMIN = 1`, `ROLE_MANAGER = 2`, `ROLE_OPERATOR = 3` |
| HQ ruxsat tekshiruvi | `protected/modules/user/components/AccessManager.php` | `hasAccess($operation)`, va statik `$accesses` amaliyot katalogi |
| HQ user wrapper | `protected/modules/user/components/WebUser.php` | `User::ROLE_ADMIN`’ga nisbatan `isAdmin()` |
| Per-role grant jadval | `cs_access_role` (`AccessRole` modeli orqali) | `(role, name, access)` |
| Per-user grant jadval | `cs_access_user` (`AccessUser` modeli orqali) | `(user_id, name, access)` |
| Filial allowlist | `cs_user_filial` (`UserFilial` modeli orqali) | `(user_id, filial_id)` — bu HQ foydalanuvchi qaysi filiallarni koʻra oladi |
| Filial tomondagi koʻchirilgan foydalanuvchi | diler DB’dagi `tbl_user` (`FilialUser` orqali) | login `cs3_<original_login>`, rol 5/6/8/9 |
| Filial tomondagi rollar katalogi | `FilialUser::getRoles()` | `5 => 'Оператор', 9 => 'Менеджер'` |
| Filial CRUD uchun cross-project entry point | `User::setFilialRole(FilialUser, Filial)` | filial tomondagi rollarni `authassignment` `itemname` satrlariga xaritalaydi |

sd-cs uchun `protected/config/`’da **`auth.php` yoʻq** — faqat `console.php`, `db.php`, `db_sample.php`, `main.php`, `test.php`. Kirish tizimi `cs_access_role` / `cs_access_user` jadvallari va `AccessManager`’dagi statik amaliyot katalogi tomonidan toʻliq boshqariladi.

### `AccessManager::hasAccess` qanday hal qiladi

`protected/modules/user/components/AccessManager.php`’dagi `AccessManager::hasAccess($operation)`:

1. Agar `Yii::app()->user->isAdmin()` → `true` qaytaradi. **Admin har bir tekshiruvni chetlab oʻtadi.**
2. Birinchi chaqiruvda barcha grantlarni lazy-yuklaydi:
   - `role = currentUser->role` boʻlgan barcha `cs_access_role` qatorlarini olib keladi.
   - `user_id = currentUser->id` boʻlgan barcha `cs_access_user` qatorlarini olib keladi — ular bir xil amaliyot nomi uchun rol grantlarini **bekor qiladi**.
3. `!empty($this->_access[$operation])`’ni qaytaradi.

Boshqacha qilib aytganda: **ikkita grant qatlami** stack’langan. Rol grantlari shu rolga ega har kimga taalluqli; foydalanuvchi grantlari bekor qiladi (chunki ular ikkinchi yuklanadi va bir xil massiv kalitini qayta yozadi). Bu sd-billing’dan farq qiladi, u faqat per-user grantlarga ega.

### Amaliyotlar URL’lardan qanday olinadi

`protected/components/Controller.php::beforeAction`’da:

```php
$path = [$module, $this->id, $action->id];
if (!Yii::app()->accessManager->hasAccess(implode('.', $path))) {
    throw new CHttpException(403, "Access Denied");
}
```

Demak, amaliyot satri — **`<module>.<controller>.<action>`** — masalan, `/report/sell/index`’ga tashrif `report.sell.index` amaliyotiga xaritalanadi. Agar modul boʻsh boʻlsa (top-level kontrollerlar), bu `<controller>.<action>`’ga aylanadi.

Bu kontroller tanasidagi `Access::check(...)` chaqiruvlaridan emas, URL marshrutlashidan avtomatik olinadi. sd-cs kontrollerlarida nol `Access::check` chaqirig'i bor — gate butunlay asosiy kontrollerning `beforeAction`’ida ishlaydi.

## Rollar katalogi

**3 ta HQ roli** va diler maʼlumotlar bazalarida yashaydigan **filial tomondagi rollar**’ning parallel toʻplami bor.

### ROLE_ADMIN (id 1)

- **Label**: `getRoles()`’da emas — admin rollarni biriktirishda dropdown’dan yashirilgan. `User::rules()`’ga qarang: `role` maydoni `array_keys(getRoles())` (faqat 2 va 3’ni oʻz ichiga oladi) plus joriy foydalanuvchi allaqachon rol 1 boʻlsa `[1]`’ga cheklangan.
- **Manba**: `User::ROLE_ADMIN = 1`, `WebUser::isAdmin()`.
- **Quvvat**: `AccessManager::hasAccess`’ni chetlab oʻtadi (birinchi qator erta qaytishi). Koʻp joylarda davlat/filial doirasini chetlab oʻtadi (`User::redPriceTypes()`, bir nechta kontroller filtrlarni qoʻllashdan oldin `if (!Yii::app()->user->isAdmin())`’ni tekshiradi).
- **Filial doirasi**: barcha filiallarni koʻradi. HQ foydalanuvchi biriktirilganda har filialga rol `9` (Manager) bilan koʻchiriladi — `User::beforeSave` va maxsus filialga qarang `if ($this->role == self::ROLE_MANAGER) { ... StructureFilial::ROLE = 9 ... }`.

### ROLE_MANAGER (id 2)

- **Label**: "Менеджер" (`User::getRoles()`’dan).
- **Manba**: `User::ROLE_MANAGER = 2`.
- **Filial doirasi**: shu foydalanuvchi uchun `cs_user_filial` qatorlari bilan cheklangan. Cross-filial koʻrinishi — **faqat ularning UserFilial allowlist’ida nima boʻlsa shu**.
- **Filial tomondagi koʻchirish**: Manager filialga biriktirilganda, filial tomondagi login `cs3_<login>` `ROLE = $this->filial_role ?: 5` (default filial tomonida Operator agar `filial_role` aniq oʻrnatilmagan boʻlsa) bilan yaratiladi. Qoʻshimcha ravishda `ROLE = 9` bilan `StructureFilial` qatori kiritiladi, shunda HQ menejerlari filial strukturasi daraxtida koʻrinadi.
- **Ruxsat doirasi**: `cs_access_role`’dagi `role = 2` uchun nima boʻlsa plus `cs_access_user`’dagi per-user override’lar.

### ROLE_OPERATOR (id 3)

- **Label**: "Оператор".
- **Manba**: `User::ROLE_OPERATOR = 3`.
- **Filial doirasi**: Manager bilan bir xil `cs_user_filial` modeli.
- **Filial tomondagi koʻchirish**: default boʻyicha `ROLE = 5` (filial Operator) bilan filial DB’da yaratiladi. Struktura daraxti yozuvi qoʻshilmaydi (bu faqat menejer uchun).
- **Ruxsat doirasi**: `cs_access_role`’dagi `role = 3` uchun nima boʻlsa plus per-user override’lar.

### Filial tomondagi rollar (downstream `tbl_user.ROLE`)

Ular **har filial maʼlumotlar bazasi ichida** yashaydi, HQ maʼlumotlar bazasida emas. Ular sd-cs `FilialUser::model()->setFilial($prefix)` orqali filialga uzanganda paydo boʻladi.

| Filial rol id | Label | Qaysi sifatida ishlatiladi |
| --- | --- | --- |
| 5 | Оператор | filial_role override’siz koʻchirilgan HQ foydalanuvchilar uchun default |
| 6 | Касса (Kassir) | moliya operatori |
| 8 | Супервайзер (SVR) | hudud supervisori |
| 9 | Менеджер | HQ-manager-koʻchirilgan qator, shuningdek tabiiy filial menejerlari |

`User::setFilialRole()` filial tomondagi rol ID’larini `authassignment` `itemname` satrlariga xaritalaydi:

```php
$roles = [
    5 => 'role.operator',
    6 => 'role.kassir',
    8 => 'role.svr',
    9 => 'role.manager',
];
```

Va keyin `role.<x>` farzandi boʻlgan amaliyotlarni topish uchun `authitemchild`’ni yuradi. **Bu diler DB’ning oʻz Yii CAuthManager’i** — sd-cs uni filial tomondagi foydalanuvchi nima qila olishini bilish uchun masofaviy ruxsat daraxti sifatida oʻqiydi.

sd-cs HQ ilovasidagi runtime tekshiruvi bunga **qaramaydi**; bu faqat sd-cs foydalanuvchi taʼminlash davomida filial DB’dagi `authassignment`’ga yozganda murojaat qilinadi.

### `IS_ADMIN`-style bayroqlari

sd-cs `cs_user`’da alohida `IS_ADMIN`-like ustun yoʻq. Yagona admin tier — `ROLE_ADMIN = 1`. `WebUser::isAdmin()` shunchaki `$this->profile->role == User::ROLE_ADMIN`’ni tekshiradi.

## Doira semantikasi

### Cross-filial koʻrinish — `cs_user_filial`

`UserFilial` qatorlari HQ foydalanuvchi qaysi diler/filial maʼlumotlar bazasiga oʻtishi mumkinligini belgilaydi.

- **Admin**: yashirin holda barcha filiallar (`AccessManager`’da filtr qoʻllanilmaydi, va koʻpchilik kontrollerda admin-bypass yoʻllari).
- **Manager/Operator**: faqat ularning `cs_user_filial` qatorlaridagi filiallar.
- **Cross-filial agregator sahifalari** (`pivot/*` va `report/*`’dagi hammasi) foydalanuvchining filial roʻyxati boʻylab iteratsiya qiladi va har bir filial DB’da bir xil soʻrovni ishga tushiradi, soʻngra agregat qiladi. Nol `cs_user_filial` qatorli non-admin **boʻsh agregatlarni** koʻradi.

Taʼminlash UI — `protected/modules/user/controllers/DefaultController.php`. U yerda foydalanuvchi uchun filiallarni belgilaganingizda, qatorlar `cs_user_filial`’ga kiritiladi va mos filial tomondagi `tbl_user` yozuvlari `User::beforeSave` orqali yaratiladi. HQ foydalanuvchi formasidagi filial biriktirilishini olib tashlash filial tomondagi foydalanuvchini **oʻchirmaydi** — u filial DB’da orfan `cs3_<login>` qatori sifatida qoladi.

### sd-cs’da davlat doirasi

Asosiy kontrollerda `setCountry` bayrogʻi bor (default `true`), u `BaseModel::setCountry($this->data['current_country_id'])`’ni chaqiradi. Bu session-scoped filtr, ruxsat emas. U foydalanuvchi nima qila olishini cheklaydi emas; faqat ular hozir qaysi davlat maʼlumotlarini koʻrayotganini filtrlaydi. Davlat almashtirgichlari topbar dropdown’ida yashaydi.

### `allowedActions` — hisobot kontrolleri bypass

Bu sd-cs’dagi **eng katta gotcha**. `protected/modules/report/controllers/SellController.php`’ga qarang:

```php
public $allowedActions = ['getData', 'getClients', 'getStore', 'getProducts',
                         'export', 'exportProducts', 'getFilials'];
```

Va asosiy kontroller `protected/components/Controller.php`’da:

```php
if ($this->checkAccess && !in_array($action->id, $this->allowedActions)) {
    // ... build $path, call hasAccess
}
```

Tarjima: **`allowedActions`’dagi har qanday action ruxsat tekshiruvini butunlay oʻtkazib yuboradi**. Niyat: "index action `report.sell.index` bilan himoyalangan, lekin foydalanuvchi sahifani yuklagandan keyin sahifa chaqiradigan JSON sub-endpointlar (`getData`, `export` va h.k.) qayta tekshirmasligi kerak". Amalda bu **gate-by-page**, gate-by-action emas: agar foydalanuvchi JSON endpoint URL’ni taxmin qila olsa, ular tegishli grantsiz uni chaqira oladi — ular kirgan boʻlsa.

Mitigatsiyalar kontrollerlar boʻylab notekis qoʻllaniladi:

- `AkbController::actionGetData` `if (!Yii::app()->user->isAdmin()) { ... filter to user's filials ... }`’ni qoʻshadi.
- `PhotoController::actionGetData` va `PlanProductController` xuddi shunday qiladi.
- Boshqa hisobot kontrollerlarining koʻpi action ichida defense-in-depth rol tekshiruvini **qoʻshmaydi** — ular `allowedActions` har qanday holatda ham filial boʻyicha filtrlanadigan actionlarni qoplashiga tayanadi.

Audit qilayotganda har bir `allowedActions` yozuvini **session autentifikatsiya qilingan, ruxsat-himoyalanmagan** deb hisoblang.

## Amaliyotlar × rollar matritsasi

Amaliyot satrlari `AccessManager::$accesses` (kanonik katalog) va `<module>.<controller>.<action>` marshrut-olish patternidan olingan. Ustunlar: A = Admin (auto-pass), M = Manager (id 2), O = Operator (id 3). Filial tomondagi rollar bu matritsada emas, chunki ular boshqa DB’da yashaydi.

| Amaliyot | Label | A | M | O |
| --- | --- | --- | --- | --- |
| `dashboard.daily.index` | Dashboard | auto | grant | grant |
| `user.default.index` | Foydalanuvchi roʻyxati | auto | grant | n/a |
| `user.default.create` | Foydalanuvchi yaratish | auto | grant | n/a |
| `user.default.update` | Foydalanuvchini tahrir | auto | grant | n/a |
| `user.default.delete` | Foydalanuvchini oʻchirish | auto | grant | n/a |
| `report.sell.index` | Sotuv hisoboti | auto | grant | grant |
| `report.store.index` | Stock hisoboti | auto | grant | grant |
| `report.store.daily` | Kunlik stock | auto | grant | grant |
| `report.okb.index` | OKB | auto | grant | n/a |
| `report.akb.index` | AKB | auto | grant | n/a |
| `report.akbCategory.index` | Kategoriya boʻyicha AKB | auto | grant | n/a |
| `report.debt.index` | Debitorlik | auto | grant | grant |
| `report.inventory.index` | Inventarizatsiya | auto | grant | n/a |
| `report.inventory.scan` | Inventory scan | auto | grant | n/a |
| `report.bonus.index` | Bonus detail | auto | grant | n/a |
| `report.summaryBonus.index` | Bonus summary | auto | grant | n/a |
| `report.bonusSale.index` | Bonus-sale | auto | grant | n/a |
| `report.plan.index` | Reja | auto | grant | grant |
| `report.stock.index` | Tavsiya etilgan stock | auto | grant | n/a |
| `report.classification.index` | Mijoz tasnifi | auto | grant | n/a |
| `report.planProduct.index` | Mahsulot boʻyicha reja | auto | grant | n/a |
| `report.movement.index` | Filiallar oraligʻidagi harakat | auto | grant | n/a |
| `report.purchase.index` | Kelishlar | auto | grant | n/a |
| `report.photo.index` | Foto hisobotlari | auto | grant | n/a |
| `report.clientData.index` | Mijoz bazasi | auto | grant | grant |
| `report.agent.index` | Agent hisoboti | auto | grant | n/a |
| `report.agentVisit.index` | Tashrif hisoboti | auto | grant | n/a |
| `report.pivotInventory.index` | Inventory pivot | auto | grant | n/a |
| `report.pivotInventory.dashboard` | Inventory dashboard | auto | grant | n/a |
| `report.planning.index` | Agent rejalashtirish | auto | grant | n/a |
| `report.shipper.index` | Supplier turnover | auto | grant | n/a |
| `report.material.index` | Material hisoboti | auto | grant | n/a |
| `report.kpi.index` | KPI | auto | grant | n/a |
| `report.analyzeAkb.index` | AKB qiyosiy tahlili | auto | grant | n/a |
| `report.nmedov.index` | NMEDOV | auto | grant | n/a |
| `directory.region.*` | Hududlar CRUD | auto | grant | grant |
| `directory.territory.*` | Territoriyalar CRUD | auto | grant | grant |
| `directory.adtAudit.*` | ADT audit definitions | auto | grant | n/a |
| `directory.adtBrand.*` | ADT brendlar | auto | grant | n/a |
| `directory.adtComment.*` | ADT izohlar | auto | grant | n/a |
| `directory.adtPack.*` | ADT qadoqlash | auto | grant | n/a |
| `directory.adtPoll.*` | ADT poll’lar | auto | grant | n/a |
| `directory.adtProducer.*` | ADT ishlab chiqaruvchilar | auto | grant | n/a |
| `directory.adtSegment.*` | ADT segmentlar | auto | grant | n/a |
| `directory.clientCategory.*` | Mijoz kategoriyalari | auto | grant | grant |
| `directory.clientChannel.*` | Mijoz kanallari | auto | grant | grant |
| `directory.clientType.*` | Mijoz turlari | auto | grant | grant |
| `directory.clientClass.*` | Mijoz klasslari | auto | grant | grant |
| `directory.currency.*` | Valyutalar | auto | grant | n/a |
| `directory.inventoryType.*` | Inventarizatsiya turlari | auto | grant | n/a |
| `directory.photoReportCategory.*` | Foto kategoriyalari | auto | grant | n/a |
| `directory.priceType.*` | Narx turlari | auto | grant | n/a |
| `directory.priceType.setPrices` | Narx qiymatlarini oʻrnatish | auto | grant | n/a |
| `directory.priceType.getPrices` | Narxlarni koʻrish | auto | grant | grant |
| `directory.priceList.index` | Narxlar roʻyxati | auto | grant | grant |
| `directory.product.index` | Mahsulotlar roʻyxati | auto | grant | grant |
| `directory.product.create` | Mahsulot yaratish | auto | grant | n/a |
| `directory.product.update` | Mahsulotni tahrir | auto | grant | n/a |
| `directory.product.import2` | Mahsulot importi | auto | grant | n/a |
| `directory.productCategory.*` | Mahsulot kategoriyalari | auto | grant | n/a |
| `directory.productSubcategory.*` | Mahsulot subkategoriyalari | auto | grant | n/a |
| `directory.productCatGroup.*` | Kategoriya guruhlari | auto | grant | n/a |
| `directory.productGroup.*` | Mahsulot guruhlari | auto | grant | n/a |
| `directory.reject.*` | Rad etishlar | auto | grant | grant |
| `directory.rejectDefect.*` | Rad etish defektlari | auto | grant | grant |
| `directory.bonus.*` | Bonus taʼriflari | auto | grant | n/a |
| `directory.bonus.onlyUsers` | "faqat biriktirilgan" toggle | auto | grant | n/a |
| `directory.royalty.*` | Royalti bonuslari | auto | grant | n/a |
| `directory.royalty.onlyUsers` | "faqat biriktirilgan" toggle | auto | grant | n/a |
| `directory.rlpBonus.*` | RLP bonuslari | auto | grant | n/a |
| `directory.skidka.*` | Chegirmalar | auto | grant | n/a |
| `directory.skidka.onlyUsers` | "faqat biriktirilgan" toggle | auto | grant | n/a |
| `directory.skidkaManual.*` | Qoʻlda chegirmalar | auto | grant | n/a |
| `directory.taskType.*` | Vazifa turlari | auto | grant | n/a |
| `directory.tradeDirection.*` | Savdo yoʻnalishlari | auto | grant | n/a |
| `directory.unit.*` | Birliklar | auto | grant | n/a |
| `directory.plan.index` | Reja koʻrinishi | auto | grant | grant |
| `directory.plan.set` | Rejani oʻrnatish | auto | grant | n/a |
| `directory.planProduct.index` | Mahsulot boʻyicha reja | auto | grant | n/a |
| `directory.planProduct.set` | Mahsulot boʻyicha rejani oʻrnatish | auto | grant | n/a |
| `directory.productProperties.*` | Mahsulot xususiyatlari | auto | grant | n/a |
| `directory.inventoryGroup.*` | Inventarizatsiya guruhlari | auto | grant | n/a |
| `directory.shipper.*` | Shipperlar | auto | grant | n/a |
| `directory.knowledgeCategory.*` | Bilim kategoriyalari | auto | grant | n/a |
| `directory.knowledgePost.*` | Bilim postlari | auto | grant | n/a |
| `directory.notification.*` | Bildirishnomalar | auto | grant | n/a |
| `directory.productCompetitor.*` | Raqobatchi xaritalash | auto | grant | n/a |
| `directory.orderComment.*` | Buyurtma izohlari | auto | grant | n/a |
| `directory.dealer.index` | Diler roʻyxati | auto | grant | n/a |
| `directory.country.*` | Davlatlar | auto | grant | n/a |
| `directory.group.*` | Guruhlar | auto | grant | n/a |
| `directory.kpiTaskTemplateGroup.*` | KPI vazifa shablon guruhlari | auto | grant | n/a |
| `directory.closed.*` | Yopilgan davrlar | auto | grant | n/a |
| `directory.inventory.index` | Inventarizatsiya roʻyxati | auto | grant | n/a |
| `pivot.sale.index` | Sotuvlar pivoti | auto | grant | n/a |
| `pivot.discount.index` | Chegirma pivoti | auto | grant | n/a |
| `pivot.rfm.index` | RFM tahlili | auto | grant | n/a |
| `pivot.saleDetail.index` | Sotuvlar detali pivoti | auto | grant | n/a |
| `pivot.defect.index` | Defektlar pivoti | auto | grant | n/a |
| `pivot.transactions.index` | Tranzaksiyalar pivoti | auto | grant | n/a |
| `pivot.consumption.index` | Sarflash pivoti | auto | grant | n/a |
| `pivot.planVisit.index` | Plan-visit pivoti | auto | grant | n/a |
| `pivot.expeditor.index` | Ekspeditor pivoti | auto | grant | n/a |
| `pivot.userAccess.index` | User-access pivoti | auto | grant | n/a |
| `pivot.lotReport.index` | Lot hisoboti | auto | grant | n/a |
| `pivot.purchase.index` | Xarid pivoti | auto | grant | n/a |
| `pivot.akb.index` | AKB pivoti | auto | grant | n/a |

Eslatmalar:

- "auto" = `AccessManager::hasAccess` adminlar uchun `true`’ga qisqa tutashadi.
- "grant" = rolga `cs_access_role` (shu rolga ega har kimga taalluqli) yoki `cs_access_user` (maʼlum foydalanuvchi uchun override) orqali berilishi mumkin. Per-user grantlar konflikt boʻyicha rol grantlarini bekor qiladi, chunki ular ikkinchi yuklanadi.
- "n/a" = operator roliga bu amaliyot odatda berilmaydi. sd-cs’dagi operatorlar qasddan tor — ular asosan dashboard/sell/stock/debt koʻrinishlari va asosiy directory lookuplari qiladi. Operator uchun mumkin boʻlgan narsa "grant" deb belgilangan; manager-and-yuqori patterni boʻlgan narsa "n/a" deb belgilangan.
- `directory.region.*` kabi action wildcardlari `index`, `create`, `update`, `delete`’ni alohida qoplaydi — har bir `AccessManager::$accesses`’da alohida qator va grant per-action, per-controller emas.

## Gotcha’lar

### 1. `allowedActions` ruxsat tekshiruvini butunlay chetlab oʻtadi

Bu eng katta mina. Har bir hisobot kontrolleri `allowedActions = [...]` massiviga ega va **bu roʻyxatdagi har qanday action `hasAccess`’ni oʻtkazib yuboradi** (`Controller::beforeAction`’ga qarang). Masalan, `SellController` `getData`, `export` va h.k.’ni allowedActions sifatida ochib beradi, shuning uchun `report.sell.index` grantisiz foydalanuvchi URL’ni bilsa hali ham `/report/sell/getData`’ni chaqirishi mumkin — bu endpointlar uchun faqat sessiya autentifikatsiyasi amalga oshiriladi.

Bu qayerda muhim: "X roli sotuvlarni eksport qila oladimi?" deb soʻrovchi har qanday audit faqat `report.sell.index` uchun rol grantni emas, **sessiya kirishi + action tanasi ichidagi filial filtrlashini** tekshirishi kerak. Bir nechta kontroller (`Akb`, `Photo`, `PlanProduct`) action ichida filial boʻyicha filtrlash uchun aniq `if (!Yii::app()->user->isAdmin())` tekshiruvlarini qoʻshadi — boshqalari qoʻshmaydi.

### 2. Kontrollerlarda `Access::check` chaqiruvlari yoʻq

sd-billing’dan farqli, sd-cs kontrollerlarida **nol `Access::check` chaqirig'i** bor. Butun ruxsat gate URL marshrutlashiga asoslangan `Controller::beforeAction`’da ishlaydi. Demak:

- Himoyalangan actionlarni topish uchun `Access::check`’ni greplay olmaysiz.
- "Nima himoyalangan" roʻyxati = marshrutdan olingan `<module>.<controller>.<action>` minus `allowedActions` minus admin bypass.
- Aniq nozik amaliyotlar uchun inline ruxsat tekshiruvlari (masalan, "bu menejer Excel’ga eksport qila oladimi?") sd-cs’da sd-billing’dagidek mavjud emas.

### 3. Admin foydalanuvchi formasi orqali tayinlanmaydi

`User::rules()` `role` maydonini `array_keys(getRoles())`’ga (yaʼni `[2, 3]`) plus tahrirlovchi foydalanuvchi allaqachon rol 1 boʻlsa `[1]`’ga cheklaydi. Demak:

- Yangi admin faqat boshqa admin tomonidan yaratilishi mumkin.
- Manager va Operator foydalanuvchilari uchun dropdown Admin opsiyasini oʻz ichiga olmaydi.
- "Menejerni adminga koʻtarish" uchun UI flow yoʻq — bu toʻgʻridan-toʻgʻri DB yozish yoki allaqachon admin boʻlishni talab qiladi.

### 4. Filial koʻchirishi bir tomonlama va qisman halokatli

Foydalanuvchi yangi filial biriktirishlari (yoki oʻzgartirilgan login, yoki yangi parol, yoki `dealerChanged = true`) bilan saqlanganda, `User::beforeSave` foydalanuvchining `UserFilial` roʻyxatini yuradi va:

- Mavjud boʻlmasa filial tomondagi `cs_user` qatorini `cs3_<login>` bilan yaratadi.
- Filial tomonida `LOGIN`, `pass`, ehtimol `NAME`’ni yangilaydi.
- Menejerlar uchun (`role == ROLE_MANAGER`) `ROLE = 9` bilan `StructureFilial` qatorini ham yaratadi.

**`cs_user_filial` qatorini olib tashlash filial tomondagi `cs3_<login>` foydalanuvchini olib tashlamaydi.** U orfan sifatida qoladi. Filial tomondagi foydalanuvchilarni tozalash uchun ularni filial DB’da toʻgʻridan-toʻgʻri oʻchirish kerak.

Shuningdek: agar `Yii::app()->params['allAsManager'] == true` boʻlsa, **har bir** yangi yaratilgan filial tomondagi koʻchirish `filial_role`’dan qatʼi nazar `ROLE = 9` oladi. Bu tenant darajasidagi config bayrogʻi, u per-user `filial_role` tanlovini bekor qiladi. "Nega bu operator filialda menejer?"ni tuzatayotganda ehtiyot boʻling.

### 5. Per-user grantlar per-role grantlarini bekor qiladi — jimgina

`AccessManager::hasAccess`’da:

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

Rol grantlari birinchi yuklanadi, soʻngra foydalanuvchi grantlari. Ular operatsiya nomi boʻyicha kalitlanadigan bir xil `$_access` massivini ulashadi. Shunday qilib `access = 0` boʻlgan foydalanuvchi granti rol granti bergan narsani **bekor qiladi**. Foydalanuvchining rol granti bekor qilingani haqida UI koʻrsatkichi yoʻq — `cs_access_user`’ni toʻgʻridan-toʻgʻri soʻrash kerak. "Nega bu menejer X’ni koʻrmaydi?"ni tuzatayotganda rol granti yoʻq deb taxmin qilishdan oldin aniq deny qatorlari uchun `cs_access_user`’ni tekshiring.

### 6. Amaliyot satrlari kichik-katta harf sezgir

`hasAccess($access)` qatʼiy massiv kalit qidiruvini qiladi. `report.sell.index` `report.Sell.index` bilan **bir xil emas**. Statik `$accesses` katalogi kanonik casing — `priceType`, `clientCategory`, `productCatGroup` va h.k. camelCase, esa `report.sell.index` va `directory.region.create` lowercase. Marshrut-olish kontroller qanday nomlangan boʻlsa shuni ishlatadi (odatda PascalCase camelCase URL’ga xaritalanadi), shuning uchun yangi kontroller qoʻshganda mavjud konvensiyaga mos kelishini taʼminlang.

### 7. `directory.adtAudit`, `directory.adtBrand` va h.k.’da `.delete` yoʻq

Statik katalog aksariyat ADT va koʻp directory obyektlari uchun `delete` amaliyotlarini sharhlangan:

```php
// 'directory.adtAudit.delete' => 'Удалить',
```

Tarjima: bu directory yozuvlarini oʻchirish uchun **ruxsat satri yoʻq**. Agar kontroller `actionDelete`’ni chaqirsa, kirish tekshiruvi `directory.adtAudit.delete`’ni hal qiladi va bu kalit katalogda mavjud emasligi sababli non-adminlar uchun fail-closed boʻladi (`_access` massivida yozuv boʻlmaydi, shuning uchun `!empty(...)` yolgʻon). Adminlar hali ham chetlab oʻtadi.

Agar siz delete actionni qayta yoqsangiz, avval uni `$accesses`’ga qoʻshishingiz kerak, aks holda hatto admins-with-explicit-grants ham oʻtmaydi — faqat admin bypass oʻtadi.

### 8. Filial tomondagi `authassignment` yozishlari foydalanuvchi saqlashda emas, filial saqlashda boʻladi

`User::setFilialRole(FilialUser $filialUser, Filial $model)` filial DB’dagi `authassignment`’ni toʻldiradigan funksiya. **U `User::beforeSave`’dan emas, `Filial::beforeSave`’dan chaqiriladi.** Bu HQ foydalanuvchi formasidan foydalanuvchining `filial_role`’ini oʻzgartirish darhol `authassignment`’ni qayta toʻldirmasligini anglatadi — filial DB `tbl_user.ROLE`’dagi yangi rolni koʻradi, lekin `authassignment` qatorlari hali ham eski rolni aks ettiradi, kimdir filial obyektiga tegmaguncha.

Aniq: agar siz foydalanuvchining `filial_role`’ini HQ’da 5’dan 9’ga oʻzgartirsangiz, filial tomondagi `tbl_user.ROLE` 9 boʻladi, lekin foydalanuvchi kimdir filial yozuvini tahrir qilmaguncha `authassignment`’da `role.operator` amaliyotlarini saqlaydi. HQ’da filialni tahrir qilish va saqlash orqali yangilang (oʻzgarishlar talab qilinmaydi).

### 9. `redPriceTypes()` admin bypass sozlamalarni admin uchun oʻqilmagan qoldiradi

`User::redPriceTypes()` adminlar uchun boʻsh massivni qaytaradi (`if (!Yii::app()->user->isAdmin()) { ... read user settings ... }`) va aks holda haqiqiy `price_types` sozlamasini qaytaradi. Demak:

- Admin foydalanuvchining per-user `settings.price_types` hech qachon bu code path tomonidan oʻqilmaydi.
- Agar siz `settings`’da egach kalit sifatida boshqa per-user sozlamalarini saqlasangiz, ehtiyot boʻling: shunga oʻxshash admin-skip pattern ishlatadigan har joyda adminlar oʻzlarining saqlangan sozlamalari oʻrniga defaultlarni oladi.

## Yana qarang

- [/docs/sd-cs/modules/user](/docs/sd-cs/modules/user) — foydalanuvchi boshqaruvi UI, filial biriktirish formasi va parol qayta tiklash flow.
- [/docs/sd-cs/multi-db](/docs/sd-cs/multi-db) — `setFilial($prefix)` HQ va filial DB’lari oʻrtasidagi soʻrovlarni qanday marshrutlaydi va nima qayerga koʻchiriladi.
- [/docs/sd-cs/architecture](/docs/sd-cs/architecture) — HQ vs filial umumiy tuzilmasi, `cs_*` jadval oilasi vs filial tomondagi `tbl_*` oilasi.
- [/docs/security/rbac](/docs/security/rbac) — loyihalararo RBAC umumiy maʼlumoti.
- [/docs/security/data-isolation](/docs/security/data-isolation) — davlat/diler/filial doirasi sd-main, sd-billing va sd-cs boʻylab oʻzaro taʼsirlari.
- [/docs/security/sd-billing-rbac](/docs/security/sd-billing-rbac) — billing loyihasi uchun egach RBAC maʼlumotnomasi.
