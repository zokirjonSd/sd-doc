---
sidebar_position: 5
title: sd-cs sozlamalari
audience: Backend muhandislari, ops, qoʻllab-quvvatlash
summary: sd-cs HQ control-plane xulqini shakllantiruvchi barcha statik konfig fayllari, ACL qatorlari, saqlangan pivotlar va rol defaultlari.
topics: [settings, toggles, sd-cs, configuration, acl, filial-visibility, role-defaults, catalog]
---

# sd-cs — sozlamalar katalogi

HQ control-plane (`sd-cs`, "Country Sales") — bu multi-dealer dashboard. Bitta sd-cs oʻrnatmasi runtime’da `Yii::app()->dealer` orqali bir nechta tenant DB’lari oʻrtasida almashinishi, ularning barchasi boʻyicha agregat hisobotlarini koʻrsatishi va filial-scope ACL orqali har bir HQ foydalanuvchi koʻrinishini cheklash mumkin. Xulq besh qatlam orqali shakllanadi:

1. **Statik konfig fayllar** `protected/config/` ostida — modullar, DB, redis, mavzu.
2. **Diler-almashinishi runtime "rychag"i** — `Yii::app()->dealer` per-tenant DB ulanishi, har soʻrovda almashtiriladi; oʻzi sozlama emas, lekin qaysi tenant maʼlumotini koʻrayotganingizni hal qiluvchi asosiy "rychag".
3. **Filial koʻrinishi ACL** — `cs_user_filial` qatorlari har bir HQ foydalanuvchini filiallar toʻplamiga cheklaydi.
4. **Saqlangan pivot layoutlari** — `cs_pivot_config` jadvali har bir pivot hisobot uchun nomlangan JSON layoutlarni saqlaydi, kontroller tomonidagi `ReportConfigCode` kaliti boʻyicha.
5. **Rol + per-action access qatorlari** — `cs_access_role` (har role × operation uchun bitta qator) va `cs_access_user` (per-user override’lar), kanonik amaliyot roʻyxati `AccessManager::$accesses`’da qattiq kodlangan.

## Statik konfig — `protected/config/`

| Fayl | Maqsadi | Oʻzgartirish nimaga taʼsir qiladi |
|------|---------|-----------------------------------|
| `main.php` | Web ilova bootstrap — modullar, komponentlar, URL qoidalari, asset manager, mavzu | Modullar roʻyxati (`user`, `directory`, `report`, `dashboard`, `pivot`, `api`, `api3`). Modulni qoʻshish yoki olib tashlash ostidagi barcha kontrollerlarni oʻchiradi. |
| `console.php` | CLI bootstrap — hozircha Yii skeleton shablonida (sqlite test DB). Production cron `db.php` override’larini ishlatadi; bu fayl tarqatilgan oʻrnatishlarda faol ishlatilmaydi. | Bugun deyarli hech narsa — `yiic` shell kirishi uchun saqlangan. |
| `db.php` | **Ikkita** DB ulanishi. `db` HQ sxemasiga ishora qiladi (default `cs3_demo`, prefiks `cs_`). `dealer` bitta tenant sxemasiga ishora qiladi (default `b_demo`, prefiks `d0_`). Ikkalasi ham repo’dagi shablonda `mysql:host=db`, user `jamshid`, password `secret`’ni meros qilib oladi — production deploy orqali bu faylni qayta yozadi. | Ilova qaysi HQ sxemasini va qaysi dastlabki tenantni oʻqishini. `dealer` ulanishi har soʻrovda qayta belgilanadi — quyiga qarang. |
| `db_sample.php` | Yuqoridagi uchun shablon | Hech narsa — birinchi oʻrnatishda `db.php`’ga koʻchiring. |
| `test.php` | PHPUnit harness konfig | Faqat test ishga tushirishlari. |
| `params.php` | `main.php`’dagi `params` massiviga birlashtirilgan opsional override params. Fayl faqat `if (file_exists(...))` boʻlganda kiritiladi. | Saytga xos qiymatlar (legacy — koʻp oʻrnatishlarda yetkazib berilmaydi). |

### `params` `main.php`’da

| Kalit | Default | Qayerda oʻqiladi |
|-------|---------|------------------|
| `adminEmail` | `tillayev00@gmail.com` | Yii xato / cron muvaffaqiyatsizligi bildirishnomalari. `params.php` bergan narsa bilan birlashtiriladi. |

### `components` `main.php`’da

Boot vaqtida kalit sifatida ishlovchi diqqatga sazovor komponentlar:

| Komponent | Effekt |
|-----------|--------|
| `accessManager` (class `user.components.AccessManager`) | Kanonik `$accesses` xaritasini yuklaydi. Har bir kontroller’ning `hasAccess(...)` chaqiruvi shu singleton’ga uradi. |
| `themeManager` `theme` = `classic` bilan | Qaysi `themes/<name>/` layout render qilinishini almashtiradi. `main.php`’da mavzu kalitini oʻzgartirish tenantga xos skin yuborishga imkon beradi. |
| `redis_cache` (`hostname` 10.0.0.11, port 6379) | Kesh backend. Qattiq kodlangan IP. Notoʻgʻri marshrutlasangiz har bir cache lookup uchadi. |
| `session` (class `CCacheHttpSession`, `cacheID` `redis_cache`, `timeout` 7200) | Sessiya saqlash. Ikki soatlik idle limit. |
| `assetManager.linkAssets` = `true`, `forceCopy` = `false` | Production’da cache invalidatsiyasi uchun assets’ni symlink qiling; dev’da koʻchiring. Symlink’ga ruxsat bermaydigan shared hostlarda `forceCopy`’ga oʻzgartiring. |

## Diler-almashinishi runtime "rychag"i

`Yii::app()->dealer` — bu `db.php`’da roʻyxatdan oʻtgan `CDbConnection`, har soʻrov boshida HQ foydalanuvchi qaysi dilerni tanlaganiga qarab qayta belgilanadi. **Bu sozlama emas** — uni doimiy almashtiradigan UI maydoni yoʻq — lekin bu qaysi tenant maʼlumotini oʻqiyotganingizni hal qiluvchi asosiy "rychag".

U oʻnlab joylarda murojaat qilinadi:

- `components/SideMenu.php` 481-qator — menyuni tenant DB’dan quradi.
- `components/BaseModel.php` 165-qator — tenant’dan model roʻyxatlarini yuklaydi.
- `components/Report.php` 360 va 362-qatorlar — har bir agregat hisobot `dealer` ustida ishlaydi.
- `commands/IsellmoreCommand.php` va `Isellmore4Command.php` — cron agregatorlari har bir faol diler ustida iteratsiya qiladi va har oʻtishda `dealer`ni qayta bogʻlaydi.
- Har bir `pivot/*Controller.php` va koʻpchilik `report/*Controller.php` hamda `directory/*Controller.php` `Yii::app()->dealer->createCommand(...)`ni toʻgʻridan-toʻgʻri chaqiradi.

```mermaid
flowchart LR
    A[HQ user logs in] --> B[Picks dealer from header dropdown]
    B --> C[Session stores selected dealer ID]
    C --> D[Each request rebinds<br/>Yii::app()->dealer to that<br/>dealer's CDbConnection]
    D --> E[Every report / pivot /<br/>directory query reads from dealer]
    F[Cron Isellmore4] --> G[Iterates active dealers]
    G --> H[Rebinds dealer per iteration]
    H --> I[Aggregates into cs_ tables]
```

Bogʻlanish: [`/docs/sd-cs/multi-db`](/docs/sd-cs)’ga qarang — toʻliq mexanika, jumladan diler DSN’i `cs_diler` qatorlaridan qanday qurilishi va cron faol roʻyxatni qanday aylanishi.

## Filial koʻrinishi ACL — `cs_user_filial`

Har bir HQ foydalanuvchi filiallar toʻplamiga cheklangan. Jadval kichik:

```sql
CREATE TABLE cs_user_filial (
    id INT NOT NULL AUTO_INCREMENT,
    filial_id INT NOT NULL,
    user_id INT NOT NULL,
    create_by INT NOT NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(id),
    CONSTRAINT user_key FOREIGN KEY (user_id) REFERENCES cs_user(id) ON DELETE CASCADE
);
```

| Ustun | Maʼnosi |
|-------|---------|
| `user_id` | `cs_user.id`’ga FK — kaskadli oʻchirish |
| `filial_id` | Tenantning `Filial` qatorlariga FK (diler DB’da yashaydi, HQ DB’da emas — DB darajasida foreign-key constraint yoʻq) |
| `create_by` | Doirani bergan HQ foydalanuvchi |
| `create_time` | Grant qachon berildi |

`UserFilial` modeli (`protected/modules/directory/models/UserFilial.php`’da) ikkita yordamchini ochib beradi:

| Yordamchi | Maqsadi |
|-----------|---------|
| `UserFilial::getFilials($prefix, $pre)` | Joriy HQ foydalanuvchi koʻra oladigan filiallar roʻyxatini qaytaradi. **Adminlar har bir faol filialni oladi** (`Filial::getList(... 'active = "Y"')`); non-admin’lar faqat `cs_user_filial`’da qator boʻlgan filiallarni oladi. |
| `UserFilial::getBonus($prefix, $modelFilial, $id)` | Foydalanuvchiga koʻrinadigan bonus / skidka / royalti ID roʻyxatini qaytaradi. Adminlar barchasini koʻradi; non-admin’lar faqat `FILIAL_ID`’si ularning doirasida boʻlganlarini koʻradi. `BonusController`, `SkidkaController`, `SkidkaManualController`, `RoyaltyController` tomonidan chaqiriladi. |

**ACL baholash patterni:**

Har bir himoyalangan kontroller taxminan shunday qiladi:

```php
$access = $this->accessManager->hasAccess('directory.bonus.update');
$user_filial_bonus = UserFilial::model()->getBonus();
if ($access || Yii::app()->user->isAdmin()
   || $bonus['create_by'] == Yii::app()->user->id
   || in_array($bonus['id'], $user_filial_bonus)) {
    // proceed
}
```

Demak, non-admin foydalanuvchi bonus’ni tahrir qila oladi, agar quyidagilardan **biri** rost boʻlsa:

1. Unda amaliyot qatori (`directory.bonus.update`) berilgan.
2. Bonusni oʻzi yaratgan.
3. Bonus uning `cs_user_filial` doirasidagi filialga biriktirilgan.

### Boshqa filial-scope jadvallari

Ular maʼlum bir maʼlumotnoma uchun xuddi shu patternni kengaytiradi:

| Jadval | Eslatma |
|--------|---------|
| `cs_filial_detail` | Filiallarni hududlarga bogʻlaydi (va `alt` yorlig'i) |
| `cs_filial_group` | Filiallar va `cs_group` guruhlari oʻrtasidagi many-to-many |

## Saqlangan pivot semantikasi — `cs_pivot_config`

Har bir pivot-style hisobot oʻzining nomli layoutlarini (qaysi ustunlar, qatorlar, filtrlar, saralashlar) `cs_pivot_config`’da saqlaydi:

```sql
CREATE TABLE cs_pivot_config (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(100) NOT NULL,
    config TEXT NOT NULL,
    create_by INT NOT NULL,
    update_by INT NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME NULL,
    PRIMARY KEY(id)
);
```

Har bir kontroller oʻzining `const ReportConfigCode`’ini eʼlon qiladi va uni roʻyxatlash yoki saqlashda `code` filtri sifatida ishlatadi. Toʻliq toʻplam:

| Kontroller | `ReportConfigCode` | Qator nimani saqlaydi |
|-----------|--------------------|----------------------|
| `pivot/UserAccessController` | `userAccess` | User-access pivot layoutlari |
| `pivot/PlanVisitController` | `planVisit` (`planVisit_detail` ham) | Plan-visit summary va detail layoutlari |
| `pivot/NewDiscountController` | `sale` | `NewSaleController` bilan ulashilgan — sale-pivot layoutlari |
| `pivot/NewSaleController` | `sale` | Yuqoridagi bilan bir xil kod — har ikki kontroller saqlangan layoutlarni ulashadi |
| `pivot/ExpeditorController` | `expeditor` (plus detail varianti) | Ekspeditor pivot layoutlari |
| `pivot/SkuController` | `consumption` | `ConsumptionController` bilan ulashilgan |
| `pivot/ConsumptionController` | `consumption` | Yuqoridagi bilan bir xil kod |
| `pivot/PurchaseController` | `purchase` | Xarid pivot layoutlari |
| `pivot/AkbController` | `akb` | AKB pivot layoutlari |
| `pivot/LotReportController` | `lot_report` | Lot kuzatish pivot layoutlari |
| `pivot/TransactionsController` | `transaction` | Tranzaksiya pivot layoutlari |
| `pivot/SaleDetailController` | `sale_detail` | Sale-detail pivot layoutlari |
| `report/PivotInventoryController` | `pivot_inventory` | Inventarizatsiya pivot layoutlari |
| `report/MovementController` | `movement` | Filiallar oraligʻidagi harakat layoutlari |
| `report/PlanningController` | `planning` | Agent-rejalashtirish pivot layoutlari |
| `report/InventoryController` | `inventoryScan` | Inventarizatsiya-skan pivot |
| `report/SummaryBonusController` | `bonus` | Summary-bonus pivot |
| `report/BonusSaleController` | `bonus-sale` | Bonus-sale pivot |
| `directory/InventoryController` | `inv` | Directory-inventory pivot |

**Saqlash / oʻchirish mexanikasi** (tipik amalga oshirish, masalan `PivotInventoryController::actionSaveReport()` 507–543-qatorlar):

1. POST body `getData()` tomonidan dekodlanadi.
2. Agar body `id`’ni olib yursa, bu `PivotConfig` qatori yuklanadi va yangilanadi; aks holda yangi qator kiritiladi.
3. `name` ← foydalanuvchi bergan sarlavha, `config` ← JSON-encoded layout, `code` ← kontrollerning `ReportConfigCode`’i.
4. `actionDeleteReport()` birlamchi kalit boʻyicha qattiq oʻchiradi — soft-delete yoʻq, kontrollerning `allowedActions` whitelist’i bajaradigandan tashqari ownership tekshiruvi yoʻq.

**Maxsus qatorlar** — bir nechta kontroller `name` + `code`’ni birgalikda singleton config slot sifatida ishlatadi, roʻyxat emas:

| Qator | Foydalanadi | Maqsadi |
|-------|-------------|---------|
| `name = 'okb_config', code = 'okb_config'` | `report/OkbController` | Yagona OKB konfiguratsiyasi (type + items) — faqat shunday bitta qator bor, joyida tahrirlanadi |
| `name = 'nmedov_categories', code = 'nmedov_categories'` | `report/NmedovController` | NMEDOV kategoriyalar whitelist’i |
| `name = 'nmedov_filials', code = 'nmedov_filials'` | `report/NmedovController` | NMEDOV filiallar whitelist’i |

## Rol defaultlari — `AccessManager::$accesses`

Kanonik amaliyot roʻyxati `protected/modules/user/components/AccessManager.php`’da statik massiv sifatida **qattiq kodlangan**. Har bir yozuv — `'<module>.<controller>.<action>' => '<Russian label>'`. Amaliyot berish — `cs_access_role` (har rol uchun) yoki `cs_access_user` (har foydalanuvchi uchun)’ga `name` amaliyot kalitiga mos keladigan va `access` = `1` bilan qator kiritish.

| Foydalanuvchi roli (`User::ROLE_*`) | Qiymat | Default kirish |
|-------------------------------------|--------|----------------|
| `ROLE_ADMIN` | `1` | **Har bir tekshiruvni chetlab oʻtadi** — `AccessManager::hasAccess()` `isAdmin()`’da short-circuit qiladi va true qaytaradi. `cs_access_role` qatorlari koʻrib chiqilmaydi. |
| `ROLE_MANAGER` | `2` | Faqat `cs_access_role`’da `role = 2` bilan aniq sanab oʻtilgan amaliyotlar |
| `ROLE_OPERATOR` | `3` | Xuddi shu pattern, `role = 3` |

Toʻliq amaliyot nomlar fazosi (≈ 250 yozuv) modullar boʻyicha guruhlangan:

| Modul | Namuna amaliyotlar | Eslatma |
|-------|--------------------|---------|
| `report.*` | `report.sell.index`, `report.store.index`, `report.okb.index`, `report.akb.index`, `report.debt.index`, `report.inventory.index`, `report.movement.index`, `report.purchase.index`, `report.kpi.index`, `report.nmedov.index`, ... | Har top-level hisobot kamida bitta `.index` amaliyotiga ega. Sub-section’lar `.scan`, `.dashboard`, `.daily`’ni qoʻshadi. |
| `user.default.*` | `user.default.index`, `.create`, `.update`, `.delete` | HQ foydalanuvchi CRUD |
| `dashboard.daily.index` | Bitta qator | Yagona daily dashboard |
| `directory.<entity>.*` | `directory.region.{index,create,update,delete}`, `directory.territory.*`, `directory.adtAudit.*`, `directory.adtBrand.*`, ..., `directory.bonus.{index,create,update,onlyUsers}`, `directory.skidka.*`, `directory.skidkaManual.*`, `directory.royalty.*`, `directory.rlpBonus.*`, ... | Eng katta guruh. Aksariyat ob’ektlarda `.index`, `.create`, `.update` bor; `.delete` koʻpchiligida sharhlangan (qasddan — faqat soft-delete). `bonus`, `skidka`, `royalty`, `skidkaManual` har biri `.onlyUsers`ni qoʻshadi (faqat joriy foydalanuvchiga biriktirilgan elementlarni koʻrsatish). |
| `pivot.<report>.index` | `pivot.sale.index`, `pivot.discount.index`, `pivot.rfm.index`, `pivot.saleDetail.index`, `pivot.defect.index`, `pivot.transactions.index`, `pivot.consumption.index`, `pivot.planVisit.index`, `pivot.expeditor.index`, `pivot.userAccess.index`, `pivot.lotReport.index`, `pivot.purchase.index`, `pivot.akb.index` | Har bir pivot hisobot oʻz grantiga muhtoj |

### Ierarxiya

`AccessManager::hasAccess($operation)`:

1. Agar foydalanuvchi admin (`User::ROLE_ADMIN = 1`) → true qaytaradi.
2. Lazy yuklash: foydalanuvchi roli uchun `cs_access_role` qatorlarini `$this->_access`’ga.
3. Soʻngra foydalanuvchi uchun `cs_access_user` qatorlarini yuklaydi — ular rol grantlarini bekor qiladi.
4. `!empty($this->_access[$operation])`ni qaytaradi.

**Natija:** `cs_access_user`’dagi per-user qatorlar `cs_access_role`’dagi per-role qatorlarni bekor qiladi. Bitta menejerda bitta amaliyotni boshqa menejerlarga taʼsir qilmasdan bekor qilish uchun `cs_access_user` qatoriga `access = 0` kiriting.

## Geografik ierarxiya maʼlumotnomasi

Toʻrtta jadval HQ filiallarni guruhlash uchun ishlatadigan geografik daraxtni hosil qiladi:

| Jadval | Ustunlar | FK | Eslatma |
|--------|----------|-----|---------|
| `cs_country` | `id`, `name`, `sort`, `create_by`, `update_by`, `create_time`, `update_time` | — | Ierarxiyaning tepasi. Oʻrnatishda `('Узбекистан', 1, 1)` bilan urugʻlangan. |
| `cs_region` | + `country_id` (default `1`) | `country_id` → `cs_country.id` | Davlat ichidagi hudud. |
| `cs_territory` | + `region_id` | `region_id` → `cs_region.id` | Hudud ichidagi territoriya. |
| `cs_group` | `id`, `name`, `sort` | — | Erkin guruhlash. `cs_filial_group` orqali filiallar bilan many-to-many. |
| `cs_filial_group` | `filial_id`, `group_id` | ikkalasi | Pivot jadval. |
| `cs_filial_detail` | `filial_id`, `territory_id`, `alt` | `territory_id` → `cs_territory.id` | Har bir filialga bitta hudud va display alias biriktiradi. |

Bular sof maʼlumotnoma jadvallar — oʻzlari hech narsani himoya qilmaydi, lekin hisobotlar ular boʻyicha filtrlaydi, va yuqoridagi filial-koʻrinish ACL’i hudud / territoriya agregatlarini olish uchun `cs_filial_detail` orqali doirani belgilaydi.

## Gotcha’lar

- **`dealer` ulanishi siz saqlaydigan sozlama emas — bu runtime "rychag".** Ularni adashtirish "men sozlamani oʻzgartirdim va u saqlanmadi" bag-hisobotlarga olib keladi. Bogʻlanish: [`/docs/sd-cs/multi-db`](/docs/sd-cs).
- **`cs_user_filial`’da `cs_filial`’ga FK yoʻq** — `filial` jadvali diler DB’da yashaydi, HQ DB’da emas. Diler DB’dagi filialni oʻchirish HQ’da osilgan `filial_id` qiymatlarini qoldiradi. Model ularni `getFilials()`’da jimgina eʼtiborga olmaydi.
- **Ikki kontroller `sale` kodini ulashadi.** `NewSaleController` va `NewDiscountController` ikkalasi ham saqlangan layoutlari uchun `ReportConfigCode = 'sale'`’ni ishlatadi. Ular bir xil `cs_pivot_config` qator hovuzini ulashadi. Bittasida saqlangan layout boshqasida koʻrinadi. Bu qasddan, lekin hujjatlanmagan — "tuzatish"dan oldin tekshiring.
- **`consumption` uchun ham xuddi shunday** — `SkuController` va `ConsumptionController` bir xil kodni ulashadi.
- **`okb_config`, `nmedov_categories`, `nmedov_filials` qatorlari faqat konvensiya boʻyicha singletons.** Sxema darajasida bir xil `name`/`code` jufti bilan ikkinchi qator yaratishni hech narsa toʻsmaydi; kontrollerlar har doim `findByAttributes(['name' => ..., 'code' => ...])`ni chaqiradi, u birinchi moslikni qaytaradi. Dublikatlar paydo boʻlsa, cleanup migration tavsiya etiladi.
- **Admin bypass toʻliq.** `AccessManager::hasAccess()` `Yii::app()->user->isAdmin()` boʻlganda har qanday amaliyot uchun true qaytaradi. Adminni maʼlum filiallarga cheklash imkonsiz — adminlar har doim `Filial::getList(... 'active = "Y"')` orqali har bir faol filialni koʻradi. Cheklash uchun foydalanuvchini menejerga tushiring va alohida amaliyotlarni bering.
- **`role = 1` standart rol dropdown orqali tayinlanmaydi.** `User.php` 36-qator `in` diapazonini cheklaydi — faqat mavjud adminlar oʻzlarini admin qoldira oladi; yangi admin grantlari toʻgʻridan-toʻgʻri DB tahriri yoki boshqa admin tomonidan amalga oshirilishi kerak.
- **`session` timeout 7200 soniya (2 soat).** Uzoq vaqt davomida ishlovchi cron uslubidagi HQ foydalanuvchilar (masalan, ochiq qoldirilgan dashboard) sessiyani yoʻqotadi va dilerni qayta tanlashlari kerak boʻladi. Saqlangan pivot layoutlari saqlanadi, lekin faol diler tanlovi yoʻqoladi.
- **`redis_cache` hostname `10.0.0.11` qattiq kodlangan.** Yangi oʻrnatishda redis konteyner faqat bu IP’da yetishtirilishi mumkin. IP’ni oʻzgartirish `main.php` redeploy talab qiladi — env-var fallback yoʻq.
- **`themeManager` default `classic`.** Custom mavzular `themes/<name>/`’ni qoʻshish va yuqori darajadagi `'theme'` kalitini oʻzgartirish orqali yetkaziladi. Oʻzgarish global — per-tenant mavzu yoʻq.
- **`cs_access_user.access` — TINYINT(1), lekin baʼzi sd-billing-style code path’larda bitmask sifatida ishlatiladi.** sd-cs’da `AccessManager` uni qatʼiy `(int)$model->access` sifatida oʻqiydi va `!empty(...)`ni ishlatadi — shuning uchun har qanday nolinchi boʻlmagan qiymat kirishni beradi. SHOW vs UPDATE deb oʻylab `2` yoki `4`’ni oʻrnatmang; bu faqat sd-billing’da ishlaydi.
- **`PivotConfig.deleteByPk`’da soft-delete yoʻq.** `actionDeleteReport` qatorni qattiq oʻchiradi. Yoʻqolgan saqlangan layoutlarni DB zaxiralarisiz tiklab boʻlmaydi.

## Yana qarang

- [`sd-cs` umumiy maʼlumot](/docs/sd-cs) — HQ control-plane batafsil, jumladan multi-DB mexanikasi
- [`sd-cs` modullari](/docs/sd-cs) — per-module chuqurroq tahlillar (`directory`, `pivot`, `report`, `user`, `api`, `api3`)
- [`sd-main` server sozlamalari](./sd-main-server-settings.md) — HQ agregator oʻqiydigan tenant tomonidagi sozlamalar
- [`sd-billing` sozlamalar](./sd-billing-settings.md) — vendor tomonidagi sozlamalar
- [Xavfsizlik / RBAC](/docs/security/rbac) — `AccessManager` va `cs_access_role` / `cs_access_user` modullar boʻylab qanday oʻzaro taʼsir qiladi
- [Sozlamalar katalogi indeksi](./index.md)
