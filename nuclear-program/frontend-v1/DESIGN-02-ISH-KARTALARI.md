# DESIGN-02 — sahifa ish kartalari

**Holat — 2026-11-15.** Bu hujjat [port rejasini](DESIGN-02-CALM-PORT-PLAN.md) bajariladigan topshiriqlarga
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
| K1–K4 (quyida) | Karta tayyor | o'quvchining asosiy yo'li |
| Qolganlar | Karta yozilmagan | navbat: Mashqlar, Imtihonlar, Natija, Chek, Profil, Landing, Katalog, KursTafsilot, Kirish |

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
