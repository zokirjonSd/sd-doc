---
title: Kassir — shu yerdan boshlang
sidebar_position: 5
audience: Cashier
summary: Kiruvchi to'lovlarni tasdiqlaydi va rad etadi. Kassalarni reestr bilan solishtiradi.
topics: [role-landing]
---

# Xush kelibsiz, Kassir

Siz **6**-rolsiz. Sizning ishingiz — kiruvchi pul: ekspeditor yoki agent xabar bergan har bir to'lov sizning navbatingizga tushadi, va sizning tasdig'ingiz uni mijoz reestridagi `TRANS_TYPE = 3` (to'lovni qabul qilish) qatoriga aylantiradi. Siz shuningdek kassalarni — diler ishlatadigan nomli kassa joylari (naqd, karta, bank hisobi) ni solishtirasiz va nomuvofiqliklarni belgilaysiz.

Siz filialingizdagi barcha to'lov hodisalarini ko'rasiz. Siz buyurtmalarning o'zini tasdiqlamaysiz, narxlarni tahrirlamaysiz va davrni yopishga aralashmaysiz.

## Birinchi 5 daqiqada

- [Payment moduli ma'lumotnomasi](../modules/payment) — ma'lumot qatlami.
- [To'lovni tasdiqlash (QA)](../quality/payment/payment-approval) — kundalik oqim.
- [Kassa boshqaruvi](../quality/settings/cashbox-management) — kassa ta'riflari.

## Kundalik vazifalar

| Vazifa | Adminda qayerda | Qo'llanma |
|------|-------------------|----------|
| Kiruvchi to'lovni tasdiqlash | `/finans/payment` | [Kassir sifatida to'lovni tasdiqlash](../tutorials/approve-payment-as-cashier) |
| Shubhali to'lovni rad etish | `/finans/payment` → qator | [To'lovni tasdiqlash](../quality/payment/payment-approval) |
| Kassa balansini kutilgan bilan solishtirish | `/finans/cashbox` | [Kassa balansi](../quality/finans/cashbox-balance) |
| Reestrga qo'lda tuzatish kiritish | `/finans/correction` | [Qo'lda tuzatish](../quality/finans/manual-correction) |
| Vebdan bir martalik to'lovni ro'yxatga olish | `/finans/payment/new` | [To'lovni ro'yxatga olish](../tutorials/register-payment) |
| Mijozning joriy qarzini kuzatish | `/finans/client` | [Mijoz qarzi ko'rinishi](../quality/finans/client-debt-view) |
| Yopilgan buyurtmani to'lov bilan yopish | `/finans/settlement` | [Hisob-kitob](../quality/finans/settlement) |
| Xarajat / PnL qatorlarini ko'rib chiqish | `/finans/expenses` | [Xarajatlar va PnL](../quality/payment/expenses-and-pnl) |

## Ma'lumotnoma

- [Payment moduli](../modules/payment)
- [Finans moduli (reestr)](../modules/finans)
- [Tranzaksiya turlari](../quality/finans/transaction-types) — TRANS_TYPE kodlari.
- [Ko'p valyutali](../quality/finans/multi-currency)
- [RBAC ruxsatlar matritsasi](../security/rbac)

## Tez-tez uchraydigan xatolar

- **Har bir to'langan buyurtmada *ikkita* reestr qatori bor.** `TRANS_TYPE = 1` (hisob-faktura — buyurtma joylashtirilganda yaratiladi) ortiqcha `TRANS_TYPE = 3` (to'lovni qabul qilish — siz tasdiqlaganda yaratiladi). Birortasi yo'qligi xato.
- **Davrni yopish tuzatishlarni bloklaydi.** Yopilgan davrga qo'lda tuzatish admin tomonidan bekor qilishni talab qiladi; siz uni to'g'ridan-to'g'ri qo'llay olmaysiz.
- **Kassa ekspeditorga bog'langan.** Har bir ekspeditorning o'z kassa tayinlovi bor — noto'g'ri kassaga yozilgan to'lov noto'g'ri solishtiriladi.
- **Kassa valyutasi qat'iy.** Bir valyutali kassaga ko'p valyutali to'lovlarni qabul qilmang — ular noto'g'ri kursda konvertatsiya qilinadi.
- **To'lovni tasdiqlash buyurtma holatiga ta'sir qilmaydi.** Buyurtma o'z holat oqimi bo'yicha harakat qiladi; to'lov shunchaki reestr hodisasi.

## Uchrashadigan glossariy atamalari

- [Savdo nuqtasi](../concepts/outlet)
- [Davrni yopish](../concepts/period-close)
- [Narx turi](../concepts/price-type) — hisob-fakturadagi valyutaga ta'sir qiladi.
- [Brak vs qaytarish](../concepts/defect-vs-reject) — ikkalasi ham siz solishtiradigan qarzga ta'sir qiladi.
- [Bonus vs chegirma](../concepts/bonus-vs-discount) — bonuslar daromad qatorlarini hosil qilmaydi; chegirmalar ularni kamaytiradi.
- [Filial](../concepts/filial)
