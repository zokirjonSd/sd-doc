---
title: Tashrif (check-in vs)
sidebar_position: 10
audience: All
summary: Tashrif — bu bir savdo nuqtasiga rejalashtirilgan/haqiqiy savdo qo'ng'irog'i. Check-in — bu shu tashrif ichidagi bitta GPS hodisasi.
topics: [concept, mobile, audit]
---

# Tashrif — agentning bitta savdo nuqtasidagi qo'ng'irog'i

> **Qisqacha** — **Tashrif** — bu agent bir kunda bir savdo nuqtasiga borganini qayd qiladigan bitta qator. U reja-fakt bayrog'ini, check-in/check-out vaqt belgilarini, GPS pinini va nima sodir bo'lganiga havolalarni (buyurtmalar, audit, to'lov, yetkazib berish) olib yuradi. **Check-in** — bu tashrif ichidagi *bitta GPS hodisasi* — tashrifda ko'pi bilan bitta check-in va ko'pi bilan bitta check-out bor.

## Bu nima

Tashrif — bu dala faolligining atom birligi. Agent va savdo nuqtasi o'rtasidagi har bir o'zaro ta'sir "tashrif ichida":

- Agent bugun savdo nuqtasiga tashrif buyurishni **rejalashtiradi** (marshrut bo'yicha).
- Agent yetib kelganda **check-in qiladi** (mobil ilova GPS koordinatalarini yuboradi).
- Tashrif davomida agent quyidagilardan har birini qilishi mumkin: buyurtma olish, audit shaklini to'ldirish, to'lov olish, qaytarishni qabul qilish, javonni rasmga olish.
- Agent ketishda **check-out qiladi**.

Ichki ravishda bitta `Visit` qatori butun qo'ng'iroqni qamrab oladi — boshlanish, tugash va natijalar. Uni past darajadagi GPS pinglar bilan chalkashtirmang: ular kun davomida doimiy ravishda quyiladi; tashriflar — bu qavslangan hodisalar.

## Nima uchun muhim

Tashriflar supervayzer va diler qaraydigan ko'rinish qatlamini boshqaradi:

- **Qamrov** — agent qilishi kerak bo'lgan savdo nuqtalariga tashrif buyurganmi? (`PLANED` = ha/yo'q)
- **Mahsuldorlik** — tashrif nima ishlab chiqardi? (`ORDER`, `AUDIT`, `PAYMENT`, `DELIVERY` bayroqlari)
- **Ishonch** — GPS pini savdo nuqtasiga yaqin edimi? (`DISTANCE`, `GPS_STATUS`)
- **AKB** hisobi `d0_order` ga qo'shiladi, lekin tashriflar OKB / konversiya ko'rinishini beradi.

QA uchun: har bir audit moduli sinovi va mobildan har bir buyurtma sinovi Tashrif konteksti ichida sodir bo'ladi.

## SalesDoctor buni qanday modellashtiradi

| Qatlam | Identifikator | Qayerda |
|---|---|---|
| Jadval | `d0_visit` | Model `Visit` (`Visit.php`) |
| Ota | `BaseFilial` | Avto-doiralangan |
| Mobil endpoint | `/api3/visit/index`, `/api3/visit/post`, `/api3/visit/postCheck` | Agent ilovasidan topshirish |
| Veb ko'rinish | `/adt/visit/index`, `/adt/visit/detail`, `/adt/visit/view`, `/adt/visit/updateAudit`, `/adt/visit/updatePoll` | Audit / ADT moduli |
| QA workflow | [Tashrif auditi](../quality/audit/visit-audit) | Operator qo'llanmasi |

`d0_visit` dagi asosiy ustunlar (jami 27):

```
ID, AGENT_ID, USER_ID, CLIENT_ID, DATE,
VISITED, ORDER, REJECT, PHOTO, AUDIT,
LON, LAT, DISTANCE, GPS_STATUS,
CHECK_IN_TIME, CHECK_OUT_TIME,
PLANED, STORE_CHECK, PAYMENT, DELIVERY, ...
```

Natija bayroqlari (`ORDER`, `REJECT`, `PHOTO`, `AUDIT`, `PAYMENT`, `DELIVERY`, `STORE_CHECK`) mustaqil booleanlar — bitta tashrif ularning barchasini ishlab chiqarishi mumkin.

## Misol

Mahsuldor tashrif shunday ko'rinadi:

| ID | AGENT_ID | CLIENT_ID | DATE | PLANED | VISITED | ORDER | AUDIT | CHECK_IN_TIME | CHECK_OUT_TIME | LAT | LON | DISTANCE | GPS_STATUS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8821 | 42 | 14823 | 2026-05-15 | 1 | 1 | 1 | 1 | 09:14 | 09:38 | 41.3625 | 69.2871 | 18 m | 0 (ok) |

Marshrutdan tashqari tashrif:

| ID | AGENT_ID | CLIENT_ID | DATE | PLANED | VISITED | ORDER | DISTANCE | GPS_STATUS |
|---|---|---|---|---|---|---|---|---|
| 8822 | 42 | 14844 | 2026-05-15 | 0 | 1 | 0 | 412 m | 1 (out of zone) |

`PLANED = 0` agent bugungi marshrutda bo'lmagan savdo nuqtasiga tashrif buyurganini bildiradi; `GPS_STATUS = 1` zonadan tashqari check-in ni belgilaydi (agent savdo nuqtasidan sozlangan geofence radiusidan uzoqroq turgan).

## Tez-tez uchraydigan chalkashliklar

| Ko'rinadi | Aslida |
|---|---|
| Tashrif = check-in | Tashrif *bitta* check-in va *bitta* check-out ni o'z ichiga oladi. Ular bir xil qatordagi ustunlar, alohida hodisalar emas. |
| GPS pinglari = tashriflar | Fon GPS pinglari yuqori chastotada boshqa joyda saqlanadi (GPS modullari). Tashrif faqat *check-in* koordinatasini qayd qiladi. |
| Tashrifdagi reject = buyurtma reject | `Visit.REJECT` = "tashrif buyurilgan, lekin buyurtma olinmagan". Buyurtma darajasidagi reject (status 4) dan farq qiladi. |
| Audit = tashrif | Audit moduli shakli **tashrif ichida to'ldiriladi**, lekin u audit jadvallaridagi (AFacing / AuditResult) alohida qator. Tashrifning `AUDIT = 1` faqat boolean bayrog'i. |

## Bog'liq tushunchalar

- [Savdo nuqtasi](./outlet.md)
- [AKB](./akb.md)
- [Brak vs qaytarish](./defect-vs-reject.md)
- [Audit moduli (ADT)](../modules/audit-adt)
- [Tashrif auditi — QA workflow](../quality/audit/visit-audit)
- [GPS kuzatuv — QA workflow](../quality/mobile/gps-tracking)
