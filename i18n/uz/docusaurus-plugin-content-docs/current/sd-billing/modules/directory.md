---
sidebar_position: 3
title: directory moduli
audience: [engineering, integrations, partner-api]
summary: sd-billing'ning ma'lumotnoma ma'lumotlari uchun faqat o'qish uchun JSON qidiruv endpointlari. Bitta amal asosidagi marshrutga ega ApiController orqali dilerlar, distribyutorlar, valyutalar, davlatlar, shaharlar, paketlar, foydalanuvchilar va davlat-sotuvlari jadvallarini ochib beradi.
topics: [sd-billing, directory, api, lookups, reference-data]
---

# sd-billing `directory` moduli

`directory` moduli — sd-billing'ning ma'lumotnoma ma'lumotlari uchun ommaviy o'qish tomoni. Sakkizta qidiruv endpointi har bir marshrutni alohida amal sinfiga delegatsiya qilish uchun Yii'ning `actions()` xaritasini ishlatadigan bitta `ApiController` ortida joylashgan. Har bir amal chaqiruvchini autentifikatsiya qiladi, so'ralgan maydonlarni ruxsat-ro'yxatga qarshi tekshiradi, asosiy jadvalga `SELECT` quradi va JSON qaytaradi.

Bu modul — sherik tizimlar sd-billing'ning master ma'lumotlarini o'z xotiralariga oynaga olish uchun ishlatadigan kontrakt sirti — valyuta ro'yxatlari, davlat ro'yxatlari, tarif paketlari, diler ro'yxatlari. Shakl barcha endpointlarda izchil: chaqiruvchi `fields` massivini uzatadi, amal bu ro'yxatni `getFields()` ruxsat-ro'yxatiga qarshi filtrlaydi va faqat ruxsat berilgan ustunlar javobga kiradi.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Egasi bo'lgan rol(lar) |
|---|---|---|
| Diler qidiruvi | `d0_diler` ro'yxatini qaytaradi — id, name, domain, balance, country, city, currency, status, mas'ul foydalanuvchi | api (ROLE 6), admin |
| Distribyutor qidiruvi | Sherik hisoboti uchun `d0_distributor` qatorlarini qaytaradi | api, admin |
| Valyuta / davlat / shahar qidiruvlari | Asosiy geografik va pul ma'lumotnoma ma'lumotlari | api, admin |
| Paket qidiruvi | Litsenziya sotib olish ekranini render qilish uchun SD-app tomonidan ishlatiladigan tarif paketlar katalogi (`d0_package`) | api, admin |
| Foydalanuvchi qidiruvi | sd-billing operator/menejer katalogi (API va sherik akkauntlari bundan mustasno) | api, admin |
| Davlat-sotuvlar qidiruvi | Sherik panellari uchun davlat bo'yicha sotuvlar yig'masi | api, admin |
| Maydon ruxsat-ro'yxati | Har bir endpoint o'z `getFields()` ruxsat-ro'yxatini e'lon qiladi; noma'lum maydonlar SQL qurilishidan oldin olib tashlanadi | n/a |

## Katalog

```
protected/modules/directory/
  DirectoryModule.php
  controllers/
    ApiController.php           (1 nozik kontroller; actions() 8 amal sinfiga xaritalaydi)
  actions/
    CityAction.php
    CountryAction.php
    CountrysaleAction.php
    CurrencyAction.php
    DealerAction.php
    DistributorAction.php
    PackageAction.php
    UserAction.php
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Avtorizatsiya |
|---|---|---|---|
| `ApiController` | Sakkizta qidiruv endpointi uchun yagona dispetcher | `get-dealers`, `get-distributors`, `get-currencies`, `get-countries`, `get-cities`, `get-packages`, `get-users`, `get-countrysales` | Har bir amal o'zining `run()` da `$this->authenticate()` ni chaqiradi — asosiy `ApiAction` sinfi avtorizatsiya tekshiruvini amalga oshiradi (token asosida, sherik-kalit yoki operator sessiyasi) |

### `actions()` xaritasi

`ApiController` da inline amal usullari yo'q. Yii ning `actions()` xaritani qaytaradi:

| Marshrut | Amal sinfi | Yo'l |
|---|---|---|
| `directory/api/get-dealers` | `DealerAction` | `actions/DealerAction.php` |
| `directory/api/get-distributors` | `DistributorAction` | `actions/DistributorAction.php` |
| `directory/api/get-currencies` | `CurrencyAction` | `actions/CurrencyAction.php` |
| `directory/api/get-countries` | `CountryAction` | `actions/CountryAction.php` |
| `directory/api/get-cities` | `CityAction` | `actions/CityAction.php` |
| `directory/api/get-packages` | `PackageAction` | `actions/PackageAction.php` |
| `directory/api/get-users` | `UserAction` | `actions/UserAction.php` |
| `directory/api/get-countrysales` | `CountrysaleAction` | `actions/CountrysaleAction.php` |

## Amal kontrakti

Har bir amal `ApiAction` ni meros qilib oladi va bir xil besh bosqichli retseptga amal qiladi (kanonik misol sifatida `DealerAction.php` ga qarang):

```mermaid
flowchart LR
  Req[POST /directory/api/get-X] --> Auth[authenticate]
  Auth --> Method{POST?}
  Method -- yo'q --> M405[405 Method Not Allowed]
  Method -- ha --> Parse[getPostData]
  Parse --> Val[Validator.validateFields<br/>getFields ruxsat-ro'yxatiga qarshi]
  Val --> ValOk{ok?}
  ValOk -- yo'q --> Err[sendError]
  ValOk -- ha --> SQL[SELECT maydonlar FROM jadval]
  SQL --> Resp[sendResult qatorlar]

  classDef action  fill:#dbeafe,stroke:#1e40af,color:#000
  classDef success fill:#dcfce7,stroke:#166534,color:#000
  classDef reject  fill:#fee2e2,stroke:#991b1b,color:#000
  class Auth,Parse,Val,SQL action
  class Resp success
  class M405,Err reject
```

### So'rov

```
POST /directory/api/get-dealers
Headers: Authorization: Bearer :token:
Content-Type: application/json
Body: { "fields": ["id", "name", "domain"] }
```

### Javob

```json
{
  "success": true,
  "data": [
    { "id": 12, "name": "Dealer Inc", "domain": "dealer.example.com" }
  ]
}
```

### Maydon ruxsat-ro'yxati (DealerAction misoli)

| Maydon kaliti | SQL ifodasi |
|---|---|
| `id` | `dil.ID AS id` |
| `name` | `dil.NAME AS name` |
| `domain` | `dil.DOMAIN AS domain` |
| `balance` | `dil.BALANS AS balance` |
| `country_id` | `dil.COUNTRY_ID AS country_id` |
| `city_id` | `dil.CITY_ID AS city_id` |
| `currency_id` | `dil.CURRENCY_ID AS currency_id` |
| `group_id` | `dil.GROUP_ID AS group_id` |
| `active_to` | `dil.ACTIVE_TO AS active_to` |
| `status` | `CASE dil.STATUS WHEN 10 THEN "active" WHEN 20 THEN "deleted" WHEN 30 THEN "archive" ELSE "unknown" END AS status` |
| `responsible_id` | `dil.USER_ID AS responsible_id` |
| `created_at` | `dil.CREATED_AT AS created_at` |
| `updated_at` | `dil.UPDATED_AT AS updated_at` |

Har bir boshqa amal o'z manba jadvaliga mos `getFields()` ni e'lon qiladi. Ruxsat-ro'yxatda bo'lmagan kalitni so'ragan so'rov yoki jim ravishda o'tib ketadi yoki noma'lum kalitlarni sanab o'tuvchi `details` bilan xato qaytaradi — `Validator::validateFields` siyosatiga bog'liq.

## Boshqa modullar bilan aloqa nuqtalari

- **`api` moduli** turli avtorizatsiya bilan (TOKEN konstantasi, shlyuz imzosini tekshirish) o'zining License/Click/Payme endpointlariga ega. `directory` standart `ApiAction` avtorizatsiya zanjiri bilan sherik tizim so'rovlari uchun mo'ljallangan yagona modul.
- **`partner` moduli** bu endpointlarni ichkarida iste'mol qiladi — sherik o'z-o'ziga xizmat portali asosiy modellarga to'g'ridan-to'g'ri murojaat qilmasdan, `directory` amallarini chaqirish orqali diler/distribyutor ro'yxatlarini render qiladi.
- **Diler javobidagi `d0_diler.STATUS` qiymatlari** satrlarga (`active`/`deleted`/`archive`) CASE-xaritalanadi. Iste'molchilar statusni butun son emas, qator enum sifatida ko'rishlari kerak.
- **Bu yerda qaytariladigan `d0_package` paket ta'riflari** SD-app litsenziya sotib olish oqimida ko'rsatilgan tarif nomlari va narxlari uchun kanonik manba.

## Tuzoqlar

- **Faqat `POST`.** Har bir amal `$this->method !== 'POST'` ni tekshiradi va GET uchun `405 Method Not Allowed` qaytaradi. REST konventsiyalariga o'rganib qolgan chaqiruvchilar hayratlanishi mumkin — bular JSON-RPC uslubidagi "get-X" endpointlari.
- **Sahifalash yo'q.** Amallar `LIMIT` bandi siz `SELECT * FROM ...` ni chiqaradi. 10 000 qatorli `d0_diler` 10 000 qator qaytaradi. Chaqiruvchi tomonida `LIMIT` filtrini qo'shing yoki to'liq jadval skanini qabul qiling.
- **Aksariyat amallarda o'chirilgan qator filtri yo'q.** `DealerAction` `STATUS = 20` (o'chirilgan) dilerlarni chiqarmaydi — ularni `status: "deleted"` bilan qaytaradi. Iste'molchilar aniq filtrlashlari kerak.
- **Maydon ruxsat-ro'yxati ustun darajasidagi yagona xavfsizlik.** `d0_diler` ga qo'shilgan yangi ustun kimdir uni `getFields()` ga qo'shmaguncha javoblarga sizib chiqmaydi. Bu xususiyat, xato emas — lekin bu yangi ustunlarni ochib berish uchun kod o'zgarishlarini talab qilishini anglatadi.
- **`authenticate()` semantikasi asosiy `ApiAction` da yashaydi.** Yangi directory amalini qo'shish bu avtorizatsiyani avtomatik meros qilishni anglatadi, lekin asosiy sinfni qayta nomlash yoki ko'chirish, agar meros buzilsa, har bir endpointni jim ravishda buzadi.
- **Status satr xaritasi CASE ifodalarida takrorlanadi.** `d0_diler.STATUS` butun son qiymatlarini tahrirlash `DealerAction::getFields()` dagi `CASE` ni ham yangilashni talab qiladi.
- **`getPostData()` mijoz yuborgan narsani qaytaradi.** Maydon ruxsat-ro'yxatidan tashqari sxema tekshiruvi yo'q — noto'g'ri shakllangan `fields` massivi `validateFields` ni `{message: ..., details: ...}` qaytarishga olib kelishi mumkin, buni amal yo'naltiradi, lekin boshqa noto'g'ri shakllangan tanalar o'tib ketadi.

## Shuningdek qarang

- [api moduli](./api.md) — shlyuzga xos avtorizatsiya bilan Click/Payme/Paynet endpointlari
- [partner moduli](./partner.md) — directory endpointlarining ichki iste'molchisi
- [Domain model](../domain-model.md) — `d0_diler`, `d0_package`, `d0_currency`, `d0_country` sxemalari
- Manba: `protected/modules/directory/controllers/ApiController.php` va `protected/modules/directory/actions/`
