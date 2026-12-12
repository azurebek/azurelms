# Messenger tarixini ko‘chirishdan oldingi tekshiruv

`python manage.py audit_messenger --dry-run --json-output` faqat o‘qiydi.
Parametrsiz ham natija JSON, yozish rejimi yo‘q. Tekshiruvni tashqi
xizmatlardan uzilgan nusxada, o‘sha nusxaga mos yopiq fayl ombori bilan bajaring.
Ishlab turgan serverda alohida kelishuvsiz ishga tushirmang.

## Natijani o‘qish

- `order_sha256` uchun xonalar ID bo‘yicha, har xonada xabarlar vaqt va ID
  bo‘yicha tartiblanadi. Har satr `xona:tartib:xabar` va yangi qator belgisidan iborat.
  Bu qiymat ko‘chirish oldidan va keyin tarix tartibini solishtiradi. Xabar matni kirmaydi.
- `findings` har sabab uchun son va dastlabki 25 ta ichki IDni beradi.
  Xonaga oid topilma xona IDsi bilan, yo‘q guruh cohort IDsi bilan beriladi.
  Xabar, biriktirma, holat va AI topshirig‘i uchun o‘z jadvalidagi ID ishlatiladi.
  Egasi topilmagan fayllar faqat sanaladi.
- `legacy_global_read` eski umumiy bayroq soni. Bir kishining o‘qiganini bundan
  aniqlab bo‘lmaydi.

## Ko‘chirishga tayyorlash

1. Yozuvlar o‘zgarmagan nusxada ikki marta hisoblang. Sonlar va tartib bir
   xil bo‘lsin. O‘zgarish tushuntirilmaguncha ko‘chirishni boshlamang.
2. Bir kursdagi ustozni faqat biriktirilgan o‘qituvchi va o‘quvchi orqali
   tekshiring. Eski superuser, bir necha mos kurs yoki eski ism bilan
   bog‘langan suhbatni qo‘lda aniqlang. Avtomatik ravishda yangi ustozga ochmang.
3. Takror guruh, bo‘sh qoralama va SmartForm manbalarini ajrating. Bir
   o‘quvchining turli mavzulardagi AI suhbatlari mustaqil qoladi. Odamlar
   suhbatiga yozilgan eski AI javoblarini alohida ko‘rib chiqing.
4. A’zolik sanasi, o‘qish vaqti va AI topshirig‘i bog‘lanishlarini tekshiring.
   Yaroqsiz sana o‘qilganlikka dalil bo‘lmaydi. Bir soatdan beri yangilanmagan
   navbatdagi yoki ishlayotgan topshiriqlar belgilanadi.
5. Fayl yo‘li, hajmi va bog‘lanishidagi muammoni yopiq omborda tekshiring.
   Topilma hech narsani o‘chirish, qayta jo‘natish yoki birlashtirishga ruxsat bermaydi.

## 2026-12-12 sinov nusxasi

Bo‘sh SQLite bazasida bir sun’iy foydalanuvchi, ikki AI suhbati va bir xil
vaqtli 10 000 xabar. Xabar IDlari navbat bilan ikki xonaga tegishli.
Uch o‘qish bir xil natija berdi. Ishlab turgan server tekshirilmagan.

```json
{"attachments":0,"dry_run":true,"findings":{},"legacy_global_read":0,"messages":10000,"order_sha256":"16b8112e64f243f88a10d674f4682082980d9872ddfa285c9f7867a955206037","rooms":2}
```

Ko‘chirish, a’zolikni o‘zgartirish yoki xabarni qayta yuborish bu buyruqqa
kirmaydi. Bekor qilish uchun tekshiruvni ishga tushirmaslik kifoya.

## A’zolikni solishtirish

Avval audit hisobotini ko‘ring. Eski xona uchun faol kurs, guruh, ustoz va
ishtirokchilarni taqqoslash quyidagi tartibda bajariladi.

```powershell
python manage.py backfill_messenger_memberships --dry-run --limit 250
python manage.py backfill_messenger_memberships --apply --limit 250
```

`more` rost bo‘lsa, keyingi bo‘lakka `--after` bilan hisobotdagi `after`
qiymatini bering. Xato bo‘lsa, oxirgi tugagan bo‘lakdan davom eting.
Bitta xonadagi yozuvlar birgalikda saqlanadi. Qayta bajarish ochiq davrni
takrorlamaydi. Bir vaqtda bitta ko‘chirish jarayonini ishlating. `--apply`
oldidan zaxira va sinov nusxasini tekshiring.

`quarantine`dagi xona o‘zgarmaydi. Egasi noaniq chatni kursga qo‘lda
tasdiqlamasdan bog‘lamang. `legacy_only` eski ro‘yxatda ortiqcha,
`source_only` esa yetishmagan a’zolar soni. Ikkala farqni tekshiring.
Bu bosqich eski ishtirokchilar ro‘yxati va o‘qilganlik belgisini o‘zgartirmaydi.
`inventory_sha256` bo‘lakdagi eski holat va global o‘qilgan belgilarini
solishtirish uchun xizmat qiladi. Guruh va ustoz suhbatlarida eski a’zolik
boshlanishi tasdiqlanmasa, joriy kuzatuvdan oldingi tarix ochilmaydi.

## Xabar tartibini tekshirish

`python manage.py rehearse_messenger_history --limit 250` bir bo‘lakdagi
xabarlar soni, raqamsiz qatorlar, ziddiyatli xona IDlari va tartib bo‘yicha
nazorat qiymatini qaytaradi. Keyingi bo‘lak uchun `--after` ishlating.
Bu buyruq yozuvlarni o‘zgartirmaydi. Faqat bir xil bazadagi bir xil
bo‘laklarning natijalarini solishtiring. Xabar va fayl mazmuni hisobotga
kirmaydi. Eski xabarga qayta yuborish tasdig‘i yoki yetkazish vazifasi
yaratilmaydi. Migratsiya `0017`dan so‘ng yetkazish usuli `compatibility`
holatida qoladi.

## Xabarlarni raqamlash

Eski yozuvchilar to‘xtagach a’zolarni tekshiring va `sync_messenger_access`
tartibini [ishga tushirish yo‘riqnomasidan](../../deploy/README.md) bajaring.
Har bo‘lak uchun `python manage.py backfill_messenger_history --limit 100`
natijasini ko‘ring. Ruxsatli nusxada `--apply` qo‘shing. Har bir xonada
xabarlar yaratilish vaqti va bir xil vaqt bo‘lsa ichki raqam bo‘yicha
tartiblanadi. `total` va `order_sha256` saqlanishi, `missing` esa nolga
tushishi kerak. `more` rost bo‘lsa keyingi bo‘lakka `--after` bering.
`quarantine`dagi yozuvlarni saqlang. Noaniq muallif yoki a’zolikni qo‘lda
aniqlash zarur. Eski xabarga yetkazish vazifasi yozilmaydi.

WebSocket, oddiy forma, fayl va JSON uchun bir amal qayta yuborilsa o‘sha
`client_message_id` va o‘sha mazmun saqlanadi. Birinchi JSON javobi 201,
tasdiqni takror olish 200, boshqa mazmun yoki band identifikator 409.
V2 so‘rovida `operation_id` ham saqlanadi. V1 uchun u foydalanuvchi, xona va
so‘rov raqamidan olinadi. Maxfiy kalit almashganda avvalgisini Django
fallback ro‘yxatida saqlash kerak. Aks holda eski tasdiqni solishtirish
imkoni bo‘lmaydi va so‘rov yangi xabar yaratmaydi. Fayl yoki vidjetning
eski versiyasi raqam yubormasa alohida POSTlar mustaqil amallar hisoblanadi.

## O‘qilmagan xabarlar

`python manage.py reconcile_messenger_unread --limit 250` joriy a’zolik
davrlari bo‘yicha eski vaqt hisobini yangi hisob bilan solishtiradi.
Hisobotda farqlar soni, bir xil vaqt yoki ishonchsiz vaqt holatlari va
solishtirish uchun nazorat qiymatlari bor. Xabar matni chiqmaydi.
`more` rost bo‘lsa `--after` bilan davom eting. Hisobot bazaga yozmaydi.

Eski o‘qilganlik vaqtiga aynan teng yozuvlar o‘qilmagan qoladi. Brauzer
ochiq suhbatning ko‘ringan oxirgi xabarini tasdiqlaganda o‘sha raqam
saqlanadi. Ikkinchi qurilmadagi avvalgi tasdiq raqamni kamaytirmaydi.
O‘chirilgan, o‘zi yozgan va joriy a’zolik davridan tashqari xabarlar
hisobga kirmaydi. Yuborishning o‘zi suhbatni o‘qilgan deb hisoblamaydi.
