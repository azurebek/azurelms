# DESIGN-02 — sahifa ish kartalari

**Holat — 2026-12-10.** Bu hujjat [port rejasini](DESIGN-02-CALM-PORT-PLAN.md) bajariladigan topshiriqlarga
aylantiradi. Maqsad: istalgan agent (kichik model ham) bitta kartani o'qib, bitta sahifani owner eskizidagi
**tuzilishda** qura olsin. Avval §1–§4 ni to'liq o'qing, keyin bitta kartani oling.

Nega kerak bo'ldi: S2–S9 da ko'p sahifa eskizni ko'rmasdan qurildi (eskiz papkasida `support.js` yo'q edi) va eski
tuzilish yangi rang bilan bo'yaldi. Owner buni qabul qilmadi: "eskizdagidek" degani tuzilish bir xil degani.

## 1. Ish joyi

- Branch: `claude/design-02-fidelity` (`origin/codex/design-02` dan). Boshqa agent o'z prefiksida shu branchdan
  davom etadi (rules §2/§3). `main`ga merge faqat owner aytganda.
- Eskiz: `playground/DESIGN-02 eskiz/` (git'ga kirmaydi). Undagi `README.md`ni o'qing.
  - Etalon rasm: `skrinshotlar/yorug/<Sahifa>.png` (1280px).
  - Tuzilish matni: `python -X utf8 tuzilish.py <Sahifa>.dc.html` — sahifaning bo'limlari, matni va asosiy
    o'lchamlari. **Har kartani shundan boshlang.**
  - Haqiqiy sahifa rasmi (serversiz, lokal owner sifatida):
    `MSYS_NO_PATHCONV=1 APP_ENV=local ./venv/Scripts/python.exe "playground/DESIGN-02 eskiz/surat.py" <papka> <nom> <url> 1280`
    (telefon uchun oxirida `390`). Repo ildizidan ishga tushiriladi.
- Lokal ko'rik: owner sahifani brauzerda o'zi ko'radi. Flaglar lokal bazada yoqilgan.

## 2. Qat'iy qoidalar

1. **Faqat taqdimot.** View'ning ruxsat tekshiruvi, queryset doirasi, forma maydonlari (`name=`), `action`,
   CSRF, redirectlar o'zgarmaydi. Formadagi har `name` va har yashirin maydon yangi shablonda ham bo'ladi.
2. **Flag OFF baytda o'zgarmaydi.** Mavjud shablonni tahrirlamang; yangi fayl yozing:
   `templates/frontend_v1/calm/<eski yo'l>`. Umumiy shablonga (base, nav) tegish kerak bo'lsa, o'zgarish
   `{% if platform_calm_v1 %}` ichida va bo'sh joy/yangi qator qo'shmasdan.
3. **Eskizdagi namuna ma'lumot ko'chirilmaydi.** Ism, sana, raqam, narx — faqat kontekstdan. Kontekstda yo'q narsa
   chizilmaydi (reja §7). Shubha bo'lsa chizmang va kartaning "Farqlar" bandiga yozing.
4. **Yangi so'rov yo'q.** Kontekstdagi obyektlardan foydalaning. Prefetch qilingan ro'yxatdan hisoblash mumkin;
   shablonda `.count`, `.exists`, `.all` ni yangi munosabatga chaqirmang. Istisno kerak bo'lsa — kartada yozilgan
   bo'ladi.
5. **CSS faqat tokenlar bilan** (`var(--az-*)`), selector `.s-calm` bilan boshlanadi, breakpoint faqat
   `(width < 900px)` va `(width < 560px)`. Mavjud bo'lmagan tokenni ishlatmang (`--az-radius-md` yo'q; burchaklar:
   `--az-radius-sm`, `--az-radius`, `--az-radius-lg`, `--az-radius-round`).
6. **Har CSS fayl gzip byudjetida** (Node testlari tekshiradi). Oshsa — avval takrorni olib tashlang; baribir
   sig'masa testdagi limitni o'lchov + ~10% ga ko'taring va commit xabarida sababini yozing.
7. **Bitta karta — bitta commit**, `git -c user.name="<Agent>" -c user.email="<noreply>" commit`, oxirida
   `Co-Authored-By:` qatori. Push va merge — owner aytganda.

## 3. Qabul sharti (har karta uchun)

- Etalon rasm bilan haqiqiy rasm 1280 va 390px'da yonma-yon: bo'limlar tartibi, sarlavha, tab/filtr qatori,
  ro'yxat qatorlari, tugmalar joyi va kenglik mos. Farq qolsa kartadagi "Farqlar"da sababi bor.
- Yangi Django testi: flag OFF'da eski shablon (`assertTemplateNotUsed`), flag ON'da yangisi
  (`data-calm-page="..."`), ruxsat/doira o'zgarmagan, forma maydonlari bor, so'rov soni OFF bilan teng.
  Namuna: `core/test_calm_admin_pages.py`, `core/test_calm_receipts.py`,
  `core/test_student_support_views.py::test_calm_list_follows_the_sketch_structure_without_new_queries_or_foreign_data`.
- Buyruqlar (`.env.local`siz):
  `node --test tests/frontend_v1/*.test.mjs` va
  `AZURELMS_SKIP_ENV_FILE=1 APP_ENV=local LOCAL_USE_REMOTE_SERVICES=False GEMINI_API_KEY= TELEGRAM_BOT_TOKEN= ./venv/Scripts/python.exe manage.py test <tegishli modullar> --noinput`.

## 4. Tayyor qismlar

Shablon tanlash: `core.frontend_v1.calm_template_names(template, enabled=...)`. Boshqaruv sahifalarida flag
`core.backoffice_navigation.flags(request)[CALM_FLAG]` dan (so'rov davomida bir marta o'qiladi).

**Boshqaruv** (`static/frontend_v1/css/calm-backoffice.css`, ramka `backoffice/workspace/base.html`):

| Eskizdagi qism | Klass | Namuna shablon |
|---|---|---|
| Sahifa konteyneri (720px) | `d2-admin-page` + `data-calm-page` | hammasi |
| Sarlavha (+ o'ngda tugma) | `d2-admin-title` | `groups.html` |
| Tablar | `d2-admin-tabs`, joriy: `aria-current="page"` | `students.html` |
| Filtr qatori, o'zi yuboriladigan | `d2-admin-filters d2-admin-filters--auto` + `data-auto-submit` + `ws-sr-only` tugma | `students.html` |
| Ro'yxat soni | `d2-admin-count` | `students.html` |
| Ro'yxat qatori: sarlavha + izoh, o'ngda belgi va strelka | `d2-admin-rows d2-admin-rows--status` | `students.html` |
| Oddiy qator (o'ngda matn/havola) | `d2-admin-rows d2-admin-rows--plain` | `receipts.html`, `student.html` |
| Holat belgisi | `d2-admin-chip` (+ `--active` ko'k, `--expired`/`--inactive` qizil) | `students.html` |
| Karta | `d2-plan-card` (`__head`, `__chips`, `__price`, `__features`, `__edit`) | `plans.html`, `groups.html` |
| Faktlar qatori (`dt`/`dd`) | `d2-admin-facts` | `receipts.html` |
| Tashxis kartasi | `d2-diagnosis` (`__head`, `__icon`, `__part`, `__foot`) | `student.html` |
| Izoh matni, kichik sarlavha, bo'sh holat | `d2-admin-note`, `d2-admin-subtitle`, `d2-admin-empty` | — |
| Tugmalar | `ws-button`, `ws-button-primary`, havola `ws-link` | — |

Bu shablonlar `templates/frontend_v1/calm/backoffice/` ichida — yangi sahifa uchun eng o'xshashini nusxa qilib
boshlang.

**O'quvchi va ustoz** (`calm-pages.css`, `calm-account.css`, `calm-teacher.css`; ramka
`frontend_v1/calm/platform.html`): `d2-page`, `d2-sketch-head`, `d2-section-head`, `d2-sketch-row`, `d2-tabs`,
`d2-panel`, `d2-status`, `d2-state`, `d2-kicker`, `d2-back`, `d2-text-action`, tugmalar `c-button c-button--primary`
/ `--secondary`. Yangi klass qo'shishdan oldin shu fayllarda mavjudini qidiring.

## 5. Holat jadvali

| Sahifa (eskiz fayli) | Holat | Izoh |
|---|---|---|
| AdminOquvchilar, AdminOquvchi, AdminCheklar, AdminTariflar, Guruhlar (admin), Menyu (admin) | Tayyor | 2026-11-12…15, `claude/design-02-fidelity` |
| AdminBosh, AdminKurslar | Tuzilish yaqin | AdminBosh: "N ta chek kutmoqda" kartasi va "Bugungi darslar" — ma'lumot yo'q (DASHBOARD-01) |
| K1–K4: Main, Kurs, Dars, Tolov | Tayyor | Codex, 2026-11-15, `codex/design-02-cards` (`d8d1711`…`fe97b65`); Dars ko'rinishi owner ko'rigida |
| T1, K5–K8: Imtihonlar, Natija, Chek, Profil | Lokal tekshiruvdan o'tdi | `codex/design-02-cards-2`, `e45101f`…`bea8df5`; K8 mos, kod o'zgarmadi |
| K9: Landing | Lokal tekshiruvdan o'tdi | `codex/design-02-cards-2`, owner ko‘rigi ochiq |
| K10–K15: Katalog, Kurs tafsiloti, Kirish, Sertifikatlar, Davomat, Sozlamalar | CALM shablonlari eskizga moslandi | `codex/design-02-cards-2`, owner ko‘rigi ochiq |
| Mashqlar, Kutubxona | Sahifa yo'q | dars ichida; karta yozilmaydi |
| K16–K18: Ustoz maydoni | Eskizga moslandi va lokal tekshiruvdan o‘tdi | `codex/design-02-cards-2`, `72fb755`, `9d73894`, `4a2a0de`; owner ko‘rigi ochiq |
| K19 — Da’volar dalili va tizim holatlari | Yangi dizaynga o‘tdi | `a9f8a27`, 6 sahifa va holat |
| K20 — Ochiq sayt | Ichki tuzilish moslandi | `20c7dc2`, 7 ekran |
| K21 — O‘quvchi va kirish | Ichki tuzilish moslandi | `1c083dc`, 8 ekran, xabarlarning mobil ko‘rinishi bilan |
| K22 — Boshqaruv | Ichki tuzilish moslandi | `28b78e9`, 17 ekran, yordamchi tahrirlash holatlari bilan |

## 6. Kartalar

### K1 — O'quvchi bosh sahifasi (`Main.dc.html`)

- **Haqiqiy:** `templates/frontend_v1/calm/dashboard.html` (bor, tahrirlanadi); view `users` dashboard
  (`FrontendV1Mixin`). Stil: `calm-pages.css`.
- **Eskiz tartibi:** sarlavha "Salom, <ism>" + sana → **keyingi dars kartasi** (chapda vaqt bloki, o'rtada dars
  nomi va guruh, o'ngda "Darsga kirish") → "Darsdan oldin" (2–3 qator, har birida o'ngda matnli havola) → kurs
  bo'limi (kurs nomi + "Barcha darslar", "N darsdan M tasi tugatilgan", keyingi 2 dars raqam bilan) → pastda AI
  qatori ("Savolingiz bormi? …" + "So'rash").
- **Kontekstda bor:** `resume_enrollment` (`.cohort.course.title`, `.cohort.name`, `.dashboard_progress`,
  `.dashboard_completed_lessons`, `.dashboard_total_lessons`), `primary_enrollment` (`.dashboard_status_label`),
  `notifications`, `active_dashboard_enrollments`.
- **Qilinadi:**
  1. Keyingi dars kartasi eskiz ko'rinishida: chap blokda foiz o'rniga "M / N dars" (jonli dars vaqti kontekstda
     yo'q), o'rtada kurs va guruh, o'ngda "Keyingi darsni ochish". Uch holat (davom etish / obuna tekshirish /
     kursga yozilmagan) saqlanadi.
  2. "Darsdan oldin" qatorlari: o'ngda vaqt o'rniga matnli havola "Ochish"; vaqt izoh qatoriga ko'chadi.
  3. Kurs bo'limi sarlavhasi: bitta faol kurs bo'lsa kurs nomi, ko'p bo'lsa "Darslarim"; ostida
     "N darsdan M tasi tugatilgan".
  4. Pastga AI qatori: `{% url 'messenger:ai' %}` ga havola, eskizdagi matn bilan.
- **Chizilmaydi:** "Bugun 19:00" vaqti, dars raqami bilan keyingi darslar ro'yxati, "vazifangiz tasdiqlandi"
  qatori (bunday proyeksiya yo'q — DASHBOARD-01).
- **Test:** `users.test_frontend_v1` ga: ON'da `data-calm-page="dashboard"`, AI havolasi bor, uch holatning
  har biri chiqadi; OFF o'zgarmagan.

### K2 — Darslarim (`Kurs.dc.html`)

- **Muhim farq:** eskizda "Darslarim" — bitta kursning darslar ro'yxati (modullar bo'yicha). Haqiqiy saytda bu
  ikki sahifa: `my_courses` (yozilgan kurslar ro'yxati, `calm/courses.html`) va kurs ichidagi reja
  (`lesson.html`dagi "Kurs rejasi" yon paneli). Yangi view qo'shilmaydi.
- **Haqiqiy:** `templates/frontend_v1/calm/courses.html` (bor, tahrirlanadi) va `calm/course_card.html`.
- **Qilinadi:**
  1. Sarlavha faqat "Darslarim" (`d2-kicker` va tavsif olib tashlanadi), ostida eskizdagi tablar:
     Darslar (`my_courses`, joriy) · Mashqlar · Materiallar. Mashqlar va Materiallar havolasi mavjud route'larga
     (practice va `library:` ro'yxati) — route nomini `core/urls.py` va `library/urls.py` dan tekshiring; route
     bo'lmasa tab chizilmaydi.
  2. Har kurs eskizdagi dars qatori ko'rinishida: chapda tartib raqami, o'rtada kurs nomi va
     "guruh · N darsdan M tasi tugatilgan", o'ngda holat (`e.get_status_display` yoki dashboard status label).
     Faol kurs qatori eskizdagi "joriy dars" kabi och fon va burchak bilan.
  3. `count_all`/`count_completed` satri qoladi (`d2-list-summary`).
- **Chizilmaydi:** modul sarlavhalari va dars holatlari ("Tugatilgan", "Yopiq") — ular kurs ichida, K3 da.
- **Test:** `courses` yoki `users` testlarida: tablar bor, kurs qatori ichida guruh va progress, OFF o'zgarmagan.

### K3 — Dars (`Dars.dc.html`)

- **Haqiqiy:** `templates/frontend_v1/calm/lesson.html` (bor, tahrirlanadi); view `lesson_detail`
  (`courses/frontend_v1_study.py` atrofida). Stil: `calm-pages.css` + `study.css`.
- **Eskiz tartibi:** orqaga havola "Darslarim / <kurs>" → sarlavha "<N>-dars: <nom>" (+ o'ngda jonli dars
  tugmasi) → **raqamli qadamlar** (1 Video · 2 Qoida · 3 So'zlar · 4 Vazifa) → asosiy ustun (qadam mazmuni,
  ostida "Oldingi" / "Keyingi: …") + yon ustun ("Materiallar" ro'yxati, "Tushunmadingizmi?" AI kartasi).
- **Kontekstda bor:** `course`, `lesson`, `active_enrollment`, `current_module`, `lesson_position`,
  `lesson_sections` (`key`, `label`: video / text / materials / homework / quiz), `default_study_tab`,
  `lesson_materials`, `modules[].lesson_items` (`is_locked`, `lock_reason`), `completed_lesson_ids`,
  `total_lessons`, `prev_lesson`, `next_lesson`, `next_lesson_locked`, `next_lesson_lock_reason`, `cohort_query`.
- **Qilinadi:**
  1. Orqaga havola: "Darslarim / {{ course.title }}". Sarlavha: "{{ lesson_position }}-dars: {{ lesson.title }}";
     guruh va modul izoh qatorida. Holat belgisi sarlavha yonida qoladi.
  2. `lesson_sections` eskizdagi raqamli qadamlar ko'rinishida (raqam + yorliq, joriy qadam ajratilgan) —
     havolalar va `?tab=` o'zgarmaydi. Yangi klass: `d2-steps`.
  3. Asosiy ustun ostida "Oldingi dars" / "Keyingi: <nom>" tugmalari eskizdagi joyda; "Bajarildi deb belgilash"
     formasi (POST `lesson_completion`, `tab`, `action`) shu tugmalar qatoridan yuqorida saqlanadi.
  4. Yon ustun tartibi: avval "Materiallar" (`lesson_materials`, har biri havola + tur), keyin
     "Tushunmadingizmi?" kartasi (`messenger:ai?lesson=`), eng pastda "Kurs rejasi" (yig'iladigan `details`
     ichida — eskizda yo'q, lekin navigatsiya uchun kerak).
- **Chizilmaydi:** alohida "Qoida" va "So'zlar" qadamlari (model yo'q, reja §7 — B3 bilan keladi); jonli dars
  tugmasidagi vaqt.
- **Tegilmaydi:** `{{ lesson.content|safe }}` (mavjud sanitizatsiya yo'li), practice include'lari,
  `data-practice-*` atributlari, video `iframe` atributlari.
- **Test:** `courses.test_frontend_v1_study`: qadamlar `?tab=` bilan, completion formasi maydonlari, qulflangan
  keyingi dars sababi chiqadi, OFF o'zgarmagan, so'rov soni teng.

### K4 — To'lovlar (`Tolov.dc.html`, ro'yxat holati)

- **Haqiqiy:** hozir `calm/records/subscriptions.html` faqat eski `frontend_v1/records/subscriptions.html`ni
  kengaytiradi. **To'liq yangi shablon yoziladi** (ramka `frontend_v1/records/base.html` bloklari saqlanadi:
  `records_intro`, `records_body`). Stil: `calm-account.css`.
- **Eskiz tartibi:** sarlavha "To'lovlar" → holat xabari (chek tekshirilmoqda / rad etildi) → **obuna kartasi**
  (kurs · guruh, tarif satri, holat belgisi; uch fakt: Navbatdagi to'lov, Kirish huquqi, Qo'shilgan sana;
  "To'lash" tugmasi va izoh) → "Tarif farqi" kartasi (summa, izoh, chek yuklash) → "Cheklar tarixi" qatorlari.
- **Kontekstda bor:** `record_enrollments[].enrollment` (`cohort.course.title`, `cohort.name`,
  `get_status_display`, `next_payment_deadline`, `joined_at`, `has_active_access`), `[].plan.name`,
  `open_difference` (`amount`, `id`, `receipt_image`, `enrollment.cohort.course.title`), `payment_receipts[]`
  (`amount`, `get_kind_display`, `plan_label`, `submitted_at`, `period_start`, `period_end`, `is_verified`,
  `receipt_image`, `pk`), `frontend_v1_checkout_ready`.
- **Qilinadi:**
  1. Eski shablonni to'liq o'qing va **har forma/havolani ro'yxat qiling** (`difference_upload` POST formasi va
     fayl maydoni, `checkout_pending`, `receipt_file`, `subscriptions:pricing`, `courses`, `my_courses`) —
     hammasi yangi shablonda bo'lishi shart.
  2. Har a'zolik — bitta obuna kartasi: sarlavha "kurs · guruh", ostida tarif nomi, o'ngda holat belgisi; faktlar
     `dl` bilan (sana bo'lmasa "Ko'rsatilmagan").
  3. Tasdiqlanmagan chek bo'lsa tepada "Chekingiz tekshirilmoqda" xabari va `checkout_pending` havolasi.
  4. "Tarif farqi" kartasi `open_difference` bo'lsa: summa bazadan, "obuna muddatini uzaytirmaydi" izohi, chek
     yuklash formasi (eski formadagi `enctype`, maydon nomi va `accept` aynan).
  5. "Cheklar tarixi": qatorda tur · tarif · summa, o'ngda holat va sana; chek rasmi havolasi bo'lsa.
- **Chizilmaydi:** rad etilgan chek xabari va sababi (rad etilgan chek o'chiriladi, sabab saqlanmaydi —
  COMMERCE-01); karta raqami (rekvizitlar checkout sahifasida, bu yerda emas); "Faqat eskizda" holat almashtirgich.
- **Tegilmaydi:** imzoli narx, yuklash cheklovlari, `frontend_v1_checkout_ready` sharti.
- **Test:** `users.test_frontend_v1_records` (yoki cohorts checkout testlari): ON'da karta va faktlar, farq
  formasi maydonlari, begona chek yo'q; OFF o'zgarmagan.

### T1 — K4 dan qolgan ikki tuzatish (To'lovlar)

- `templates/frontend_v1/calm/records/subscriptions.html`:
  1. Summa `299000.00 so‘m` bo'lib chiqyapti. Hamma summada `|floatformat:"0g"` ishlating (boshqaruv
     shablonlaridagidek).
  2. Obuna kartasidagi holat uzun matn (`Faol (To'lov qilingan)`). Eskizdagi kabi qisqa belgi qiling:
     `e.has_active_access` bo'lsa "Faol" (ko'k belgi), aks holda `e.get_status_display` dan qavsdan oldingi qism
     yetmaydi — shablonda kesmang; o'rniga holat kaliti bo'yicha yozing: `pending` → "To‘lov kutilmoqda",
     `expired` → "Muddati tugagan", `frozen` → "Muzlatilgan" (`e.status` ga qarab `{% if %}`).
- Test: mavjud K4 testiga summa formati va qisqa belgi uchun ikki tekshiruv.

### K5 — Imtihonlar (`Imtihonlar.dc.html`)

- **Haqiqiy:** hozir `calm/exams/center.html` faqat `frontend_v1/exams/center.html`ni kengaytiradi.
  **To'liq yangi shablon** yoziladi: `{% extends "frontend_v1/calm/platform.html" %}`, assetlar
  `calm/page_assets.html`; eski shablondagi `extra_head`/skriptlar bo'lsa ko'chiriladi. View o'zgarmaydi.
- **Eskiz tartibi:** sarlavha "Imtihonlar" → izoh qatori "Ro‘yxatni ochish urinishni boshlamaydi. Taymer faqat
  imtihonni boshlaganingizda yuradi." → har imtihon **karta**: nom, ostida "tur · N bo‘lim · M daqiqa · O‘tish
  bali P%", o'ngda holat belgisi; pastida "A / B urinish ishlatildi" va bitta asosiy tugma.
- **Kontekstda bor** (`exams` ro'yxati, har `exam`): `title`, `course.title`, `get_exam_type_display`,
  `section_count`, `passing_score`, `max_attempts`, `attempts_used`, `attempts_left`, `latest_attempt`
  (`is_completed`), `latest_result` (`score`, `passed`, `is_reviewed`), `id`; shuningdek `minutes` — eski shablonda
  qanday hisoblanayotganini o'qing va aynan shuni ishlating.
- **Qilinadi:**
  1. Eski shablonni to'liq o'qing; undagi **har shart va har havola** (`exam_detail`, `exam_result`,
     `my_courses`) yangi shablonda saqlanadi — faqat joylashuv o'zgaradi.
  2. Holat belgisi eski shartlardan: natija tekshirilgan va o'tgan → "O‘tdingiz · S%" (ko'k); tekshirilgan,
     o'tmagan → "O‘tmadingiz · S%" (qizil); topshirilgan, tekshirilmagan → "Tekshiruv kutilmoqda"; boshlangan,
     tugallanmagan → "Davom etmoqda"; aks holda belgi yo'q.
  3. Tugma: tugallanmagan urinish → "Davom etish"; natija bor → "Natijani ko‘rish"; urinish qolgan → "Imtihonni
     ochish" (shartlar va boshlash `exam_detail` sahifasida — eskizdagi "Shartlar" bloki shu yerda chizilmaydi).
  4. Bo'sh holat: imtihon yo'q bo'lsa eski matn va `my_courses` havolasi.
  5. Kartalar uchun yangi klass kerak bo'lsa `calm-pages.css`ga `d2-exam-card` (ramka, `--az-radius-lg`,
     `--az-space-6`).
- **Chizilmaydi:** "Yakuniy imtihon hali yopiq" shartlar ro'yxati (kontekstda yo'q), kurs · guruh satri
  (bir nechta kurs bo'lishi mumkin — kurs nomi karta ichidagi izohda), "Ustozga yozish".
- **Test:** imtihon markazi testlari turgan modulga (`courses` ichida `exam_center` bo'yicha qidiring): ON'da
  `data-calm-page="exam-center"`, to'rt holatning belgisi va tugmasi, OFF o'zgarmagan, so'rov soni teng.

### K6 — Imtihon natijasi (`Natija.dc.html`)

- **Haqiqiy:** `calm/exams/result.html` hozir faqat kengaytma. **To'liq yangi shablon**, ramka
  `frontend_v1/calm/platform.html`.
- **Eskiz tartibi:** orqaga "Imtihonlarga qaytish" va "kurs · imtihon" izohi → ikki holatdan biri:
  (a) tekshiruv kutilmoqda: sarlavha "Ustoz tekshiruvi kutilmoqda" + izoh; (b) tekshirilgan: **natija kartasi**
  (katta foiz, "O‘tdingiz"/"O‘tmadingiz", "O‘tish bali P%. Ustoz tasdiqlagan, sana") → "Bo‘limlar" (har bo'lim
  qatori: nom, ball / maksimal, izoh) → "Ustoz izohi" → "Javoblaringizga izohlar" → pastda bitta asosiy tugma.
- **Kontekstda bor:** `result` (`score`, `passed`, `is_reviewed`, `passing_score`, `review_notes`, `reviewed_at`,
  `details_unavailable`), `attempt` (`attempt_number`, `completed_time`), `exam` (`title`, `max_attempts`),
  `course.title`, `duration_minutes`, `section_reviews[]` (`section.title`, `section.get_section_type_display`,
  `section.max_score`, `awarded_score`, `feedback`), `feedback_answers[]` (`question.text`, `question.points`,
  `question.exam_section.get_section_type_display`, `awarded_score`, `grader_feedback`), `can_retake`,
  `remaining_attempts`, `course_certificate`.
- **Qilinadi:**
  1. Eski shablonni to'liq o'qing; har shart (`result.details_unavailable`, `is_reviewed`, `can_retake`,
     `course_certificate`) va havola (`exam_center`, `exam_detail`, `certificate_detail`, `certificates`,
     `course_detail`) saqlanadi.
  2. Tekshirilmagan holatda **ball ko'rsatilmaydi** (eski shablon shunday qilsa — aynan saqlang; bu rostlik
     qoidasi).
  3. Bo'limlar va izohlar boshqaruvdagi `d2-admin-rows--plain` ga o'xshash oddiy qatorlar — `calm-pages.css`da
     mavjud `d2-sketch-row`/`d2-sketch-list` dan foydalaning.
  4. Pastki tugma eski mantiqdan: qayta topshirish mumkin → "Qayta topshirish" (`exam_detail`), sertifikat bor →
     "Sertifikatni ko‘rish", aks holda "Imtihonlarga qaytish".
- **Chizilmaydi:** "sizga xabar ham boradi" jumlasi (natija e'lonida bildirishnoma yuborilmaydi — reja §7),
  ustoz ismi (kontekstda yo'q bo'lsa).
- **Test:** natija testlari turgan modulda: ON'da `data-calm-page="exam-result"`, kutilayotgan holatda ball
  matni yo'q, tekshirilganida bo'lim qatorlari va izohlar, OFF o'zgarmagan.

### K7 — Chek holati (`Chek.dc.html`)

- **Haqiqiy:** `calm/checkout/status.html` hozir faqat `frontend_v1/checkout/status.html`ni kengaytiradi.
  **To'liq yangi shablon** (eski shablon qaysi ramkani ishlatsa o'shani — odatda `calm/platform.html`).
- **Eskiz tartibi:** sarlavha (holatga qarab) + bir satr izoh → **uch qadam** raqam bilan: 01 "Guruh va tarif"
  (guruh · tarif, summa / davr), 02 "Chek yuklandi" (vaqt · davr), 03 "Administrator tasdig‘i" → kutilayotgan
  holatda: izoh "Sahifani yopish mumkin: chek saqlangan." + tugmalar "Holatni yangilash", "Chekni ko‘rish" →
  tasdiqlangan holatda: "Keyingi qadam" kartasi va "Kurslarimga o‘tish".
- **Kontekstda bor:** `receipt` (`is_verified`, `kind`, `amount`, `discount_amount`, `promo_code_snapshot`,
  `plan_label`, `submitted_at`, `period_start`, `period_end`, `receipt_image`, `pk`,
  `enrollment.cohort.course.title`), `access_open`.
- **Qilinadi:**
  1. Eski shablonni to'liq o'qing; har shart va havola (`checkout_pending`, `receipt_file`, `my_courses`,
     `subscriptions`) saqlanadi. "Holatni yangilash" — shu sahifaning o'ziga havola (`checkout_pending`).
  2. Sarlavha: tasdiqlangan → "To‘lov tasdiqlandi"; aks holda "Chekingiz tekshirilmoqda". `access_open` sharti
     eski shablondagidek ishlatiladi.
  3. Uch qadam `ol` bilan; bajarilgan qadam raqami ko'k, kutilayotgani kulrang. Summa `|floatformat:"0g"`.
  4. Tasdiqlangan holatda asosiy tugma "Kurslarimga o‘tish" (`my_courses`), ostida "Cheklar tarixi To‘lovlar
     sahifasida" (`subscriptions`).
- **Chizilmaydi:** Telegram guruhiga havola va "Birinchi dars: sana" (kontekstda yo'q), "Administratorga
  yozish", "Natija chiqqach bildirishnoma keladi" (eski shablonda shunday va'da bo'lsa saqlang, bo'lmasa yozmang),
  "Faqat eskizda" almashtirgich.
- **Test:** `cohorts.test_frontend_v1_checkout`: ON'da `data-calm-page="checkout-status"`, ikki holat matni,
  begona chek 404 o'zgarmagan, OFF o'zgarmagan.

### K8 — Profil (`Profil.dc.html`) — faqat solishtirish

- **Haqiqiy:** `templates/frontend_v1/calm/profile.html` allaqachon alohida yozilgan (S5). Qayta yozilmaydi.
- **Qilinadi:** `tuzilish.py Profil.dc.html` chiqishi va etalon rasm bilan solishtiring. Eskiz tartibi: avatar +
  ism + guruh, o'ngda "Tahrirlash" → bio → uch ko'rsatkich (Daraja, XP, Nishon) → "Hisob" qatorlari (tarif →
  To‘lovlar; Telegram → Boshqarish; Sozlamalar → Ochish; Yordam → Ochish) → "Boshqa bo‘limlar" havolalari →
  "Hisobdan chiqish". Tartib yoki qator ko'rinishi farq qilsa — tuzating; farq bo'lmasa commit qilmang va
  hisobotda "mos" deb yozing.
- **Kontekstda bor:** `request.user` (`get_full_name`, `bio`, `current_level`, `total_xp`, `avatar`),
  `earned_badges`, `current_plan.name`, `telegram_linked`, `telegram_username`, `unread_notifications_count`.
- **Chizilmaydi:** tarif narxi va keyingi to'lov sanasi profil qatorida (kontekstda yo'q), guruh nomi (kontekstda
  yo'q bo'lsa).
- **Tegilmaydi:** chiqish formasi (`logout`, POST, CSRF), ustoz uchun shartlar (`teacher_cohorts`,
  `teacher_grading`).

### K9 — Ochiq bosh sahifa (`Landing.dc.html`)

- **Haqiqiy:** `/` mehmonlar uchun. CALM ramkasida hozir editorial `index.html` ishlaydi.
- **Qilinadi:** `calm/index.html` alohida shablon. Kirish matni va amallar chapda, owner yuklagan video yoki rasm
  o‘ngda; media yo‘q bo‘lsa bo‘sh karta chiqmaydi. Amallar: amaldagi tariflar sahifasi va shu sahifadagi kurslar
  bo‘limi. Sozlangan va navigatsiya tekshiruvidan o‘tgan Telegram havolasi ko‘rsatiladi.
  `Qanday ishlaydi` mavjud qadamlarni chiziqli ustunlarda, `Kurslar` mavjud nom, daraja va dars sonini yassi
  qatorlarda chizadi. Kurs tafsiloti tugmasi o‘ngda, telefonda pastda. Yakunda mavjud CTA saqlanadi.
- **Tegilmaydi:** mehmon chegarasi, owner matnlari, daraja filtri (`GET`, `level`), tasdiqlangan raqamlar va fikrlar,
  Journal, Turkiyada o‘qish, Biz haqimizda, navigatsiya va footer. Shablon mavjud kontekst bilan ishlaydi.
- **Farqlar:** tilga oid dars parchasi, o‘xshash so‘zlar va kabinet namunalari uchun Landing proyeksiyasida
  tasdiqlangan kontent yo‘q. Narx kartalari uchun tariflar ro‘yxati kontekstda yo‘q, ularni amaldagi tariflar
  sahifasi ko‘rsatadi. Owner belgilagan qadam va kurslar soni eskizdagi namuna soniga cheklanmaydi.
  Telefonda ro‘yxatdan o‘tish umumiy CALM menyusida. Yakuniy CTA umumiy footer oldida qoladi.
- **Test:** `frontend.test_public_editorial`, `frontend.test_public_content` va `frontend.test_public_a11y`.
  CALM yoqilgan va o‘chiq javoblar, so‘rov soni, amallar, bo‘sh holat va telefon kengligi tekshiriladi.

### K10 — Katalog (`Katalog.dc.html`)

- `/courses/` sahifasida sarlavha, qidiruv va filtr qatori, natija soni, muqovali kurs kartalari va sahifalash.
- **Farqlar:** Daraja ochilmasi bir nechta darajani tanlashni saqlaydi. GET shakli “Qo‘llash” bilan
  yuboriladi. Narx va muddat haqiqiy taklifdan chiqadi. Yuklangan muqova bo‘lmasa kurs darajasi ko‘rinadi.
- **Test:** flag OFF, bir nechta filtr, normallashgan qaytish havolasi, yashirin kurs va so‘rov pariteti.

### K11 — Kurs tafsiloti (`KursTafsilot.dc.html`)

- Kurs sarlavhasi va qisqa taklif yonma-yon. Keyin mavjud video, ochiladigan dastur, baholash va o‘qituvchi,
  sotuvdagi tariflar va foydalanuvchiga mos keyingi qadam.
- **Farqlar:** video, sertifikat sharti va aloqa ma’lumoti faqat mavjud bo‘lsa ko‘rinadi. Narx va muddat
  taklifdan olinadi. Sertifikat namunasiga ommaviy havola va eskizdagi demo rol almashtirgich ko‘rsatilmaydi.
- **Test:** flag OFF, dastur va taklif havolasi, so‘rov pariteti.

### K12 — Kirish (`Kirish.dc.html`)

- Ixcham header/footer, 400px shakl, kirish va ro‘yxatdan o‘tish tablari, parolni ko‘rsatish, tiklash havolasi
  va kanonik Telegram paneli. Ro‘yxatdan o‘tish va parolni tiklash mavjud shakllari bilan shu ramkada ochiladi.
- **Farqlar:** ro‘yxatga olish holati va yordam havolasi loyiha sozlamalariga bog‘liq. Xato, tasdiq va Telegram
  kod oqimlari mavjud endpointlardan foydalanadi.
- **Test:** renderer matritsasi, `next`, CSRF, parol ko‘rsatish va Telegram paneli.

### K13 — Sertifikatlar (`Sertifikatlar.dc.html`)

- Natijalarim tablari, berilgan sertifikatlar qatori, hujjat va ballar ilovasi havolalari, mavjud nishonlar.
- **Farqlar:** kelgusi sertifikat progressi bu sahifaning kanonik kontekstida yo‘q. Bo‘sh holat va amaldagi
  tekshirish havolasi saqlanadi.
- **Test:** flag OFF, o‘quvchiga tegishli hujjat va ilova, so‘rov pariteti.

### K14 — Davomat (`Davomat.dc.html`)

- Natijalarim tablari, guruh va oy filtri, oy strelkalari, kalendar, oy xulosasi va kunlar bo‘yicha qaydlar.
- **Farqlar:** kanonik kunlik holatlar ko‘rinadi. Eskizdagi uch bosqichli dars belgilari CLASSBOOK-01 doirasida.
  Guruh, oy va yil parametrlari amaldagi GET shaklida saqlanadi.
- **Test:** flag OFF, ruxsatli guruh, oy filtri, kunlik jamlanma va so‘rov pariteti.

### K15 — Sozlamalar (`Sozlamalar.dc.html`)

- Mavjud to‘rtta tab saqlanadi. Hisobda profil rasmi, shaxsiy ma’lumot, parol va tema bir ustunda.
- **Farqlar:** parol Hisob tabida. Maxfiylik, To‘lov va AI repetitor mavjud servis ma’lumotlari va shakllari
  bilan ishlaydi. Eskizdagi alohida demo boshqaruvlari uchun endpoint qo‘shilmagan.
- **Test:** flag OFF, avatar, profil reviziyasi, parol shakli va sozlama tablari.

### K16 — Ustoz bosh sahifasi va o‘quv jarayoni

- `UstozBosh`, `Guruhlar`, `Guruh`, `UstozOquvchilar`, `UstozKurslar`: ustoz bosh sahifasi, guruh
  kartalari, guruhdagi o‘quvchilar, dars ruxsati, davomat va kurs kartalari. Guruh bo‘limlari mavjud uchta
  manzil orqali ochiladi. Yopiq guruhda yozish tugmalari chiqmaydi.
- **Farqlar:** bosh sahifada haqiqiy ochiq sessiya ko‘rsatiladi; sessiya yo‘q paytda dars rejasi ochiladi.
  Dars jadvali ko‘rinishi va mavjud bo‘lmagan hisoblar chizilmaydi. O‘quvchilar ism, a’zolik sanasi va
  oxirgi dars faolligi bo‘yicha saralanadi. Davomat bir darsga amaldagi holat bilan olinadi.
- **Test:** kurs va guruh ko‘lami, holat filtri, yopiq guruh, kanonik davomat va dars ruxsati.

### K17 — Tekshiruv, vazifa va imtihon

- `Oqituvchi`, `Tekshirish`, `UstozImtihon`: o‘quvchi va ish nomi bo‘yicha yassi navbat, vazifa va
  javobning ketma-ket o‘qish oqimi, ochiladigan imtihon bo‘limlari va alohida natijani e’lon qilish qismi.
- **Farqlar:** kurs va holat filtrlari ochiladigan blokda. Topshiriq qarori, XP va tasdiq amaldagi shaklda.
  Imtihon bo‘limining ochilmasi saqlangan balni ko‘rsatadi. Qoralama mustaqil saqlanadi va e’lon qilishda faqat
  saqlangan ballar qo‘llanadi.
- **Test:** navbat va qaytish havolalari, shaxsiy javoblar, qoralama va e’lon qilish shakllari.

### K18 — Ustozning Classbook sahifalari

- `UstozDars`, `UstozMashqlar`, `UstozMashq`: dars rejasi, mashqlar banki, mashq yaratish va tahrirlash,
  jonli boshqaruv va mashq natijalari. Darsda joriy yoki navbatdagi mashq va haqiqiy javob muddati ko‘rinadi.
- **Farqlar:** mashq matnini jonli ko‘rish faqat savol matnini chizadi. Variantlar va kalit amaldagi matn
  sintaksisida saqlanadi. Eskizdagi alohida proyektor ekrani, kodsiz javob konstruktori va uch bosqichli
  davomat CLASSBOOK-01 uchun ochiq. Telegram jo‘natish tayyorlovdan ajratilgan amaldagi sessiya amallarida.
- **Test:** bank filtrlari, revision tokenlar, snapshot va javob kaliti maxfiyligi, mashq va sessiya amallari.

### K19 — Da’volar dalili va xizmat holatlari

- `AdminDalil`da jamlanma, izohli qatorlar va ochiladigan formalar bor. Tasdiqlangan dalil, rozilik va e’lon
  amallari mavjud yozuvlar hamda ruxsatlar orqali ishlaydi.
- `Xizmat` eskizidagi 403, 404, 500, texnik ishlar va oflayn holati umumiy ixcham ramkada. CSRF rad javobi ham
  shu ramkadan foydalanadi. 500 shabloni bazadan mustaqil. Oflayn sahifasi lokal shrift bilan va tizim
  mavzusiga qarab chiziladi.
- Holat va tugmalar HTTP javobi hamda xavfsiz qaytish yo‘liga bog‘liq. Eskizdagi holat va mavzuni
  almashtirish vositalari namuna uchun.

### K20 — Ochiq sayt

- `Haqida`, `Huquq`, `Blog`, `BlogMaqola`, `Sit`, `SitRoyxat`, `SitUniver`. Haqida sahifasida usul va
  jamoa, huquqiy sahifada hujjat tanlovi va maqola, Blogda yassi ro‘yxat, SIT’da qabul ma’lumotlari hamda
  dasturlar bosqichlari eskizdagi tartibda.
- Usul, jamoa, nashrlar va qabul statistikasi saqlangan ma’lumotlardan olinadi. Huquqiy hujjat hali nashr
  qilinmagan bo‘lsa 503 qaytadi. SIT katalogining yettita filtri, Blogdagi teg, izoh va olqish saqlanadi.
  Dasturlar bosqichlari klaviatura bilan almashtiriladi.

### K21 — O‘quvchi va kirish

- `AI` va uning `XabarTel` mobil holati, `AITanishuv`, `Jonli`, `Yangi`, `Imtihon`, `Bildirishnomalar`,
  `Reyting` va `Yordam`. Xabarlarda chapda ruxsatli suhbatlar va o‘ngda yozishma, telefonda navbat bilan
  bitta panel. Imtihonda vaqt, savollar xaritasi va savolma-savol yurish. Jonli darsda joriy holat va mashq.
- AI bilan tanishuv amaldagi suhbat yaratish formasidan foydalanadi. Imtihon taymeri, saqlash va
  topshirish mavjud server holatiga bog‘liq. Reytingda guruh filtri saqlanadi. Yordamda faqat nashr etilgan
  savol-javoblar va sozlangan aloqa ko‘rinadi. `Yangi` kursga yozilmagan o‘quvchida tavsiyalar uchun
  amaldagi `recommended_courses` proyeksiyasini ishlatadi. Shu holatda ko‘pi bilan bitta qo‘shimcha so‘rov
  bajariladi.

### K22 — Boshqaruv

- `AdminAI`, `AdminBrend`, `AdminDars`, `AdminDizayn`, `AdminHolat`, `AdminImtihon`, `AdminKontent`,
  `AdminKurs`, `AdminMateriallar`, `AdminQidiruv`, `AdminSayt`, `AdminSitMuharrir`, `AdminSozlamalar`,
  `AdminTest`, `AdminTopshiriq`, `AdminXodimlar` va `Guruh`ning admin holati. Kurs modullar ro‘yxatida
  ochiladi. Tahrirlash va ko‘rish panellari, kurs va guruh tanlovi, hujjat nashri va material amallari
  amaldagi formalar orqali ishlaydi.
- Brend va landing muharriri mavjud sozlamalarni ko‘rsatadi. Landing dastlab birinchi ekran
  bo‘limida ochiladi. Imtihonni tahrirlash amaldagi urinishlar bo‘lganda yopiq, xodimlar sahifasida mavjud
  rollar va filtrlash ishlaydi. Admin bosh sahifasidagi dars jadvali va chek navbati jamlanmasi
  DASHBOARD-01 doirasida.
- 23 admin yo‘nalishi flag o‘chiq va yoqilgan holatlarda taqqoslandi. POST manzillari va maydon
  nomlari teng, yangi ko‘rinish so‘rovlar sonini oshirmaydi. Django formalaridagi yorliq, identifikator va
  tavsif bog‘lanishlari ham tekshirildi.

### Sahifasi yo‘q yoki kirish yopiq eskizlar

- **Mashqlar** (`Mashqlar.dc.html`) va **Materiallar/Kutubxona** o'quvchi uchun alohida ro'yxat sahifasi sifatida
  saytda yo'q: mashq va materiallar dars ichida (`lesson.html`, `?tab=homework|quiz|materials`). Yangi view
  qo'shilmaydi; bu ikki eskiz uchun karta yo'q. Dars ichidagi mashq ko'rinishi K3 doirasida.
- **AdminXabarlar** (`AdminXabarlar.dc.html`) uchun `/backoffice/chats/` amaldagi ruxsat siyosati bo‘yicha
  403 qaytaradi. Bu yo‘nalishda yangi sahifa yoki xabarlarni o‘qish vakolati ochilmagan.
