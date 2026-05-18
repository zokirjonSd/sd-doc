---
sidebar_position: 6
title: Litsenziya va tenant hayot tsikli (sd-billingdan sd-mainga)
audience: ops, dev, support, partner-success
summary: Dilerning sd-billingdagi to'lovi litsenziya berishga, dilerning sd-main nusxasiga uzatishga, har bir sd-main so'rovida bajarilish vaqtida tekshirishga va obuna muddati o'tganda bloklashga qanday o'tadi.
topics: [licensing, sd-billing, sd-main, subscription, cron, lockdown, recovery]
---

## Maqsadi

Har bir SalesDoctor dileri o'zining sd-main tenantini ishga tushiradi. O'sha
tenantga kirish sd-billingda yashaydigan va dilerning to'lovi yoki obuna holati o'zgarganda
sd-mainga uzatiladigan **litsenziya** orqali boshqariladi.
Litsenziyaning amal qilish muddati bor; o'sha sana o'tganda (va hech qanday muddatni
uzaytirish oynasi yoki kredit chegarasi farqni qoplamasa), sd-main tenantni
faqat to'lov sahifalari to'plamiga bloklaydi va oddiy ilova trafigini rad etadi.

Ushbu oqim to'liq aylanishni hujjatlashtiradi:

1. To'lov sd-billingga keladi.
2. sd-billingdagi obuna yaratiladi, uzaytiriladi, almashtiriladi yoki bekor qilinadi.
3. sd-billing dilerning sd-mainiga kesh-invalidatsiya signalini yuboradi.
4. sd-main sd-billingdan yangi litsenziya JSONini oladi, uni
   `protected/license2/<date>.txt`ga yozadi va uni keyingi 24 soat uchun
   bajarilish vaqti darvozasi sifatida ishlatadi.
5. To'lov mavjud bo'lmaganda yoki obuna bekor qilinganda, xuddi shu aylanish
   ochish o'rniga bloklashga olib keladi.

Oqimda ham sinxron tezkor yo'l (sd-billingning interaktiv harakatlarida ishlatiladi,
ular javob qaytishidan oldin dilerning keshini tozalashi kerak), ham
asinxron navbat yo'li (fon obuna yozuvlarida ishlatiladi) bor.

## Ishtirok etgan loyihalar va modullar

| Loyiha / Modul | Bu oqimdagi roli | Asosiy fayl yo'li |
| --- | --- | --- |
| sd-billing / `operation` | Diler to'lovini yozadi, keyingi bosqichni boshlaydi | `protected/modules/operation/controllers/PaymentController.php` |
| sd-billing / `operation` | Obunalarni yaratadi, almashtiradi yoki o'chiradi | `protected/modules/operation/actions/subscription/SubscriptionCreateAction.php` |
| sd-billing / `operation` | Xuddi shunday — o'chirish va almashtirish yo'llari | `protected/modules/operation/actions/subscription/SubscriptionDeleteAction.php`, `SubscriptionExchangeAction.php` |
| sd-billing / `api` | sd-main chaqiriqlari uchun TOKEN bilan himoyalangan API yuzasi | `protected/modules/api/controllers/LicenseController.php` |
| sd-billing / model | Diler modeli, kesh-invalidatsiya so'rovini navbatga qo'yadi | `protected/models/Diler.php` (`deleteLicense`, `writeVisit`) |
| sd-billing / model | Kesh-invalidatsiya tomonidan ishlatiladigan asinxron outbox qatori | `protected/models/NotifyCron.php` (`TYPE_LICENSE_DELETE`) |
| sd-billing / cron | Outboxni daqiqada bir marta bo'shatadi | `protected/commands/NotifyCommand.php` (`sendLicenseDelete`) |
| sd-main / `api` | Kesh-invalidatsiya GETni qabul qiladi, bugungi litsenziya faylini o'chiradi | `protected/modules/api/controllers/BillingController.php` (`actionLicense`) |
| sd-main / runtime | So'rov vaqtida litsenziyani o'qiydi, agar mavjud bo'lmasa sd-billingdan yangi JSONni oladi | `protected/components/Distr.php` (`getLicense`, `checkAccess`, `deniedAccess`) |
| sd-main / fayl tizimi | Litsenziya JSONini kun uchun saqlaydi | `protected/license2/<YYYY-MM-DD>.txt` |
| sd-main / `dashboard` | Bloklanganda tenant yo'naltiriladigan "billing" sahifalari | `protected/modules/dashboard/controllers/SupervayzerController.php` |
| sd-main / `integration` | Ba'zi integratsiya endpointlari uchinchi tomon chaqiriqlariga ruxsat berishdan oldin litsenziyani oldindan tekshiradi | `protected/modules/integration/IntegrationModule.php` |

## Boshidan oxirigacha ketma-ketlik

```mermaid
sequenceDiagram
    autonumber
    participant Op as Diler / hamkor
    participant Pay as sd-billing PaymentController
    participant Sub as sd-billing Subscription harakatlari
    participant Dlr as sd-billing Diler modeli
    participant Q as sd-billing notify_cron jadvali
    participant Cron as sd-billing NotifyCommand cron
    participant Bill as sd-main BillingController
    participant FS as sd-main license2 papkasi
    participant Req as sd-main so'rov quvuri
    participant Distr as sd-main Distr::getLicense
    participant Lic as sd-billing LicenseController

    Op->>Pay: to'lovni ro'yxatga olish (cash, click, payme, paynet, 1c)
    Pay->>Dlr: BALANSni yangilash, Payment qatorini yozish
    Pay->>Dlr: $dealer->deleteLicense()
    Dlr->>Q: INSERT notify_cron type=license_delete<br/>text=https://dealer.salesdoc.io/api/billing/license

    Note over Pay,Sub: Xuddi shu chaqiriq yo'li:<br/>SubscriptionCreate, SubscriptionDelete,<br/>SubscriptionExchange, paket sotib olish.

    Cron->>Q: SELECT status=0
    Cron->>Bill: GET dealer.DOMAIN/api/billing/license
    Bill->>FS: unlink license2/*.txt
    Bill-->>Cron: 200 {"status": true, "files": [...]}
    Cron->>Q: UPDATE status=1 muvaffaqiyatda

    Op->>Req: diler agenti har qanday sd-main sahifani ochadi
    Req->>Distr: getLicense()
    Distr->>FS: file_exists license2/2026-05-18.txt?
    alt kesh topildi
        FS-->>Distr: keshlangan litsenziya JSONi
    else kesh topilmadi
        Distr->>Lic: POST billingDomain/dashboard/dashboard/license<br/>{host: tenant kodi}
        Lic-->>Distr: {active_to, free_to, balans, credit_limit, ...}
        Distr->>FS: license2/2026-05-18.txt yozish
    end
    Distr->>Distr: checkAccess(license)
    alt bloklangan
        Distr-->>Req: /dashboard/supervayzer/license ga yo'naltirish
    else aktiv
        Distr-->>Req: kontrollerga davom etish
    end
```

## Bosqichma-bosqich tavsif

### 1. To'lov keladi

To'lov sd-billingning har qanday qabul qilish kanali orqali kelishi mumkin:

- Hamkor tomonidan `PaymentController::actionCreate` orqali qo'lda kiritilgan naqd pul.
- `/api/click/...` dagi Click webhooki (Click integratsiyasi).
- `/api/payme/...` dagi Payme webhooki.
- `/api/paynet/...` dagi Paynet webhooki.
- `/api/api1c/...` orqali 1C / hisobchilik integratsiyasi.

Har bir kanal sd-billingdagi `Payment` qatoriga birlashadi va
dilerning joriy balansini (`Diler.BALANS`) yangilaydi. To'lov qarzni yopganda
yoki keyingi oyni oldindan to'laganda, kontroller foydalanuvchiga qaytishdan oldin
`$dealer->deleteLicense()` ni chaqiradi — bu "dilerning sd-mainidagi suratga
olish eskirgan, yangilashni yuboring" deydigan trigger. Metod nomi
chalg'ituvchi: u obunani o'chirmaydi, faqat dilerning nusxasidagi
keshlangan litsenziya faylini o'chiradi.

### 2. Obuna holati o'zgarishlari

Xom to'lovlar bilan parallel ravishda, obuna yozuvlari ham
`Diler::deleteLicense()` ni chaqiradi:

- Yangi oyga bog'langan obunalarni yaratgandan keyin `SubscriptionCreateAction`.
- Bekor qilgandan keyin `SubscriptionDeleteAction`.
- Diler-dan-dilerga almashtirishning ikkala uchida `SubscriptionExchangeAction`.
- Oy boshidagi tahrirlash oynasida miqdor yoki summa o'zgarganda
  `SubscriptionUpdateAction`.

Bu yozuv yo'llarining har biri xuddi shu `Diler::deleteLicense()` metodiga yetib boradi
va aniq bitta `notify_cron` qatorini navbatga qo'yadi.

### 3. Asinxron outbox

`Diler::deleteLicense()` HTTP chaqirig'ini ichki holatda **qilmaydi**. U
`NotifyCron::createLicenseDelete($url)` ni chaqiradi, bu yerda URL — dilerning
o'z domeni va undan keyin `/api/billing/license`. Bu qator
`d0_notify_cron` jadvalida `status = 0` va `type = 'license_delete'` bilan
cron uni olmaguncha turadi.

Bu ajratish muhim: kesh invalidatsiyasi eng yaxshi harakat bo'yicha amalga oshiriladi,
diler tomonidagi vaqtinchalik uzilishlardan omon qolishi kerak va operator
UI javobini bloklamasligi kerak. Murosalashish — yetkazib berish kechikishi
bir daqiqagacha (cron tikr intervali).

### 4. Sinxron tezkor yo'l

`LicenseController` ichidagi kichik API harakatlar to'plami javob qaytishdan **oldin**
dilerning keshini invalidatsiya qilishi kerak, chunki o'sha diler darhol
suratga olishni qayta o'qiydi. Bu harakatlar outboxni o'tkazib yuboradi va
o'rniga `deleteLicenseImmediately($diler)` ni chaqiradi, u xuddi shu
URLni ichki holatda curl qiladi (20 s ulash, 60 s timeout) va xatoliklarni
logga yutib, API javobiga ta'sir qilmaydi.

Sinxron yo'l `actionBuyPackages`, `actionChangePackage`,
`actionExchange` va `actionDeleteOne` uchun ishlaydi — sd-mainning o'zidan
kelib chiqadigan har bir yozuv.

### 5. Cron outboxni bo'shatadi

`php cron.php notify` daqiqada bir marta jadval bo'yicha ishlaydi (infra darajasida
sozlangan). `NotifyCommand::run` `status = 0` bilan har bir `notify_cron` qatorini
tanlaydi va `type` bo'yicha yuboradi. `license_delete` uchun,
yuboruvchi `sendLicenseDelete()` ni ishga tushiradi, u umumiy yordamchi
`sendUrlGetExpectingStatusOk` ga delegatsiya qiladi. Yordamchi:

- 20 s ulash / 60 s timeout bilan URLni curl qiladi.
- JSON javobini dekodlaydi.
- Faqat `decoded.status` rost bo'lganda muvaffaqiyat deb hisoblaydi.
- Muvaffaqiyatda qatorni `status = 1` ga o'tkazadi va `error_response` ni tozalaydi.
- Xatolikda `status = 0` ni qoldiradi va curl/HTTP xatolikni
  `error_response` ga yozadi, shunda keyingi cron tikri qayta urinadi.

Maksimal qayta urinish soni yo'q. Bir soat oflayn bo'lgan diler
qaytib kelganda navbatning bo'shatilishini qator tartibida ko'radi.

### 6. sd-main invalidatsiyani qabul qiladi

Dilerning sd-maini `/api/billing/license` ga
`BillingController::actionLicense` bilan javob beradi. Amalga oshirish ataylab
trivial: `protected/license2/*` dagi har bir faylni `glob` qilish, har birini `unlink` qilish
va `{"status": true, "files": [...]}` qaytarish. Endpointda auth yo'q —
taxmin dilerning hostnomi yetarlicha shaxsiy va ruxsatsiz chaqiriqning
yagona oqibati keyingi so'rovda majburiy kesh yangilanishidir. Endpoint
diagnostika maqsadlarida chaqiruvchi IP sd-billing asosiysi (`185.22.234.226`) ga
teng bo'lganda to'liq `$_SERVER` massivini ham qaytaradi.

### 7. Har bir sd-main so'rovida ish vaqtida litsenziya tekshiruvi

`Distr::getLicense()` so'rov quvuridan (ServerSettings qatlami va dashboard
maketlari orqali) chaqiriladi. Mantiq:

- Bugungi fayl nomi — `protected/license2/<YYYY-MM-DD>.txt`.
- Agar fayl mavjud bo'lsa va uning `cached` bayrog'i `true` bo'lsa, uni to'g'ridan-to'g'ri ishlating
  (fayl — kesh).
- Agar fayl mavjud bo'lmasa, dilerning hostini tana sifatida
  `<billingDomain>/dashboard/dashboard/license` ga POST qiling, javobni
  `active_to`, `free_to`, `balans`, `credit_limit`, `credit_date`,
  `tariff_name` va `subcription` (yukning qolgan qismi) bilan tekis tuzilishga
  tahlil qiling, `cached = true` ni o'rnating va uni kunlik faylga yozing.
- Papkani kichik saqlash uchun kechagi fayl o'chiriladi.

`Distr::checkAccess($license)` — bu to'g'ri darvoza. U uch holatda
kirishni rad etadi:

1. `license.status === false` — yuqori oqim chaqirig'i dilerni rad etdi.
2. `left_days < 0` va bekor qiluvchi `free_to` oynasi yo'q — obuna
   muddati o'tdi va muddatni uzaytirish davri yo'q.
3. `balans + (credit_date ichida bo'lsa credit_limit) < 0` — diler
   qarzdor.

Bu triggerlardan biri ishga tushganda, so'rov
`/dashboard/supervayzer/license` ga (yoki bloklash davrida diler hali ham hisobini
to'lashi uchun ochiq qoladigan tanlangan URLlar uchun `/dashboard/billing` ga) yo'naltiriladi.
Aks holda boshqaruv haqiqiy kontrollerga qaytadi.

### 8. Muddatni uzaytirish semantikasi

Belgilangan muddatni uzaytirish davri yo'q. Buning o'rniga ikkita bekor qilish bor:

- **`free_to`** — litsenziya yukidagi sana satri. Agar bugun shu sana yoki
  undan oldin bo'lsa, `left_days` ga qaramay kirish beriladi. Bu
  sinov hisoblari va yaxshi niyat uzaytirishlari uchun ishlatiladi.
- **`credit_limit` + `credit_date`** — sd-billing belgilangan sanagacha
  yumshoq kredit chegarasini uzaytirishi mumkin.
  `balans + credit_limit >= 0` va bugun `credit_date` ga yoki undan oldin bo'lganda,
  diler obunasi texnik jihatdan muddati o'tgan bo'lsa ham kirishni saqlaydi.

Ikkala tugma sd-billingdagi dilerning yozuvida
(`Diler.CREDIT_LIMIT`, `Diler.CREDIT_DATE`) sozlanadi va keyingi yangilanishda
litsenziya yuki orqali tarqatiladi.

### 9. Bloklashni bekor qilish

sd-billing balansni nolga qaytaruvchi (yoki obunani tiklovchi) to'lovni
qabul qilganda, xuddi shu zanjir teskari ishlaydi:

- `PaymentController` `Payment` qatorini yozadi va `BALANS` ni yangilaydi.
- `Diler::deleteLicense()` kesh invalidatsiyasini navbatga qo'yadi.
- Bir cron tikr ichida, sd-mainning kunlik litsenziya fayli o'chiriladi.
- Keyingi sd-main sahifa yuklanishi litsenziyani qayta oladi, ijobiy
  balansni ko'radi va billing sahifalariga yo'naltirishni to'xtatadi.

Shuning uchun diler odatda to'lovdan keyin 60–90 soniya ichida ochiladi.

## Holat o'zgarishlari

| Trigger | sd-billing tomoni | sd-main tomoni | Dilerga ko'rinadigan natija |
| --- | --- | --- | --- |
| Webhook orqali to'lov yaratildi | yangi `Payment` qatori, `BALANS` yangilandi, `notify_cron(license_delete)` navbatga qo'yildi | o'zgarmagan | hali yo'q |
| Cron navbatni bo'shatadi | `notify_cron.status` 0 dan 1 ga | bugungi `license2/*.txt` fayllari o'chirildi | hali yo'q |
| Keyingi sd-main sahifa yuklanishi | yo'q | `Distr::getLicense` sd-billingga POST qiladi, yangi fayl yozadi | obuna haqiqiy bo'lsa to'liq kirish |
| `actionBuyPackages` (sd-main boshlangan) | yangi `Subscription` qatorlari, yangi `Payment(TYPE=10)`, sinxron invalidatsiya | bugungi litsenziya fayli ichki holatda o'chirildi | yangilangan obunani darhol ko'radi |
| `actionDeleteOne` 1-5 kunlari | `Subscription.DELETED=1` plyus to'lov tuzatishi, sinxron invalidatsiya | bugungi litsenziya fayli ichki holatda o'chirildi | keyingi yangilanishda joy soni kamayadi |
| `SubscriptionDeleteAction` | `Subscription.DELETED=1` plyus to'lovni teskari aylantirish, asinxron invalidatsiya | bugungi litsenziya fayli keyingi cron tikrida o'chiriladi | boshqa obunalar bo'lmasa bir tikr ichida bloklash |
| Cron HTTP chaqiriq muvaffaqiyatsiz | qator `status=0` da qoladi, `error_response` to'ldirildi, keyingi tikr qayta urinadi | o'zgarmagan | cron muvaffaqiyatga erishmaguncha hech narsa |
| sd-main kesh topildi (bugungi fayl mavjud) | yo'q | yo'q, fayl diskdan xizmat qiladi | oddiy kirish |
| sd-main kesh topilmadi | sd-billing `/dashboard/dashboard/license` ga POST | yangi kunlik fayl yozildi | oddiy kirish |
| Yarim tundagi kesh almashinuvi | yo'q | kechagi fayl o'chirildi, bugungi olindi | bir martalik kesh topilmasligi |

## Muvaffaqiyatsizlik rejimlari va tiklash

**Cron ishlamayapti.** "Men to'ladim va hech narsa o'zgarmadi" ariza uchun
eng keng tarqalgan sabab. `notify_cron` jadvali `status=0` qatorlari bilan to'ladi.
Tiklash: cron xostni tekshiring (`/etc/cron.d/`, `crontab -l` yoki
systemd timer), cron stdoutni kuzating. `php cron.php notify` ni bir marta
qayta ishga tushirish backlogni bo'shatadi.

**Diler domeni yetib bo'lmaydi.** Har bir qatorning `error_response` ida curl xatosi
va HTTP kodi bor. Tiklash: dilerning xostida DNS / SSLni tuzating,
keyingi cron tikriga qayta urinishga ruxsat bering. Agar diler doimo
domenlarni o'zgartirsa, kelajakdagi navbatlar yangi URLni ishlatishi uchun
`Diler.DOMAIN` ni yangilang — mavjud yopishib qolgan qatorlarni qo'lda qayta urinish
(matn ustunini tahrirlash) yoki ularni tashlash uchun `status=2` deb belgilash mumkin.

**Kesh invalidatsiyasi muvaffaqiyatli bo'ldi, ammo sd-main hali ham bloklangan.** Ikki
holat:
- Bugungi litsenziya fayli o'chirildi, ammo keyingi so'rov sd-billing
  yetib bo'lmas paytida tushdi. `Distr::getLicense` bo'sh javobdan
  `status=false` ni qaytaradi va `checkAccess` billingga yo'naltiradi.
  Tiklash: sd-billing ulanishini tiklang, keyingi so'rov
  qayta oladi.
- Obuna haqiqatan muddati o'tgan yoki bekor qilingan. Tiklash: sd-billingda
  obunani to'lang yoki qayta yarating, bu butun zanjirni qayta ishga tushiradi.

**Qo'lda qayta uzatish.** Operatorlar GETni qo'lda yuborish orqali xuddi shu
oqimni majburlashi mumkin: `curl https://dealer.example/api/billing/license`. Bu
cron amalga oshiradigan xuddi shu chaqiriq va yopishib qolgan navbat qatori uchun
qo'llab-quvvatlanadigan tiklash. GETdan keyin operator har qanday sd-main sahifani
yuklash orqali ochilishni tekshirishi mumkin — so'rov kunlik litsenziya faylini
yangilashni boshlaydi.

**Noto'g'ri tenant ochildi.** Ikki `Diler` qatori bir xil `DOMAIN` ni baham ko'rgani uchun
noto'g'ri yo'naltirilgan. Tiklash: `Diler` jadvalini deduplikatsiya qiling,
asosiy qatorni yangilang va invalidatsiyani qayta yuboring. Diagnostik
barmoq izi `BillingController::actionLicense` da (`185.22.234.226` dan chaqirilganda
qaytariladigan `server` bloki) qaysi tenant javob berganini tasdiqlashga
yordam beradi.

**Litsenziya JSONi tashqi jarayon tomonidan diskdan o'chirildi.** Zararsiz — 
keyingi so'rov uni sd-billingdan qayta quradi. Tizim shu atrofida loyihalashtirilgan,
chunki kesh invalidatsiyasi O'CHIRISHNING o'zi.

**`free_to` xatosi.** Noto'g'ri formatlangan `free_to` sanasi sinov dilerini
erta bloklashi yoki yopilgan hisobni aktiv saqlashi mumkin. Tiklash: sd-billingdagi
`Diler` qatoridagi sanani tuzating, keshni invalidatsiya qiling. Keyingi
yangilanish to'g'rilangan qiymatni qabul qiladi.

**License2 papkasi ruxsatlari.** `protected/license2/` ga yoza olmaydigan veb-server
har bir so'rovda JSONni qayta oladi, bu ham sd-billingni spamlaydi, ham har bir sahifani
sekinlashtiradi. Tiklash: papka PHP foydalanuvchisiga tegishli va yoziladigan
ekanligiga ishonch hosil qiling.

**Sodir bo'lmasligi kerak bo'lgan hamkor tomonidan bekor qilish.** Agar
SubscriptionDelete xato bilan o'tgan bo'lsa, obunani `SubscriptionCreateAction`
(yoki operator UI) orqali qayta yarating. Almashtirish
invalidatsiyani qayta navbatga qo'yadi va diler keyingi cron tikrida
ochiladi. Audit logi cancel-then-recreate ni saqlaydi, shunda moliya
solishtirishi mumkin.

## Shuningdek qarang

- [Litsenziya push API (sd-billing)](/docs/sd-billing/workflows/license-push) — 
  `LicenseController` uchun to'liq kontroller-bo'yicha-kontroller ma'lumotnomasi,
  jumladan 15 ta harakat, TOKEN auth va sinxron tezkor yo'l yordamchisi.
- [Operatsiya: to'lov](/docs/sd-billing/workflows/operation-payment) — to'lovlar
  qanday yoziladi va har bir kanal xuddi shu navbatga qanday birlashadi.
- [Operatsiya: obuna](/docs/sd-billing/workflows/operation-subscription) — 
  obuna yaratish / o'chirish / almashtirish / yangilash harakatlari va erta
  tahrirlash oynasi.
- [Operation modulining umumiy ko'rinishi](/docs/sd-billing/modules/operation) — 
  to'lov va obuna holat mashinalariga ega bo'lgan modul.
- [Bildirishnoma moduli](/docs/sd-billing/modules/notification) — 
  bu oqim asoslangan outbox va cron.
- [Loyihalararo integratsiya](/docs/architecture/cross-project-integration) — 
  qaysi loyihalar qaysi loyihalarga qo'ng'iroq qilishining kengroq surati.
- [Ekotizim umumiy ko'rinishi](/docs/ecosystem) — sd-main, sd-billing va sd-cs
  ning yuqori darajadagi xaritasi.
