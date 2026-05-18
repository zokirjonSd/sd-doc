---
sidebar_position: 1
title: api moduli
audience: [engineering, integrators]
summary: sd-cs yuqori darajadagi brend egalariga, distribyutor-hamkorlarga, billingga va bitta Vue-app v2 mijoziga taqdim etadigan server-server endpointlari.
topics: [sd-cs, api, integration, isellmore, cislink, pradata, lianeks]
---

# sd-cs `api` moduli

`api` moduli — bu sd-cs ning chiquvchi integratsiyalar yuzasi. Ko'pchilik
kontrollerlar UI ko'rsatmaydi — ular diler bazalaridan o'qiydi (`dealer`
ulanishi orqali, [sd-cs - sd-main integratsiyasi](../sd-main-integration.md)
ga qarang), hamkorga xos formatda fayl yaratadi va uni yo HTTP orqali
taqdim etadi, yo hamkorga jo'natadi. Bir nechta kontroller — operator
utilitalari yoki billing va Vue mobil mijoz uchun yordamchi endpointlar.

O'n ikkita kontroller, jami taxminan 80 ta chaqirilishi mumkin bo'lgan
amal. Ularning hech biri oddiy sessiya/cookie autentifikatsiyasi ortida
emas — ular `checkIsGuest = false` va `checkAccess = false` qo'yadi va
tarmoq darajasidagi nazoratlarga (IP-allowlist, xususiy VPC, hamkor
tomonidagi hisob ma'lumotlari) hamda har kontroller bo'yicha token
mantig'iga (qo'llanilsa) tayanadi.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Chaqiruvchi |
|---|---|---|
| Hamkor data feedlari | Hamkorga xos sxemada TSV/CSV/text fayllar yaratish | Distribyutor integratorlari (Isellmore, Lianeks, Cislink, Pradata) |
| Ko'p versiyali Isellmore | Isellmore eksport quvurining to'rtta parallel versiyasi migratsiya xavfsizligi uchun yonma-yon yashaydi | Isellmore platformasi |
| Mobile v2 RPC | Vue mobil mijoz uchun HMAC tokenli JSON-RPC uslubidagi endpoint | sd-mobile / Vue ilova |
| Operator utilitalari | Bir martalik xizmat amallari (narx turi backfill, log tozalash, foto tuzatish) | HQ muhandis, ba'zan cron |
| Billing handshake | sd-billing ga country-sale server deskriptorini qaytaradi | sd-billing |
| Diler bo'yicha kirish audit | Bitta diler darajasidagi auth tayinlash hisobotini yaratadi | HQ admin UI orqali |
| Telegram hisobotlari | Rejalashtirilgan xulosalarni Telegram guruhga yuboradi | cron |

## Papka

```
protected/modules/api/
  controllers/
    AccessReportController.php       (1 action)
    BillingController.php            (1 action)
    CislinkController.php            (5 actions)
    IsellmoreController.php          (14 actions)
    Isellmore2Controller.php         (13 actions)
    Isellmore3Controller.php         (14 actions)
    Isellmore4Controller.php         (14 actions)
    LianeksstockController.php       (7 actions)
    OperatorController.php           (6 actions)
    PradataController.php            (4 actions)
    TelegramReportController.php     (2 actions)
    V2Controller.php                 (1 action; 5 dispatched methods)
  views/                             # only for Index/Status admin pages
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Chaqiruvchi / triger | Auth |
|---|---|---|---|---|
| `IsellmoreController` | Isellmore hamkori uchun asl eksport. Mijozlar, mahsulotlar, omborlar, qoldiq, sotuvlar, qaytarishlar, kvitansiyalarni `/uploads/isellmore/` ichida `*.txt` fayl sifatida yaratadi | 14 | Cron + Isellmore tomonidan pull | Yo'q (fayl tizimi ACL + tarmoq) |
| `Isellmore2Controller` | Ikkinchi Isellmore tenanti yoki sxemani generatsiya qilish uchun variant. Xuddi shu amallar to'plami minus `salesOrigin`, plyus `receiptVtorichka` | 13 | Shu | Yo'q |
| `Isellmore3Controller` | Uchinchi variant `generateCheck` ni qo'shadi (yaratilgan fayllar bo'yicha audit/validatsiya o'tishi) | 14 | Shu | Yo'q |
| `Isellmore4Controller` | To'rtinchi variant — hozir eng yangi tirik, v3 ning ko'zgusi | 14 | Shu | Yo'q |
| `LianeksstockController` | Lianeks hamkori uchun xuddi shu g'oya. Sotuvlar/qaytarishlar/kvitansiyalar/mijozlar/mahsulotlar/omborlar/qoldiq fayllarini chiqaradi | 7 | Cron + Lianeks pull | Yo'q |
| `CislinkController` | cislinkdts.com bilan distribyutor integratsiyasi. Fayllarni lokal yaratadi, keyin `actionUpload` ularni `dapi.cislinkdts.com` ga POST qiladi | 5 (`index`, `status`, `log`, `generate`, `upload`) | Cron + UI status sahifa | Hamkor API kaliti (configda) |
| `PradataController` | Pradata hamkor integratsiyasi. `generateReport` hisobot faylini yozadi; `upload` uni jo'natadi | 4 | Cron | Yo'q |
| `V2Controller` | Bitta `actionIndex` JSON-RPC uslubidagi `method` maydonini dispetcher qiladi: `login`, `getFilials`, `getAgent`, `getClient`, `getVisit`. `limit/page/total` orqali sahifalash | 1 + 5 | Vue mobil mijoz | HMAC-SHA256 token, 30 kunlik TTL, har so'rovga `userId` + `token` |
| `BillingController` | `actionStatus` `{status, url, code, type: "countrysale"}` ni qaytaradi, sd-billing HQ instansini ro'yxatga olishi uchun | 1 | sd-billing | Yashirin (`app=sdmanager` bayrog'i) |
| `OperatorController` | Bir martalik xizmat: `fixPrices` (`OldPriceType` backfill), `cleaner` (60/120 kundan eski `cs_dblog` ni tozalash), `fixPhotos`, `fixAppleIcon`, `user`, `getRaw($year)` | 6 | HQ muhandis; `cleaner` cron uchun mos | Yo'q (faqat admin tarmoq) |
| `AccessReportController` | Bitta diler darajasidagi auth dump: har filial bo'yicha `authassignment` + `authitem` ni join qiladi va audit uchun jadval chiqaradi. `dealer` ulanishi orqali o'qiydi | 1 | HQ admin UI orqali | Oddiy sessiya |
| `TelegramReportController` | `index` config UI ni render qiladi; `cron` kunlik sotuvlar xulosasini quradi va Telegram chatga post qiladi | 2 | Cron (`cron`), HQ admin (`index`) | `cron` uchun yo'q; `index` uchun sessiya |

### Isellmore amallar to'plami (kanonik)

Har bir `Isellmore*Controller` bir xil amallar yuzasini taqdim etadi
(yo'llar kontroller nomi bilan farq qiladi):

| Amal | Chiquvchi fayl | Tarkib |
|---|---|---|
| `actionCustomers` | `customers.txt` | Hamma filiallar bo'yicha har mijozga bitta TSV-ga o'xshash qator |
| `actionProducts` | `products.txt` | Katalog snapshot |
| `actionWarehouses` | `warehouses.txt` | Filial-ombor xaritasi |
| `actionStockbalance` | `stockbalance.txt` | Filial bo'yicha qoldiq |
| `actionSales` | `sales.txt` | So'nggi 5 kun to'langan/yetkazilgan buyurtmalar |
| `actionSalesOrigin` (faqat v1) | `salesOrigin.txt` | Qayta yozishdan oldingi sotuvlar feed |
| `actionReturn` | `return.txt` | Qaytarishlar |
| `actionReceipt` | `receipt.txt` | Kvitansiyalar |
| `actionReceiptVtorichka` | `receipt_vtorichka.txt` | Ikkilamchi sotuv kvitansiyalari |
| `actionChecksum` | `checksum.txt` | Fayl darajasidagi yaxlitlik checksum |
| `actionDocuments` | `documents.txt` | Hujjatlar indeksi |
| `actionUploadToISM` | - | Yaratilgan fayllarni Isellmore endpointga POST |
| `actionUpload2` | - | Yuklash yo'lining varianti |
| `actionGenerate` | - | Hamma generatorlarni tartib bilan ishga tushiruvchi bir martalik drayver |
| `actionGenerateCheck` (v3, v4) | - | Generatorlarni dry-run da qayta ishga tushiradi va so'nggi yaxshi chiqish bilan diff qiladi |

Ko'pchilik amallar bir xil shaklda: har modelda `setFilial($prefix)`,
so'rovni `dealer` ulanishi orqali yo'naltirish uchun, keyin TSV qatorini
qo'shish uchun `addLineToFile()`.

## Diqqatga sazovor jarayonlar

### Isellmore kunlik push

```mermaid
flowchart LR
  A([cron: 02:00]) --> B[actionGenerate]
  B --> C[customers.txt + products.txt + ...]
  C --> D{checksum ok?}
  D -- yes --> E[actionUploadToISM]
  D -- no --> F[alert HQ ops]
  E --> G([Isellmore inbox])

  classDef action   fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success  fill:#dcfce7,stroke:#166534,color:#000
  classDef reject   fill:#fee2e2,stroke:#991b1b,color:#000
  classDef external fill:#f3f4f6,stroke:#374151,color:#000
  classDef cron     fill:#ede9fe,stroke:#6d28d9,color:#000
  class A cron
  class B,C,E action
  class D action
  class F reject
  class G external
```

### V2 RPC auth handshake

1. Mijoz `{method: "login", auth: {login, password}}` ni `/api/v2` ga POST qiladi.
2. `V2Controller::login` HQ foydalanuvchini topadi, `hash` ni (bcrypt/argon)
   tekshiradi, keyin zaxira sifatida `dealer_password` (md5/legacy) ni.
3. Muvaffaqiyatda: `{userId: "d0_<id>", token: "<b64u(payload).b64u(sig)>"}`
   ni qaytaradi. Token — `header.payload` bo'yicha sir bilan HMAC-SHA256,
   30 kunlik TTL, KID `salesdoc-v2`.
4. Keyingi barcha so'rovlar `{auth: {userId, token}, method, params, ...}`
   uzatadi. `verifyToken()` HMAC ni qayta hisoblaydi va `hash_equals` bilan
   solishtiradi.

`needAuth()` — bu `login` dan tashqari har metod uchun darvoza.

## Modullararo aloqalar

- **`dealer` ulanishi**: har bir Isellmore/Lianeks/Cislink/Pradata amali
  `Filial::model()->findAll()` ni aylantiradi va har filial uchun dealer
  ulanishini qayta o'zgartiradi. [sd-cs - sd-main integratsiyasi](../sd-main-integration.md)
  ga qarang.
- **`cs_dblog`**: `OperatorController::cleaner` bu jadvalni tozalaydi; har
  bir baza aro o'qish uchun audit log yozuvchi shu yerda yashaydi.
- **`User` jadvali**: V2Controller cs HQ user jadvaliga qarshi
  autentifikatsiya qiladi, lekin mobil mijoz sd-main bilan bir id
  fazosini bo'lishishi uchun `d0_<id>` uslubidagi identifikator beradi.
- **sd-billing**: `BillingController::status` — bu billing servisi
  country-sale instansini provijinlashda uradigan handshake endpoint.

## Tuzoqlar

- **To'rtta parallel Isellmore kontrollerlari**: hamkor tenantlari
  migratsiya qilayotgan paytda atayin yonma-yon saqlanadi. Birini sxemaga
  patch qilganda — qaysi versiyaga har tenant bog'langanini boshqalarni
  o'zgartirishdan oldin so'rang.
- **Auth yo'q, by design**: ko'pchilik kontroller `checkIsGuest = false;
  checkAccess = false;` bilan ishlaydi. Himoya — reverse-proxy IP allowlist
  va endpointlar hamkor alohida kanal orqali oladigan fayl tizimi yo'llariga
  yozishi. Agar bularning birortasini firewallsiz ochiq xostga ochsangiz,
  har dilerning ma'lumoti oqib chiqadi.
- **`actionGenerate` og'ir**: u har subaktni har filial bo'ylab ketma-ket
  ishga tushiradi. 30 filialli o'rnatishda 5-10 daqiqa wall clock kuting.
  Oddiy timeoutga ega so'rov handleridan triger qilmang — CLI dan yoki
  uzun timeoutli cron ishchidan ishga tushiring.
- **`emulatePrepare = true`** har siklda dealer ulanishida talab qilinadi;
  yo'qligi eski MySQL versiyalaridagi filiallar uchun sokin nosozliklarni
  keltirib chiqaradi.
- **TelegramReport.cron** o'zini `times` va `days` massivlarini o'qib
  rejalashtiradi — bu konstantalardagi har qanday o'zgarish keyingi cron
  tickda kuchga kiradi, deploy kerak emas.
- **V2 token sir aylantirish**: `getSecret()` ni aylantirish hamma kutilayotgan
  mobil tokenni bekor qiladi. Majburiy qayta login oynasini rejalashtiring.

## Shuningdek qarang

- [sd-cs - sd-main integratsiyasi](../sd-main-integration.md)
- [sd-cs ko'p bazali ulanish](../multi-db.md)
- [Xavfsizlik - auth va rollar](../../security/auth-and-roles.md)
- [api3 moduli](./api3.md)
