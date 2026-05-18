---
sidebar_position: 2
title: api3 moduli
audience: [engineering, integrators, mobile]
summary: sd-manager mobil ilovasi uchun JSON-RPC endpoint. Bitta ManagerController, o'nta dispetcher qilingan metod, IP-allowlist ortidagi telefon asosidagi auth.
topics: [sd-cs, api3, manager-app, json-rpc, mobile]
---

# sd-cs `api3` moduli

`api3` — bu brend egasi menejerlari ishlatadigan `sdmanager` mobil
ilovasi uchun JSON-RPC backend, mamlakatdagi har dilerda sotuvlar,
qoldiqlar, omborlar va KPI ni tekshirish uchun. Unda aniq bitta
kontroller bor, bitta HTTP-chaqirilishi mumkin bo'lgan amal bilan;
qolgan hammasi JSON-RPC konvertning `method` maydoni orqali jarayon
ichida dispetcher qilinadi.

Modul IP-allowlist ortida — faqat sdmanager.salesdoc.uz proksilari
(hozir `37.143.15.206` va `178.218.201.191`) autentifikatsiya qila
oladi. So'rov bo'yicha auth — HQ `User` jadvaliga qarshi telefon raqami
bo'yicha, `ROLE_ADMIN` va `ROLE_MANAGER` rollariga cheklangan.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Egasining rol(lar)i |
|---|---|---|
| Telefon asosidagi login | Chaqiruvchining telefoni mavjud, faol va menejer roliga ega ekanligini tekshiradi; Yii sessiyaga loginlaydi | admin, manager |
| Kunlik xulosa | Tanlangan dilerlar uchun kunlik sotuvlar, qaytarishlar va maqsadlarni kuzatish | admin, manager |
| Sotuvlar drilldown | Davr va o'lchov bo'yicha sotuvlar (filial, agent, mijoz, mahsulot) | admin, manager |
| Ombor ko'rinishi | Tanlangan dilerlar bo'ylab agregatlangan qoldiqlar | admin, manager |
| Mijoz ma'lumotlari | Diler bazasidagi bir mijoz haqida tafsilot | admin, manager |
| CS pivot o'qishlari | `dataCS`, `saleReportCS`, `getProductsCS` oldindan qurilgan HQ pivotlarini (`cs_*`) o'qiydi, har diler bo'yicha sikllarsiz | admin, manager |
| CORS ochiq | `Access-Control-Allow-Origin: *`, mobil qobiq har qanday origin dan chaqirishi uchun | - |

## Papka

```
protected/modules/api3/
  controllers/
    ManagerController.php   (1 action, 10 dispatched RPC methods)
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Auth |
|---|---|---|---|
| `ManagerController` | Bitta JSON-RPC kirish nuqtasi. `JsonRPCController` ni (platformaning kichik dispetcheri) kengaytiradi. So'rovni tasdiqlaydi, IP-allowlist + telefonni tekshiradi, keyin nomlangan xususiy metodni chaqiradi | 1 | `cs_user` da telefon mosligi + IP-allowlist + `JsonRPCController::checkAuth` token |

## Yagona amal

| | |
|---|---|
| Marshrut | `POST /api3/manager` (`ManagerController` ning `actionIndex` i) |
| Content-Type | `application/json` |
| CORS | To'liq ochiq (`*`), `GET, POST, OPTIONS`, sarlavhalar `Content-Type, Authorization` |
| Tana | JSON-RPC 2.0 uslubida: `{"id": <n>, "method": "<name>", "params": { ... }}` |
| Dispatch | `actionIndex` -> validate -> `checkAuth(method)` -> `$this->{$method}($data)` |
| Xato konverti | `{code: <int>, message: <string>}` `JsonRPCController::fail()` orqali qaytariladi |

Agar `method` allowlist da (xususiy `methods()` metodida) bo'lmasa:

```json
{"code": -32601, "message": "Method not found"}
```

### Metodlar jadvali

| `method` | Maqsadi | Login talab qiladi | Eslatmalar |
|---|---|---|---|
| `authByPhone` | Telefon raqami orqali bootstrap login. `UserIdentity` ni o'rnatadi va so'rov davomida Yii sessiyaga loginlaydi | yo'q | Faqat allowlisted REMOTE_ADDR ga |
| `daily` | Tanlangan dilerlar va sana oralig'i uchun kunlik sotuvlar / qaytarishlar / reja | ha | Mavjud bo'lganda `dataCS` keshini ishlatadi |
| `sales` | Sotuvlar drilldown (davr + filial + agent + mijoz + mahsulot) | ha | Eng og'ir metod |
| `warehouse` | Tanlangan dilerlar bo'ylab qoldiqlar | ha | |
| `balance` | Debitorlar / kreditorlar yig'indilari | ha | |
| `clientInfo` | Bir mijoz tafsilot sahifasi | ha | |
| `dataCS` | Oldindan qurilgan sd-cs pivotlarini (`cs_*`) bevosita o'qiydi | ha | Har diler bo'yicha sikllardan qochadi |
| `saleReportCS` | `cs_*` pivot jadvallaridan olingan sotuvlar hisoboti | ha | |
| `getProductsCS` | `cs_*` dan katalog proyeksiyasi | ha | Mahsulotlar soni `productCount` (standart 60) dan ko'p bo'lsa kategoriya ko'rinishiga avtomatik yig'iladi |
| `checking` | Mobil ilova uchun health/diag metod | ha | |

### Auth oqimi

```mermaid
sequenceDiagram
  participant App as sdmanager app
  participant Proxy as sdmanager.salesdoc.uz
  participant CS as sd-cs /api3/manager
  participant DB as cs_user

  App->>Proxy: POST { method: "authByPhone", params: { phone } }
  Proxy->>CS: forward (REMOTE_ADDR = allowlisted proxy)
  CS->>CS: actionIndex - validData - checkAuth("authByPhone")
  CS->>CS: IP in [37.143.15.206, 178.218.201.191] ?
  CS->>DB: User.findByAttributes({phone})
  DB-->>CS: user row
  CS->>CS: user.active and role in [ADMIN, MANAGER]
  CS->>CS: UserIdentity.authenticate + Yii session login
  CS-->>App: { result: { ok: true, token: ... } }

  App->>CS: POST { method: "sales", params: { ... }, token }
  CS->>CS: parent.checkAuth - phone match - role check
  CS->>CS: dispatch sales()
  CS-->>App: { result: { ... } }
```

### Xato kodlari

| Kod | Ma'no |
|---|---|
| `-32601` | Metod topilmadi |
| `-40100` | Foydalanuvchi topilmadi (bu telefon bilan `cs_user` qatori yo'q) |
| `-40102` | Foydalanuvchi faol emas |
| `-40103` | Foydalanuvchida ADMIN/MANAGER roli yo'q |
| `-40104` | Masofaviy IP allowlist da emas (`<ip>: this server does not have access`) |

## Modullararo aloqalar

- **HQ `User` jadvali**: identifikatsiya — bu foydalanuvchining `phone`
  maydoni, uning login emas. Telefon — mobil ilova bazasi bilan ham
  join kaliti. [user moduli](./user.md) ga qarang.
- **`cs_*` pivotlari**: `dataCS`, `saleReportCS` va `getProductsCS` har
  diler bo'yicha siklni butunlay o'tkazib yuboradi va `pivot` moduli
  tomonidan tayyorlangan pivot jadvallaridan o'qiydi. Tezroq, lekin
  pivotning so'nggi qayta qurilishi qanchalik yangi bo'lsa, shuncha yangi.
- **`dealer` ulanishi**: `daily`, `sales`, `warehouse`, `balance`,
  `clientInfo` har diler bo'yicha kanonik siklni ishlatadi
  ([sd-cs - sd-main integratsiyasi](../sd-main-integration.md) ga qarang).
  Katta mamlakat o'rnatishlarida sekin bo'lishi mumkin.
- **`api/V2Controller`**: bog'liq, lekin alohida, boshqa mobil ilova uchun
  RPC uslubidagi endpoint. Ular kodni bo'lishmaydi. [api moduli](./api.md)
  ga qarang.

## Tuzoqlar

- **IP-allowlist hardkod qilingan.** Ikkita menejer-proksi IP `authByPhone()`
  ichida literal massiv sifatida yashaydi. Proksini ko'chirish kod
  o'zgarishini va deployni anglatadi.
- **`getProductsCS` o'lcham bo'yicha yig'iladi.** Natija `productCount`
  (standart 60) dan ko'p mahsulot bo'lsa, kontroller sukut bilan
  kategoriya darajasidagi agregatsiyaga o'tadi. Mobil ilova buni
  kutadi — chegarani muvofiqlashtirishsiz o'zgartirmang.
- **Dispetcher metod nomiga ishonadi.** `$this->{$method}($data)` `methods()`
  ga qarshi bitta `in_array` tekshiruvidan keyin dinamik dispatch orqali
  chaqiriladi. `methods()` da bo'lmagan yangi xususiy metodni qo'shish
  xavfsiz; mavjud xususiy metodni `methods()` ni yangilamasdan qayta
  nomlash — bu jim sinishdir.
- **Telefonning yagonaligi enforce qilinmagan** DB darajasida. Agar ikki
  `cs_user` qatori bir xil telefonga ega bo'lsa, `findByAttributes`
  birinchisini qaytaradi — bu so'rovni haqiqatda yuborgan operator
  bo'lmasligi mumkin.
- **CORS to'liq ochiq.** Har qanday origin bu endpointga POST qila oladi
  va yaroqli telefonlarni zondlay oladi. IP-allowlist — buni to'xtatuvchi
  yagona narsa.

## Shuningdek qarang

- [api moduli](./api.md) - V2Controller ga ega opa-singil modul (boshqa
  mobil mijoz, boshqa auth sxemasi)
- [user moduli](./user.md) - `authByPhone` so'rovini yuboradigan `cs_user`
  jadvali
- [sd-cs - sd-main integratsiyasi](../sd-main-integration.md) - og'ir
  RPC metodlari ishlatadigan diler aro o'qish naqshi
- [Xavfsizlik - auth va rollar](../../security/auth-and-roles.md)
