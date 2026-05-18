---
sidebar_position: 2
title: dbservice moduli
audience: [engineering, ops, sre]
summary: DB parvarish va ijarachi-server sog'ligi yordamchi vositalari. Operatsion guruh yopilib qolgan yozuvlar va eski ijarachilarni ko'rishlari uchun har bir dilerning ma'lumotlar bazasi/web-server ro'yxatdan o'tkazilishini ularning oxirgi faol obunalari bilan birga ro'yxatlaydi.
topics: [sd-billing, dbservice, ops, maintenance, server-health]
---

# sd-billing `dbservice` moduli

`dbservice` moduli — sd-billing'ning SD-app server parkiga qarashi uchun operatsion konsol. Har bir diler (`d0_diler`) ning `d0_server` da juftlangan qatori bor, u ularning MySQL ma'lumotlar bazasi va veb frontendi qayerda yashashini, qaysi shox joylashtirilganini va oxirgi sog'liq tekshiruvi natijasini tasvirlaydi. Bu modul shu ma'lumotlarni dilerning eng so'nggi faol obunasi bilan birlashtirib ko'rsatadi, shuning uchun operatsion guruh bir qarashda qaysi ijarachilar joylashtirilgan lekin obunasiz, obuna qilingan lekin yetib bo'lmaydigan yoki boshqa har qanday buzilgan kombinatsiyada ekanini ko'rishi mumkin.

Nomiga qaramay, bu modul sahifada buzg'unchi ishlarni bajarmaydi. Yagona ahamiyatsiz bo'lmagan amal — bu o'qish so'rovi. Ommaviy DB tuzatishlari va ad-hoc migratsiyalar bu yerda emas, `protected/commands/` cron buyruqlari va `api/MaintenanceController` da yashaydi. Tuzatish kerak bo'lgan narsani **ko'rish** uchun bu moduldan foydalaning; **tuzatish** uchun cron yoki parvarish endpointlaridan foydalaning.

## Asosiy xususiyatlar

| Xususiyat | Nima qiladi | Egasi bo'lgan rol(lar) |
|---|---|---|
| Server reestri ko'rinishi | `d0_server` ni `d0_diler` va dilerning oxirgi `d0_subscription.ACTIVE_TO` bilan birlashtiruvchi server ro'yxati sahifasini render qiladi | admin, ops |
| Oxirgi-faol filtri | Oxirgi obunasi sana chekkasidan oldin tugagan ijarachilarni filtrlash (eski serverlarni paydo qilishga yordam beradi) | admin, ops |
| Loyihaviy faqat-o'qish | CREATE/UPDATE/DELETE endpointlari yo'q — tahrirlash panel orqali yoki to'g'ridan-to'g'ri DB aralashuvi orqali sodir bo'ladi | n/a |

## Katalog

```
protected/modules/dbservice/
  DbserviceModule.php
  controllers/
    ServiceController.php       (2 amal: index, list)
  actions/
    service/
      ListAction.php            # ro'yxat ko'rinishi uchun JSON ma'lumoti
  views/
    service/
      index.php
```

## Kontrollerlar

| Kontroller | Maqsadi | Amallar | Avtorizatsiya |
|---|---|---|---|
| `ServiceController` | Server parki ko'rinishi | `index` (ko'rinishni render qilish), `list` (`ListAction` ga delegatsiya) | `index` da `Access::check('operation.server.index', Access::SHOW)`; `ListAction` `authorize([], ['operation.server.index', Access::SHOW])` ni chaqiradi |

### `ServiceController::actionIndex`

| Metod | Ruxsat darvozasi | Nima qiladi |
|---|---|---|
| GET | `operation.server.index` SHOW | `views/service/index.php` ni render qiladi — `list` amalidan ma'lumotlarni oladigan server ro'yxati sahifasi |

### `ServiceController::list` (`ListAction` ga delegatsiya qiladi)

| Metod | Ruxsat darvozasi | Nima qiladi |
|---|---|---|
| GET | `operation.server.index` SHOW | `d0_server` ni `d0_diler` va dilerning oxirgi faol obunasi bilan birlashtiruvchi JSON qatorlarini qaytaradi |

Qaytariladigan ustunlar:

| Ustun | Manba | Ma'nosi |
|---|---|---|
| `id` | `d0_server.id` | Server ro'yxatga olish id |
| `name` | `d0_diler.NAME` | Dilerning ko'rsatiladigan nomi |
| `host` | `d0_diler.HOST` | Ichki host taxallusi (SMS qayta chaqiruvi va notify cron uchun ishlatiladi) |
| `diler_id` | `d0_server.diler_id` | `d0_diler.ID` ga FK |
| `db_name`, `db_user`, `db_server` | `d0_server` | MySQL ulanish maqsadi |
| `status`, `status_code` | `d0_server` | Oxirgi sog'liq tekshiruvi natijasi |
| `domain` | `d0_diler.DOMAIN` | Ommaviy SD-app URL |
| `web_server`, `web_branch` | `d0_server` | Frontend hosti va joylashtirilgan git shoxi |
| `created` | `d0_diler.CREATED_AT` | Diler onboarding sanasi |
| `dstatus` | `d0_diler.STATUS` | 10 = faol, 20 = o'chirilgan, 30 = arxiv |
| `last_sub` | `MAX(d0_subscription.ACTIVE_TO)` `IS_DELETED = 0` bo'lganida | Oxirgi obuna tugashi |

### Ixtiyoriy `date` filtri

`ListAction::run` `getSearchParams()` orqali `?date=MM/DD/YYYY` ni qabul qiladi. Mavjud va to'g'ri bo'lsa (`DateHelper::validateDate`), uni o'sha oyning **oxirgi kuni** ga normallashtiradi (`date('Y-m-t', strtotime($date))`) va so'rovga `HAVING last_sub <= :last_sub` ni qo'shadi. Niyat: "menga obunasi X oyining oxiri yoki undan oldin tugagan ijarachilarni ko'rsat" — ya'ni, ehtimol, ekspluatatsiyadan chiqarish mumkin bo'lgan ijarachilar.

Amal `AND HAVING ...` ni `AND` prefiksi bilan chiqarganligini eslang, bu yaxshi, chunki tashqi `WHERE s.ID` har doim mavjud, lekin standart SQL da `HAVING` `GROUP BY` dan keyin keladi — joriy so'rovda na `GROUP BY` na haqiqiy yig'ma yo'q. Shart ishlaydi, chunki MySQL guruhlashsiz ham `WHERE` dan keyin `HAVING` ni qabul qiladi, lekin konstruksiya mo'rt.

## Boshqa modullar bilan aloqa nuqtalari

- **`d0_server`** SD-app onboarding quvurli yo'li (sd-billing dan tashqarida) tomonidan va har bir ijarachidan `api/HostController` server-status qayta chaqiruvi tomonidan yoziladi. [sd-billing api moduli](./api.md) ga qarang.
- **`d0_subscription`** `operation` moduli va cron asosidagi hisob-kitob buyrug'iga tegishli. Bu yerdagi "oxirgi faol obuna" birlashtirishi "bu ijarachi hozir to'layapti mi?" savoliga ishonchli javobdir.
- **`api/MaintenanceController`** — buzg'unchi tozalash (yetim yozuvlar, eski tokenlar, log qisqartirish) joyi. U qattiq kodlangan TOKEN tomonidan darvozalanadi va cron orqali ishlaydi. Bu modul — o'qish-tomon hamkasbi.
- **`dashboard` moduli** o'zining server-status vidjetlariga ega — ular asosiy `d0_server` jadvalini baham ko'radi lekin boshqacha render qiladi. Muhandislik ko'rinishi uchun `dbservice` dan foydalaning; operatsion panel uchun `dashboard` dan foydalaning.

## Tuzoqlar

- **Faqat-o'qish kafolat emas — bu konventsiya.** Modul nomi tarixiy buzg'unchi yordamchilarni o'z ichiga olgan "DB service" ni taklif qiladi. Agar kelajakda amal qo'shilsa, u faqat SHOW emas, tegishli bit (CREATE/UPDATE/DELETE) bilan `Access::check` orqali o'tishini ta'minlang.
- **`GROUP BY` siz `HAVING` mo'rt.** MySQL bunga ruxsat beradi, lekin qattiqroq `ANSI` rejimi yoki PostgreSQL ga o'tish sana filtrini buzadi. Agar bu so'rovga tegsangiz, `WHERE` ga aylantiring yoki aniq `GROUP BY s.id` qo'shing.
- **Sahifalash yo'q.** Sahifa `d0_server` dagi har bir qatorni render qiladi. Minglab ijarachilar bilan o'rnatishlar uchun sahifa sekin bo'ladi; mavjud sana filtri natijalar to'plamini qisqartirishning yagona yo'li.
- **Ko'rinish standart bo'yicha obunasiz ijarachilarni o'z ichiga olmaydi.** Agar dilerda nol obuna qatori bo'lsa, `MAX(ACTIVE_TO)` `NULL` qaytaradi va `HAVING last_sub <= :date` filtri ularni chiqarib tashlaydi. Hech qachon obuna qilmagan ijarachilarni ko'rish uchun filtrni olib tashlang.
- **`status_code` semantikasi SD-app da yashaydi, bu yerda emas.** Butun son kodi ijarachining o'z status itarishi orqali `api/host` ga o'rnatiladi. Dekodlash SD-app manbasini kross-havola qilishni talab qiladi.
- **Bu modulda bugun buzg'unchi operatsiya yashamaydi, lekin `operation.server.index` kirish kaliti `d0_access_operations` da mavjud.** Uni admin bo'lmaganlarga berish JSON javobida har bir ijarachining DB ma'lumotlarini ochib beradi. Bu kalitdagi SHOW bitini samarali admin darajasidagi deb hisoblang.

## Shuningdek qarang

- [api moduli](./api.md) — `d0_server.status` ni yozadigan `HostController` server-status qayta chaqiruvi
- [Cron and settlement](../cron-and-settlement.md) — obuna qatorlari qachon nofaol bo'ladi
- [Domain model](../domain-model.md) — `d0_server` va `d0_diler` sxemasi
- Manba: `protected/modules/dbservice/controllers/ServiceController.php` va `protected/modules/dbservice/actions/service/ListAction.php`
