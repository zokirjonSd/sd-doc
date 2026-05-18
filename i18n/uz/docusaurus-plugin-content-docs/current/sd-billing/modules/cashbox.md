---
sidebar_position: 9
title: "cashbox · Diler tomonidagi kassalar"
audience: Backend muhandislari, moliya operatorlari
summary: 6 kontroller, 27 amal. Diler tomonidagi kassa defteri — manba bo'yicha kirim/chiqimni (naqd, naqd bo'lmagan, litsenziya, distribute, xizmat) kuzatadi, iste'molni tiplangan oqimlar bo'yicha marshrutlaydi, har bir qatorni foydalanuvchiga tegishli kassaga bog'laydi.
topics: [sd-billing, cashbox, ledger, consumption, transfer, flow-type, coming-type]
---

# `cashbox` moduli

`sd-billing/protected/modules/cashbox/` — bu **diler tomonidagi kassa
defteri**. Bu sd-billing ichidagi joy bo'lib, alohida pul harakatlari
tiplangan, foydalanuvchi tomonidan egalik qilinadi va asosiy
`d0_payment` defteri va `d0_diler.BALANS` qayta hisoblanishi bilan
solishtirilgan.

Bu sd-main'ning `cashbox` moduli **emas** — sd-main kassasi har bir
ijarachi bo'yicha va dilerning mijozlardan o'z dalada naqd yig'ishini
kuzatadi. Bu sd-billing kassasi qarama-qarshi yo'nalishni kuzatadi:
diler SalesDoctor'ga litsenziya uchun to'laganida ularning to'lovi
qaysi SalesDoctor kassasiga tushganini.

## Beshta tiplangan oqim

`d0_consumption` (bu modul egalik qiluvchi markaziy defter jadvali)
dagi har bir qator pastoqim iste'molchilari qatorni qanday ko'rib
chiqishini belgilaydigan oqim tegini olib yuradi:

| Oqim tegi | Bu nimani anglatadi | Kim o'rnatadi |
|---|---|---|
| `cash` | Kassada qabul qilingan jismoniy naqd to'lov | `ConsumptionController` orqali qo'lda kiritish |
| `cashless` | Bank o'tkazmasi / karta to'lovi | Qo'lda kiritish — odatda ko'chirmadan paketli |
| `license` | Faol obuna balansni iste'mol qilganda avto-yaratilgan qator | `SettlementCommand` ([Cron va hisob-kitob](../cron-and-settlement.md) ga qarang) |
| `distribute` | Distribyutor to'lov qatori — SalesDoctor sherik / distribyutorga ulushini to'laganida | `dashboard` dagi `DistrPaymentController` |
| `service` | Xizmat to'lov qatori — sozlash / o'qitish / migratsiya ishi uchun qo'lda hisob | Qo'lda kiritish |

Oqim tegi ham real-vs-offline bo'linishini ta'minlaydi: `cash` va
`cashless` *haqiqiy* pul oqimlari; `license`, `distribute` va
`service` allaqachon olingan pulning *ichki* qayta taqsimlanishi.
Real-vs-offline moliya uchun muhim, chunki faqat haqiqiy qatorlar
bank ko'chirmasi bilan solishtiriladi.

## Kontroller katalogi

Jami 6 ta kontroller, 27 ta amal:

| Kontroller | Maqsadi | # amal |
|---|---|---:|
| `TransferController` | Kassalar o'rtasida pul o'tkazmalari — index + add + o'tkazma qatorlarida CRUD. | 6 |
| `CashboxController` | Kassa master jadvali — kassalarning o'zi. Ajax formalar orqali CRUD. | 5 |
| `ComingTypeController` | Kirim turlari lug'ati — kirim qatorlari nima hisoblanishini sub-klassifikatsiya qiladi. | 5 |
| `ConsumptionController` | Markaziy defter — har bir kirim / chiqim qatori. Eng katta ma'lumotlar feedi. | 5 |
| `FlowTypeController` | Chiqim turlari lug'ati — iste'mol qatorlari nima hisoblanishini sub-klassifikatsiya qiladi. | 5 |
| `CashDeskController` | Faqat o'qish uchun kassa paneli ko'rinishi. | 1 |

Manba: `protected/modules/cashbox/controllers/*Controller.php`.
Amallar yig'indisi `grep -c "public function action"` dan.

Bu moduldagi barcha yozish amallari faqat admin uchun — `accessRules`
har bir kontrollerni `roles => array(3)` (admin) ga cheklaydi.

## To'lov qanday kassaga oqadi

```mermaid
sequenceDiagram
  autonumber
  participant U as Operator
  participant P as PaymentController (operation)
  participant CB as Cashbox modeli
  participant CON as Consumption defteri
  participant D as Diler.BALANS

  U->>P: POST createOrUpdate (amount, cashbox_id, ...)
  P->>CB: Tekshirish USER_ID = joriy foydalanuvchi (agar ACCESS_CASHBOX = 1 bo'lmasa)
  P->>P: Tranzaksiyani ochish
  P->>P: Payment::save() → afterSave
  Note over P,D: Payment.afterSave Diler::changeBalans() ni chaqiradi
  P->>D: BALANS += AMOUNT + DISCOUNT
  P->>D: LogBalans qatori yozildi
  P->>D: updateBalance() SUM qayta hisoblash
  P->>CON: Defter qatori cashbox_id ostida paydo bo'ladi
  P-->>U: {"success": true}
  Note over CON: ConsumptionController.actionIndex<br/>bu qatorni kassa ko'rinishida o'qiydi
```

Cashbox modeli o'zi `USER_ID` ga tegishli. `ACCESS_CASHBOX = 1` ga
ega foydalanuvchi bu egalik tekshiruvini chetlab o'tadi va barcha
kassalarda harakat qiladi. To'lov tomonidagi to'liq zanjir uchun
[`operation.payment` workflow](../workflows/operation-payment.md) ga
qarang.

## Top 3 kontroller tafsilotda

### `ConsumptionController` (5 amal)

Markaziy defter ko'rinishi. `d0_payment` oqimidan tashqarida yashaydigan
har bir kirim / chiqim qatori bu yerda paydo bo'ladi. Ikki qator turi
jadvalni baham ko'radi:

- `CONSUM_TYPE = Consumption::TYPE_INCOME` — kirim klassifikatsiyasi
  uchun `ComingType` ni birlashtiradi.
- `CONSUM_TYPE = Consumption::TYPE_OUTCOME` — chiqim klassifikatsiyasi
  uchun `FlowType` ni birlashtiradi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Defter ko'rinishini render qiladi — filtr formasi + guruhlangan jamilar (ComingType bo'yicha kirim, FlowType bo'yicha chiqim). |
| `actionReturnAjaxForm` | Yaratish / tahrirlash modal partial ni render qiladi. |
| `actionCreateAjax` | Yangi defter qatorini kiritadi. |
| `actionUpdateAjax` | Mavjud qatorni tahrirlash. |
| `actionDelete` | Qatorni yumshoq o'chirish. |

Index filtri `currency_id`, `cashbox[]`, `consum[]` (FlowType),
`flow_types[]` (ConsumType), `payment_types[]` (to'lov klassifikatsiyasi)
va `users[]` ni qabul qiladi. Sahifa shuningdek tip bo'yicha jamilarni
server tomonida hisoblaydi va ularni ko'rinishga `$details` sifatida
o'tkazadi.

### `TransferController` (6 amal)

Ikki kassa o'rtasida pulni ko'chiradi. O'tkazma ikki tomonlama — u
manba kassada chiqim qatorini va maqsad kassada kirim qatorini atomik
ravishda yozadi.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Mavjud o'tkazma qatorlarini ro'yxatlash. |
| `actionAdd` | Forma asosida yaratish oqimi (ko'p bosqichli). |
| `actionReturnAjaxForm` | Modal-forma partial. |
| `actionCreateAjax` | Yangi o'tkazma juftini saqlash. |
| `actionUpdateAjax` | Mavjud o'tkazmani tahrirlash. |
| `actionDelete` | O'tkazmani teskari qaytarish — ikkala oyoqni yumshoq o'chiradi. |

Ikki oyoqli atomik yozish `Transfer::save()` ichida sodir bo'ladi.
Agar oyoqlardan biri muvaffaqiyatsiz bo'lsa, tranzaksiya orqaga
qaytariladi.

### `CashboxController` (5 amal)

Kassa master jadvali — kassalarning o'zida CRUD. Har bir `Cashbox`
qatori quyidagilarni olib yuradi:

- `CODE` — qisqa yorliq.
- `NAME` — odamga tushunarli nom.
- `USER_ID` — bu kassaga egalik qiluvchi operator. To'lov kontrollerining
  egalik tekshiruvi tomonidan ishlatiladi.
- `CURRENCY_ID` — kassaning mahalliy valyutasi. Bu kassaga
  marshrutlanadigan to'lovlar diler valyutasiga mos kelishi kerak.

| Amal | Maqsadi |
|---|---|
| `actionIndex` | Kassa ro'yxatini render qilish. |
| `actionReturnAjaxForm` | Modal-forma partial. |
| `actionCreateAjax` | Yangi kassa yaratish — `CODE` bo'yicha noyobligi tekshiriladi. |
| `actionUpdateAjax` | Mavjud kassani tahrirlash. |
| `actionDelete` | Kassani yumshoq o'chirish — faqat unga ochiq `Consumption` qatorlari murojaat qilmasa ruxsat etiladi. |

## Boshqa modullar bilan aloqa nuqtalari

### O'qishlar

| Kontroller | O'qiladigan jadvallar |
|---|---|
| `ConsumptionController` | `d0_consumption`, `d0_cashbox`, `d0_flow_type`, `d0_coming_type`, `d0_currency`, `d0_user` |
| `TransferController` | `d0_consumption` (ikkala oyoq), `d0_cashbox`, `d0_currency` |
| `CashboxController` | `d0_cashbox`, `d0_user`, `d0_currency` |
| `ComingTypeController` | `d0_coming_type` |
| `FlowTypeController` | `d0_flow_type` |
| `CashDeskController` | `d0_cashbox`, `d0_consumption` (faqat o'qish uchun yig'ma) |

### Yozishlar

Har bir yozish `d0_consumption` ga to'g'ridan-to'g'ri yoki
`AjaxCrudBehavior` (model sinfiga delegatsiya qiluvchi) orqali tegadi.
O'tkazmalar ikkita qator yozadi; qolgan hammasi bittani.

### Boshqa joydagi aloqa nuqtalari

- `operation/PaymentController` — asosiy yuqori oqim ishlab chiqaruvchisi.
  Har bir to'lov qatori `cashbox_id` ni o'zida olib yuradi va shu
  tariqa bu modul ko'rsatadigan kassa jamilariga hissa qo'shadi.
- `Cashbox.USER_ID` `operation/PaymentController` tomonidan har bir
  qator uchun tahrir / o'chirish darvozasi sifatida tekshiriladi.
  Aniq qoidalar uchun [`operation.payment` workflow](../workflows/operation-payment.md) ga qarang.
- `User.ACCESS_CASHBOX = 1` ham bu modulda ham `operation/Payment` da
  har bir kassa egalik tekshiruvini chetlab o'tadi. Bu rol emas — bu
  `d0_user` dagi ustun darajasidagi bayroq.

## Tuzoqlar

- **Bu yerdagi Cashbox sd-main dagi Cashbox emas.** sd-main da o'z
  `Cashbox` modeli bor, u dilerlarning oxirgi mijozlardan o'z dalada
  naqd yig'ishini kuzatadi. Ikkalasi bog'liq emas — bir xil model nomi,
  turli ma'lumotlar bazalarida turli jadvallar. So'rovlar / migratsiyalar
  ko'chiriladi deb taxmin qilmang.
- **Barcha kontrollerlar faqat admin uchun.** Bu moduldagi har bir
  kontrollerda `accessRules` `roles => array(3)` (admin) ni qattiq
  kodlaydi. Admin bo'lmagan foydalanuvchilar `/cashbox/*` ostidagi
  hech qanday URLga yeta olmaydi, hatto ular kassaga egalik qilsalar
  ham. Operatorlar kassa jamilarini faqat `operation/payment` index
  sahifasi orqali bilvosita ko'radi.
- **`USER_ID` egaligi kassa bo'yicha, qator bo'yicha emas.** Iste'mol
  qatori egalikni u joylashgan kassadan oladi, uni yaratgan
  foydalanuvchidan emas. `Cashbox.USER_ID` ni qayta tayinlash retroaktiv
  ravishda har bir tarixiy qatorning egaligini siljitadi.
- **O'tkazmalar ikki qatorli, bitta tranzaksiya.** Muvaffaqiyatsiz
  o'tkazmani qayta ishga tushirish xuddi shu kontroller oqimidan o'tishi
  kerak, xom SQL dan emas — aks holda ikki oyoqli invariant buziladi.
- **`consum_type` yo'qligi qator yo'qligi bilan bir xil.** Index sahifa
  `consum_type` (kirim/chiqim) bo'yicha filtrlaydi. Bu ustun yo'q qator
  (legacy migratsiya ma'lumotlari) na kirim na chiqim jamilari ostida
  render qilinmaydi, lekin kassa balansiga ta'sir qiladi — jim ravishda.
  Importlarda har doim `CONSUM_TYPE` ni to'ldiring.
- **`license`, `distribute`, `service` qatorlari avto-yaratiladi.**
  `license` qatorini tahrirlash orqali "tuzatishga" urinmang — cron uni
  keyingi taklarda qayta yozadi. Hisob-kitob xatosini tuzatish uchun
  yuqori oqimdagi obuna yoki distribyutorni tahrirlang.
- **`d0_cashbox.CODE` birlashtirish kaliti, ID emas.** Ba'zi legacy
  hisobotlar `ID` o'rniga `CODE` (qisqa yorliq) bo'yicha birlashtiradi.
  Qatorlar mavjud bo'lganidan keyin kassaning `CODE` ini qayta nomlash
  tashqi kalit muvaffaqiyatsizligisiz bu hisobotlarni etim qiladi.

## Shuningdek qarang

- [`operation.payment` workflow](../workflows/operation-payment.md) —
  bu yerda defter qatorlarini ishlab chiqaradigan yuqori oqim to'lov zanjiri.
- [Cron & settlement](../cron-and-settlement.md) — `SettlementCommand`
  `license` va `distribute` qatorlari ishlab chiqaruvchisi.
- [Balance & money math](../balance-and-money-math.md) — `Diler.BALANS`
  va `d0_consumption` jamilari qanday sinxronda qoladi.
- [Domain model](../domain-model.md) — `Cashbox`, `Consumption`,
  `Transfer`, `FlowType`, `ComingType` sxemalari.
- Manba: `protected/modules/cashbox/controllers/`.
