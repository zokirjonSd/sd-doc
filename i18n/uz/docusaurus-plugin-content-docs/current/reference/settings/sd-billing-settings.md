---
sidebar_position: 4
title: sd-billing sozlamalari
audience: Backend muhandislari, ops, qoʻllab-quvvatlash
summary: Vendor tomonidagi billing platformasi xulqini oʻzgartiruvchi barcha statik konfig fayllar, dinamik sozlamalar, foydalanuvchi darajasidagi bayroqlar va qattiq kodlangan bayroqlar.
topics: [settings, toggles, billing, sd-billing, configuration, flags, catalog]
---

# sd-billing — sozlamalar katalogi

Billing platformasi (`sd-billing`) — vendor tomonidagi admin ilova: u tenantlar, litsenziyalar, toʻlovlar, obunalar va tenantlar oʻrtasidagi taqsimotlarni boshqaradi. sd-main’dan farqli, u **`params.json` runtime-do‘koniga ega emas** va `ServerSettings` jadvali yoʻq. Xulq toʻrtta qatlam orqali shakllanadi:

1. **Statik konfig fayllar** `protected/config/` ostida — ularni oʻzgartirish redeploy talab qiladi.
2. **Dinamik sozlamalar**, `setting` moduli CRUD UI orqali tahrirlanadi — valyutalar, tasniflar, shaharlar, tizim jurnali.
3. **Per-user bayroqlar** `User` qatorida — eng muhimi `ACCESS_CASHBOX`, global kassa override.
4. **Qattiq kodlangan type-konstantalar** asosiy modellarda — `Payment::TYPE_*`, `NotifyCron::TYPE_*`, `Subscription::DELETED_*` — enum sifatida ham, feature-gate sifatida ham ishlaydi.

Yana bitta muhim runtime "rychag": **`HostController` peak-soatlarda (server vaqti 08:00–19:00) har qanday non-auth API chaqiruvini rad etadi**, shu endpointni ish kuni davomida yoʻldan olib tashlash uchun.

## Bu sahifani qanday oʻqish kerak

Agar siz quyidagi savol bilan kelgan boʻlsangiz…

| Savol | Bu yerga oʻting |
|-------|-----------------|
| "Valyuta kursini qayerda oʻzgartiraman?" | [Dinamik sozlamalar — `setting` moduli](#dynamic-settings--the-setting-module) (`CurrencyController`) |
| "Nega bu foydalanuvchi har bir kassani koʻradi?" | [Per-user bayroqlar](#per-user-flags) (`ACCESS_CASHBOX`) |
| "Nega analitika agregatori 403 oladi?" | [Operatsion bayroqlar — peak-soat](#peak-hour-cutoff-in-hostcontroller) |
| "Litsenziya toʻlovi va xizmat toʻlovi orasidagi farq nima?" | [Qattiq kodlangan type-konstantalar — Payment](#payment-protectedmodelspaymentphp) |
| "Nega bu rol u rolga merosxoʻr?" | [Rollar daraxti](#role-tree-authphp) |
| "DB ulanish satri qayerdan keladi?" | [Statik konfig — `protected/config/`](#static-config--protectedconfig) (`db.php`) |
| "Litsenziya oʻchirishni qaysi cron boshqaradi?" | [Qattiq kodlangan type-konstantalar — NotifyCron](#notifycron-protectedmodelsnotifycronphp) (`TYPE_LICENSE_DELETE`) |

## Statik konfig — `protected/config/`

Har bir fayl — ilova bootstrap’iga birlashtirilgan Yii 1 massiv. Oʻzgarishlar konteynerni qayta deploy qilishni talab qiladi.

| Fayl | Maqsadi | Oʻzgartirish nimaga taʼsir qiladi |
|------|---------|-----------------------------------|
| `main.php` | Web ilova bootstrap’i — modullar, komponentlar, URL qoidalari, log marshrutlari, default params | Modul roʻyxati (`api`, `sms`, `bonus`, `access`, `report`, `partner`, `cashbox`, `setting`, `dashboard`, `operation`, `notification`, `directory`, `dbservice`). Modulni bu roʻyxatdan qoʻshish yoki olib tashlash, ostidagi barcha kontrollerni oʻchiradi. |
| `console.php` | CLI bootstrap — bir xil komponentlar + `MigrateCommand` xaritalashi | Cron ishlari va `yiic` buyruqlari. Console ilovasi `db.php` oʻrniga `db-console.php`ni oʻqiydi. |
| `db.php` | Web DB ulanishi. Har bir qiymatni env oʻzgaruvchilaridan oʻqiydi: `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`. Fallback: `mysql:3306/billing`, user `root`, boʻsh parol. `tablePrefix` — `d0_`. | Hammasi. Legacy qattiq kodlangan local-dev kredlar fayl oxirida sharhlangan. |
| `db-console.php` | Console DB ulanishi | Faqat cron uchun DB kirishi. Odatda productionda `db.php` bilan bir xil. |
| `_db.php` | Oʻchirilgan shablon | Hech narsa. Maʼlumot uchun saqlangan. |
| `auth.php` | Toʻliq Yii RBAC rollar daraxti — 1–10 rollar, oʻz merosi bilan | Billing rollari uchun kim-kimdan-meros. Quyidagi rol jadvaliga qarang. Faqat `PhpAuthManager` tomonidan ishlatiladi. |

### `params` `main.php`’da

`main.php` oxiridagi ilova params minimal:

| Kalit | Default | Qayerda oʻqiladi |
|-------|---------|------------------|
| `adminEmail` | `sherzod.usmon.91@gmail.com` | xato / cron muvaffaqiyatsizligi haqida bildirishnomalar |
| `dbPrefix` | `d0_` | tenant DB’lariga raw SQL quruvchi yordamchilar |
| `dbName` | `billing` | logging konteksti |

Ular statik — ularni tahrirlash uchun UI yoʻq.

### Rollar daraxti (`auth.php`)

| Rol ID | Nomi | Kimdan meros oladi |
|--------|------|---------------------|
| `1` | Super Administrator | `2` |
| `2` | Administrator Filial | `3` |
| `3` | Администратор (Admin) | `4` |
| `4` | Менеджер (Manager) | guest |
| `5` | Оператор (Operator) | guest |
| `6` | API | guest |
| `7` | Продавец (Sale) | guest |
| `8` | Ментор (Mentor) | `7` |
| `9` | Ключевой менеджер (Key account) | `4` |
| `10` | Партнер (Partner) | guest |

Bu ID’lar `User.ROLE`’ga moslashtiriladi (konstantalar `ROLE_ADMIN = 3`, `ROLE_MANAGER = 4`, `ROLE_OPERATOR = 5`, `ROLE_API = 6`, `ROLE_SALE = 7`, `ROLE_MENTOR = 8`, `ROLE_KEY_ACCOUNT = 9`, `ROLE_PARTNER = 10` `protected/models/User.php`’da).

## Dinamik sozlamalar — `setting` moduli

`setting` moduli billing admin runtime’da tahrirlaydigan maʼlumotnomalar uchun CRUD sahifalarini ochib beradi. Manba: `protected/modules/setting/controllers/`. Ruxsatlar `Access::check('operation.<name>', Access::SHOW|CREATE|UPDATE|DELETE)` orqali tekshiriladi — [Xavfsizlik / RBAC](/docs/security/rbac)’ga qarang.

| Kontroller | UI yorligʻi | Asosiy jadval | Nimani boshqaradi | RBAC amaliyoti |
|-----------|-------------|---------------|-------------------|----------------|
| `CityController` | Shaharlar | `d0_city` | Tenantlar manzil yaratishda va kvitansiyalarni marshrutlashda foydalanadigan shaharlar roʻyxati | `operation.setting.city` |
| `CountryController` | Davlatlar | `d0_country` | Valyutalar va soliq rejimlariga bogʻlangan davlatlar roʻyxati | `operation.setting.country` |
| `CurrencyController` | Valyutalar | `d0_currency` | Valyutalar maʼlumotnomasi — kod, belgi, asosga nisbatan kurs. Bu yerdagi tahrirlar har bir tenantga directory-sync orqali keladi | `operation.setting.currency` |
| `ClassificationController` | Tasniflar | `d0_classification` | Partnyor tomonidagi hisobotlar foydalanadigan tenant tasnif yorliqlari | `operation.setting.classification` |
| `SystemLogController` | Tizim jurnali | `d0_system_log` | Audit jurnali ustidan read-only koʻruvchi. Yozish amallari yoʻq | `operation.setting.systemLog` |
| `UserController` | Foydalanuvchilar (katalog) | `d0_user` | Billing-foydalanuvchilar roʻyxati — yaratish, yangilash, tokenlarni oʻchirish, rollarni belgilash | `operation.setting.user` |
| `ViewController` | View qobigʻi | — | Boʻlimning tab navigatsiyasi uchun layout xost; oʻzi sozlama emas | — |

`setting` moduli yana `actions/user/` ostida beshta sub-action’ga ega:
`GetUsersAction`, `GetRolesAction`, `CreateUserAction`, `UpdateUserAction`, `CreateTokenAction`. Token action billing-foydalanuvchiga qaytariladigan API kalitini chiqaradi — qoʻlda oʻchirib qayta yaratishdan tashqari rotation siyosati yoʻq.

```mermaid
flowchart LR
    A[Billing admin] --> B[Settings → Currencies]
    B --> C[CurrencyController]
    C --> D[d0_currency row updated]
    D --> E[Read by partner / cashbox /<br/>operation modules at the next request]
    F[Billing admin] --> G[Settings → Users]
    G --> H[UserController → Create]
    H --> I[d0_user row inserted]
    I --> J{ROLE field}
    J --> K[Yii authManager loads auth.php<br/>and resolves role hierarchy]
```

## Per-user bayroqlar

Ular `User` qatorida (`protected/models/User.php`) joylashgan va admin har bir shaxs uchun yoqib oʻchiradigan feature-gate sifatida ishlaydi.

| Maydon | Tur | Effekt |
|--------|-----|--------|
| `ACCESS_CASHBOX` | int 0/1 | **Global kassa override.** `1` boʻlganda, foydalanuvchi egalikdan qatʼi nazar har bir kassani koʻradi va u bilan ishlaydi. `protected/modules/operation/controllers/PaymentController.php`’ning 36 va 168-qatorlarida oʻqiladi — yoki foydalanuvchi kassaga egadir (`$user->USER_ID == $cashbox["ownerId"]`) yoki bu bayroq oʻrnatilgan, aks holda kassa filtrlanadi. Yordamchi `User::hasFullCashboxAccess()` tekshiruvni oʻradi (`User.php`’ning 121-qatori). |
| `ROLE` | int | `auth.php` rol ID’lariga koʻrsatkich. Yii authManager merosini boshqaradi. |
| `STATUS` | int | Faol / faol emas — nofaol foydalanuvchilar tizimga kira olmaydi. |

"Maxsus kassalarni bloklash" bayrogi yoʻq — model allow-list-by-ownership’ga asoslangan, `ACCESS_CASHBOX = 1` esa master bypass. Tejamkor ishlating; auditorlar belgilab oladi.

## Qattiq kodlangan type-konstantalar

Bu asosiy modellardagi class konstantalari. Ularni UI’dan tahrirlash mumkin emas — kod oʻzgarishi deploy talab qiladi. Lekin ular sozlama kabi taʼsir koʻrsatadi, chunki bir nechta kontroller maxsus qiymatlarni alohida ishlaydi.

### `Payment` (`protected/models/Payment.php`)

| Konstanta | Qiymat | Maʼnosi | Xulq |
|-----------|--------|---------|------|
| `TYPE_CASH` | `1` | Нал (naqd) | Standart naqd kvitansiya |
| `TYPE_CASHLESS` | `2` | Безнал (bank o‘tkazmasi) | Standart naqdsiz kvitansiya |
| `TYPE_P2PCLICK` | `3` | P2P Click | Click orqali karta-kartaga oʻtkazma |
| `TYPE_LICENSE` | `10` | Лицензия (litsenziya) | Operator UI uchun `Payment::getTypes()`’dan olib tashlangan — faqat partnyor / tizim litsenziya toʻlovlarini yarata oladi. `Payment.php`’ning 273-qatorida chiqarib tashlangan. |
| `TYPE_DISTRIBUTE` | `11` | Распределение (taqsimot) | Tenantlar oʻrtasidagi balans oʻtkazmasi. Operator turlari roʻyxatidan (274-qator) va kassa roʻyxatidan (303-qator) olib tashlangan. |
| `TYPE_PAYMEONLINE` | `12` | Online Payme | Faqat provayder webhook |
| `TYPE_CLICKONLINE` | `13` | Online Click | Faqat provayder webhook |
| `TYPE_SERVICE` | `14` | Услуга (xizmat haqi) | Operator roʻyxatidan olib tashlangan (275-qator). Tizim tomonidan qoʻllab-quvvatlash / xizmat toʻlovlarini yozish uchun ishlatiladi. |
| `TYPE_PAYNETONLINE` | `15` | Online Paynet | Faqat provayder webhook |
| `TYPE_MBANK` | `16` | MBANK (KG) | Qirgʻizistonga xos onlayn provayder |

**Bu nega sozlama sifatida muhim:** 10, 11 va 14 turlari himoyalangan. UI xato birini yuborishga ruxsat bersa ham, asosiy tur roʻyxatlari ularni yashiradi — yangi license-style toʻlov qoʻshish `Payment::getTypes()`’dagi `unset()` chaqiruvlarini tahrirlashni talab qiladi. Aksincha, mavjud tenant UI’sini distribute toʻlovlarini koʻrsatishga ochish `TYPE_DISTRIBUTE` uchun `unset`’ni olib tashlashni talab qiladi.

### `NotifyCron` (`protected/models/NotifyCron.php`)

| Konstanta | Qiymat | Nima uchun |
|-----------|--------|------------|
| `STATUS_DEFAULT` | `0` | Cron qatori navbatda, ishlamayapti |
| `STATUS_RUN` | `1` | Cron qatori hozir bajarilmoqda — bir vaqtda ishga tushishga qarshi lock sifatida ishlatiladi |
| `TYPE_TELEGRAM` | `'telegram'` | Chiquvchi Telegram bot bildirishnomasi (litsenziya muddati tugashi haqida ogohlantirish) |
| `TYPE_LICENSE_DELETE` | `'license_delete'` | Litsenziya muddati tugaganidan keyin grace davridan keyin rejalashtirilgan tenant oʻchirish |
| `TYPE_VISIT_WRITE` | `'visit_write'` | Tenant DB’laridan tashrif agregatlarini orqaga yozadigan cron |

Cron dispatcher qatorlarni `type` boʻyicha oʻqiydi va mos handler’ga yuboradi. Yangi cron turini qoʻshish `NotifyCron` plus `commands/`’dagi dispetcherni tahrirlashni anglatadi.

**Lock protokoli:** dispetcher handler chaqirilishidan oldin `STATUS_DEFAULT`ni `STATUS_RUN`ga oʻzgartiradi va bajarilgandan keyin `STATUS_DEFAULT`ga qaytadi (yoki qatorni oʻchiradi). `STATUS_RUN`’da qotib qolgan qator — oldingi qulash. Agar handler tashqi tomondan tugagan boʻlsa, uni qoʻlda orqaga oʻtkazish xavfsiz.

### `Subscription` (`protected/models/Subscription.php`)

| Konstanta | Qiymat | Maʼnosi |
|-----------|--------|---------|
| `DELETED_DEFAULT` | `0` | Obuna mantiqan oʻchirilgan / faol emas |
| `DELETED_ACTIVE` | `1` | Obuna faol va tenant litsenziya ishlatishida hisobga olinadi |

Soft-delete pattern: qatorlar oʻzgartiriladi, hech qachon olib tashlanmaydi. Litsenziya hisoblash soʻrovlari `DELETED = 1` boʻyicha filtrlaydi.

**Operatsion eslatma:** `Subscription` jadvali monoton oʻsadi. Koʻp litsenziya tariflarini aylanib chiqqan tenant har bir tsikl uchun `DELETED = 0` boʻlgan qatorni qoldiradi. License-overview UI tenant + tarif boʻyicha guruhlaydi va faqat faol qatorni koʻrsatadi, lekin asosiy jadval — toʻliq tarix. Billing auditlari uchun foydali; uzoq muddatli oʻrnatishlarda katta boʻlishini kuting.

## Operatsion bayroqlar — peak-soat va qattiq kodlangan kredlar

### `HostController`’dagi peak-soat cutoff

`protected/modules/api/controllers/HostController.php` `beforeAction()`ni qayta belgilaydi. `auth`’dan **boshqa** har qanday action uchun u `checkPeakHours()`ni chaqiradi, bu esa server soati 8 va 19 oraligʻida boʻlsa, HTTP 403 va `"This API is not available during peak hours (08:00-19:00)"` xabari bilan soʻrovni rad etadi.

```php
protected function checkPeakHours() {
    $currentHour = (int)date('H');
    if ($currentHour >= 8 && $currentHour < 19) {
        $this->response([
            "success" => false,
            "message" => "This API is not available during peak hours (08:00-19:00)"
        ], 403);
    }
}
```

**Natijalar:**

- Server vaqt mintaqasi muhim — PHP’ning `date('H')` ishlatiladi, u konteynerning `TZ` env’ini hurmat qiladi. `TZ`’ni notoʻgʻri sozlasangiz cutoff siljiydi.
- `auth` action istisno qilingan, shuning uchun mijozlar kun davomida tokenlarni ola olishadi. Ular faqat `activeHosts`, `activities` va h.k.larni chaqira olmaydi.
- UI bayrogʻi yoʻq. Cutoff’ni oʻchirish uchun `beforeAction()`’dagi `checkPeakHours()` chaqiruvini sharhlang va redeploy qiling.
- Cutoff faqat `api/host/*` action’larga taalluqli. Boshqa modullar (`operation`, `partner`, `cashbox` va h.k.) uni eʼtiborga olmaydi. Tenantlar oʻrtasidagi toʻlov post’lari va partnyor-distribution sinxronlari kun davomida ishlaydi.
- Taʼsirlangan action’lar: `activeHosts`, `activities`, `analyticsReport` va aniq voz kechmagan kelajakdagi har qanday HostController action.

### `actionActivities`’dagi qattiq kodlangan HTTP Basic kredlar

Xuddi shu kontroller’ning `actionActivities`’i har bir faol dilerga multi-curl fan-out qiladi va qattiq kodlangan Basic auth header’ini uzatadi:

```
CURLOPT_USERPWD => "billing:F0X86tLDJ6OgD6nDZx07SLOzQf5MqgQ8"
```

Manba: `HostController.php`’ning 80-qatori. Har bir tenant API analitika agregatori ishlashi uchun aynan shu kredlarni qabul qilishi kerak. Ularni almashtirish — har bir tenantda deploy’ni muvofiqlashtirish.

**Bu yerda "defence in depth" amalda yoʻq** — kredlar repo’da, auth sxemasi tenant ochib bergan transport (productionda HTTPS, lab oʻrnatishlarda HTTP) ustidagi Basic, va ratasiyaning belgilangan vaqti yoʻq. Har bir tenantdagi analitika endpoint’iga "world-readable" deb qarang va u yerga hech qachon nozik xom maʼlumot qoʻymang. Agregator faqat sarjam metrikalarini olishi kerak.

### Xuddi shu kontrollerdagi boshqa eslatmalar

| Masala | Qayerda | Eslatma |
|--------|---------|---------|
| `curl_multi_exec` timeout | `CURLOPT_TIMEOUT => 300` har handle uchun | Har host uchun besh daqiqalik shift. Sekin tenantlar agregatorni toʻxtatadi. |
| Boʻsh-domen oʻtkazish | tsiklda erta | `DOMAIN` qiymatisiz hostlar jimgina oʻtkazib yuboriladi. Staging dilerlari uchun foydali. |
| Token validatsiyasi | `validateToken()` har bir non-auth action’da peak-hour gate’dan oldin chaqiriladi | Token modeli — JWT uslubida — `User::getToken()`’ga qarang. Refresh flow yoʻq; User qatorining sirri aylanganda tokenlar tugaydi. |

## Gotcha’lar

- **`params.json` yoʻq** — sd-billing’dagi har qanday "X xususiyat yoqilganmi?" savoli yoki (a) `Payment::TYPE_*` / `User::ACCESS_CASHBOX` bayrogʻi ustidagi `if` orqali, yoki (b) maʼlumotnoma jadvalida qator borligi/yoʻqligi orqali javob beriladi. sd-main’dagidek markaziy JSON fayl yoʻq.
- **`setting` moduli faqat admin uchun.** Barcha besh CRUD kontrolleri `operation.setting.<name>` amaliyotlari bilan himoyalangan. `AccessUser` orqali bu amaliyotlar berilmagan foydalanuvchi menyu yozuvlarini koʻrmaydi.
- **`ACCESS_CASHBOX = 1` jimgina kuchli.** Bu non-admin’ga billing DB’dagi har bir kassani roʻyxatlashga imkon beradigan yagona bayroq. Auditorlar nolinchi boʻlmagan qiymatlarni davriy tekshirib turishi kerak.
- **Distribute toʻlovlari (`TYPE_DISTRIBUTE = 11`) operator UI’sida hech qachon koʻrinmaydi.** Agar partnyor "taqsimotni yoza olmayman" desa, uning admin huquqlari borligini tasdiqlang — qoʻlda yoʻl alohida distribution endpoint orqali boradi, kassa toʻlovi ekrani orqali emas.
- **Peak-soatlar analitika agregatorini buzadi.** Agar sd-main HQ cron’i sd-billing’ning `activeHosts`’ini server vaqti 08:00 va 19:00 oraligʻida chaqirishga harakat qilsa, HTTP 403 oladi. Uni ish soatlaridan keyin rejalashtiring.
- **Qattiq kodlangan Basic kredlar tenant onboarding qadami.** API’si `billing:F0X86tLDJ6OgD6nDZx07SLOzQf5MqgQ8`’ni rad etadigan yangi tenant analitika agregatori uchun koʻrinmaydi. To‘g‘ridan-to‘g‘ri `/api/analytics`’ga curl bilan urib tekshiring.
- **`d0_` jadval prefiksi ikki joyda qattiq kodlangan** — ikkalasi ham `main.php` params va `db.php` `tablePrefix`. Birini boshqasisiz oʻzgartirish `Access::like()` va boshqa joylardagi raw-SQL soʻrovlarini notoʻgʻri jadvallarga koʻrsatadi.
- **`auth.php` rol ID’lari butun sonlar, lekin massivda satr sifatida saqlanadi.** Kalitlar `'1'` dan `'10'` gacha, `1` dan `10` gacha emas. PHP’ning loose-comparison’i buni yashiradi, lekin strict authManager kengaytmasi yashirmaydi.
- **`Subscription::DELETED_*` baʼzi tenant DB’larida `Payment::DELETED`’dan teskari** — billing `1 = active, 0 = deleted`’ni ishlatadi, eski tenant jadvallari esa baʼzan teskarisini. Har doim model konstantalari bilan tasdiqlang, intuitsiya bilan emas.
- **Valyuta kurslarida versiya belgisi yoʻq.** `d0_currency.rate`’ni tahrirlash joyida qayta yozadi — tarix yoʻq. sd-billing tizim jurnali faqat yangilanish faktini qayd etadi, oldingi/keyingi qiymatlarni emas. Kurs oʻzgarishi munozarali boʻlsa, oldingi/keyingi qiymatni yon-skript bilan qoʻlga oling.
- **`setting/view` kontrolleri layout’ni xizmat qiladi, maʼlumotni emas.** Uning URL’lariga toʻgʻridan-toʻgʻri urish boʻsh qobiqni render qiladi. Har doim nomli tablar (`/setting/currency`, `/setting/city` va h.k.) orqali oʻting.
- **`PhpAuthManager` har bir soʻrovda `auth.php`’ni oʻqiydi** — kesh yoʻq. Rol merosini oʻzgartirish faqat fayl tahrirlanishini talab qiladi (clear-cache qadami yoʻq), lekin bu shuningdek notoʻgʻri tahrir darhol kuchga kirishi va adminlarni bloklashi mumkinligini anglatadi. Versiya nazoratidagi nusxani saqlang va hech qachon jonli mashinada tahrirlamang.
- **`db.php`’da `enableProfiling` va `enableParamLogging` `false`.** Diagnostika uchun yoqish xavfsiz, lekin sergap — Yii har bir soʻrovni framework log’iga yozadi va javob vaqti "DB query" yoki "log flush"’ning sekinrogʻi boʻladi. Ketishdan oldin yana oʻchiring.
- **`PhpAuthManager`’dagi `defaultRoles` — `['guest']`.** `ROLE`’si `null`, `0` yoki `auth.php`’da boʻlmagan har qanday foydalanuvchi guest sifatida koʻriladi va har qanday himoyalangan amaldan jimgina bloklanadi. "Foydalanuvchi menyularni koʻra olmaydi"ni avval `User.ROLE`ni tekshirib diagnostika qiling.

## Belgilar boʻyicha cross-walk

| Belgi | Avval qarang | Keyin |
|-------|--------------|-------|
| "Tenantda valyuta kursi notoʻgʻri" | `CurrencyController` orqali `d0_currency` qatorini | Tahriridan keyin tenantning directory-sync ishlaganini tasdiqlang |
| "Foydalanuvchi uchun kassa roʻyxati boʻsh" | `User.ACCESS_CASHBOX` + biror kassa egaligi | Soʻngra foydalanuvchining `operation.operation.payment.*` grantlarini |
| "License-delete cron ishlamadi" | `d0_notify_cron` qatorlari `type = 'license_delete'` va `status = 0` bilan | Soʻngra cron-worker loglari; quladi oldingi yugurishdan qotib qolgan `status = 1` qatorlarni tekshiring |
| "Distribution toʻlov yoʻqoldi" | Operator UI’si `TYPE_DISTRIBUTE`ni koʻrsatdimi (koʻrsatmasligi kerak) | Soʻngra partnyor modulining distribution jurnali |
| "Analitika agregatori 0 host qaytaradi" | `Diler::STATUS = ACTIVE` filtri | Soʻngra har bir tenantning `billing:F0X...` Basic auth’ga javobi |
| "Obuna soni notoʻgʻri" | `Subscription.DELETED` faollar uchun `1`, `0` emas | Hisoblash soʻrovi `DELETED = 1` boʻyicha filtrlanishini tasdiqlang |
| "Rol merosi gʻalati ishlaydi" | `auth.php` massiv tuzilmasi — kalitlar satr, int emas | Soʻngra foydalanuvchi `ROLE` qiymatining tur-coercion’i |

## Qatlamma-qatlam fikriy model

```mermaid
flowchart TB
    subgraph STATIC["Static (deploy to change)"]
        A1[protected/config/main.php<br/>modules + components]
        A2[protected/config/db.php<br/>env-driven DSN]
        A3[protected/config/auth.php<br/>role tree]
    end
    subgraph DYNAMIC["Dynamic (UI-editable)"]
        B1[d0_currency · CurrencyController]
        B2[d0_city · CityController]
        B3[d0_country · CountryController]
        B4[d0_classification · ClassificationController]
        B5[d0_user · UserController]
    end
    subgraph FLAGS["Per-user flags (admin-edited)"]
        C1[User.ACCESS_CASHBOX]
        C2[User.ROLE]
        C3[User.STATUS]
    end
    subgraph CONST["Code constants (deploy to change)"]
        D1[Payment::TYPE_* gates]
        D2[NotifyCron::TYPE_* + STATUS_*]
        D3[Subscription::DELETED_*]
    end
    subgraph RUNTIME["Runtime gates"]
        E1[HostController peak-hour 08-19]
        E2[Hardcoded Basic creds]
    end
    STATIC --> APP[Billing app]
    DYNAMIC --> APP
    FLAGS --> APP
    CONST --> APP
    RUNTIME --> APP
```

## Yana qarang

- [`sd-billing` modullari / setting](/docs/sd-billing) — modul darajasidagi tavsiflar va skrinshotlar
- [`sd-main` server sozlamalari](./sd-main-server-settings.md) — tenant tomonidagi ancha kattaroq sozlamalar qatlami
- [Xavfsizlik / RBAC](/docs/security/rbac) — har bir `setting` action’ni himoyalovchi amaliyot satrlari
- [Arxitektura / konfiguratsiya](/docs/project/configuration) — uchta loyiha boʻylab toʻliq fayllar boʻyicha konfiguratsiya tahlili
- [Litsenziya → tenant hayot davri](/docs/concepts/license-lifecycle) — `Subscription::DELETED_*` license-delete cron bilan qanday oʻzaro taʼsir qiladi
- [Sozlamalar katalogi indeksi](./index.md)
