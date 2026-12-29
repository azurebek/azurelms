# AzureLMS — Marinebook (loyiha kundaligi)

Bu fayl loyihaga qo'shilgan har major contribution'ning xronologik yozuvi. Yangi yozuv **eng yuqoriga** qo'shiladi (teskari xronologik) — yangi agent faylni ochishi bilan eng so'nggi holatni darhol ko'radi.

**Format:**
```markdown
## YYYY-MM-DD [Agent nomi]: Qisqa sarlavha

Qisqa izoh (2-4 jumla) — nima qilindi va nima uchun muhim.

- Branch: `<branch-nomi>` yoki `main`
- Commitlar: `abc1234`, `def5678`
- Test holati: <pass/fail soni>
- Davom etilishi kerak: <agar bor bo'lsa>
```

---

## 2026-12-29 [Claude Code] — Yangi Azure logosi

- Owner so‘rovi. Lokal saytda Boshqaruv → Brend maydonlari to‘ldirildi: asosiy (ko‘k), to‘q fon
  uchun (oq), kvadrat belgi va favicon; manba `azure-brand-kit/` (repoda yo‘q). Boshqa muhitda
  shu bo‘limdan qayta yuklanadi: rasm bazada va `media/`da, kodda emas.
- Lojuvard telefonda to‘q ko‘k menyuni va kirish sahifasi tepasini saqlaydi: `lojuvard/brand.html`
  kichik ekranda “Qorong‘i fon uchun logo”ni oladi. U yuklanmasa, asosiy logo och fonda chiqadi.
- Test: `frontend` 365, `users` 459 OK, `node --test` 254/254, `check` toza; brauzerda 320–1440 px.
- Migratsiya yo‘q. Branch: `claude/brand-logo`

## 2026-12-29 [Claude Code] — Kirish sahifalarida forma osti soddalashdi

- Owner izohi: forma ostida yozuv ko‘p edi. Endi o‘tish havolasi va bitta yopiq qator
  “Maxfiylik va yordam”: ichida ma’lumot eslatmasi va uchta havola. Telefonda footer yo‘q; yopiq
  qator bo‘lmagan sahifalarda (tiklash natijasi, yopiq ro‘yxatdan o‘tish) faqat uch havola qoladi.
- Test: `frontend` 364, `users` 459 OK, `node --test` 254/254, `check` toza; brauzerda 12 holat × 9 o‘lcham.
- Migratsiya yo‘q. Branch: `claude/auth-less-noise`

## 2026-12-29 [Claude Code] — Bosh sahifa telefonda: sarlavha naqsh ustida

- Owner so‘rovi: telefonda (≤640 px) sarlavha, matn va tugmalar naqsh ustida turadi, so‘zli kataklar
  ko‘rinmaydi va fokus olmaydi. Tepa qism 393 px da 543 px edi, endi 340–360 px. Naqsh pastga
  qarab so‘nadi. Planshet va kompyuter o‘zgarmadi, muharrirdagi so‘zlar joyida.
- Test: `frontend` 364 OK, `node --test` 254/254, `check` toza; brauzerda 320–1440 px.
- Migratsiya yo‘q. Branch: `claude/hero-on-pattern`
- Davom etilishi kerak: haqiqiy telefonda ko‘rilmagan.

## 2026-12-29 [Claude Code] — Kirish sahifalari lojuvard prototipi bo‘yicha qayta ishlandi

- Kirish, ro‘yxatdan o‘tish (ochiq va yopiq), parolni tiklashning to‘rt sahifasi va tanishuv
  endi umumiy V1 bo‘laklari emas, `lojuvard/auth/` dagi o‘z shablonlarida. Kompyuterda o‘ngda
  naqsh devori va oyna: kirishda “Salom → Merhaba”, qolganida shu sahifaga oid qisqa yo‘riq.
  Telefonda tepada ikki qator naqsh va logo, keyin darhol forma.
- Telegram tasdig‘i kutilayotganda forma yashirinadi, faqat kod, qadamlar va tugma qoladi;
  bekor qilinsa forma qaytadi. Tanishuvda asosiy tugma endi suhbat, o‘tkazib yuborish ikkinchi.
- Owner izohlari bo‘yicha: ma’lumot eslatmalari bitta qatorda, bosilganda ochiladi (matn
  `activity_notices.py` da o‘sha-o‘sha); telefonda yon oyna matni yo‘q, footer guruhlari
  yopiq qator va bir vaqtda bittasi ochiladi. Footer uchun mavjud `data-footer-fold` ishlatildi: JS bo‘lmasa ochiq turadi.
- Tuzatildi: menyudagi faol bandning o‘ng chetidagi och chiziq (`inset` soya kasr kenglikda
  sizib chiqardi); kirish sahifalarida server xabari ikki marta chiqardi. Endi bir marta, oddiysi
  6 soniyada o‘zi yo‘qoladi, xato va ogohlantirish yopilguncha turadi (`notices.js`).
- Tuzatildi: AI suhbatida `[matn](/yo‘l)` xom matn bo‘lib chiqardi. Endi AI xabaridagi sayt ichki
  yo‘llari havola bo‘ladi, tashqi manzil va o‘quvchi yozgani matnligicha qoladi (`messageParts`).
- Dizayn studiyasidagi mavzu bu sahifalarda maydon va tugma shaklini o‘zgartirmaydi
  (`.lj-body` dagi `--dc-*`); maydon chizig‘i oq fonda 3:1 dan yuqori.
- Flag o‘sha-o‘sha: `public_lojuvard_v1`. Boshqa ko‘rinishlar, view, token, CSRF, `next` va
  cheklovlar o‘zgarmadi. Uslub alohida `lojuvard-auth.css` da, `auth.css` yuklanmaydi.
- Test: `frontend` 364, `users` 459, `core` 1256, `messenger` 240 — hammasi OK; `node --test` 254/254; `check` va
  `makemigrations --check` toza. Brauzerda 320–1920 px da sahifa yon tomonga surilmaydi.
- Migratsiya yo‘q.
- Branch: `claude/auth-pages-lojuvard`
- Davom etilishi kerak: haqiqiy telefonda ko‘rilmagan.

## 2026-12-29 [Claude Code] — Qolgan ochiq sahifalar ham lojuvard ko‘rinishida

- Kurslar, kurs, narxlar, biz haqimizda, huquqiy sahifalar, blog, Turkiyada o‘qish,
  kirish/ro‘yxatdan o‘tish/parol tiklash va sertifikat tekshiruvi bosh sahifa bilan bitta
  menyu, footer va uslubda. `public_lojuvard_v1` orqasida, default OFF; o‘chirilsa
  oldingi ko‘rinish qaytadi. Bosh sahifa o‘z flagida qoladi.
- Telefon alohida kompozitsiya: yupqa naqsh, rasm chapda turgan qator-kartalar, yonga
  suriladigan filtrlar, kurs sahifasida pastga yopishgan narx va yozilish tugmasi.
- 403/404/500, texnik ishlar, oflayn va CSRF sahifalari ham shu rangda. Ular bazasiz
  ishlashi kerak, shuning uchun flagga bog‘lanmagan: o‘zgarish hammaga ko‘rinadi.
- Tuzatildi: huquqiy matn, qo‘llanma va tarif davri konteksti endi CALM’ga ham beriladi;
  tarif belgilari bosh sahifaning kompyuter ko‘rinishida ham chiqadi.
- Test: `frontend`, `blog`, `sit`, `courses`, `subscriptions`, `aicontrol`, `users`, `core`
  4 parallel qismda, 2676 ta. Bittasi yiqildi: `subscriptions.test_catalog` migratsiya testi
  `courses` bilan bitta jarayonda yurganda yiqiladi, toza `main`da ham xuddi shunday;
  yolg‘iz o‘tadi. Node 251/251. Brauzerda 11 sahifa 320–1440 px da toshmaydi.
- Migratsiya yo‘q. CSS gzipda ochiq sahifada 17 KB, kirishda 18 KB.
- Branch: `claude/public-pages-lojuvard`
- Davom etilishi kerak: flagni yoqish owner qarori. Universitet va qo‘llanma lokal bazada yo‘q,
  ular namuna ma’lumot bilan tekshirildi.

## 2026-12-29 [Claude Code] — Bosh sahifaning telefon ko‘rinishi qayta qurildi

- Owner izohi: telefonda sahifa kompyuter ko‘rinishining cho‘zilgani edi. Endi
  640 px gacha alohida kompozitsiya: to‘liq kenglikdagi menyu, avval naqsh, keyin
  gap va yonma-yon tugmalar. Kurs, tarif, ustoz, qo‘llanma va fikrlar yonga suriladi.
  Lokal bazada 393 px da sahifa 8,2 ekrandan 4,6 ekranga qisqardi.
- Hero “rasm” varianti 1023 px gacha surat ustida matn bilan chiqadi.
- Tuzatildi: 320 px da yonga toshish; dizayn mavzusi sarlavha shriftini
  almashtirib yuborishi; guruh sanasidagi inglizcha oy nomi (`public_day`).
- CSS chegarasi 11 400 dan 12 000 ga ko‘tarildi, sabab telefon qoidalari.
- Branch: `claude/homepage-mobile`
- Davom etilishi kerak: hero va “Biz haqimizda” uchun haqiqiy suratlar owner’dan.

## 2026-12-29 [Claude Code] — Arizalar: sayt formasi va boshqaruv sahifasi

- Bosh sahifa bloklariga ariza formasi qo‘shildi: ism, telefon, kurs. Hisob
  ochilmaydi, JavaScript’siz ham ishlaydi. Xato bo‘lsa yozilgan matn saqlanib qoladi.
- `/backoffice/leads/`: ochiq, navbatdagi va yopilgan arizalar, holat, eslatma,
  qo‘ng‘iroq havolasi. Eskirgan oyna 409 oladi va boshqa xodimning eslatmasini
  ko‘rsatadi. Butunlay o‘chirish faqat superuserda.
- Himoya: bir telefon va kurs uchun bitta yangi ariza (baza cheklovi), IP chegarasi,
  tuzoq maydoni, CSRF. Ism, telefon va eslatma audit, bildirishnoma va
  Telegram’ga yozilmaydi. Ko‘rish `learner_pii_view` ruxsati bilan.
- Qabul qarori: `ADMIT — post-launch`, owner so‘rovi. Natija: hisob ochishga
  tayyor bo‘lmagan odam ham raqam qoldiradi. KPI: arizadan birinchi javobgacha vaqt.
  Yagona yozuv yo‘li `frontend/lead_service.py`. PUB-D2 defaulti shu qaror bilan bekor.
- Migratsiya `frontend.0030` bitta jadval qo‘shadi, eski ma’lumotga tegmaydi.
- `python manage.py test` (`core`, `frontend`, `users`, `sit`, `blog`, `bot`, `aicontrol`, 6 parallel
  qismda): 2457 ta sinov, 48 tasi o‘tkazib yuborildi. Birinchi yurishda ikkitasi
  yiqildi: `test_public_meta` yangi manzilni bilmasdi, tuzatildi; `test_runtime_gate`
  faqat `python -X utf8` bilan yiqiladi, odatiy buyruqda 17/17. Frontend 251/251.
- Brauzerda 375, 820, 1280 va 1440 px, yorug‘ va tungi mavzu: forma, xato, qabul,
  ro‘yxat, ariza oynasi, ikki oyna to‘qnashuvi, muharrirdagi namuna.
- Branch: `claude/homepage-leads`
- Davom etilishi kerak: maxfiylik siyosatida ariza formasi (ism, telefon) yozilishi
  va saqlash muddati owner qarori. “Guruhga yozildi” enrollment yaratmaydi.

## 2026-12-29 [Claude Code] — Bosh sahifa bloklari va muharriri

- Owner bosh sahifani `/backoffice/landing/blocks/`da bloklardan yig‘adi:
  tartib, matn, rasm, ko‘rinish. Yozganda qoralama o‘zi saqlanadi, o‘ng tomonda
  saytdagi shablonning o‘zi namuna bo‘lib turadi. Nashr sabab va tasdiq bilan
  chiqadi, tarixdan qaytarish mumkin. Eskirgan oyna yangi ishni bosib ketmaydi.
- Sahifa `playground/Fourteenth Trial` ko‘rinishida, `public_home_blocks_v1`
  orqasida (default OFF). O‘chirilsa oldingi bosh sahifa qaytadi, nashrlar qoladi.
- Qabul qarori: `ADMIT — post-launch`. Natija: owner bosh sahifani dasturchisiz
  yangilaydi. KPI: bosh sahifadan tarif yoki kurs sahifasiga o‘tish ulushi.
  Kanonik holat `HomePageState`/`HomePageVersion`, yagona yozuv yo‘li
  `frontend/home_service.py`; HTTP muharrir va ochiq sahifa uni iste’mol qiladi.
  Haftalik yuk oshmaydi: narx, kurs va sana o‘z bo‘limidan olinadi.
- Migratsiya `frontend.0029` faqat jadval qo‘shadi. Ochiq sahifa CSS’i gzipda
  10,4 KB, tashqi manba yo‘q.
- `python manage.py test` (`core`, `frontend`, `sit`, `blog`, `aicontrol`, 7 parallel qismda):
  1684 ta sinovdan 1641 tasi o‘tdi, 43 tasi o‘tkazib yuborildi. Frontend 251/251.
  Tizim va migratsiya tekshiruvlari toza.
- Brauzerda 375, 820 va 1440 px: yon tomonga toshish yo‘q. Saqlash, blok
  qo‘shish va surish, rasm yuklash, nashr, tarix, bekor qilish va ikki oyna
  to‘qnashuvi tekshirildi.
- `main`ga kutubxonalar PR’i qo‘shilgach jurnalning o‘zida conflict chiqdi, ikkala
  yozuv saqlandi. Kodda conflict bo‘lmadi.
- Branch: `claude/homepage-block-editor`
- Davom etilishi kerak: flagni yoqish owner qarori. Ariza bloki arizalar
  bo‘limidan keyin. Prototipdagi Unbounded shrifti repoda yo‘q, sarlavhalar
  Figtree’da.

## 2026-12-29 [Claude Code] — To‘rtta kutubxona zaifligi

- CI’dagi `pip-audit` yangi e’lon qilingan to‘rtta advisory topdi. pypdf 7.2.0,
  sqlparse 0.6.1 va ujson 6.0.0 ga ko‘tarildi. pypdf yuklangan PDF’ni o‘qiydi,
  shuning uchun uning zaifligi (CVE-2026-150312) platformaga bevosita tegadi.
- Pillow 13.0.0 (CVE-2026-137940) uchun tuzatilgan reliz yo‘q. Owner roziligi
  bilan reyestrga 2027-01-28 qayta ko‘rish sanasi bilan yozildi. Zaif
  `ImageMath` ishlatilmasligini `core.test_supply_chain_gate` qo‘riqlaydi.
- Yangi versiyalar bilan `ai`, `messenger`, `classbook`, `library`, `bot` va
  `core.test_supply_chain_gate`: 785 ta sinov, yiqilgani yo‘q.
- Branch: `claude/dependency-advisories-dec29`
- Davom etilishi kerak: Pillow’ning tuzatilgan relizi chiqqach ko‘tarish va
  istisnoni olib tashlash.

## 2026-12-19 [Codex] — To‘lov tasdig‘iga bitta xabar

- `f4b2da3` chek tasdig‘ida a’zolik statusidan keladigan ikkinchi
  bildirishnomani bostiradi. Tasdiq xabari chek raqami bilan bog‘lanadi.
  Web va botda birinchi to‘lov hamda takroriy tasdiq tekshirildi. Telegram
  ulangan hisob uchun bitta navbat yozuvi yaratildi.
- `python manage.py test cohorts subscriptions core.test_receipt_decisions core.test_audit_money_and_enrollment bot.tests.AdminReceiptActionTests bot.test_checkout_parity --noinput`
  281 ta sinovdan 275 tasi o‘tdi, 6 tasi o‘tkazib yuborildi. Tizim va
  migratsiya tekshiruvlari toza.

## 2026-12-15 [Codex] — Dashboardda tugatilgan darslar hisobi

- `aa71061` web, ustoz paneli, bot va Mini App’da tugatilgan darsni joriy
  kursdagi `LessonProgress`dan oladi. Bo‘sh kursda foiz ko‘rsatilmaydi.
  Davomat alohida sanaladi. Profil taxminiy soatlarni chiqarmaydi va daraja
  foydalanuvchi bildirgan qiymat sifatida belgilanadi.
- Eski boshqaruv panelidan taxminiy daromad, bitiruv foizi va talabga bog‘liq
  RAG skani olib tashlandi. Kurs tavsiyasi faol a’zolik bo‘yicha ommabop kurslar
  ro‘yxati sifatida ko‘rsatiladi.
- `python manage.py test users.test_dashboard_progress users.test_frontend_v1 core.tests.BackofficeDashboardTests core.test_dashboard_privacy --noinput`
  44 ta sinovdan 43 tasi o‘tdi. 1 ta PostgreSQL sinovi SQLite’da o‘tkazib yuborildi.
  Django tizim va migratsiya tekshiruvlari toza. Frontend 247/247.
- Edge’da Dashboard, Kurslarim, profil, Mini App kurslari, ustoz ro‘yxati va eski
  boshqaruv paneli 320/390/1280 px da tekshirildi. Yon tomonga toshish va JS
  xatosi kuzatilmadi. Dashboarddagi davomat havolasi ochildi.

## 2026-12-15 [Codex] — Imtihon va sertifikat uchun davomat

- `19c5e25` davomat yozuvi yo‘qligini alohida holat sifatida qaytaradi.
  Musbat minimum yozuv va yetarli foiz talab qiladi. 0% minimumda davomat
  shart emas. Oldingi guruhning shu kursga oid yozuvlari ham hisoblanadi.
- `python manage.py test courses.test_attendance_eligibility courses.tests.ExamEntryPolicyTests courses.tests.CertificatePolicyTests --noinput`
  9/9. Eski va CALM imtihon sahifasi, ikkala boshlash so‘rovi, davomatdagi
  o‘zgarishdan so‘ng qayta baholash va sertifikat yozuvi tekshirildi.
  `manage.py check --fail-level WARNING` va
  `manage.py makemigrations --check --dry-run --noinput` muvaffaqiyatli.

## 2026-12-14 [Codex] — Dashboard va Mini App kirishi

- `3ed429f` shaxsiy javoblarga `private, no-store` va `Vary: Cookie` qo‘llaydi.
  Dashboard, AI kvotasi va sozlamalar paneli GET/HEAD’da domen yozuvi yaratmaydi.
  Bildirishnoma o‘qilganini belgilash CSRF bilan himoyalangan POST orqali bajariladi.
- Mini App’da HMAC, brauzer challenge’i va CSRF tekshiriladi. Atomik tasdiq
  takroriy sessiyani bloklaydi. Faol bog‘lanish, rol va sessiya muddati har so‘rovda
  tekshiriladi. Dars, to‘lov va yordam sahifalariga brauzer orqali o‘tiladi.
- Yangi limitlar Operatsion sozlamalarda parol, sabab va tasdiq bilan saqlanadi.
  Lokal SQLite nusxasi tekshirildi, so‘ng `bot.0012` va `core.0014` qo‘llandi.
- `python manage.py test bot core.test_dashboard_privacy core.test_csp core.test_miniapp_runtime core.test_runtime_settings core.test_settings_readability users.test_registration_policy users.test_frontend_v1_settings users.test_frontend_v1_records frontend.test_public_route_registry frontend.test_public_response messenger.test_message_transport messenger.test_protocol --noinput`
  439 ta sinovdan 435 tasi o‘tdi, 4 tasi o‘tkazib yuborildi.
  `python manage.py test bot.test_miniapp_parity users.test_telegram_auth_method_split --noinput`
  35 ta sinovdan 34 tasi o‘tdi, 1 tasi o‘tkazib yuborildi.
  `node --test --test-reporter=dot tests/frontend_v1/*.test.mjs` 247/247.
- Edge’da 390 px da imzolangan sinov ma’lumoti bilan kirish va ichki menyular,
  mavjud sessiya hamda yangi brauzer orqali o‘tish tekshirildi. Haqiqiy Telegram
  Android, iOS va Desktop WebView reliz sinovi ochiq.
- `python manage.py test courses.test_exam_attempt_v1 frontend.test_legal_revisions core.test_csp core.test_dashboard_privacy frontend.test_public_response --noinput`
  97 ta sinovdan 88 tasi o‘tdi, 9 tasi o‘tkazib yuborildi. Imtihonda audio
  preview uchun CSP istisnosi ishlaydi va veb sahifa ramkaga ochilmaydi.

## 2026-12-14 [Codex] — Dars tarixi, kursga kirish, blog va SIT

- `52b08c8` Classbook’da dars boshlanganda amaldagi reja va ro‘yxatni saqlaydi.
  Web va Telegram yakunda shu sozlamalarni ishlatadi. CSV boshlang‘ich ro‘yxat,
  check-in va yakuniy belgini ko‘rsatadi. Eski darslarda avvalgi moslik oqimi saqlanadi.
- `0992888` chek tasdiqlanganda qabul va a’zolik holatini tekshiradi. Sinov chek
  tasdiqlanishidan oldin bloklangan kurs darsi tasdiqdan so‘ng ochilishini tekshiradi.
- `cc79736` blog studiyasiga tahrir reviziyasi, nashr tarixi, mustaqil qoralama va
  tarixdagi matnni qoralamaga tiklash imkonini qo‘shdi.
- `774fb9d` SIT’da universitet va dastur bo‘yicha murojaat, yuborish dublikatlarini
  yig‘ish, shaxsiy holat sahifasi, egasining javobi, bekor qilish va bildirishnomalarni qo‘shdi.
- Messenger’da `core.test_websocket_security`, `messenger.test_socket_access_recheck`,
  `messenger.test_message_transport` va `messenger.test_writer` origin, joriy ruxsat va
  qayta yuborish invariantlarini tekshirdi.
- `python manage.py test classbook.test_session_history sit.test_inquiries frontend.test_public_route_registry --noinput`
  16 ta sinovdan 15 tasi o‘tdi, PostgreSQL race testi SQLite’da o‘tkazib yuborildi.
  `node --test --test-reporter=dot tests/frontend_v1/*.test.mjs` 247/247.
  `manage.py check --fail-level WARNING` va `manage.py makemigrations --check --dry-run --noinput` toza.
- Edge’da 390 px va 1280 px da SIT murojaati, javob, bekor qilish va blog qoralamasini
  saqlash tekshirildi. Lokal SQLite nusxasi tekshirildi, so‘ng `blog.0003`, `bot.0011`
  va `sit.0003–0004` qo‘llandi.
- Classbook bosh sahifasidan yakunlangan dars hisobotiga qaytish uchta shablonda tekshirildi.
  `python manage.py test classbook.test_session_history classbook.test_frontend_v1 frontend.test_public_route_registry --noinput`
  38 ta sinovdan 36 tasi o‘tdi, 2 tasi SQLite’da o‘tkazib yuborildi. Edge’da 390 px va
  1280 px da hisobot va CSV havolasi ochildi.

## 2026-12-13 [Codex] — Faqat hero uchun fon

- `084fad1` bosh sahifaning to‘rtta ko‘rinishida fon rasmi yoki ovozsiz videoni birinchi bo‘lim ichida
  ko‘rsatadi. `core/landing_media_service.py` namuna, tasdiq, tarix, parallel tahrir va qaytarishni
  fon hamda yon media uchun alohida yuritadi. `frontend.0028` lokal zaxira tekshirilgach qo‘llandi.
- `python manage.py test core.test_landing_media core.test_landing_editor core.test_backoffice_navigation frontend.test_public_editorial frontend.test_public_budgets frontend.test_public_a11y frontend.test_public_route_registry core.test_backoffice_capabilities core.test_calm_admin_pages --noinput` 123/123.
  `node --test --test-reporter=dot tests/frontend_v1/*.test.mjs` 247/247. `manage.py check --fail-level WARNING`
  va `manage.py makemigrations --check --dry-run --noinput` toza.
- Edge’da lokal nusxada PNG va WebM, 1280/390/320px, yorug‘ va qorong‘i mavzu, shaffoflikni qayta
  yuklamay sozlash, video pauzasi va kamaytirilgan harakat rejimi tekshirildi.
- DESIGN-02 [PR #254](https://github.com/azurebek/azurelms/pull/254) orqali `e5887a4` bilan main’ga qo‘shildi.

## 2026-12-13 [Codex] — DESIGN-02 va joriy funksiyalar

- Owner so‘roviga ko‘ra `9499460` dizaynning `15dc457` holatini `main`dagi `82b3244` bilan birlashtirdi.
  Messengerda yuborish va o‘qilganlik, imtihonda savol navigatsiyasi va nashr, bosh sahifada matn va
  media, AI limitlarida tasdiqlash hamda xizmatlar holatida yo‘riqnoma yangi interfeysga ulandi.
- `python manage.py check --fail-level WARNING`, `python manage.py makemigrations --check --dry-run --noinput`
  va `git diff --check origin/main` toza. `node --test --test-reporter=dot tests/frontend_v1/*.test.mjs`
  247 ta testdan o‘tdi. [PR #254](https://github.com/azurebek/azurelms/pull/254) dagi Django kesimida
  311 sinovdan 303 tasi o‘tdi, 8 tasi o‘tkazib yuborildi.
- Edge’da 15 sahifa 1280, 390 va 320 px kenglikda tekshirildi. Jami 45 holatda CALM yuklandi va
  gorizontal toshish kuzatilmadi. Lokal baza nusxasi tekshirildi, so‘ng `courses.0028–0030` qo‘llandi.
  Telegram ichida haqiqiy qurilma ko‘rigi va production uchun yoqish alohida qoladi.

## 2026-12-13 [Codex] — Forma maydonlari va tugmalar

- `5cb9073` aloqa va to‘lov formasini bo‘limlarga ajratdi, bosh sahifa matni va media muharrirlarini mavjud forma komponentlariga uladi. Maxsus uslubi bor elementlar o‘z dizaynini saqlaydi. Boshqa maydonlar, tanlovlar va oddiy tugmalarga umumiy uslub beriladi.
- `python manage.py check --fail-level WARNING` va `python manage.py test core.test_site_settings core.test_landing_editor core.test_landing_media core.test_backoffice_navigation core.test_backoffice_acceptance frontend.test_public_budgets frontend.test_public_v1 frontend.test_public_route_registry --noinput` (63 ta o‘tdi).
- Edge’da eski va yangi backoffice qobig‘ida uchta muharrir 320, 390 va 1280 pikselda tekshirildi. 18 holatda yon tomonga chiqish kuzatilmadi. Kirish sahifasining uchta va checkout’ning ikkita ko‘rinishi umumiy uslubni yukladi. Yangi CSS siqilgan holda 754 bayt. V1 sahifalarining CSS chegarasiga 760 bayt qo‘shildi.

## 2026-12-13 [Codex] — B3.5 Bosh sahifa va PUB1.8b2 sozlamalari

- `5fe16d0` matn, tugma matni va qadam uchun yozuvsiz namuna, sabab, tasdiq, audit, parallel tahrirni tekshirish va qaytarishni qo‘shdi. Legacy, V1 va Editorial manzillari saqlandi.
- `f8fa418` hero media tekshiruvi, namunasi va xavfsiz qaytarish yo‘lini qo‘shdi. Eski fayl joyida qoladi. Edge’da PNG va WebM ko‘rildi, video V1 va Editorial sahifalarda yuklandi. Media yozish darvozasi owner uchun.
- `python manage.py test core.test_landing_media core.test_landing_editor frontend.tests frontend.test_public_content_policy frontend.test_public_route_registry core.test_backoffice_capabilities core.test_backoffice_navigation core.test_backoffice_acceptance core.test_upload_validation frontend.test_release_readiness --noinput` (157 ta). Fayl turi va takror saqlash yakuniy tuzatishidan keyin `python manage.py test core.test_landing_media core.test_upload_validation --noinput` (23 ta). `python manage.py check --fail-level WARNING`, `python manage.py makemigrations --check --dry-run --noinput`.
- To‘lov va aloqa [PR #270](https://github.com/azurebek/azurelms/pull/270) orqali `d3bb856`ga qo‘shildi. `a7bc385`dan so‘ng ruxsatlar va chek oqimi bo‘yicha 78 ta sinovdan 73 tasi o‘tdi, 5 tasi o‘tkazildi. Ikkala checkout sahifasi brauzerda tekshirildi. Productionda rekvizit yoki kontent almashtirilmadi.

## 2026-12-13 [Codex] — PUB1.8b2 Aloqa va to‘lov sozlamalari

- `0fdce62` owner telefon, email va karta ma’lumotlarini tasdiq bilan saqlaydigan sahifa qo‘shdi. Checkout, bot va reliz tekshiruvi bir xil rekvizitni oladi. Eski namuna va to‘liq bo‘lmagan rekvizitlar xaridorga ko‘rinmaydi.
- `python manage.py test frontend.test_public_route_registry core.test_site_settings cohorts.test_checkout_shows_where_to_pay frontend.test_release_readiness bot.test_checkout_parity bot.test_receipt_target bot.tests.EnrollmentFlowTests core.test_brand_control --noinput` (80 ta muvaffaqiyatli), `python manage.py check --fail-level WARNING`, `python manage.py makemigrations --check --dry-run --noinput`.
- `frontend.0025` bo‘sh defaultga o‘tadi va mavjud qiymatni saqlaydi. Sinovda faqat sun’iy rekvizitlar ishlatildi.

## 2026-12-13 [Codex] — Messenger ulanish, yetkazish va o‘qilganlik yakuniy tekshiruvi

- [PR #268](https://github.com/azurebek/azurelms/pull/268) `44dac72` bilan main’ga qo‘shildi. SQLite, PostgreSQL + Valkey va Docker hamda bog‘liqlik tekshiruvlari o‘tdi. [Tekshiruvlar](https://github.com/azurebek/azurelms/actions/runs/49028432202)
- Mahalliy bazaning zaxirasi tekshirildi va `0016`–`0020` migratsiyalari qo‘llandi. 31 xabarning mazmuni, muallifi, vaqti, fayl ko‘rsatkichi va eski o‘qilganlik maydoni saqlandi. Sakkiz xona va 30 xabar tartiblandi. `12`, `13`, `15` xonalarining kursi tasdiqlanmagani uchun ular alohida qoldi. Mahalliy baza `compatibility` rejimida.
- Mahalliy `python manage.py check_messenger_epoch`, `python manage.py reconcile_messenger_unread --limit 100`, `python manage.py check --fail-level WARNING` va `python manage.py showmigrations messenger` tekshirildi. Edge’da ikkita mustaqil sessiya bitta hisobda bir xil o‘qilmaganlar soniga keldi. [UX ko‘rigi](frontend-v1/MESSENGER-UX-REVIEW.md) uchta ekran kengligidagi xulosalarni saqlaydi.

## 2026-12-13 [Codex] — MSG1.2d O‘qilmagan xabarlar va yakuniy UX ko‘rigi

- `8fb12f1` xabarni joriy a’zolik davri va ko‘rilgan tartib raqamigacha o‘qilgan deb belgilaydi. Ikkinchi qurilma eski raqam bilan hisobni orqaga surmaydi. `reconcile_messenger_unread` eski va yangi hisobdagi farqlarni yozuvlarni o‘zgartirmay chiqaradi. Eski va yangi interfeys faylni qayta yuborganda bir xil raqamdan foydalanadi. Yangi ko‘rinish JavaScript o‘chiq holatda ham yaqindagi tarixni ko‘rsatadi.
- `python manage.py check --fail-level WARNING`, `python manage.py makemigrations --check --dry-run --noinput`, `node --test tests/frontend_v1/*.test.mjs` (198 ta), `python manage.py test messenger classbook users.tests users.test_ai_skill_preference frontend.test_public_route_registry core.test_realtime_sessions core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation core.test_health_endpoints bot.tests aicontrol.tests cohorts.tests core.test_worker_heartbeat core.test_seed_demo courses.test_public_offer --noinput` (609 ta, 11 tasi o‘tkazildi). Faylli SQLite bilan `python manage.py test messenger.test_watermarks messenger.test_writer.ConcurrentWriterTests messenger.test_delivery --noinput` (15 ta).
- Edge’da V2 sinovida ikkala ko‘rinish bo‘yicha uzilish, qayta yuborish, fayl, oddiy forma, fon tabi va sessiya yopilishi tekshirildi. Javobsiz WebSocket 90 soniyada yopildi. Ping olgan ulanish to‘rtta 30 soniyalik davrdan o‘tdi. [Messenger UX ko‘rigi](frontend-v1/MESSENGER-UX-REVIEW.md) uch sahifa va uch ekran kengligini qamraydi. Mahalliy baza nusxasida 31 xabar saqlandi va uch noaniq suhbat ajratildi.

## 2026-12-13 [Codex] — MSG1.2c Uzilishdan keyin tarixni tiklash

- `213d116` xona tarixidagi hodisalarni saqlaydi va ruxsatli oluvchiga faqat yangilanish belgisini yuboradi. Brauzer yo‘qolgan xabar, tahrir va o‘chirishlarni HTTP orqali tekshiradi. Yuborish tasdig‘i kechiksa ikkala ko‘rinishda avvalgi amal qayta yuboriladi. Alohida jarayon yetkazishni takrorlaydi.
- `python manage.py check --fail-level WARNING`, `python manage.py makemigrations --check --dry-run --noinput`, `node --test tests/frontend_v1/*.test.mjs` (198 ta), `python manage.py test messenger classbook users.tests users.test_ai_skill_preference frontend.test_public_route_registry core.test_realtime_sessions core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation core.test_health_endpoints bot.tests aicontrol.tests cohorts.tests core.test_worker_heartbeat core.test_seed_demo courses.test_public_offer --noinput` (603 ta, 10 tasi o‘tkazildi).
- Edge va alohida SQLite bazasida V2 ishga tushirildi. Guruh chatida ham eski, ham yangi ko‘rinishda ikki foydalanuvchining yuborishi, uzilishdan tiklanish, HTTP orqali takrorlash, fon tabidagi hisob va sessiya yopilishi tasdiqlandi. Asl baza nusxasidagi 31 xabar saqlandi. Ishga tushirish tartibi `deploy/README.md`da.

## 2026-12-12 [Codex] — MSG1.2b Xabarni bir marta yozish va tasdiqni tiklash

- `f5ad232` WebSocket, HTTP, oddiy forma, fayl, Telegram, AI javobi va onboarding xabarlarini `messenger/writer.py` orqali yozadi. Xabar, xona tartibi, amal tasdig‘i va yetkazish yozuvi bitta tranzaksiyada. Qayta yuborish asl natijani qaytaradi. Band identifikatorni boshqa mazmunga ishlatib bo‘lmaydi.
- `manage.py check --fail-level WARNING`, `manage.py makemigrations --check --dry-run --noinput`, `node --test tests/frontend_v1/*.test.mjs` (198 ta). `manage.py test messenger classbook users.tests users.test_ai_skill_preference frontend.test_public_route_registry core.test_realtime_sessions core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation core.test_health_endpoints bot.tests aicontrol.tests cohorts.tests core.test_worker_heartbeat core.test_seed_demo courses.test_public_offer --noinput` (596 ta, 10 tasi o‘tkazildi). `AZURELMS_TEST_FILE_DB=1 manage.py test messenger.test_writer.ConcurrentWriterTests --noinput` (2 ta). Tartib va vidjetning yakuniy tuzatishidan so‘ng `manage.py test messenger.test_writer messenger.test_message_transport messenger.tests.WidgetAiMessageTests bot.tests.WorkspaceServiceTests --noinput` (25 ta, 2 tasi o‘tkazildi).
- Mahalliy SQLite xotira nusxasida 31 xabarning oldingi maydonlari saqlandi. Sakkiz xona va 30 xabar tartiblandi. Uch xona egasi va kursi uchun tasdiq talab etiladi. Ikki marta bajarilgan sinovda bir xil natija olindi.

## 2026-12-12 [Codex] — MSG1.2a Kursga tegishli suhbatlar va maxfiylik

- `80f76eb` PostgreSQL qayta tekshiruvida qolgan ikki demo sinovi uchun qulfni faqat xona qatoriga chekladi. Mahalliy `manage.py test core.test_seed_demo --noinput` (9/9).
- `6c4961a` SQLite va PostgreSQL umumiy testlaridagi uchta xatoni tuzatdi. Demo tozalashda suhbat tarixi saqlanadi. Kurs tanlash sinovlari alohida bajariladi. `manage.py test core.test_seed_demo courses.test_public_offer messenger.test_policy --noinput` mahalliy muhitda 30 ta testdan o‘tdi.

- `bd4da33` bir kurs va bir o‘quvchiga bitta ustoz xonasini ajratadi. A’zolikdan chiqish, qaytish va ustoz almashganda ko‘rinadigan tarix chegarasi yangilanadi. Faqat shaxsiy AI xonasida savolga javob tayyorlanadi. Guruhdagi `@azure` avtomatik AI so‘rovi yubormaydi.
- `0018` versiya almashtirish yozuvlari uchun. Hozircha almashtirish bajarilmadi. Docker ishga tushish tekshiruvi va `sync_messenger_access` tartibi `deploy/README.md`da. Asl bazaga yozilmadi. Xotiradagi sinovda xabarlar soni o‘zgarmadi, noaniq suhbatlar saqlandi.
- `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput`, `node --test tests/frontend_v1/*.test.mjs` (198), `manage.py test messenger classbook users.tests users.test_ai_skill_preference frontend.test_public_route_registry core.test_realtime_sessions core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation core.test_health_endpoints bot.tests aicontrol.tests cohorts.tests --noinput` (549 ta, 8 tasi o‘tkazib yuborildi). Bo‘sh guruhlar uchun qo‘shimchadan keyin `manage.py test messenger.test_policy messenger.test_membership core.test_health_endpoints core.test_deploy_artifacts --noinput` (44 ta muvaffaqiyatli).

## 2026-12-12 [Codex] — MSG1.1d Xabarlarning tartibi va yetkazish tarixi

- `806242c` bilan `0017` eski xabarlarga soxta tasdiq bermasdan yangi ustun va jadvallarni qo‘shadi. Alohida sinovda eski matn, AI va fayl qatorlari saqlandi. Yozilgan ma’lumotni yo‘qotuvchi teskari migratsiya to‘xtaydi.
- `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput`, `node --test tests/frontend_v1/*.test.mjs` (198), `manage.py test messenger courses.test_exam_lifecycle_migration --noinput` (205 ta, bittasi o‘tkazib yuborildi). Faqat sinov bazasi ishlatildi.

## 2026-12-12 [Codex] — MSG1.1c A’zolik davrlari va eski ro‘yxatni solishtirish

- `3d4ecd6` bilan `backfill_messenger_memberships` qo‘shildi. Odatiy rejim yozmaydi. `--apply` tasdiqlangan eski a’zolar uchun vaqtinchalik davr ochadi. Noaniq xonalar hisobotda alohida qoladi. Ko‘rsatma `frontend-v1/MESSENGER-01-INTEGRITY.md`da.
- `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput`, `node --test tests/frontend_v1/*.test.mjs` (198), `manage.py test messenger --noinput` (200 ta, bittasi o‘tkazib yuborildi). Faqat sinov bazasi ishlatildi.

## 2026-12-12 [Codex] — MSG1.1b Xona va a’zolik sxemasi

- `01fea15` migratsiya `0016` bilan xona, a’zolik davri va versiya jadvalini qo‘shadi. Eski qatorlarda UUID vaqtincha bo‘sh. Yangi ma’lumot bo‘lsa sxemani orqaga qaytarish to‘xtaydi.
- `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput`, `node --test tests/frontend_v1/*.test.mjs` (198), `manage.py test messenger courses.test_exam_lifecycle_migration --noinput` (196 ta, bittasi o‘tkazib yuborildi). Faqat sinov bazasi ishlatildi.

## 2026-12-12 [Codex] — MSG1.1a Messenger tarixini ko‘chirishdan avval tekshirish

- `codex/msg11a-integrity`, kod `354b29d`. #260 uchala CI tekshiruvidan o‘tib `d34bb1b` bilan qo‘shildi.
- `manage.py audit_messenger --dry-run --json-output` xonalar, a’zolik, o‘qish vaqti, fayllar, AI topshiriqlari va tartibni tekshiradi. Yozish yoki ta’mirlash rejimi yo‘q. 10 ming xabarli sun’iy nusxa natijasi [tekshiruv yozuvida](frontend-v1/MESSENGER-01-INTEGRITY.md). Haqiqiy baza tekshirilmadi.
- Oflayn `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput` toza. `manage.py test messenger --noinput` 190/190. Superuser va umumiy chatdagi AI javoblarini tekshirish qo‘shilgach `manage.py test messenger.test_integrity --noinput` 4/4. `node --test tests/frontend_v1/*.test.mjs` 198/198. Migratsiya yo‘q.

## 2026-12-12 [Codex] — MSG1.0e suhbat tarixi va o‘qilganlik

- `codex/msg10e-visible-history`, kod `837bad8`. #259 uchala CI tekshiruvidan o‘tib `50d8139` bilan qo‘shildi.
- GET orqali xona, a’zolik va o‘qish belgisi yozilmaydi. Yangi AI qoralamasi aniq POST orqali boshlanadi. Ikkala shablon so‘nggi xabar ko‘ringanda CSRF bilan POST qiladi. O‘z xabari va o‘chirilgan xabar hisobga kirmaydi. Legacy barcha ruxsatli xonalarni va oxirgi 100 xabarni ko‘rsatadi. Yolg‘on faollik va o‘qilganlik belgilari olib tashlandi.
- Migratsiya yo‘q. Bu vaqtinchalik `through_message_id` va `last_read_at` mosligi. Teng vaqtlar uchun aniq chegarani, qurilmalararo xabarnoma va qayta a’zolikni MSG1.2d yakunlaydi. GET yoki send orqali o‘qilganlikni qayta yoqmang.
- Oflayn `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput` toza. `manage.py test messenger classbook users.test_ai_skill_preference frontend.test_public_route_registry core.test_realtime_sessions core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation bot.test_outbox_lease bot.test_outbox_miniapp_link aicontrol.tests --noinput` 404 tadan 396 o‘tdi, 8 skip. `node --test tests/frontend_v1/*.test.mjs` 198/198.
- Edge va Daphne alohida SQLite bazasida legacy va V1 ikki hisob bilan sinaldi. Yashirin tab holati sun’iy berildi. Qabul qiluvchi ko‘rmaguncha hisob musbat, ko‘rgach 0. V1 sessiya bekor qilingach yangi xabar yopiq qoldi.

## 2026-12-12 [Codex] — MSG1.0a3 WebSocket sessiyasi va cheklovlar

- `codex/msg10a3-sessions`, kod `7ea3207`. #258 barcha tekshiruvlardan keyin `f3f064e` bilan qo‘shildi.
- Messenger va Classbook sessiya kaliti, auth hash va faol hisobni buyruqda hamda jo‘natish oldidan tekshiradi. Valkey bir foydalanuvchiga jami 6 ta ulanish, 10 soniyada 30, daqiqada 180 kadr, xonada 10 soniyada 10, daqiqada 60 o‘zgartirishni nazorat qiladi. Lokal bitta jarayonda xotira keshi ishlaydi. Kesh ishlamasa yangi ulanish va yozish rad etiladi. Heartbeat va replay istisnosi keyingi bosqichlarda.
- Oflayn `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput` toza. `manage.py test messenger classbook core.test_realtime_sessions core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation bot.test_outbox_lease bot.test_outbox_miniapp_link aicontrol.tests --noinput` 384 tadan 376 o‘tdi, 8 skip. `node --test tests/frontend_v1/*.test.mjs` 198/198. Edge va Daphne alohida bazada eski hamda V1 shablonda ikki foydalanuvchi almashinuvi tekshirildi. V1 ochiq chatida sessiya o‘chirilgach keyingi xabar kelmadi va socket yopildi. Haqiqiy xizmatlar ishlatilmadi.
- Keyingi ish uchun egasi tanlovni agentga topshirdi. MSG-D1 bo‘yicha o‘quvchi va kurs juftligi tanlandi. MSG-D2 bo‘yicha guruh va shaxsiy suhbatda a’zolikdan avvalgi va a’zo bo‘lmagan davrdagi yozishmalar yopiq. MSG-D14 bo‘yicha bir foydalanuvchiga bir nechta mavzuli suhbat va bitta qayta ishlatiladigan bo‘sh qoralama, SmartForm alohida. Bu qarorlar shu kodda hali amalga oshirilmagan.

## 2026-12-12 [Codex] — MSG1.0a2 Messenger buyruqlarini tekshirish

- `codex/msg10a2-commands`, kod `708b6b5`. #257 uchala CI tekshiruvidan so‘ng `25c7423` bilan qo‘shildi.
- Legacy va V1 matn, ID, kontekst va amal tekshiriladi. Binary, noma’lum maydonlar, 4000 belgidan katta matn rad etiladi. V2 formati tekshiriladi, public room va receipt yozuvchisi ulanmaguncha socketda qabul qilinmaydi.
- ASGI va Caddy Messenger POST hajmini cheklaydi. Faqat aniq fayl yuklash yo‘li alohida. Tashqi proksi hali ishga tushirilmagan. Migratsiya yo‘q.
- Oflayn `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput` toza. `manage.py test messenger classbook core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation bot.test_outbox_lease bot.test_outbox_miniapp_link aicontrol.tests --noinput` 370 tadan 363 o‘tdi, 7 skip. Global HTTP sinovi qo‘shilgach `manage.py test messenger.test_protocol --noinput` 7/7. `node --test tests/frontend_v1/*.test.mjs` 198/198.

## 2026-12-12 [Codex] — MSG1.0a1 WebSocket kirish nazorati

- `codex/msg10a1-origin`, kod `b65a47f`. Barcha socketlarda cookie tekshiruvidan avval aniq Origin talab qilinadi. Lokal LAN va ngrok uchun mobile QA yo‘riqnomasi yangilandi.
- Dastlab runserver 1 MiB oldi. O‘zgarishdan keyin lokal Daphne runserver sinovida alohida ASGI hisoblagichi 65 536 baytni qabul qildi. 65 537 baytli bitta va ikki qismli xabar unga yetmadi, klientda 1006 kuzatildi. Staging va platforma jarayoni tekshirilmagan, deploy yo‘riqnomasida ochiq.
- Oflayn `manage.py check --fail-level WARNING`, `makemigrations --check --dry-run --noinput` toza. `manage.py test messenger classbook core.test_websocket_security core.test_deploy_artifacts core.test_private_media core.test_upload_validation bot.test_outbox_lease bot.test_outbox_miniapp_link aicontrol.tests --noinput` 364 tadan 357 o‘tdi, 7 skip. `node --test tests/frontend_v1/*.test.mjs` 198/198.
- Migratsiya yo‘q. Xatoda faqat aniq origin ro‘yxati tiklanadi.
- PR #257 tekshiruvining birinchi urinishida Django 6.0.8 uchun 9 ta yangi advisory chiqdi. CI hisobotidagi 6.0.11 patchiga o‘tildi. Istisno qo‘shilmadi. Shu versiyada pip check va yuqoridagi tekshiruvlar qayta o‘tdi.

## 2026-12-11 [Codex] — B3.1 AI limitlari, tarif va bonus auditi

Umumiy AI limitlari saqlanganda oldindan saqlangan model va qidiruv darajasi o‘z joyida
qoladi. Ega umumiy va tarif limitlarini, hisob yangilash hamda bonusni sabab kiritib,
oldindan ko‘rib va tasdiqlab yuboradi. Qamrov yoki ma’lumot o‘zgarsa, tasdiq qayta olinadi.
Yozuv va audit bitta tranzaksiyada. Eski bot amallari vebga olib boradi, Django adminning
AI sozlama, tarif, amal va shaxsiy kvota sahifalari ko‘rish uchun.

- Branch `codex/b31-audited-ai-limits`, kod `673ffbc`. Migratsiya yo‘q. A8 uchun
  mavjud provider, kvota va cheklov qoidalari ishlatiladi. A9 release gate ochiq.
- `manage.py check --fail-level WARNING` va `manage.py makemigrations --check --dry-run --noinput` toza.
- Oflayn `manage.py test core.test_ai_control_changes core.tests.BackofficeAIControlTests
  core.test_settings_readability core.test_control_center core.test_runtime_settings
  core.test_backoffice_capabilities frontend.test_public_route_registry aicontrol bot subscriptions
  --noinput` 432 testdan 423 tasi o‘tdi, 9 tasi muhitga bog‘liq skip. Ikki bir vaqtdagi
  bonus tasdig‘i PostgreSQL CI suite’ida tekshiriladi. `node --test tests/frontend_v1/*.test.mjs` 198/198.
- Edge’da alohida bazada va JavaScriptsiz umumiy/tarif limiti, model va effortning qolishi,
  bonus namunasidagi qamrov, tasdiq, audit tarixi va xizmatlar izohi tekshirildi.
  320 px’da bonus tasdiqlash paneli gorizontal toshishsiz ochildi.

## 2026-12-11 [Codex] — B3.2–B3.3 imtihon qoralamasi va savollar muharriri

Ustoz kursidagi imtihonni qoralamada saqlaydi, tarkibni tekshiradi, o‘quvchi namunasini ko‘radi va
ta’sirini tasdiqlab nashr qiladi. O‘qish va eshitish bo‘limlaridagi sakkizta savol turi, oddiy savollar,
audio va diagramma mavjud baholash tizimiga ulandi. Qoralama ro‘yxat, kirish, baho va sertifikat hisobiga
kirmaydi. Mavjud imtihonlar nashr etilgan holatda saqlanadi.

- `codex/exam-draft-authoring` branchi, kod commit `cc20883`. Oqimning yagona yozish xizmati imtihon
  qatori qulfi, reviziya va auditdan foydalanadi. Nashrga tayyor bo‘lmagan tarkib yopiq qoladi.
- Oflayn `manage.py check --fail-level WARNING` va `manage.py makemigrations --check --dry-run --noinput`
  toza. `manage.py test courses core.test_backoffice_exams core.test_backoffice_exam_authoring
  core.test_backoffice_return core.test_frontend_v1_exam_review core.test_frontend_v1_review
  core.test_private_media core.test_student_support_results core.test_student_support_return
  core.test_student_support_evidence_views core.test_demo_seed_exam frontend.test_public_route_registry
  --noinput` 603 ta testdan 587 tasi o‘tdi, 16 tasi skip.
- Yangi va ta’sirlangan yo‘llarning oxirgi kesimida 148 testdan 138 tasi o‘tdi, 10 tasi skip.
  `manage.py test courses.test_exam_content --noinput` barcha 4 testdan o‘tdi.
  `node --test tests/frontend_v1/*.test.mjs` 198/198.
- Edge’da alohida bazada qoralama yaratish, CKEditor orqali matn va savol qo‘shish, namuna va
  yozuvsiz javob maydonlari, tasdiqli nashr hamda nashrdan keyingi ko‘rish holati tekshirildi.
  Namuna 1280, 390 va 320 px’da gorizontal toshishsiz ochildi.
- `0028–0030` migratsiyalari eski imtihon, natija va sertifikat IDlarini saqlaydi. Qoralama yoki yangi
  faylga havola mavjud bo‘lsa tegishli migratsiyani orqaga olish bloklanadi. PostgreSQL’da bir vaqtda
  yuborilgan nashr amallari CI integration ishida tekshiriladi.
## 2026-12-10 [Codex] — DESIGN-02 / K19–K22 eskizlarini ko‘chirish

Da’volar dalili va beshta tizim holati yangi dizaynga o‘tdi. Ochiq saytning 7, o‘quvchi va kirishning 8 hamda
boshqaruvning 17 ekrani eskizdagi tuzilishga moslashtirildi. Mobil xabarlarda bitta panel ko‘rinadi, imtihonda
savollar orasida alohida yuriladi, kurs muharriri esa modullar ro‘yxatidan ochiladi.

- `codex/design-02-cards-2` branchidagi commitlar `a9f8a27`, `20c7dc2`, `1c083dc` va `28b78e9`.
- `manage.py check --fail-level WARNING` toza. Ta’sirlangan modullar bo‘yicha `manage.py test … --noinput`
  700 ta testning 688 tasi o‘tdi, 12 tasi skip. `node --test --test-reporter=dot tests/frontend_v1/*.test.mjs`
  247 ta testdan o‘tdi.
- Edge brauzerida 50 ta sahifa va holat 1280, 390 va 320 px’da gorizontal toshishsiz ochildi. 1280 va
  390 px’da etalon bilan yonma-yon ko‘rildi. Shakllar, mobil xabar navigatsiyasi, imtihon fokusi, SIT dasturlari
  tablari va kurs, dizayn hamda landing muharrirlari sinovdan o‘tdi. 50 holatning statik HTML tekshiruvida
  topilma yo‘q.
- Owner ko‘rigi, Telegram Mini App’ning haqiqiy telefon sinovi va S10 qabuli ochiq. Farqlar va
  amaldagi ma’lumot chegaralari [ish kartalarida](frontend-v1/DESIGN-02-ISH-KARTALARI.md#k19--davolar-dalili-va-xizmat-holatlari).

## 2026-12-10 [Codex]: DESIGN-02 / K16–K18 — ustoz maydoni

Ustoz bosh sahifasi, guruhlar, o‘quvchilar, kurslar, ishlarni tekshirish va Classbook ekranlari eskizga
moslandi. Jonli darsda joriy mashq, ochish yoki yopish amali va sessiya holati bir ekranda ko‘rinadi.
Proyektor ekrani, kodsiz javob muharriri va uch bosqichli davomat CLASSBOOK-01 doirasida.

- `codex/design-02-cards-2` branchi. K16 `72fb755`, K17 `9d73894`, K18 `4a2a0de`.
- `manage.py check --fail-level WARNING` toza. `manage.py test core.test_frontend_v1_directory
  core.test_frontend_v1_review core.test_frontend_v1_exam_review core.tests.TeacherPanelTests
  core.tests.TeacherScopeDefaultDenyTests classbook frontend.test_public_route_registry --noinput` —
  161 muvaffaqiyatli, 9 skip. Ochiq sayt, auth va hisob regressiya to‘plamida 167/167.
  `node --test tests/frontend_v1/*.test.mjs` — 245/245. `calm-teacher.css` gzip hajmi 2 909 / 3 600 bayt.
- Lokal sinov bazasida 17 sahifa va holat 1280, 390 va 320px’da tekshirildi. Filtrlar, davomat, darsni ochish,
  vazifa bahosi, imtihon qoralamasi va e’loni, mashq muharriri hamda jonli sessiya amallari ishladi.
  `a11y_probe` 17 HTML hujjatida ogohlantirish bermadi. Sinov real Telegram jo‘natmalarisiz bajarildi.
- Owner ko‘rigi, Telegram Mini App qurilma qabuli (S9) va dizaynning yakuniy S10 qabuli ochiq.

## 2026-12-10 [Codex]: DESIGN-02 / K10–K15 — olti sahifa eskizga moslandi

Katalog va Kurs tafsiloti alohida CALM shablonlarini oldi. Kirish ixcham auth ramkasi va mavjud Telegram
panelidan foydalanadi. Sertifikatlar, Davomat va Sozlamalar o‘zlarining amaldagi ma’lumotlari va shakllarini
eskizga mos tuzilishda ko‘rsatadi. Kunlik davomat va sertifikat uchun mavjud ma’lumot chegaralari ish kartalarida.

- Branch: `codex/design-02-cards-2`. Commitlar: K10 `09c0d96`, K11 `c9ae642`, K12 `b847181`,
  K13 `09a61bb`, K14 `5f94b9a`, K15 `ad5a613`.
- Test: `manage.py test frontend.test_public_editorial frontend.test_public_budgets frontend.test_public_a11y
  frontend.test_public_route_registry courses.test_public_catalog users.test_frontend_v1_auth
  users.test_frontend_v1_records users.test_frontend_v1_account users.test_frontend_v1_settings --noinput` —
  **177/177**. `node --test tests/frontend_v1/*.test.mjs` — **245/245**.
  `manage.py check --fail-level WARNING` va `git diff --check` toza.
- Brauzer: lokal sinov bazasida eskizlar bilan 1280/390px solishtirildi, 320px ham tekshirildi.
  Katalog filtrlari, kurs moduli, parolni ko‘rsatish va kirish, sertifikat havolalari, oy navigatsiyasi,
  avatar tanlash paneli, profilni saqlash va tema tekshirildi.
- Davomi: owner ko‘rigi; ustoz sahifalari hamda Telegram Mini App va S10 qabuli alohida turadi.

## 2026-11-27 [Codex]: DESIGN-02 / K9 — ochiq bosh sahifa eskizga moslandi

Landing CALM uchun alohida shablon oldi. Kirish qismi haqiqiy matn va mavjud media bilan, qadamlar chiziqli
ustunlarda, kurslar esa yassi qatorlarda ko‘rinadi. Amaldagi tariflar o‘z sahifasida ochiladi. Daraja filtri,
tasdiqlangan raqamlar va fikrlar, Journal va Turkiyada o‘qish mavjud proyeksiyadan chiqadi.

- Branch: `codex/design-02-cards-2`; K9: `8d85bd0`.
- Test: `node --test tests/frontend_v1/*.test.mjs` 245/245. `manage.py test frontend.test_public_editorial
  frontend.test_public_content frontend.test_public_a11y --noinput` 52/52. `manage.py check` va
  `git diff --check` toza. CALM yoqilganda so‘rov soni o‘zgarmadi, o‘chiq editorial javob baytlari teng.
- Brauzer: 1280/390px eskiz bilan solishtirildi, 320px ham tekshirildi. Gorizontal toshish va console xatolari
  yo‘q. Kurslar tugmasi ichki bo‘limga, tariflar tugmasi `/pricing/` ga olib bordi.
- Davomi: owner lokal `http://localhost:8000/` sahifasini mehmon sifatida ko‘radi. Keyingi karta Katalog.

## 2026-11-15 [Codex]: DESIGN-02 — T1 va K5–K8 ish kartalari yakunlandi

To‘lovlar tuzatishi, imtihonlar ro‘yxati, imtihon natijasi va chek holati eskizdagi sokin bir ustunli oqimga
moslandi; barcha eski holatlar, havolalar va renderer rollback chegarasi saqlandi. Profil desktop va mobil
etalon bilan qayta solishtirildi va mos bo‘lgani uchun K8’da kod o‘zgarmadi.

- Branch: `codex/design-02-cards-2`; kartalar: T1 `e45101f`, K5 `1fc07e3`, K6 `9a0ef8f`, K7 `bea8df5`;
  K8 uchun commit yo‘q.
- Test: to‘liq frontend Node **245/245**; imtihonlar **36/36**; checkout **32/32**; records/account **40/40**;
  `check` va `git diff --check` toza.
- Brauzer: K7 pending/tasdiqlangan holatlari 1280px va 390px’da, K8 profil 1280px va 390px’da tekshirildi;
  gorizontal overflow yoki console error/warning yo‘q. Lokal server `127.0.0.1:8000` da ochiq qoldirildi.
- Davom etilishi kerak: owner T1 va K5–K8’ni lokal ko‘radi; kartalarda yozilmagan domen qarori qabul qilinmadi.

## 2026-11-12 [Codex]: DESIGN-02 / S9 — Telegram Mini App CALM ramkasi owner ko‘rigiga tayyor

Mini-ilova eskizdagi kichik profil/bosh sahifa, real XP/kurs/dars ko‘rsatkichlari, tezkor plitkalar, Menyu va
to‘rtta pastki tab bilan CALM’ga ko‘chirildi. Darslar, Azure AI, bildirishnoma va boshqa bo‘limlar alohida
shablonda takrorlanmaydi: kanonik sayt sahifalari D7 bo‘yicha `tgmini` nomli ramkada menyusiz ochiladi;
Telegram BackButton/tema/deep-link auth va safe-area shu bitta shell’da ishlaydi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `895d66b`. Bosqich boshida `origin/main` merge bilan
  tekshirildi — branch ortda emas edi. Owner S8’ni 2026-11-12 da “davom et” bilan lokal ko‘rikdan qabul qildi.
- Rollback/kontrakt: `platform_calm_v1` OFF explicit/default home renderi baytga teng, eski entry/home/courses/AI/
  profile shablonlari aynan qoladi. Mini App sessiyasi canonical access/release/write qoidalariga imtiyoz bermaydi;
  query soni legacy’dan oshmaydi. Lokal preview production’dagi frame/CSP sessiya kontraktini takrorlaydi.
- Test: to‘liq `bot` — **260 OK (2 skip)**; bot/CSP/shell ta’sir kesimi — **67 OK**; to‘liq frontend Node —
  **239/239**; `check`, `makemigrations --check --dry-run`, statik a11y probe va `git diff --check` toza.
- Brauzer: 390px va 320px’da bosh sahifa/Menyu hamda canonical Darslar/Azure AI ramkasi ko‘rildi; parent
  `390/390`, `320/320`, child `360/360`, `305/305`, `data-mini` faol, ichki sidebar yashirin. Yangi console
  error/warning yo‘q. Edge’da lokal ko‘rik tabi ochiq qoldirildi.
- Asset: `calm-miniapp.css` **1 858/3 000**, `calm-miniapp.js` **1 209/1 500** gzip bayt; gradient/soya va
  eskizdagi namuna raqam/vaqt production’ga ko‘chmadi.
- Davom etilishi kerak: owner lokal Mini App’ni va haqiqiy Telegram qurilmasida initData/BackButton/theme/safe-area
  oqimini ko‘radi. Qabul qilsa S9 yopilib S10 yoqish/tozalash boshlanadi; `main`ga merge faqat S10 oxirida.

## 2026-11-12 [Codex]: DESIGN-02 / S8 — Ochiq sayt va kirish CALM ramkasi owner ko‘rigiga tayyor

Landing, katalog/kurs/tarif, Biz haqimizda, Blog/maqola, SIT va huquqiy sahifalar PUBLIC-02 dagi haqiqiy
kontekst va query kontraktini saqlagan holda 1200px sokin public ramkaga ko‘chirildi. Login, ro‘yxat,
onboarding va reset kanonik forma/CSRF/safe-next/Telegram oqimlari bilan 400px auth fokusiga tushdi; sertifikat
tekshiruvi minimal ma’lumotli alohida CALM shell oldi. Eskizdagi demo qutilar production ma’lumoti sifatida
ko‘chirilmagan — owner media yoki domen ma’lumoti yo‘q joy halol neytral/bo‘sh holatda qoladi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `34c438a`. Bosqich boshida `origin/main` merge qilindi —
  branch ortda emas edi. Owner S7’ni 2026-11-12 da “davom et” bilan lokal ko‘rikdan qabul qildi.
- Rollback/kontrakt: `platform_calm_v1` OFF explicit/default public renderi baytga teng. Public query/rost da’vo,
  SEO/cache/sitemap, auth CSRF/xato/safe-next/Telegram va verifier no-store/noindex/minimal projection o‘zgarmaydi.
- Test: public/auth/verifier Django to‘plami — **163 OK**; to‘liq frontend Node — **234/234**; `check`,
  `makemigrations --check --dry-run` va `git diff --check` toza.
- Brauzer: Landing, Katalog, Kurs va Kirish eskiz bilan yonma-yon ko‘rildi; 320px’da 10 ta public/auth route
  `scrollWidth=320`, console error/warning yo‘q. Kirish/ro‘yxat tablari va mobil parol ko‘rsatish nazorati bir
  qatorda. Asosiy server `127.0.0.1:8000` da ishlayapti.
- Asset: `calm-public.css` **2 676/3 600** gzip bayt; faqat 900/560px breakpointlar, gradient yo‘q.
- Davom etilishi kerak: owner S8’ni lokal serverda ko‘radi; qabul qilsa S9 Telegram mini-ilova shu branchda
  boshlanadi. `main`ga merge faqat S10 oxirida.

## 2026-11-11 [Codex]: DESIGN-02 / S7 — Boshqaruv CALM ramkasi owner ko‘rigiga tayyor

Ish stoli va Kurslar eskizdagi 820/720px o‘qish oqimiga ko‘chirildi; mavjud backoffice workspace va legacy
sahifalar esa bitta 232px sidebar, yassi tab/qatorlar va mobil besh slotli CALM ramkada saqlandi. Hech bir domen
writeri almashtirilmadi: course/student/capability, chek/tarif, AI/holat, sayt/brend/dizayn/kontent/SIT oqimlari
kanonik view va formalarda qoladi. Guruh sozlamasi endi haqiqiy ID bilan `/link_cohort ID` buyrug‘ini ko‘rsatadi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `d9b5d1f`. Bosqich boshida `origin/main` merge qilindi —
  branch ortda emas edi. S3–S6 moslik tuzatishini owner lokal ko‘rikdan keyin “davom et” bilan qabul qildi.
- Rollback/ruxsat: `platform_calm_v1` OFF renderi CSRF maskidan tashqari baytga teng; CALM unified-only hub’larni
  ochmaydi, `/backoffice/chats/` yopiq, capability va owner chegaralari o‘zgarmaydi.
- Test: backoffice ta’sir to‘plami — **280 OK**; yakuniy catalog/navigation kesimi — **22 OK**; to‘liq frontend
  Node — **230/230**; `check`, `makemigrations --check --dry-run` va `git diff --check` toza.
- Brauzer: Ish stoli, Kurslar, O‘quvchilar, Guruhlar, Cheklar, Sayt va dizayn, Sozlamalar desktopda ko‘rildi;
  Ish stoli/Kurslar 320px’da `scrollWidth=305` (viewport 320), besh mobil slot, console error/warning yo‘q.
  Guruh sozlamasida `/link_cohort 8` haqiqiy lokal ID bilan ko‘rindi.
- Asset: `calm-backoffice.css` **2 372/4 200** gzip bayt.
- Davom etilishi kerak: owner S7’ni lokal serverda ko‘radi; qabul qilsa S8 Ochiq sayt va kirish shu branchda
  boshlanadi. `main`ga merge faqat S10 oxirida.

## 2026-11-11 [Codex]: DESIGN-02 / S3–S6 — eskiz mosligi qayta tekshirildi

Owner ko‘rigida ichki CALM sahifalar eskizdan keng va kartochkali bo‘lib qolgani aniqlandi; shu sabab oldingi
S6 “owner ko‘rigiga tayyor” checkpointi qabul deb hisoblanmadi. O‘quvchi va ustoz dashboardlari eskizdagi
760px bitta qaror ustuniga qaytarildi, natija/hisob/tekshiruv sahifalari 640–820px fokus kengliklariga tushirildi,
Classbook bosh sahifasi va Mashqlar banki tabli yassi qatorlarga, tekshirish/jonli dars esa fokus ramkaga o‘tdi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `ae1802d`; bosqich boshida `origin/main` merge bilan
  tekshirildi — branch 0 commit ortda edi. Flag OFF V1/legacy shablon va asset yo‘lini o‘zgartirmaydi.
- Test: ta’sirlangan Django to‘plami — **130 OK (7 skip)**; to‘liq frontend Node suite — **227/227**;
  `check`, `makemigrations --check --dry-run` va `git diff --check` toza. Moslik testlari bir ustun, fokus ramka,
  eskiz kengliklari va bezak statistikasi qaytmasligini mahkamladi.
- Brauzer: Ustoz dashboardi, Classbook/Mashqlar banki, playbook muharriri va Guruhlar desktopda ko‘rildi;
  320px’da Guruhlar va playbook `scrollWidth=305` (viewport 320), console error/warning yo‘q.
- Asset: `calm-pages.css` **3 069/4 300**, `calm-account.css` **1 495/2 400**,
  `calm-teacher.css` **2 261/3 600** gzip bayt.
- Davom etilishi kerak: owner tuzatilgan S3–S6 ichki sahifalarni lokal serverda qayta ko‘radi; qabul qilsa S6
  yopilib S7 Boshqaruv shu branchda boshlanadi. `main`ga merge faqat S10 oxirida.

## 2026-11-10 [Codex]: DESIGN-02 / S6 — Ustoz maydoni owner ko‘rigiga tayyor

Ustoz bosh sahifasi, Tekshiruv navbati va yozma/imtihon tekshiruvi, Guruhlar/O‘quvchilar/Kurslar, Davomat,
dars ruxsatlari, Classbook dars tayyorlash/jonli boshqaruv va Mashqlar banki default-OFF CALM qatlamiga
ko‘chirildi. Mavjud course-scope, baholash/publish, davomat, lesson release, Telegram delivery va mashq javob
sintaksisi o‘zgarmadi; ustoz kurs muharriridagi amaldagi capability chegarasi kengaytirilmadi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `14392c7`; S5 owner tomonidan 2026-11-10 da
  “davom et” bilan qabul qilindi. Bosqich boshida `origin/main` merge bilan tekshirildi — yangi commit yo‘q edi.
- Renderer: CALM ustoz dashboardi, sakkizta teacher wrapper, sakkizta Classbook wrapper va faqat CALM’da
  yuklanadigan `calm-teacher.css`; Classbook preparation/live rendererlari flaglarni bitta snapshot’da o‘qib,
  CALM → V1 fallback qiladi. Flag OFF eski V1/legacy chiqishiga qaytadi.
- Test: S6 Django to‘plami — **102 OK (7 skip)**; to‘liq frontend Node suite — **224/224**; `check`,
  `makemigrations --check --dry-run` va `git diff --check` toza. Begona kurs/guruh, GET yozmasligi,
  stale/confirmation, javob kaliti maxfiyligi va learner/teacher chegaralari saqlandi.
- Brauzer: Bosh sahifa, Guruhlar, Tekshiruv navbati va Classbook desktopda `1265=1265`; 390px’da `375=375`,
  320px’da `305=305`; console error/warning yo‘q. `calm-teacher.css` **2 131 / 3 600 gzip bayt**.
- Davom etilishi kerak: lokal tabda ustozning yangi Classbook sahifasi ochiladi. Owner qabul qilsa S6 yopilib
  S7 Boshqaruv shu branchda boshlanadi; `main`ga merge faqat S10 oxirida.

## 2026-11-10 [Codex]: DESIGN-02 / S5 — Hisob va to‘lov owner ko‘rigiga tayyor

Profil, Sozlamalarning Hisob/Maxfiylik/To‘lov/AI repetitor bo‘limlari, Yordam, To‘lovlar, checkout va chek
holati default-OFF CALM qatlamiga ko‘chirildi. Profil o‘quvchi uchun haqiqiy tarif/Telegram holatini, ustoz uchun
esa to‘lovsiz rol yo‘llarini ko‘rsatadi; imzoli quote, serverdagi summa qayta hisobi, upload, receipt scope,
AI preference/memory va stale-form writer kontraktlari o‘zgarmadi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `6fbc66e`; S4 owner tomonidan 2026-11-10 da
  “davom et” bilan qabul qilindi. Bosqich boshida `origin/main` merge bilan tekshirildi — yangi commit yo‘q edi.
- Renderer: profil uchun haqiqiy kontekstli CALM sahifa, settings/help/subscriptions/checkout uchun to‘qqizta
  wrapper va faqat CALM’da yuklanadigan `calm-account.css`; flag OFF avvalgi V1/legacy chiqishiga qaytadi.
  Asset **1 482 / 2 400 gzip bayt**; faqat 900/560px breakpointlar.
- Test: S5 kengaytirilgan Django to‘plami — **162 OK (1 skip)**; to‘liq frontend Node suite — **220/220**;
  `check`, `makemigrations --check --dry-run`, a11y probe va `git diff --check` toza. Checkout GET yozmaydi,
  quote user/tarif/guruh/davrga bog‘langan va POST’da qayta hisoblanadi; owner-scope/private receipt saqlandi.
- Brauzer: Profil, Hisob, Maxfiylik, Yordam, To‘lovlar va Checkout 390px’da `375=375`, 320px’da `305=305`;
  desktop `1265=1265`, console error/warning yo‘q. Lokal haqiqiy checkout va tasdiqlangan, lekin access yopiq
  receipt holati yolg‘on va’dasiz ko‘rsatildi.
- Owner qabuli (2026-11-10): lokal ko‘rikdan keyin “davom et” dedi; S5 yopildi. S6 natijasi yuqoridagi yozuvda.

## 2026-11-10 [Codex]: DESIGN-02 / S4 — Natijalarim owner ko‘rigiga tayyor

Imtihonlar markazi, imtihon topshirish va natija, Sertifikatlar, sertifikat/ballar ilovasi, Davomat va Reyting
default-OFF CALM qatlamiga ko‘chirildi. Imtihon topshirish yon menyusiz fokus sahifasi, sertifikat esa mavzudan
qat’i nazar oq hujjat va neytral print ko‘rinishida; canonical attempt, publication, certificate, davomat va XP
qoidalari o‘zgarmadi. Natijalarim CALM tablari S4 doirasidagi `Davomat → Reyting → Sertifikatlar` bilan cheklangan.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `d2bfc0a`; S3 owner tomonidan 2026-11-10 da
  “davom et” bilan qabul qilindi. Bosqich boshida `origin/main` merge bilan tekshirildi — yangi commit yo‘q edi.
- Renderer: sakkizta `calm/exams|records|certificates` wrapper va internal-only `calm-pages.css`; flag OFF eski
  V1/legacy shabloniga qaytadi. `calm-pages.css` **3 058 / 4 300 gzip bayt**.
- Test: S4 Django to‘plami — **115 OK (7 skip)**; to‘liq frontend Node suite — **217/217**; `check`,
  `makemigrations --check --dry-run` va `git diff --check` toza. Print faqat foydalanuvchi bosganda ishga tushishi,
  qoralama/e’lon qilingan natija chegarasi, offline/double-submit va record scope testlari o‘tdi.
- Brauzer: Davomat/Reyting/Sertifikatlar/Imtihonlar 390px’da `clientWidth=scrollWidth=375`; desktop Natijalarim
  `830=830`; console error/warning yo‘q. Lokal `demo-tolov`da sertifikat va attempt yo‘qligi sabab bu ikki to‘liq
  holat fixture testida, lokal brauzerda esa halol bo‘sh holatda tekshirildi.
- Owner qabuli (2026-11-10): lokal ko‘rikdan keyin “davom et” dedi; S4 yopildi. S5 natijasi yuqoridagi yozuvda.

## 2026-11-10 [Codex]: DESIGN-02 / S3 — o‘quvchining kundalik yo‘li owner ko‘rigiga tayyor

CALM flag ON holatda o‘quvchi bosh sahifasi keyingi haqiqiy qadamga, Darslarim ixcham kurs qatorlariga, dars esa
o‘qish maydoni va kurs rejasiga ajratildi. Yangi foydalanuvchi/obuna yopiq holatlari, practice, kutubxona,
inson/AI xabarlari va bildirishnomalar ham shu sokin qatlamda; access, form action, CSRF, chat JS va notification
URL siyosati o‘zgarmadi. Flag OFF mavjud V1/legacy rendererga qaytadi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `fdfa86f`; S2 owner tomonidan 2026-11-10 da
  “davom et” bilan qabul qilindi. Bosqich boshida `origin/main` branchga merge qilindi — yangi commit yo‘q edi.
- Renderer: `calm/dashboard.html`, `courses.html`, `lesson.html`, practice wrapperlari, Messenger/AI/notification
  wrapperlari va internal-only `calm-pages.css`; kutubxona flaglari bitta request snapshot’ida o‘qiladi.
- Test: ta’sirlangan Django to‘plami — **173 OK (3 skip)**; to‘liq frontend Node suite — **214/214**;
  `check`, `makemigrations --check --dry-run`, `findstatic`, a11y probe va `git diff --check` toza. Dashboard
  CALM so‘rovlari V1 bazasidan ko‘pi bilan +3 chegarada; `calm-pages.css` **2 231 / 4 300 gzip bayt**.
- Brauzer: 1280px Darslarim/Xabarlar/Bildirishnomalar; 390px `clientWidth=scrollWidth=375`, 320px `305=305`;
  mobil menyu 5 ta va 64px, asosiy amal 560px ostida to‘liq kenglikda. Konsolda error/warning yo‘q.
- Owner qabuli (2026-11-10): lokal ko‘rikdan keyin “davom et” dedi; S3 yopildi. S4 natijasi yuqoridagi yozuvda.

## 2026-11-10 [Codex]: DESIGN-02 / S2 — sokin ichki shell owner ko‘rigiga tayyor

Learner va teacher ichki sahifalari flag ON holatda 232px sokin yon menyu, 900px ostida besh bandli pastki
menyu, hisob/bildirishnoma popoverlari va `tgmini`/`?mini` rejimini oldi. Legacy platforma manbasi aynan
`platform_legacy.html`ga ko‘chirildi; dinamik parent flag OFF’da o‘sha baytlarni, ON’da CALM shell’ni tanlaydi.
`calm-shell.css` faqat ichki CALM bazasida yuklanadi — public/auth asset byudjeti va OFF bundle o‘zgarmaydi.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `56d50e4`; `main`ga oraliq merge yo‘q.
- Menyu: learner desktop — Bosh sahifa, Darslarim, Jonli dars, Natijalarim, Xabarlar; teacher desktop —
  Bosh sahifa, Jonli dars, Guruhlarim, Tekshiruv, Xabarlar. Telefonda rol bandlaridan to‘rttasi + Hisob.
- Xavfsizlik/a11y: notification popup raw model URL’ini ochmaydi, notification markazidagi ichki anchor’ga boradi;
  logout POST+CSRF; popoverlar bir-birini va tashqi klik/Back’da yopadi, Escape summary fokusini qaytaradi.
- Test: `manage.py test users.test_frontend_v1 frontend.test_public_budgets` — **36 OK**; to‘liq frontend Node
  suite — **210/210**; `check`, `makemigrations --check --dry-run`, a11y probe va diff check toza. Ichki shell
  gzip: CSS **1 861 / 2 700**, JS **1 056 / 1 100** bayt; public byudjetlar o‘zgartirilmadi.
- Brauzer: desktop 1280px; 320px `clientWidth=scrollWidth=305`, 390px `375=375`; mobil bandlar 5 ta,
  har biri 64px, main pastki bo‘shlig‘i 88px. Account/notification, Escape/fokus va mini rejim tekshirildi.
- Owner qabuli (2026-11-10): lokal ko‘rikdan keyin “davom et” dedi; S2 yopildi. `origin/main` branchga merge
  bilan tekshirildi — yangi commit yo‘q edi; S3 natijasi yuqoridagi yozuvda.

## 2026-11-08 [Codex]: DESIGN-02 / S1 — sokin poydevor owner ko'rigiga tayyor

Default-OFF `platform_calm_v1` flagi ichki, auth, sertifikat, backoffice va public renderer tanlovlariga bitta
snapshot bilan qo'shildi; CALM nusxasi hali yo'q sahifa editorial/V1 ko'rinishiga xavfsiz qaytadi. Ustaxonaga
yorug'/qorong'i "Sokin" varianti va 15/13px oralig'i, repoga esa rasmiy OFL Figtree 400/500/600, litsenziya,
manba-hash dalili va faqat flag ON'da ulanadigan token-only `calm.css` kirdi. Migration va canonical state yo'q.

- Branch: `codex/design-02`; draft PR #254. Kod commit: `0439027`. PR #253 owner tomonidan yopilishi kerak;
  Claude branchiga push qilinmadi, `main`ga oraliq merge yo'q.
- Rollback: flag default OFF. OFF holat explicit/default renderer bayt pariteti va
  `frontend/public_route_snapshot.json` o'zgarmasligi testda; CALM zanjiri va fallback ON holatda alohida testda.
- Figtree: upstream `erikdkennedy/figtree@032dfa7`; 400/500/600 jami 70 428 bayt, SHA-256 pin, OFL. Turkcha
  gliflar va UI'dagi U+2018/U+2019 bor; upstreamda yo'q U+02BB/U+02BC system fallback/search normalization bilan.
- Test: `manage.py test` — **3368 OK (70 skip)**; `node --test tests/frontend_v1/*.test.mjs` — **203/203**;
  `manage.py check`, public route audit va `git diff --check` toza. CALM public/auth CSS gzip 13 442/14 531,
  limit 13 500/14 600; V1 Figtree deklaratsiyasidan keyin 9 258/9 300.
- Davom etilishi kerak: lokal serverda owner yorug'/qorong'i token proyeksiyasini ko'radi; qabuldan keyin S1
  hujjatda yopilib S2 shell/menyu boshlanadi. S10 va owner umumiy qabuligacha `main`ga merge qilinmaydi.
- Owner qabuli (2026-11-10): lokal ko'rikdan keyin "davom et" dedi; uchala PR CI yashil, S1 yopildi va S2
  shell/menyu bosqichi boshlandi. `origin/main` branchga tekshirildi — yangi commit yo'q edi.
- S2 natijasi yuqoridagi 2026-11-10 yozuvida; ko‘rikdan keyingi navbat S3.

## 2026-11-08 [Claude]: DESIGN-02 / S0 — yangi dizayn tizimi port rejasi

Owner 2026-11-07 da o'zi bilan qurilgan eskiz dizayn tizimini butun platformaning yangi dizayn tizimi qildi
(tokenlar, Figtree, 900/560px, komponentlar, rolga qarab menyu, ichki sahifalar va ochiq sayt). Reja repo'ga
kirdi: qarorlar D1–D8, admission, arxitektura (flag `platform_calm_v1`, `calm_template_names`, `CALM` renderer,
ustaxona "Sokin" varianti), tokenlar xaritasi, S0–S10 bosqichlar, domen chegaralari va rollback. Eskiz va qoidalar
hujjati owner'ning shaxsiy artefaktlari, git'dan tashqarida — normativ qismi hujjatning o'zida.

- Branch: `claude/design-02-plan`. Commit: `bd383ec` (docs-only; runtime, shablon, DB, flag o'zgarmadi).
- Qarorlar: PUBLIC-02 PE9–PE10 to'xtatildi, PE1–PE8 kontekst/so'rov/test ishi DESIGN-02 S8 ga meros; D5 — DASH1.0a
  merge bo'lgach owner "boshla" dedi (2026-11-08). Ochiq: D8 (qorong'i rejim eskizi owner ko'rigida) — S1 darvozasi.
  README, frontend indeksi, PORT-LEDGER va DASHBOARD rejasi DASH1.0a merge holatiga moslandi.
- Tekshiruv: `git diff --check` toza; nisbiy havolalar skripti — 0 buzilgan. Rejadagi fayl, token, menyu va katalog
  oralig'i da'volari 2026-11-08 kodiga solishtirildi. Django/Node testlari yugurilmadi (docs-only).
- Owner qarori (2026-11-08): DESIGN-02 bitta branchda (`claude/design-02-plan`, PR #253) qoladi va S10 dan keyin
  bitta merge bilan qo'shiladi; bosqichlar shu branchda commit, ko'rik lokal serverda (rejaning §6).
- Davom etilishi kerak: S1 — Claude S0 da to'xtadi; keyingi agent o'z prefiksidagi bitta branchda, rejaning §10 dagi
  tartibda (eskiz nusxasi `playground/DESIGN-02 eskiz/`; flag, tanlov funksiyasi, "Sokin" varianti va matn
  oralig'i, Figtree, `calm.css`, `calm.test.mjs`); D8 owner ko'rigidan keyin.

## 2026-11-08 [Claude]: DASH1.0a — boshqaruv ruxsatlari va PII containment

Oddiy `is_staff` (kurs ustozi ham) endi global statistika, tushum, o'quvchilar ro'yxati (email/telefon), boshqa
o'quvchining chek fayli, chek qarori va bot admin buyruqlarini olmaydi. Veb, `cohorts/receipt_service.py`, private
media va Telegram bot bitta `core/backoffice_capabilities.py` qoidasini so'raydi: default-deny, owner = faol
superuser, qolgan xodim faqat aniq berilgan Permission bilan. `/backoffice/chats/` hamma uchun (owner ham) 403.

- Branch: `claude/dash10a-capability-containment`. Kod commit: `d139d75` (owner 2026-11-08 commit va PR'ga ruxsat berdi).
  Migration `core/0013_backoffice_capability` (jadvalsiz `managed=False`, faqat beshta Permission).
- Qarorlar: `course_scoped_teaching` alohida Permission emas — kurs biriktirilishi va `teacher_course_queryset`;
  mavjud staffga avtomatik grant yo'q; botda "admin" roli faqat global capability bilan, har handler/servis o'zi
  tekshiradi, AI buyruqlari faqat owner. Menyu, logo, user menu, support kartasi, search va "orqaga" havolalari
  ruxsatsiz xodimni 403 sahifaga olib bormaydi. Grant: `manage.py backoffice_capability grant|revoke|list`
  (Django admin default o'chiq), audit `backoffice.capability.*`, `source=cli`.
- Test: yangi `core/test_backoffice_capabilities.py` (matritsa, veb/chek/fayl/bot, buyruq, 73 route inventory,
  unclassified=0); eski testlar yangi qoidaga moslandi (ruxsatsiz holat endi alohida tekshiriladi). To'liq
  `manage.py test` — **3358, 1 fail**: `public_route_snapshot.json`da kirgan o'quvchi uchun `backoffice_receipts`
  va `backoffice_chats` `302>login` → `403` (ataylab; snapshot yangilandi, modul 10/10 OK). Shundan keyingi
  dashboard helper refaktori ta'sirlangan 8 modulda — **126 OK**. `check --fail-level WARNING`,
  `makemigrations --check --dry-run`, `git diff --check` toza.
- Davom etilishi kerak: owner-only legacy route'lardagi `user_passes_test` 302 → 403 (login aylanmasi), keyin
  DASH1.0b. Hujjat: `DASHBOARD-REFORM-PLAN.md` DASH1.0a holati, `05-launch-ops.md` §3.
- Merge (2026-11-08): Codex review topilmasi to'g'ri edi — guruh orqali berilgan ruxsatni `revoke` "olindi" deb
  ko'rsatardi; `8d4b8b7` da tuzatildi (amaldagi ruxsat qayta o'qiladi, guruh nomi bilan xato, audit
  `still_effective`; `core.test_backoffice_capabilities` 26/26), thread'ga javob yozilib resolve qilindi.
  Uchala required check yashil, [PR #252](https://github.com/azurebek/azurelms/pull/252) `6dff8c4` bilan merge.
  Shu uch commit muallifi repo-local identity sabab `Codex` bo'lib qolgan (`Co-Authored-By: Claude` trailer bor);
  keyingi commitlar `-c user.name=Claude` bilan. Merge bo'lgan branchni o'chirishga sessiya ruxsati berilmadi —
  `claude/dash10a-capability-containment` remote'da qoldi.

## 2026-11-06 [Codex]: PUBLIC-02 / PE8 — editorial auth sahifalari

`public_editorial_v1` yoqilsa login, ro'yxatdan o'tish, onboarding va parolni tiklash oqimi public editorial
header/footer hamda inverse yon panel ichida chiqadi. Canonical auth form/action, CSRF, `next`, server xatolari,
Telegram, faoliyat eslatmalari va delivery/registration siyosati o'zgarmadi; yangi model yoki migration yo'q.

- Branch: `codex/pe8-editorial-auth`. Kod commit: `68dea9f`. Migration yo'q.
- Qarorlar: `editorial/auth_base.html` mavjud auth body'larini qayta ishlatadi, login alohida editorial shablonda;
  barcha uch renderer flag matritsasida qulflangan. Email delivery unavailable bo'lsa inverse panel havola kelishini
  va'da qilmaydi. Auth CSS `learning.css`dan `auth.css`ga ajratildi; editorial auth `learning.css`/`shell.js`siz.
  Barcha auth route'lari byudjetda: maksimum 13 791 CSS / 8 245 JS gzip, limit 15 200 / 9 100.
- Test: form/CSRF/xato fokusi/Telegram/activity notice/reset unavailable/registration closed/query pariteti va
  legacy/V1/editorial origin/byudjet regressionlari. To'liq `manage.py test --keepdb` — **3329 OK (skipped=70)**;
  `node --test tests/frontend_v1/*.test.mjs` — **198/198**; `check --fail-level WARNING`, `check --deploy`,
  `makemigrations --check --dry-run`, `collectstatic`, secret scan va staged diff check toza.
- Brauzer: 1440/1024/768/390/320px, yorug'/qorong'i; gorizontal toshish va konsol warning/error 0. Mobil menyu
  va footer, parol ko'rsatish, noto'g'ri login fokusi, login/register/reset hamda done/invalid/complete holatlari
  tekshirildi.
- Davom etilishi kerak: PE9 (o'quv maydoni header/logo uzluksizligi va 1200px breakpoint).

## 2026-11-05 [Codex]: PUBLIC-02 / PE7 — editorial huquqiy sahifalar

`public_editorial_v1` yoqilsa foydalanish shartlari, maxfiylik va savol-javob sahifalari editorial hujjat
ko'rinishida chiqadi. Canonical huquqiy revision/FAQ manbasi, sanitizer profili, 503 va cache/index siyosati
o'zgarmadi; yangi model, migration yoki JavaScript qo'shilmadi.

- Branch: `codex/pe7-editorial-legal`. Kod commit: `c91cf88`. Migration yo'q.
- Qarorlar: yangi `editorial/legal_page.html` PE6dagi shared `project_public_document`ni qayta ishlatadi —
  sanitizatsiyadan keyingi `h2`lardan xavfsiz/takrorlanmaydigan fragmentlar; `h2` yo'q bo'lsa TOC yo'q. Privacy va
  shartlar faqat amaldagi `LegalRevision`, FAQ faqat nashrdagi `LegalPage`; nashr yo'q bo'lsa mundarijasiz halol 503.
  D5 “Savol-javob” sahifa navigatsiyasi va editorial footer defaultida; owner maxsus footer nomi saqlanadi.
- Test: PE7 regressionlari owner content/sanitizer/injection/duplicate slug/no-h2, 503/noindex/no-store/no-write,
  D5 va V1 query paritetini qoplaydi. To'liq `manage.py test` — **3325 OK (skipped=70)**; Node — **198/198**;
  `check --fail-level WARNING`, `check --deploy`, `makemigrations --check --dry-run`, `collectstatic`, secret scan va
  `git diff --check` toza.
- Brauzer (alohida temp DB): 1440/1024/768/390/320px yorug'/qorong'i; gorizontal toshish va konsol
  warning/error 0. Sticky/stacked TOC, fragment nishoni, mobil menyu, FAQ savollar TOC'i hamda nashr qilinmagan
  sahifaning haqiqiy 503 + `no-store` + `noindex` javobi tekshirildi; original DB o'zgarmadi.
- Davom etilishi kerak: PE8 (kirish, ro'yxat va parolni tiklash editorial ramkada).

## 2026-11-01 [Codex]: CI PostgreSQL backup klienti server majoriga pinlandi

GitHub `ubuntu-latest` Ubuntu 26 ga ko'chib, integration gate'da PG18 klientini PG16 servisiga uladi;
dumpdagi `transaction_timeout`ni PG16 tanimagani uchun ikkita restore-drill testi yiqildi. Integration runneri
Ubuntu 24.04 ga, `pg_dump`/`pg_restore` esa aniq PG16 paket/path'iga pinlandi va majorlar regression testida
bir-biriga bog'landi; ilova runtime'i, model va migration o'zgarmadi.

- Branch: `codex/ci-pin-postgres-client-16`. Kod commit: `8c25332`.
- Test: `manage.py test core.test_backup_target core.test_pg_backup` — **33 OK (skipped=11)**;
  `manage.py check --fail-level WARNING`, CI YAML parse va `git diff --check` toza; mustaqil review topilmasiz.
- Yakun: PR #249 required CI yashil holda merge qilindi (`644d7c5`); PE6 PR #248 shu `main` bilan yangilandi.

## 2026-11-01 [Codex]: PUBLIC-02 / PE6 — editorial Turkiyada o'qish

`public_editorial_v1` yoqilsa SIT bosh sahifasi, universitet katalogi/detail'i va qo'llanma editorial ko'rinishda.
Canonical SIT adapter/selectorlari, nashr/preview siyosati va rost CTA kontrakti o'zgarmadi; yangi model yoki migration yo'q.

- Branch: `codex/pe6-editorial-sit`. Kod commit: `e39ea71`. Migration yo'q.
- Qarorlar: `templates/frontend_v1/editorial/sit/` besh shabloni yetti filtr, normallashgan pagination/`return_to`,
  mobil `.p-public-offer-summary`, cover/fallback/loading va sozlangan aloqa yoki rost unavailable holatini saqlaydi;
  fee, umumiy AI/tutor CTA yo'q. Qo'llanma TOC'i shared `frontend.public_documents.project_public_document`da
  **sanitizer-first**: xavfsiz/takrorlanmaydigan fragmentlar, bo'sh heading wrapperisiz. PE7 shu primitivni qayta ishlatadi.
- Test: PUB1.6b legacy/V1/editorial; rich content/unsafe URL, preview/noindex/no-store, media, bo'sh holat, query pariteti
  va asset/a11y byudjeti. To'liq `manage.py test` — **3318 OK (skipped=70)**; Node — **198/198**;
  `check --fail-level WARNING`, `check --deploy`, `makemigrations --check --dry-run`, `collectstatic`, secret scan va
  `git diff --check` toza. Mustaqil review topgan bo'sh `<h2>` a11y nuqsoni commitdan oldin tuzatildi.
- Brauzer (WAL-safe baza nusxasi): 1440/1024/768/390/320px yorug'/qorong'i; gorizontal toshish va konsol
  warning/error 0. Yetti filtr, bo'sh natija, page 2 → detail → back, mobil qabul xulosasi, TOC fragmentlari va mobil
  menyu tekshirildi; original DB o'zgarmadi.
- Integratsiya: PR #249 sababli `main` yangilanganda chiqqan marinebook docs konflikti ikkala yozuvni saqlab,
  yangiroq CI qaydini yuqoriga qo'yib yechildi; feature logikasi to'qnashmadi.
- Davom etilishi kerak: PE7 (huquqiy sahifalar).

## 2026-10-31 [Codex]: PUBLIC-02 / PE5 — editorial Azure Journal

`public_editorial_v1` yoqilsa Azure Journal ro'yxati spotlight + story qatori, maqola esa xavfsiz muallif
qatori, muqova, izoh va olqish bilan editorial ko'rinishda. Canonical Blog view/endpointlari, preview va PUB1.6a
qoidalari o'zgarmadi; yangi selector, model, migration yoki JavaScript qo'shilmadi.

- Branch: `codex/pe5-editorial-journal`. Kod commit: `e6591ba`. Migration yo'q.
- Qarorlar: `templates/frontend_v1/editorial/blog/` ro'yxat/karta/detail shablonlari mavjud `blog.listing`
  kontekstini, `public_person`/`public_initials` PII siyosatini, `public_rich` sanitizatsiyasini, V1 izoh partiallari
  va `public.js` reaction oqimini qayta ishlatadi. Tanlangan maqola URL'i bir marta; filtr → maqola → filtrga
  qaytish normallashgan; preview mutationlarni yashiradi; muqova bo'lmasa token-asosli fon.
- Test: PUB1.6a kontrakti legacy/V1/editorial uchalasida; PE5 regressionlari (PII, rich content, preview,
  canonical POST endpointlar, muqova/LCP va V1 bilan teng so'rov soni). To'liq `manage.py test` — **3309 OK
  (skipped=70)**; `node --test tests\\frontend_v1\\*.test.mjs` — **198/198**; `check --fail-level WARNING`,
  `makemigrations --check --dry-run` va `git diff --check` toza. Mustaqil Codex review actionable finding topmadi.
- Brauzer (bazaning nusxasi): list/detail/filter va filtrga qaytish 1440/768/390/320px, yorug'/qorong'i;
  gorizontal toshish 0, konsol warning/error 0. Nusxa DB temp katalogida, original DB o'zgarmadi.
- Davom etilishi kerak: PE6 (Turkiyada o'qish).

## 2026-10-31 [Claude]: PUBLIC-02 / PE4 — editorial katalog, kurs va tariflar

`public_editorial_v1` yoqilsa katalog kartalari va kurs sahifasi muqova bilan, kurs ostida "Boshqa kurslar", tariflar
yangi ko'rinishda. Taklif, faktlar va "keyingi qadam" V1 bilan bitta belgilashdan — ikki joyda ikki mantiq yo'q.

- Branch: `claude/pe4-editorial-catalog-course-pricing`. Migration yo'q.
- Qarorlar: V1 katalog/kurs tanasi `_catalog_body.html`/`_detail_body.html` ga chiqdi (V1 chiqishi bo'shliqdan tashqari
  o'zgarmagan, V1 testlari o'tdi); `course_card.html` ixtiyoriy `with_cover`. `courses.catalog.related_courses`,
  `courses.public_offer.billing_period_days`. Tariflarda prototipdagi "Narx kursga bog'liq" rost emas (narx
  `Plan.price`) — "Avval kursni tanlang" bo'ldi; "Ommabop" yo'q; tugma katalogga. `subscriptions/views.py` aralash
  satr oxirli — HEAD baytlaridan, yangi qatorlar LF bilan.
- Test: `frontend/test_public_editorial.py` +5 (katalog muqovasi so'rovsiz, yuklangan rasm muqova, kurs "keyingi
  qadam" V1 bilan bir xil, "Boshqa kurslar" katalog qoidasi va +1 so'rov, tariflar rostligi). To'liq `manage.py test` —
  **3304 OK (skipped=70)**; `node --test` 198/198; `check`, `makemigrations --check` toza. Nazorat: 6 buzish (keyingi qadam
  farqi, muqova N+1, boshqa kurslar qoidasi, "Ommabop", tugma ro'yxatga, qotirilgan davr) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (bazaning nusxasi): katalog, kurs, tariflar 1440/390/320px yorug'/qorong'i — toshish 0.
- Ko'rilgan, tuzatilmagan (reja §8.1, V1'da ham): yopiq "Dastur" kartasi ostida ortiqcha joy.
- Davom etilishi kerak: PE5 (Azure Journal).

## 2026-10-31 [Claude]: PUBLIC-02 / PE3 — editorial bosh sahifa va "Biz haqimizda"

`public_editorial_v1` yoqilsa bosh sahifa va "Biz haqimizda" prototip tuzilishida: katta rasmli hero, kurslar qatori,
raqamlar va daraja tanlash bandi, Journal spotlight, Turkiyada o'qish bandi, to'q tanlash bandi. Faqat owner va domen
ma'lumoti — bo'sh band chizilmaydi, dalilsiz raqam va roziliksiz fikr chiqmaydi.

- Branch: `claude/pe3-editorial-home-about`. Migration yo'q.
- Qarorlar: projeksiya EDITORIAL tarmog'i (`frontend/public_content.py`) Journal'ni `blog.listing.latest_posts`
  (ro'yxat tartibi, muallifsiz — bosh sahifa foydalanuvchi jadvalini o'qimaydi) va SIT'ni yangi
  `sit.selectors.featured_open_universities` dan oladi; SIT bosh sahifasi ham shu funksiyaga o'tdi (bitta qoida).
  Prototipdagi "Yangiliklar" qatori kurslar qatori bo'ldi (kanonik yangilik modeli yo'q). Uy kurs kartasida rasm yo'q:
  `home_courses()` `.only()` bilan rasm ustunini o'qimaydi — o'qisa har kurs uchun so'rov bo'lardi.
- Ustaxona: oddiy "Shakllar"ga "Urg‘u burchagi", namunaga "Ochiq sahifa".
- Test: `frontend/test_public_editorial.py` +5 (mazmun va rostlik, bo'sh sayt, about, bitta SIT qoidasi, so'rov
  barqarorligi 6↔12 = 22); `test_public_content` uchala renderer (byudjet, PII, determinizm, yashirin elementlar);
  a11y probe va byudjet editorial bosh sahifa/about bilan; `core.test_design_views` +1. To'liq `manage.py test` — **3299 OK (skipped=70)**; `node --test` 198/198;
  `check`, `makemigrations --check` toza. Nazorat: 6 buzish (dalilsiz raqam, muallif/PII, SIT boshqa qoida, qotirilgan daraja,
  bo'sh Journal bandi, kartada muallif — N+1) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (bazaning nusxasi): bosh sahifa va about 1440/390/320px yorug'/qorong'i — toshish 0; ustaxonada parolsiz sinov
  owner (faqat nusxada) bilan "Katta" → namunada urg'u burchagi 48px, qolganlari 14px; sinov sessiyasi o'chirildi.
- Davom etilishi kerak: PE4 (katalog, kurs, tariflar).

## 2026-10-31 [Claude]: PUBLIC-02 / PE2 — editorial umumiy ramka

`public_editorial_v1` yoqilsa barcha V1 ochiq sahifalar yangi ramkada: to'liq kenglikdagi header, owner'ning
gorizontal logosi (mavzu bo'yicha), to'q inverse footer. Sahifa mazmuni hozirgi V1 shablonidan — PE3+ sahifama-sahifa
almashtiradi. Flag OFF — hech narsa o'zgarmaydi.

- Branch: `claude/pe2-editorial-frame`. Migration yo'q.
- Qarorlar: renderer `LEGACY`/`V1`/`EDITORIAL` (`frontend/public_content.py::current_renderer`), ikkala flag
  `core.flags.flags_enabled` bilan bitta so'rovda — ochiq sahifalarning so'rov byudjeti o'zgarmadi (test bilan).
  Yagona tanlov `frontend/public_v1.py::public_template_names` (editorial nusxa → hozirgi V1). 12 V1 ochiq shablon
  `{% extends public_frame|default:… %}`; ramka `templates/frontend_v1/editorial/base.html`; header qoidalari
  `public.css`da `.s-editorial` bilan cheklangan. Logo yuklanmagan bo'lsa hozirgi belgi + nom.
- Test: `frontend/test_public_editorial.py` (7: flag matritsasi, bitta so'rov, 14 marshrut × 3 holat, logo); a11y
  probe (21 sahifa × mehmon/a'zo) va asset byudjeti uchala renderer bilan — editorial'da topilma 0, CSS byudjet ichida.
  To'liq `manage.py test`: 3293 dan 2 xato — `test_renderer_is_decided_once_per_request` eski o'qish nuqtasini
  (`flag_enabled`) mock qilardi; maqsadi saqlanib `flags_enabled`ga moslandi (birinchi o'qish bir qiymat, keyingisi teskari),
  `frontend.test_public_content` 7/7. `node --test` 198/198; `check`, `makemigrations --check` toza. Nazorat: 5 buzish
  (qayta o'qish, V1'siz editorial, ikki so'rov, ramka yo'q, footer to'q emas) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (bazaning nusxasi, flaglar ON): bosh sahifa, kurslar, SIT — 1440px yorug'/qorong'i, 390/320px: toshish 0,
  telefonda menyu tugmasi logodan oldin, footer guruhlari yig'iladi. Nusxa bazada migratsiyalar orqada edi —
  faqat nusxa migratsiya qilindi.
- Davom etilishi kerak: PE3 (bosh sahifa va "Biz haqimizda" editorial shablonlari; "Shakllar"ga "Urg‘u burchagi").

## 2026-10-31 [Claude]: PUBLIC-02 / PE1 — editorial dizayn poydevori

Editorial public dizaynning (Thirteenth Trial) birinchi kod kesimi: tokenlar, owner sozlamasi, CSS patternlar
va ularni qo'riqlaydigan CI qoidasi. Hech bir sahifa hali yangi CSS'ni yuklamaydi; flag OFF — sayt bugungidek.

- Branch: `claude/pe1-editorial-foundation`. Migration yo'q.
- `static/frontend_v1/css/tokens.css`: `--az-inverse` oilasi (D1), `--az-logo: 2.5rem` (D2), `--az-radius-tile`,
  `--az-radius-shape`, `[data-surface="inverse"]` yuzasi. `--az-action` `#1257e6` qoladi (D3).
  `static/backoffice/design-runtime.css` burchak tokenlarini owner sozlamasiga bog'laydi.
- DESIGN-01 (D4): S14'ga `shape-radius` "Urg‘u burchagi" (0–48px, bo'sh = karta × 2). **Topilgan xavf:**
  `design_schema.validate` kalitlarni qat'iy tenglik bilan tekshiradi — yangi maydon bazadagi eski nashrni
  o'qib bo'lmaydigan qilib, deploy'dan keyin owner ko'rinishini jimgina standartga tushirardi va ustaxonani
  yopardi. Endi keyin qo'shilgan maydon `"added"` bilan belgilanadi va eski qiymatda standart oladi (server va
  `design-model.mjs` bir qoida; boshqa yo'q/begona kalit, `__proto__` ham, rad etiladi).
- `static/frontend_v1/css/public-editorial.css` (prototip patternlari), flag `public_editorial_v1` (default OFF),
  `tests/frontend_v1/public-editorial.test.mjs` — token, breakpoint, selector, inverse kontrast AA, burchak bog'i.
- Test: `manage.py test core.test_design_service core.test_design_runtime core.test_design_views` 67 OK
  (skipped=2); `node --test tests/frontend_v1/*.test.mjs` 194/194. Nazorat yugurishi: 6 buzish (xom rang, yangi
  breakpoint, `.c-card` selectori, past kontrast, `added` olib tashlash, server qat'iyligi) — hammasi FAIL,
  tiklangach bayt-bayt bir xil. To'liq `manage.py test` — **3286 OK (skipped=70)**; `check`, `makemigrations --check` toza.
- Davom etilishi kerak: PE2 (umumiy ramka — editorial base, header, to'q footer, logo; `public_template_names`).

## 2026-10-31 [Claude]: pyasn1 0.6.4 → 0.6.5 (4 ta CVE)

Supply-chain skani yangi advisory'lar bilan PR'larni (#242) blokladi: pyasn1 0.6.4 — BER/CER/DER dekodlashda
kvadratik CPU (BIT STRING, OCTET STRING va string bo'laklari, uzun tag ID'lar, REAL mantissa): CVE-2026-119194,
-119195, -119196, -119197. Tuzatish 0.6.5 da (patch). Loyiha kodi pyasn1'ni import qilmaydi — `service-identity`
(Twisted TLS) va `pyasn1_modules` bog'liqligi.

- Branch: `claude/deps-pyasn1-0-6-5`. Kod o'zgarmadi.
- Tekshiruv (lokal): `pip check` toza; `pip-audit` + `manage.py audit_dependencies` — 0 advisory, reyestr bo'sh;
  `pyasn1`, `pyasn1_modules`, `service_identity` import; `manage.py check`; `manage.py test core.test_supply_chain_gate
  core.test_health_endpoints` — 39 OK. To'liq suite CI'da.
- Davom etilishi kerak: keyingi deploy'da Docker image qayta yig'ilsin.

## 2026-10-30 [Claude]: Xavfsizlik — 22 advisory yopildi, istisnolar reyestri yana bo'sh

Supply-chain skani 2026-10-28 dan barcha PR'larni blokladi: pypdf 6.19.0 (11), Twisted 26.4.0 (6 yangi +
istisnodagi CVE-2026-106454), fpdf2 2.8.7 (2), msgpack 1.2.1 (1); 2026-10-30 da autobahn 26.7.1 (1) qo'shildi.
Twisted'ning bittasi (CVE-2026-115877, `twisted.web.http` sarlavhada yolg'iz CR/LF — request smuggling) Daphne'ning
o'z HTTP yo'lida edi. 2026-10-28 da tuzatish faqat 26.10.0rc'da edi va owner istisnoni tanladi; 2026-10-30 da
26.10.0 final chiqdi, shuning uchun reyestr qoidasi bo'yicha (birinchi yo'l — ko'tarish) paket ko'tarildi.

- Branch: `claude/deps-2026-10-30`. `Twisted 26.4.0 → 26.10.0`, `autobahn 26.7.1 → 26.10.2`, `cbor2 5.9.0 → 6.1.5`
  (autobahn 26.10.x `cbor2>=6.1` talab qiladi; cbor2'ni faqat autobahn ishlatadi), `msgpack 1.2.1 → 1.2.4`,
  `fpdf2 2.8.7 → 2.8.9`, `pypdf 6.19.0 → 6.21.4`. Twisted 26.10.0 CVE-2026-106454ni ham tuzatdi — reyestr
  bo'sh (maqsad holati), `REVIEWED_EXEMPTIONS = {}`, `twisted.mail` qo'riqchi testi asossiz bo'lib olib tashlandi.
- Tekshiruv (lokal): `pip check` toza; `pip-audit` + `manage.py audit_dependencies` — 0 advisory. Daphne tutun
  sinovi eski va yangi versiyada bir xil: `/healthz` `/readyz` `/robots.txt` 200, WebSocket handshake autobahn
  orqali (403 — kirmagan foydalanuvchi); sarlavhada yolg'iz LF: eski 200, yangi **400** (CVE tuzatilgani ko'rindi).
  To'liq `manage.py test` — **3284 OK (skipped=70)**.
- Oldindan bor, bog'liq emas: lokal Daphne ostida HTML sahifalar (`/`, `/about/`, `/users/login/`, `/courses/`)
  20 s ichida javob bermaydi — ikkala Twisted versiyasida bir xil; `runserver` va R2 relizida ishlaydi.
- Davom etilishi kerak: keyingi deploy'da Docker image qayta yig'ilsin; PDF o'qish/yozish (AI hujjatlari,
  sertifikat) deploy'dan keyin bir marta qo'lda sinalsin.

## 2026-10-28 [Claude]: PUBLIC-02 — editorial public dizaynini ko'chirish rejasi

Owner bilan 2026-10-21…28 da lokal prototip (`playground/Thirteenth Trial/`, git'ga kirmaydi) qurildi: 18 ochiq
sahifa + o'quv maydoni, faqat production V1 tokenlarida, ochiq sahifa → kirish → o'quv maydoni logo/header
uzluksizligi ±1px. Endi uni production'ga ko'chirish rejasi yozildi; kod o'zgarmadi.

- Branch: `claude/public-editorial-port-plan`; hujjat `nuclear-program/frontend-v1/PUBLIC-EDITORIAL-PORT-PLAN.md`.
- Qarorlar: flag `public_editorial_v1` (default OFF; OFF — bugungi V1 aynan); shablon tanlovi bitta
  `public_template_names` funksiyasida, ko'chirilmagan sahifa hozirgi V1'ga tushadi; kontekst va adapterlar
  o'zgarmaydi; prototip qoidalari (`verify.mjs`) CI Node testiga ko'chadi. Kesimlar PE0–PE10, taklif status
  `ADMIT — post-launch`.
- Owner qarorlari PE1 dan oldin: D1 to'q footer, D2 logo balandligi, D3 tugma rangi (`#1257e6` tavsiya),
  D4 DESIGN-01 "Urg'u burchagi", D5 "FAQ" → "Savol-javob".
- Prototipda sinab ko'rilib rad etilgan: o'quv maydonidagi "ko'prik" media (owner: keragi yo'q).
- Production'da topilgan beshta mustaqil xato (rejaning 8-bo'limi): yopiq `details` kartadagi ortiqcha joy,
  cho'zilgan nishon, o'lik `.f-study-art`, tariflarda "/ oy", ro'yxat eslatmasi tugmaga yopishgan.
- Test: docs-only — `git diff --check` toza. Prototipda `node --test verify.mjs` 8/8, `continuity.mjs` ±1px.
- 2026-10-30: owner D1–D5ni tavsiya bo'yicha qabul qildi (to'q footer, logo `2.5rem`, tugma `#1257e6`,
  "Urg'u burchagi" maydoni, "Savol-javob"). PR #240 supply-chain skani tufayli kutdi — #241 bilan ochildi.
- Davom etilishi kerak: PE1 (poydevor).

## 2026-10-21 [Claude]: PUBLIC-01 / PUB1.8b — reliz tayyorligi darvozasi

Saytni pilotga ochishdan oldin nima tayyor emasligini bitta joyda ko'rsatadigan darvoza yo'q edi. Endi
bitta selector har bandni yashil/sariq/qizil, sababi va tuzatish yo'li bilan beradi; owner faqat majburiy
bandlar yashil bo'lganda, sabab bilan tasdiqlaydi va bu audit yozuvi bo'lib qoladi.

- Branch: `claude/pub18b-readiness-gate`; kod commit **`1d177b6`**. Migration yo'q.
- Selector `frontend/release_readiness.py::release_readiness()` — owner sahifasi `/backoffice/release/`
  (Sozlamalar → Reliz tayyorligi, Control Center'dan ham havola), Control Center `public_release`
  (Governance, `high` — `/readyz`ga ta'sir qilmaydi) va `manage.py public_release_gate [--json]
  [--fail-on pilot|red|amber|never]` (default `pilot`) ayni natijani ko'rsatadi.
- Majburiy: maxfiylik, shartlar, sotuvdagi kurs, aloqa, **to'lov rekvizitlari**, email, asosiy manzil,
  sitemap, ochiq media. Ixtiyoriy: FAQ, yopiq kurslar, da'volar, fikrlar, sertifikat kodlari, SIT
  dolzarbligi, sozlama qatorlari. Tasdiq: server qayta tekshiradi, holat izi (digest) mos kelishi shart;
  audit `public.release.signoff`.
- Preview bazasida: maxfiylik, shartlar, aloqa va to'lov rekvizitlari qizil (karta raqami model namunasi
  `8600 1234 …`); email va domen lokal profil sababli sariq.
- Test: `frontend/test_release_readiness.py` — 41 test, 32 ta ataylab buzish (hammasi ushlandi); to'liq
  `manage.py test` — 3283 OK (skipped=70); `check`, `makemigrations --check` toza. Brauzer: preview'da
  owner sahifasi, 375px'da gorizontal toshish yo'q.
- Topilgan bo'shliq (keyingi kesim **PUB1.8b2**): aloqa, to'lov rekvizitlari, FAQ va "Biz haqimizda"
  faqat legacy `/admin/` orqali tahrirlanadi (`ENABLE_LEGACY_ADMIN`, default o'chiq); checkout va bot
  qator saqlanmagan bo'lsa namuna karta raqamini ko'rsatadi.
- Codex review (#239): CLI default endi pilotga tayyorlik bo'yicha yiqiladi (majburiy sariq ham);
  asosiy manzilda yo'l/so'rov/login qizil; `PUBLIC_MEDIA` fikrlardan faqat saytda chiqadiganini tekshiradi
  (`audit_public_media` ham).
- Risk: media tekshiruvi har fayl uchun saqlovchidan so'raydi — hozir lokal disk (`USE_S3=False`), S3
  yoqilsa Control Center sekinlashishi mumkin (kesh kerak bo'ladi).

## 2026-10-21 [Claude]: Pillow 12.3.0 → 13.0.0 (8 ta CVE)

Supply-chain skani yangi advisory'lar bilan barcha PR'larni blokladi: Pillow 12.3.0 — TIFF tile
decode OOB read/uninitialised, GIF seek, PPM/PGM nol kenglik, PDF append, EPS scale (CVE-2026-112395,
-112397, -112400, -112404, -112895, -112896, -112897, -112899). Tuzatish faqat 13.0.0 da (major).

- Branch: `claude/pillow-13`. Kod o'zgarmadi: loyiha faqat barqaror API'lardan foydalanadi
  (`Image.open`, `ImageOps.exif_transpose/fit`, `Image.Resampling.LANCZOS`, `ImageDraw`, `ImageFont`).
- Tekshiruv (lokal, Pillow 13.0.0 o'rnatilgan): `pip check` — buzilgan bog'liqlik yo'q; `pip-audit` +
  `manage.py audit_dependencies` — yangi zaiflik yo'q (qolgani reyestrdagi Twisted); to'liq
  `manage.py test` — 3229 OK (skipped=70).
- Davom etilishi kerak: keyingi deploy'da Docker image qayta yig'ilsin. Rasm yuklash (kurs muqovasi,
  avatar, AI hujjat rasmi) deploy'dan keyin bir marta qo'lda sinab ko'rilsin.

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.8a — shaxsiy ma'lumotsiz server voronkasi

Asosiy KPI (kurs sahifasidan checkout/chekka o'tish) uchun hech qanday o'lchov yo'q edi; tashqi
analitika esa PUB-D6 qarorisiz taqiqlangan. Endi server tomonida, cookie va shaxsiy ma'lumotsiz
kunlik sonlar yig'iladi — owner flagni yoqqanda.

- Branch: `claude/pub18a-funnel-baseline`; kod commit **`c59a630`**. Migration frontend 0024
  (`PublicFunnelDay`, `PublicFunnelReceipt` — yangi jadvallar, additiv).
- Qarorlar: `frontend/public_telemetry.py` (10 hodisa allowlist, o'lcham allowlist, HMAC takror
  kaliti, savepoint + log, kunlik o'z-o'zini tozalash), `PublicFunnelMiddleware`, registrdagi
  `telemetry` maydoni (bosh/katalog/kurs), kurs sahifasi va continue view'dan sabab/natija belgisi,
  `PaymentReceipt` `post_save` → `on_commit`; `public_funnel_report`, `purge_public_telemetry`;
  flag `public_telemetry_v1` default OFF. Bosh va katalog so'rov byudjeti +1 (flag o'qish).
- Test: yangi `frontend/test_public_telemetry.py` (13); to'liq `manage.py test` — **3242 OK (skipped=70)**.
  Nazorat yugurishi: 12 ta buzilish (flag e'tiborsiz, takror bloklash yo'q, erkin o'lcham, kirgan
  sanaladi, bot sanaladi, chek commit'dan oldin, chek takror, xato sahifaga chiqadi, tozalash yo'q,
  xom kalit, noto'g'ri maxraj, middleware yo'q) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (DB nusxasi, flag vaqtincha yoqilgan): mehmon bosh/katalog (qidiruv bilan)/kurs → kurs
  sahifasidan xarid havolasi → kirish sahifasi 2 marta: ko'rishlar sanaldi, qidiruv matni yo'q,
  niyat 1 marta, kalit HMAC; hisobot surat/maxraj bilan. Keyin flag o'chirildi, qatorlar tozalandi.
- Davom etilishi kerak: owner flagni yoqib 2–4 hafta baseline yig'adi; maxfiylik siyosatiga
  "umumlashtirilgan sahifa statistikasi" jumlasi (owner matni). Keyingi kesim PUB1.8b.

## 2026-10-20 [Claude]: certifi 2026.2.25 → 2026.10.19 (GHSA-6q48-6c7w-9gw2)

Supply-chain skani (`audit_dependencies`) yangi advisory topib barcha PR'larni blokladi:
`certifi` 2026.10.18 dan oldingi versiyalari CA to'plamida `emSign ECC Root CA - G3` ildiz
sertifikatini saqlaydi. Tuzatilgan versiya 2026.10.19 — faqat CA to'plami, kod o'zgarmadi.

- Branch: `claude/certifi-2026-10-19`; commit `2ec03b3`.
- Tekshiruv (lokal): `pip-audit -r requirements.txt --no-deps -f json` + `python manage.py
  audit_dependencies --report pip-audit.json` — yangi zaiflik yo'q (qolgani — reyestrdagi Twisted,
  `review_by` 2026-11-15); `python manage.py check` OK; `python manage.py test core.test_supply_chain_gate
  core.test_health_endpoints bot` — 291 OK. CI uchala job yashil.
- Davom etilishi kerak: keyingi deploy'da Docker image qayta yig'ilsin (yangi certifi).

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.7c — qulaylik qabuli: CI probe, kontrast, reflow, rost OPEN

Ochiq sahifalarning qulayligi avtomatik qulflanmagan edi; legacy xira matn rangi (`#8a92a0`) faqat
nashr qilingan dizayn mavzusi bo'lsa AA'dan o'tardi — mavzusiz (production) SIT'da 3.05:1; legacy
katalog 320px'da 18px chiqib ketardi.

- Branch: `claude/pub17c-wcag-acceptance`; kod commit **`fee9439`**. Migration yo'q.
- Qarorlar: `frontend/a11y_probe.py` (axe critical/serious'ning HTML'dan aniqlanadigan 16 qoidasi,
  `page_forms`, `missing_fragment_targets`); legacy/SIT/design-runtime `--ink-3/--ink-4` yorug'
  `#626b79`, qorong'i `#868e9d`; V1 kurs/SIT ichki `aside` → nomlangan `section`; legacy setkalar
  `minmax(min(Npx,100%),1fr)`; `PUBLIC-A11Y-EVIDENCE.md` — dalil va OPEN bandlar.
- Test: yangi `frontend/test_public_a11y.py` (7; 21 sahifa × 2 renderer × mehmon/kirgan);
  to'liq `manage.py test` — **3229 OK (skipped=70)**. Nazorat yugurishi: 10 ta buzilish (eski kontrast,
  buzilgan label, `main`siz holat sahifasi, o'lik `#kb`, JS'siz qidiruv nomi, yashirin nav,
  CSRF'siz izoh formasi, fokus qoidasi, alt'siz brend rasmi, nomsiz ikonka-tugma) — hammasi FAIL,
  tiklangach bayt-bayt bir xil. Birinchi yugurishda 4 tasi o'tib ketdi (kontrast rejimini noto'g'ri
  taxmin, umumiy fokus qidiruvi, rasm chizilmagan, bo'sh `aria-label` aslida xato emas) — testlar
  kuchaytirildi/ssenariy almashtirildi.
- Brauzer (DB nusxasi, axe-core 4.10.3 vaqtincha preview static'da): V1 yorug'/qorong'i va legacy
  (mavzu bilan/mavzusiz, yorug'/qorong'i) — critical/serious 0 (tuzatishdan keyin); 320px reflow
  barcha sahifada 320; klaviatura: birinchi Tab skip link, fokus ko'rinadi.
- Davom etilishi kerak: NVDA/VoiceOver/TalkBack, zoom 200–400%, matn oralig'i, to'liq klaviatura
  yo'li, forced colors, owner qurilmasi — OPEN. Moderate `heading-order` (legacy kartalar, kontent).
  Keyingi kesim PUB1.8a.

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.7b — o'z serverimizdagi shrift/ikonka, route bundle, asset byudjeti

Legacy sahifalar har tashrifda Google Fonts va jsDelivr'ga murojaat qilardi (IP uchinchi tomonga,
CDN yiqilsa ikonkasiz), V1 ochiq sahifalar ishlatilmaydigan `auth.css`/`learning.css`/`shell.js`ni
yuklardi, sekinlashishni ushlaydigan signal yo'q edi.

- Branch: `claude/pub17b-route-bundles`; kod commit **`be95064`**. Migration yo'q.
- Qarorlar: `static/vendor/` (Space Grotesk 5.2.10 o'zgaruvchan, Space Mono 5.2.9, Bootstrap Icons
  1.11.3; OFL/MIT litsenziyalari; npm'dan, pinned) — 7 shablon; CSP'dan Google Fonts va jsDelivr
  olib tashlandi (`font-src 'self'`), maxfiylik inventaridan ham; V1 `app_bundle` bloki ochiq
  sahifada bo'sh (CSS ~11 000 → 8 210 bayt gzip); `frontend/public_budgets.py` byudjeti CI'da;
  karta rasmlari lazy + band joy, bosh rasm sekin emas; `audit_public_media` (faqat o'qiydi);
  legacy CSS'da reduced-motion. `collectstatic` manifest vendor fayllarni hash bilan qayta yozdi.
- Test: yangi `frontend/test_public_budgets.py` (9); to'liq `manage.py test` — **3222 OK (skipped=70)**; `node
  --test` 193 OK. Nazorat yugurishi: 10 ta buzilish (CDN qaytdi, CSP kengaydi, ochiq sahifada
  ilova bundle, tor byudjet, bosh rasm lazy, karta joyi yo'q, auditda qoralama, xabar uslubsiz,
  ikonka so'rov qatori, yo'q static fayl) — hammasi FAIL, tiklangach bayt-bayt bir xil. Birinchi
  yugurishda CDN buzilishini faqat shablon skaneri ushladi (tahlilchi `href`→`rel` tartibini
  ko'rmasdi) — tahlilchi tuzatildi, endi sahifa testi ham ushlaydi.
- Brauzer (DB nusxasi): legacy Blog — tashqi so'rov 0, Space Grotesk va ikonkalar lokal, turkcha
  `latin-ext` faqat kerak bo'lganda; V1 Blog — `auth`/`learning`/`shell` yo'q, ko'rinish o'zgarmagan.
- Davom etilishi kerak: Docker image qayta yig'ilishi (yangi static); renditions/srcset, video
  poster/caption, Lighthouse/RUM — keyingi kesimlar. Keyingi kesim PUB1.7c.

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.7a — rost va o'zi yetarli holat sahifalari

Xato sahifalari Google Fonts va jsDelivr'ga tayanardi, 500 "jamoamiz xabardor qilindi" derdi (alert
kanali yo'q), 500 shabloni kontekst protsessorlari orqali bazaga tegardi, texnik ishlar va oflayn
sahifalari `location.reload()` bilan POST'ni qayta yuborishi mumkin edi, `/healthz`/`/readyz` esa
begonaga muhit, reliz va probe ro'yxatini berardi.

- Branch: `claude/pub17a-system-states`; kod commit **`e06d765`**. Migration core 0012
  (`maintenance_retry_after_minutes`, default 0 — additiv).
- Qarorlar: `core/system_states.py::render_state` (kontekst protsessorlarisiz; 500 `allow_db=False`
  va `BARE_500` zaxirasi; `no-store` + `noindex`); lokal `css/system-states.css`; 403 kirish faqat
  mehmonga; 404 real yo'llar; POST qayta yuborilmaydi; `Retry-After` faqat owner belgilasa; oflayn
  sahifa service worker va'da qilmaydi; CSRF sahifasi ham shu qobiqda; probe'lar begonaga faqat
  `status`, egasiga tafsilot (Docker healthcheck o'zgarmadi). Owner sahifasida 10-panel.
- Test: yangi `core/test_system_states.py` (16); readiness testlari tafsilotni egasi sifatida
  o'qiydi; panel soni 9→10; to'liq `manage.py test` — **3213 OK (skipped=70)**. Nazorat yugurishi: 13 ta buzilish
  (soxta "xabardor", tashqi shrift, inline skript, POST replay, 500'da baza, sarlavhasiz, a'zoga
  kirish, taxminiy Retry-After, healthz va readyz sizishi, BARE_500'siz, 404 yo'lsiz, reload tugmasi)
  — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (DB nusxasi, 375px, yorug' va qorong'i): `/maintenance/` 503, `Retry-After` yo'q, "hali
  belgilanmagan"; `/offline/` rost matn; yagona tashqi so'rov — lokal CSS; `/healthz`, `/readyz`
  begonaga faqat `status`. Preview bazaga core 0012 qo'llandi.
- Davom etilishi kerak: Django butunlay o'chganda Caddy o'z 502'sini beradi — statik outage sahifasi
  deploy kesimi; sayt bo'ylab texnik ishlar rejimi yo'q. Keyingi kesim PUB1.7b.

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.6b — SIT bitta adapter orqali umumiy ochiq qatlamda

SIT route registri, meta, sitemap va cache'ni PUB1.1'dan olgan edi, lekin "nashr etilgan" qoidasi
view, selector va sitemap'da alohida-alohida yozilgan, katalog sahifalash havolalari `page`ni
takrorlardi, nashr etilmagan universitet e'lon orqali sizardi va universitet sahifasi 5 000 so'm
to'lov, ustoz xonasi va umumiy AI suhbatiga yo'llardi (SIT-01 audit: dead-end).

- Branch: `claude/pub16b-sit-public-adapter`; kod commit **`35daa88`**. Migration yo'q.
- Qarorlar: `sit/public.py` effective selectorlari + `catalog_url`; `sit/policy.py::can_preview`;
  katalog kirishi umumiy chegarada, mavjud bo'lmagan sahifa 404, toza raqamli sahifalar va qaytish
  ikkala rendererda; eskirgan universitet yashirilmaydi (SIT1.0b qoidasi); CTA'lar SIT1.0a 1–2-band
  bilan bir xil (katalog solishtiruvi, sozlangan aloqa yoki halol "hozircha qabul qilinmaydi").
  SIT-REFORM-PLAN'ga koordinatsiya izohi qo'shildi.
- Test: yangi `sit/test_public_adapter.py` (11, ikkala renderer); to'liq `manage.py test` —
  **3197 OK (skipped=70)**. Nazorat yugurishi: 13 ta buzilish (sitemap o'z qoidasi, selector o'z qoidasi, e'lon
  sizishi, har kimga preview, URL'da standart status, sahifa siqish, chegarasiz q, legacy orqaga
  ildizga, AI CTA qaytdi, to'lov da'vosi qaytdi, aloqa e'tiborsiz, kartada qaytishsiz, N+1) —
  hammasi FAIL, tiklangach bayt-bayt bir xil. To'lov da'vosi testi avval o'tib ketdi (HTML
  `&#x27;`), test tuzatildi.
- Brauzer (DB nusxasi, V1 va legacy, 375px): vaqtinchalik e'lon qilingan va qoralama universitet
  bilan — qoralama va uning e'loni hech qayerda yo'q, `utm` qaytishdan tushdi, orqaga ayni filtrga,
  eskirgan sana ko'rinadi, aloqa sozlanmagani uchun halol xabar. Sinov ma'lumoti o'chirildi.
- Davom etilishi kerak: owner `Sayt sozlamalari`da telefon/email kiritsa SIT yordam bloki shu
  aloqani ko'rsatadi. Keyingi kesim PUB1.7a.

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.6a — Blog umumiy ochiq kontraktda

Blog meta/cache/tracking qoidalarini PUB1.0–1.1’dan olgan edi, lekin ro'yxat so'rovi chegarasiz,
legacy sahifa havolalari kodlanmagan, muallif va izoh egasi ismi o'rnida login chiqardi, legacy
qoralama ko'rinishida olqish/izoh formasi bor edi. Domen (izoh, olqish, studio) o'zgarmadi.

- Branch: `claude/pub16a-blog-public-contract`; kod commit **`517b88f`**. Migration yo'q.
- Qarorlar: `frontend/public_query.py` — katalog va Blog uchun bitta kirish/sahifa qoidasi;
  `blog/listing.py::BlogListQuery` (teg faqat slug, to'liq tartib, toza havolalar, carousel so'rovi
  olib tashlandi); `public_v1.safe_return_to` ikkala rendererda; `frontend/public_people.py` —
  ism yoki umumiy nom, login hech qayerda (JSON-LD va kurs o'qituvchisi ham); legacy qoralama/yopiq izoh/ko'rishlar soni
  rost ko'rsatildi; JavaScriptsiz olqish formasi maqolaga qaytadi (JSON standart javob saqlandi).
- Test: yangi `blog/test_public_contract.py` (16, ikkala renderer) va `frontend/test_public_people.py` (2);
  to'liq `manage.py test` —
  **3186 OK (skipped=70)**. Nazorat yugurishi: 16 ta buzilish (chegarasiz q, tekshirilmagan teg, `id`siz tartib,
  kodlanmagan havola, har qanday return_to, username zaxirasi, JSON-LD username, qoralamada olqish,
  yopiq izoh yashirilgan, JSON sahifa, N+1, tanlangan ikki marta, bir xil karta nomi, izohga kirish
  boshiga, kurs kartasi va kurs sahifasida username) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (DB nusxasi, V1 va legacy, 375px): qidiruv 80 belgi, filtrlangan ro'yxat `noindex, follow`,
  canonical toza; karta → maqola → "Blog" ayni qidiruvga qaytdi; muallif "Platforma muallifi"
  (DB'dagi akkauntda ism yo'q); gorizontal siljish yo'q. Renderer flagi qaytarildi.
- Davom etilishi kerak: owner akkauntida to'liq ism bo'lmasa maqolalarda "Platforma muallifi"
  chiqadi — ism sozlamalardan qo'yiladi (kurs o'qituvchisi uchun ham). Keyingi kesim PUB1.6b.

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.5d — ballar ilovasi yopildi, eski havola minimal

Ballar ilovasi (imtihon natijalari) aniq `AZ-…` ID bilan har kimga ochiq edi; eski sertifikat
sahifasi esa ism, ball, daraja va o'qituvchini ko'rsatardi — ID'da o'quvchi va kurs raqami bor,
qolgan 24 bit taxmin qilinadi.

- Branch: `claude/pub15d-certificate-legacy`; kod commit **`0b54d55`**. Migration yo'q.
- Qarorlar: ilova private (login + egasi/xodim, aks holda 404); eski havola — egasi/xodimga to'liq
  hujjat, boshqalarga minimal ko'rinish (o'tish davri flagi `certificate_legacy_public_view`, default
  ON; owner yopadi); kesh telemetriyasi (`certificate_legacy_views_30d`); `backfill_certificate_tokens`
  (davom ettiriladi, digest, kod chiqarilmaydi); o'quvchiga yangi havola flag yoqilgandagina, o'chsa
  eski havola qaytadi. Hech narsa o'chirilmadi.
- Test: yangi `courses/test_certificate_legacy.py` (14); 4 ta mavjud test fayli ilova/hujjatni egasi
  sifatida ochadigan qilib moslandi; route snapshot'da ilova private; to'liq `manage.py test` —
  **3168 OK (skipped=70)**. Nazorat yugurishi: 11 ta buzilish (ochiq ilova, loginsiz ilova, hammaga to'liq hujjat,
  xodim e'tiborsiz, o'tish davri flagi e'tiborsiz, noto'g'ri ID sanalmaydi, yashirin ko'rinadi,
  telemetriyasiz, flagsiz havola, backfill hamma qatorga, backfill yozmaydi) — hammasi FAIL, tiklangach
  bayt-bayt bir xil.
- Brauzer (DB nusxasi): mehmon eski havolada minimal tasdiq va "Bu eski havola" izohini ko'rdi;
  ilova login sahifasiga yo'naltirdi. Sinov sertifikati o'chirildi, flag qaytarildi.
- Davom etilishi kerak: deploy'dan keyin `backfill_certificate_tokens --apply`; owner — yangi
  tekshiruvni yoqish (PUB-D4) va o'tish davrini yopish (PUB-D15). Keyingi kesim PUB1.6a.

## 2026-10-20 [Claude]: PUBLIC-01 / PUB1.5c — sertifikatni tasodifiy kod bilan tekshirish

2026-10-19 da limit tufayli WIP sifatida to'xtatilgan (`3d1127a`), 2026-10-20 da yakunlandi.
Eski sertifikat havolasi `AZ-<kurs>-<o'quvchi>-<6 belgi>` — ID'lar ochiq, qolgan 24 bit taxmin
qilinadi; sahifa ism va ballni, ilova imtihon natijalarini ko'rsatadi.

- Branch: `claude/pub15c-certificate-token`; kod commit **`53d0e54`**. Migration courses0027 +
  core0011 (additive).
- Qarorlar: 192-bitli `public_token` (to'qnashuvda qayta urinish), issuance'da beriladi; minimal
  `lookup` (holat, default qisqartirilgan ism, kurs, sana; bitta so'rov); bekor qilish rost, sababi
  yopiq; o'chiq flag, yo'q, yashirin va noto'g'ri kod bir xil 404; noto'g'ri kod IP throttle (owner
  sozlamasi), to'g'ri kod sanalmaydi; kod logga/auditga/hisoblagichga yozilmaydi; flag
  `certificate_public_verifier` default OFF (PUB-D4); `certificate_public_status` buyrug'i.
- Test: `courses/test_certificate_verifier.py` — 17 test; to'liq `manage.py test` — **3153 test, OK (skipped=70)**.
  Birinchi to'liq yugurishda `public_meta` kontrakti 2 FAIL: o'chiq flagda Django 404 sahifasi
  `noarchive`siz edi — endi ayni "topilmadi" shabloni (imkoniyat borligi ham bilinmaydi).
  Nazorat yugurishi: 12 ta buzilish (qisqa kod, qayta urinishsiz, issuance'siz, flag e'tiborsiz,
  doim to'liq ism, yashirin ko'rinadi, bekor qilingan "amalda", noto'g'ri kod sanalmaydi, to'g'ri
  kod sanaladi, CAS'siz, format tekshiruvisiz, tashqi shrift) — hammasi FAIL (bittasi test kuchaytirilgach),
  tiklangach bayt-bayt bir xil.
- Brauzer (DB nusxasi, flag vaqtincha ON): "Haqiqiy sertifikat", "Dilnoza K.", kurs, sana; ball/ID
  yo'q; 375px'da siljish yo'q; qorong'i rejimda status rangi kontrasti ko'tarildi; noto'g'ri kod —
  "topilmadi". Sinov sertifikati o'chirildi, flag qaytarildi.
- Davom etilishi kerak: PUB1.5d (mavjud sertifikatlarga kod, o'quvchiga yangi havola, ilovani
  yopish, eski havola grace); Caddy log filtri (reja bo'limida, ops sinab qo'llaydi); flagni yoqish —
  owner qarori.

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.5b — brauzerda nima saqlanadi: dalil bilan ro'yxat

Sayt qaysi cookie va brauzer xotirasini nima uchun yozishi hech qayerda yozilmagan edi; CSP esa
ishlatilmayotgan Google Analytics/Tag Manager'ga ruxsat berib turardi; formalar nima yig'ilishini
aytmasdi.

- Branch: `claude/pub15b-cookie-inventory`; kod commit **`c5b751d`**. Migration yo'q.
- Qarorlar: `frontend/privacy_inventory.py` registry (3 faol cookie + 1 olib tashlangan, 4 mavzu
  kaliti, 5 sessionStorage prefiksi, 4 tashqi manba) → `PUBLIC-COOKIE-INVENTORY.md`
  (`manage.py privacy_inventory --write`); qamrov koddan (fayl skaneri) va javobdan (public route'lar
  ×2 renderer × mehmon/a'zo, login/logout); CSP'dan analitika domenlari olib tashlandi; ixtiyoriy
  maqsad yo'q (PUB-D6) — rozilik banneri qurilmadi; `frontend/activity_notices.py` +
  `{% activity_notice %}` — ro'yxat, tiklash, Telegram, blog izohi, to'lov cheki (V1 va legacy).
- Test: `frontend.test_privacy_inventory` — 13 test, OK; to'liq `manage.py test` — **3136 test, OK (skipped=70)**.
  Nazorat yugurishi: 10 ta buzilish (ro'yxatsiz storage fayli, o'chirilgan yozuv, qo'lda tahrirlangan
  hujjat, CSP'da tracker, sahifada gtag, KVKK da'vosi, eslatmasiz ro'yxat, yopiq ro'yxatda Telegram
  eslatmasi, legacy chekda eslatmasiz, ro'yxatsiz cookie) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer: ro'yxat sahifasida eslatma va Telegram eslatmasi maxfiylik havolasi bilan; tugmadan
  ajralishi va havola tagchizig'i uchun kichik V1 CSS qoidasi qo'shildi; 320px'da siljish yo'q.
- Davom etilishi kerak: Google Fonts/jsDelivr'ni o'z serverdan berish (PUB1.7b); ixtiyoriy analitika
  faqat PUB-D6 qaroridan keyin (avval ro'yxat, keyin rozilik). Keyingi kesim PUB1.5c.
## 2026-10-19 [Claude]: Xavfsizlik — aiohttp 3.14.3 → 3.14.5 (3 yangi advisory)

PUB1.5b PR'ida "Sir va bog'liqlik zaifligi skani" yiqildi: `aiohttp==3.14.3` uchun yangi
advisory'lar — CVE-2026-111063 (umumiy cookie'da Secure atributi), CVE-2026-111064 (server
so'rov/sarlavha timeout'i yo'q), GHSA-2g87-pp6c-29x5 (cheksiz xotira/CPU). Uchalasi 3.14.4'da
tuzatilgan (OSV); 3.14.5'da advisory yo'q. aiohttp 3.14.5 `yarl>=1.25.1` talab qiladi →
`yarl` 1.23.0 → 1.25.1 (advisory yo'q). aiogram 3.30.0 `aiohttp<3.15` bilan mos; `pip check` toza.

- Branch: `claude/deps-aiohttp-3-14-5`; faqat `requirements.txt`. Istisno reyestriga yozilmadi —
  tuzatilgan versiya bor.
- Test: to'liq `manage.py test` (yangi versiyalar bilan) — **3123 test, OK (skipped=70)**.
- Deploy: Docker image qayta qurilishi kerak (yangi paket versiyalari).

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.5a — maxfiylik va shartlar: o'zgarmas versiyalar

Maxfiylik siyosati va foydalanish shartlari bitta o'zgaruvchan `LegalPage` qatori edi: kim, qachon
qaysi matnni tasdiqlagani, qachondan amal qilishi va oldingi matn saqlanmasdi; owner uni faqat
production'da o'chiq turgan Django admin orqali tahrirlay olardi.

- Branch: `claude/pub15a-legal-revisions`; kod commit **`cee672a`**. Migration frontend0023
  (expand-only: `LegalDocument`, `LegalRevision`).
- Qarorlar: `frontend/legal_revisions.py` yagona hayot sikli (qoralama → tasdiq → nashr → arxiv;
  tasdiqlangan matn o'zgarmaydi; saqlashda tozalash + SHA-256; CAS + row lock; har o'tish auditda);
  amaldagi versiya hisoblanadi (rejalashtirilgan versiya cron'siz kuchga kiradi, public GET
  yozmaydi); amaldagisi arxivlansa oldingisi qaytadi; umumiy namuna matn tasdiqlanmaydi (PUB-D5);
  eski qatordan faqat tasdiqlanmagan qoralama (`backfill_legal_revisions`, owner tugmasi).
  Owner sahifasi `/backoffice/legal/` (yangi, tahrir, yopiq ko'rib chiqish) — 4 private route
  registry va snapshot'ga qo'shildi. FAQ `LegalPage`da qoldi.
- **Deploy oqibati:** owner versiyani nashr qilmaguncha production'da maxfiylik va shartlar
  "hali e'lon qilinmagan" (503, Control Center qizil). Owner yo'li: `/backoffice/legal/` → matn
  (yoki "Eski matndan qoralama", agar haqiqiy matn bo'lsa) → tasdiqlash → nashr.
- Test: yangi `frontend/test_legal_revisions.py` — 25 test (1 PostgreSQL parallel nashr, CI'da);
  9 ta mavjud test fayli fixture'i amaldagi versiyaga moslandi (`frontend/testing_legal.py`);
  to'liq `manage.py test` — **3123 test, OK (skipped=70)**. Nazorat yugurishi: 12 ta buzilish (jadvalni e'tiborsiz
  qoldirish, har holat amalda, tasdiqlanganni tahrirlash, namunani tasdiqlash, CAS'siz, arxivsiz,
  tozalanmagan matn, eski qatorga fallback, keshlanadigan ko'rib chiqish, ikki marta backfill, ochiq
  owner sahifasi, readiness eski qatordan) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (DB nusxasi): CKEditor bilan qoralama → tasdiq → nashr → `/terms-of-service/` "Versiya 1.0 ·
  19.10.2026 dan amal qiladi" va matn; maxfiylik 503 qoldi. Sinov owner'i va yozuvlar o'chirildi.
- Davom etilishi kerak: owner/yurist haqiqiy matnni beradi va nashr qiladi; `LegalAcceptance` faqat
  yurist talab qilsa; keyingi kesim PUB1.5b.

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.4e — Telegram kirishiga QR kod

Owner ruxsati bilan (2026-10-19) PUB1.4e'da qoldirilgan QR qo'shildi: kompyuterda boshlagan odam
telefon kamerasi bilan skanerlaydi va tasdiqni telefondagi Telegramda qiladi.

- Branch: `claude/pub14e-telegram-qr`; kod commit **`feadc61`**. Yangi bog'liqlik: `segno==1.6.6`
  (sof Python, o'z bog'liqligi yo'q) — **Docker image qayta qurilishi kerak**. Migration yo'q.
- Qarorlar: init javobida `qr` — bot havolasining SVG `data:` URI'si (oq fon, CSP `img-src data:`
  allaqachon ruxsat beradi); JS faqat `data:image/svg+xml`ni yuklaydi; telefonda (<640px) QR
  yashirin, havola tugmasi qoladi; `figcaption` va `alt` bilan.
- Test: `users.test_telegram_auth_ux` — 15 test, OK; `node --test` **193/193**; to'liq
  `manage.py test` — **3098 test, OK (skipped=69)**. QR `zxing-cpp` (vaqtinchalik papkada, venv'ga emas) bilan
  dekodlandi — natija aynan bot havolasi (version 5). Nazorat: SVG bo'lmagan QR yuklanadi,
  init'da QR yo'q, ko'rinadigan QR qutisi — 3/3 FAIL, tiklangach bayt-bayt bir xil.
- Brauzer: kompyuterda 164px QR, 375px'da yashirin va siljish yo'q. Jonli server ilova
  tomonidan to'xtatilgan ekan — qayta ishga tushirildi (telefon manzili yana ishlaydi).

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.4e — Telegram orqali kirish: tugma bilan tasdiq va tushunarli holatlar

Bot `/start auth_…` olgan zahoti kirishni tasdiqlardi: begona odam o'z brauzerida boshlagan
havolani yuborib, uni bosganning hisobiga kirib olishi mumkin edi. Rad etilgan oqim (ro'yxat yopiq,
hisob faol emas) brauzerda 5 daqiqa jim "kutilmoqda" turardi. Legacy sahifa havolani `window.open`
bilan asinxron ochardi (popup bloklanardi), bekor qilish yo'q edi, JS'siz o'lik `href="#"` tugma
qolardi.

- Branch: `claude/pub14e-telegram-auth-ux`; kod commit **`4e8f41d`**. Migration users0024
  (faqat `declined` choice, sxema o'zgarmaydi).
- Qarorlar: bot avval nima so'ralayotganini, yangi profil nima yozishini va saytdagi 3 xonali kodni
  (`confirmation_code`, saqlanmaydi) ko'rsatib «Kirishni tasdiqlash» / «Bu men emas» tugmasini
  kutadi; umidsiz so'rov (faol emas; ro'yxat yopiq va ulanmagan) darhol `declined`; tasdiqlagan
  odam brauzer olishidan oldin qaytarib olishi mumkin, begona Telegram yo'q. Ikki renderer bitta
  panel (`components/telegram_auth_panel.html`) va `frontend_v1/js/login.js`; `static/js/telegram-login.js`
  o'chirildi. Muddat daqiqalarda (alohida taymer yo'q), jonli hudud faqat holat o'zgarganda,
  `visibilitychange`da darhol tekshiruv. QR kod qilinmadi — yangi kutubxona owner ruxsati bilan.
- Test: `manage.py test users.test_telegram_auth_ux users.test_registration_policy` — 41 test, OK;
  `node --test` **191/191**; to'liq `manage.py test` — **3097 test, OK (skipped=69)**. Ro'yxat yopiq holati testi
  `pending` o'rniga `declined` va brauzer `status` javobini kutadigan qilib yangilandi.
  Nazorat yugurishi: 13 ta buzilish (avto-tasdiq, erta rad etish, declined terminal emas, begona
  qaytarib olish, kodsiz init, ko'rinadigan panel, eski legacy skript, bir xil kirish matni, ro'yxat
  yopiqda pending, JS declined, JS panel ochilmaydi, JS visibilitychange, JS kod tekshiruvi) —
  hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (DB nusxalari): V1 — kod 755 brauzer va bot xabarida bir xil, tasdiqdan keyin
  `/courses/`ga (next) kirdi; legacy — «Bu men emas»dan keyin darhol “tasdiqlanmadi”, kirish yo'q;
  bekor qilish POST 200; 320px'da gorizontal siljish yo'q. Sinov hisoblari va hisoblagichlar
  o'chirildi.
- CI PostgreSQL ishi birinchi urinishda testlardan keyin yiqildi: bot handler testlaridagi
  `sync_to_async` oqimi DB ulanishini ochiq qoldirib, test bazasini o'chirishga to'sqinlik qildi
  ("being accessed by other users"). Test endi handlerni `connections.close_all` bilan yopadi
  (`bot/test_metrics.py` naqshi); production kodi o'zgarmadi.
- Davom etilishi kerak: real Telegram bilan owner qabul tekshiruvi (bot tugmalari prod tokenida);
  QR uchun kutubxona qarori; PUB1.4d (SMTP) yoki PUB1.5a.

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.4c — auth javoblari hisob borligini bildirmaydi

Login noma'lum email uchun bitta parol xeshiga kam ishlardi (javob vaqti hisob borligini
bildirardi); parol tiklash xati so'rov ichida yuborilib, mavjud email uchun javob SMTP vaqtiga
cho'zilardi; ro'yxatda faqat muvaffaqiyatli hisob sanalardi — band-email xatosi orqali
emaillarni cheksiz sinab chiqish mumkin edi, limitdan keyingi 429 sahifasi ham band-email
xatosini chizardi; `/admin/` login va sozlamalardagi joriy parol tekshiruvi cheklanmagan edi;
username boshqa hisob emailiga teng bo'lsa login 500 berardi.

- Branch: `claude/pub14c-auth-enumeration`; kod commit **`d36ff89`**. Migration core0010
  (`auth_register_attempt_ip_limit`, additive, default 20).
- Qarorlar: backend noma'lum/noaniq identifikatorda ham xeshlaydi, username ustun, yagona email;
  `AfterResponseRedirect` — tiklash ishi `close()`da (Daphne logida 302 qatori xatdan oldin);
  ro'yxat xato urinishi sanaladi va limit sahifasi bog'lanmagan forma; band-email matni
  tiklashni faqat xat yetadigan muhitda taklif qiladi; admin login va parol o'zgartirish
  `auth_abuse`ga ulandi (login limitini bo'lishadi); parol tiklansa login hisoblagichi
  tozalanadi. Serverda `sleep`, CAPTCHA va sessiya qatlami ataylab qo'shilmadi (reja
  bo'limida sabablari); ro'yxat enumeration qoldig'i PUB-D14 (email tasdig'i)ga bog'liq.
- Test: `manage.py test users.test_auth_enumeration users.test_auth_throttle
  users.test_auth_clarity` — **58 test, OK (skipped=1, PostgreSQL)**; to'liq `manage.py test`
  — **3083 test, OK (skipped=69)**. Vaqt shartnomasi soat bilan emas: har yo'lda xesh soni bir xil, javobdan oldin
  `users_customuser`ga so'rov 0. Nazorat yugurishi: 12 ta buzilish (dummy xesh, eski lookup,
  xato urinish yozuvi, bog'langan limit formasi, urinish peek'i, sinxron tiklash, ikki marta
  close, close xatosi, tiklashdan keyin tozalash, parol o'zgartirish bloki, admin forma, tiklash
  matni) — hammasi FAIL, tiklangach bayt-bayt bir xil.
- Brauzer (DB nusxasi, ASGI): band email — yangi matn, fokus emailda, parol bo'sh; 20 xato
  urinishdan keyin 429, umumiy xabar, band-email matni yo'q, email saqlangan; parol tiklashda
  302 javob logi xatdan oldin. Vaqtinchalik sinov hisobi va hisoblagichlar o'chirildi.
- CI PostgreSQL ishi birinchi urinishda 2 ERROR berdi: testdagi to'g'ridan-to'g'ri
  `response.close()` `request_finished` → `close_old_connections` orqali test tranzaksiyasi
  ulanishini yopardi (SQLite'da ko'rinmaydi). Test endi test client kabi yopadi (`1bf2e7c`);
  production kodi o'zgarmadi — xat ishi `super().close()`dan oldin.
- Davom etilishi kerak: PUB1.4d (tiklash xatini production'da yetkazish dalili — SMTP owner
  qo'lida). Ro'yxat enumeration'ini to'liq yopish uchun PUB-D14 (email tasdig'i) owner qarori.

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.4b — auth formalarida xato bir marta, aniq va o‘zbekcha

Owner qarori (2026-10-19): PUB1.4a (pricing) keyinga qoldirildi — refund/renewal siyosati
matni yo‘q. Shuning uchun keyingi to‘siqsiz kesim PUB1.4b qilindi.

Ro‘yxat formasi xato bilan qaytsa xato uch joyda turardi (flash xabar, umumiy banner, maydon
yonida); legacy’da Django’ning `aria-describedby` havolalari mavjud bo‘lmagan elementga
ishora qilardi, xatolar inglizcha edi (“This field is required.”, “Please enter a correct
username…”); login xato bilan qaytganda fokus yana nom maydonida edi; CSRF rad etilsa
inglizcha texnik sahifa chiqardi.

- Branch: `claude/pub14b-auth-clarity`; kod commit **`a6382e9`**. Migration yo‘q.
- Qarorlar: bitta xulosa (umumiy xato + “N ta maydonni tekshiring”), flash takrori olib
  tashlandi; legacy xato/yordam matni `id` oladi; `auth-validation.js` (ikki renderer) — inline
  required/email/mos emas, birinchi xatoga fokus, tuzatishda eskirgan xabar olinadi, parol
  siyosati faqat serverda; o‘zbekcha xatolar va autocomplete ikkala renderer’da; imzoli niyatdan
  “to‘lov sahifasiga qaytasiz” eslatmasi; `CSRF_FAILURE_VIEW` → o‘zbekcha “Sahifa eskirgan”;
  legacy auth footer’ida huquqiy havolalar (44px), soxta “UZ/EN” olib tashlandi.
- Test: `manage.py test users.test_auth_clarity` — **11 test, OK**; `node --test` 184/184
  (yangi `auth-validation.test.mjs`); to‘liq `manage.py test` — **3065 test, OK (skipped=69)**
  (birinchi yugurishdagi favicon shartnomasi xatosi CSRF sahifasiga favicon qo‘shib tuzatildi);
  o‘z-review tozalashidan keyin `manage.py test users core.test_brand_control frontend
  courses.test_public_intent` — **576 test, OK**. Nazorat yugurishi: 11 ta buzilish (flash
  takrori, xato `id`si, autofocus, xom `next` eslatmasi, CSRF sahifasi, huquqiy havolalar,
  inglizcha login/required, xulosa soni, JS mos emaslik, legacy onboarding eslatmasi) — hammasi
  FAIL, tiklangach PASS.
- Brauzer (DB nusxasi, V1 va legacy): bo‘sh/yaroqsiz email/mos emas birga, “3 ta maydonni
  tekshiring”, fokus birinchi xatoda, tuzatishda “2 ta”; server dublikat email — bitta xato,
  fokus emailda, parol bo‘sh qaytdi, email saqlandi, flash yo‘q; 320/375px’da siljish yo‘q,
  huquqiy havolalar 44px.
- Davom etilishi kerak: PUB1.4c (login/register/reset throttle va enumeration). UX-04’ning
  native klaviatura/AT va owner qabul qismi ochiq.

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.3d — kurs sahifasidan kirgan mehmon aynan o‘sha checkout’ga qaytadi

Kurs sahifasida mehmon “Kirish”ni bossa, kirgach yana o‘sha kurs sahifasiga tushardi va
“Kursga yozilish”ni qayta bosishi kerak edi; “Ro‘yxatdan o‘tish” havolasi esa umuman qaytish
manzilini olib yurmasdi. Tanlangan tarif ham yo‘qolardi.

- Branch: `claude/pub13d-public-intent`; kod commit **`0d336ee`**. Migration `core/0009`
  (`OperationalSettings.public_intent_minutes`, qo‘shimcha maydon).
- Qarorlar: `frontend/public_intent.py` — imzoli turlangan konvert (manzil turi, kurs, tarif
  kodi, nonce; URL/narx/PII yo‘q); token xavfsiz ichki `next` bo‘lib mavjud auth oqimida yuradi;
  `public_intent_continue` (login, GET, yozuvsiz) kurs/a’zolik/qabul/tarifni PUB1.3b taklifi
  orqali qayta tekshiradi va checkout (`plan_id` bilan), kurs sahifasi (sabab) yoki katalogga
  yuboradi; nonce bo‘yicha bir martalik jurnal. Muddat owner panelida (5–1440 daqiqa, default
  120). Kurs sahifasida har tarifga “… bilan davom etish” havolasi.
- Test: `manage.py test courses.test_public_intent` — **15 test, OK**; to‘liq `manage.py test` (main bilan merge’dan keyin) — **3055 test, OK (skipped=69)**; `node --test` 179/179;
  nazorat yugurishi: 10 ta buzilish (V1 raw next, legacy ro‘yxat havolasi, yopiq qabul, tarifga
  ishonish, a’zolik, versiya, qotirilgan muddat, nonce takrori, yopiq ro‘yxat `next`, panel
  konteksti) — hammasi FAIL, tiklangach PASS.
- Brauzer (DB nusxasi): mehmon → “Pro bilan davom etish” → kirish → `/checkout/course/7/?plan_id=2`,
  Pro (199 000 so‘m) tanlangan. Shu tekshiruvda formalar `Origin: null` bilan 403 olayotgani
  topildi — PR #220 bilan alohida tuzatildi va bu branch’ga merge qilindi.
- Davom etilishi kerak: PUB1.4a (pricing) — A4 offer/legal-copy schema stop gate’i bor.

## 2026-10-19 [Claude]: Tuzatish — haqiqiy brauzerda login/ro‘yxat/parol formasi CSRF 403 berardi

PUB1.3d’ni brauzerda sinayotganda ro‘yxatdan o‘tish formasi “CSRF verification failed —
Origin checking failed: null” bilan 403 qaytardi. Sabab mening ikki o‘zgarishim edi:
PUB1.1d sensitive sahifalarga (login, ro‘yxat, parol) va PUB1.0f yangi parol sahifasiga
`Referrer-Policy: no-referrer` qo‘ygan. Fetch standarti bo‘yicha brauzer bunday sahifadagi
formani `Origin: null` bilan yuboradi, Django CSRF esa uni rad etadi. Django test client
`Origin` yubormagani uchun hamma testlar yashil edi.

- Branch: `claude/fix-auth-form-origin`; kod commit **`a01605e`**. Migration yo‘q.
- Tuzatish: ikki joyda `same-origin` (`frontend/public_response.py`,
  `users/frontend_v1_auth.py`) — token/URL boshqa saytga Referer bo‘lib ketmaydi, bir xil
  saytdagi forma haqiqiy `Origin` bilan boradi. Yangi `frontend/test_form_origin.py`
  sahifaning referrer siyosatidan brauzer yuboradigan `Origin`ni hisoblab, login, ro‘yxat,
  parol so‘rovi va yangi parol formalarini CSRF yoqilgan holda yuboradi (ikki renderer).
- Test: `manage.py test frontend.test_form_origin frontend.test_public_response
  users.test_password_reset_delivery` — **23 test, OK**; nazorat: ikkala joyni `no-referrer`ga
  qaytarish — origin testlari FAIL (403), tiklangach PASS. Brauzer: DB nusxasida ro‘yxat
  formasi endi onboarding’ga o‘tdi (avval 403).
- Ta’sir: production’ga yetmagan (oxirgi AWS relizi 2026-09-26). Lokal `main`da 2026-10-17
  (PR #207/#212) dan beri brauzerda login/ro‘yxat/parol formasi ishlamagan.

## 2026-10-19 [Claude]: PUBLIC-01 / PUB1.3c — kurs sahifasi va kartasi faqat bor faktlar bilan

Kurs sahifasi “0 imtihon”, “0 o‘quvchi” kabi bo‘sh faktlarni ko‘rsatardi, legacy
sidebar esa dalilsiz va’dalar ro‘yxatini qotirib chizardi (“Cheksiz AI repetitor”,
“Jonli guruh darslari”, “To‘liq imtihon muhiti”, “Tasdiqlangan sertifikat”). Narx
va tariflar kurs sahifasida umuman yo‘q edi; telefonda keyingi qadam sahifa oxirida.

- Branch: `claude/pub13c-course-page`; kod commit **`09e60c1`**. Migration yo‘q.
- Qarorlar: `build_course_facts` (sertifikat faqat oraliq + yakuniy imtihon bo‘lsa —
  `completion_service` shuni talab qiladi; kurs shartlari ro‘yxat); sidebar’da PUB1.3b
  taklifidagi mavjud tariflar (narx `public_som`, 30 kun, imkoniyatlar); yopiq qabulda narx
  yo‘q; sozlangan aloqa bo‘lsa “Savolingiz bormi?”; tanishtiruv videosi (`preload="none"`);
  tor ekranda birinchi ekranda qisqa taklif; katalog kartasida eng arzon mavjud narx,
  0 son yo‘q, V1 havola nomi noyob. Natija/talab/yuklama maydoni yo‘q — taxmin qilinmadi.
- Test: safe env’da `manage.py test courses.test_public_course_page` — **10 test, OK**;
  to‘liq `manage.py test` — **3036 test, OK (skipped=69)**; `node --test` 179/179;
  `check`, `makemigrations --check` toza. Nazorat yugurishi: 10 ta buzilish (legacy
  dalilsiz band, sertifikat qoidasi, V1/legacy 0 fakt, yopiqda narx, aloqa namunasi,
  karta nomi, eng arzon narx manbai, narx formati) — hammasi FAIL, tiklangach PASS.
- Brauzer (DB nusxasi, V1 :8050 va legacy :8051): uch tarif (99 000 / 199 000 /
  299 000 so‘m) imkoniyatlari bilan; “8 dars, 3 modul”, imtihonsiz kursda sertifikat
  va’dasi yo‘q; 375px’da qisqa taklif 341–548px oralig‘ida (birinchi ekran), gorizontal
  siljish yo‘q; legacy telefonda bitta ustun. Owner jonli serverni telefonda ham ochishi
  uchun DB nusxasi serveri LAN’da (`0.0.0.0:8050`, faqat scratch sozlama) ishga tushirildi.
- Davom etilishi kerak: keyingi kesim PUB1.3d (signed intent va exact auth return).

## 2026-10-18 [Claude]: PUBLIC-01 / owner ko‘rigi — yig‘iladigan footer, bir qatorli sarlavha, tekis filtr

Owner jonli serverda ko‘rdi: telefonda footer “dabdala” (ikki ustun, bo‘shliqlar
katta), oyna biroz toraytirilganda V1 navbar ikki qatorga tushardi, katalog
filtrlari notekis (daraja checkbox’lari tik turib, qidiruv pastga surilardi).
British Council saytidagi yig‘iladigan footer namuna sifatida ko‘rsatildi.

- Branch: `claude/public-shell-responsive`; kod commit **`1d63948`**. Migration yo‘q.
- Qarorlar: footer guruhlari telefonda (V1 < 640px, legacy ≤ 760px) native
  `<details>` (+/−), server ochiq chizadi — JS bo‘lmasa hech narsa yashirinmaydi;
  kengroq ekranda ustunlar doim ochiq. V1 sarlavha < 1200px da mobil menyu
  (6 element + tugmalar ~1090px talab qiladi), yorliq va tugmalar bo‘linmaydi.
  V1 filtri: 1-qator qidiruv, 2-qator daraja chiplari + tartib + tugma (DOM
  tartibi bilan bir xil). Legacy footer’da 5 ustun 4 ustunli gridga sig‘mas edi —
  endi moslashuvchan, “Aloqa” faqat sozlangan bo‘lsa; legacy JS menyu chegarasi
  CSS bilan qayta mos (1040 → 1180).
- Test: safe env’da `manage.py test frontend.test_public_responsive` — **6 test, OK**
  (CSS/JS chegaralari mosligi, ochiq chiziladigan fold’lar, “Aloqa” sharti, filtr
  tartibi); to‘liq `manage.py test` — **3026 test, OK (skipped=69)**. Nazorat
  yugurishi: 7 ta buzilish — hammasi FAIL, tiklangach PASS. CI’dagi Node to‘plami
  (`node --test tests/frontend_v1/*.test.mjs`) lokal yugurilmagan edi: `public-header.js`
  stub `document`ida `querySelectorAll` yo‘q — 3 test yiqildi. Tuzatish **`c15ca76`**: harness
  kengaytirildi, fold’lar uchun 3 Node test qo‘shildi — 179/179 PASS.
- Brauzer (DB nusxasi, V1 :8050 va legacy :8051): sarlavha 1024/1199/1200/1440px’da
  64px bir qator; filtr 1440px’da chiplar, tartib va tugma bir chiziqda, 900 va
  375px’da tartibli ustun, gorizontal siljish yo‘q; 375px’da footer yig‘ilgan,
  “Platforma” bosilsa ochiladi/yopiladi (−/+), desktop’da uch ustun ochiq.
- Davom etilishi kerak: keyingi kesim PUB1.3c.

## 2026-10-18 [Claude]: PUBLIC-01 / PUB1.3b — kurs taklifi checkout bilan bir manbadan

Kurs sahifasi qabul holatini bilmasdi: tizimga kirgan har odamga “Kursga
yozilish” chiqardi, guruh ochilmagan yoki to‘lgan bo‘lsa checkout uni “qabul hali
ochilmagan” xabari bilan kurs sahifasiga qaytarardi. Faol guruhlar soni alohida
so‘rov bilan hisoblanardi, legacy sidebar esa 30 kunlik obunaga zid “umrbod
kirish” deb yozardi.

- Branch: `claude/pub13b-offer-projection`; kod commit **`e281b64`**. Migration yo‘q.
- Qarorlar: `courses/public_offer.py` (yangi model emas) — tariflar
  `purchase_plans()`, narx `Plan.price`, davr `checkout_period`, guruh tanlash
  yangi `choose_checkout_cohort` (checkout’dagi `pick_checkout_cohort` ham endi
  shuni chaqiradi, xulq o‘zgarmagan); sabab taxonomy’si `available/not_open/full/
  no_plans`; `source_revision` — kirish faktlari barmoq izi; CTA enum
  `study/checkout/catalog`. Yopiq kursda sahifa sababni aytadi va katalogni beradi;
  kursda a’zoligi bor odam checkout’da davom etadi. Katalog kartasi qabul holatini
  ko‘rsatadi; “umrbod kirish” olib tashlandi.
- Test: safe env’da `manage.py test courses.test_public_offer` — **14 test, OK**
  (6 holat × 2 tarif × 2 checkout renderer’da taklif = checkout: guruh, narx, davr,
  imkoniyatlar; yopiqda rad; GET yozuvi 0); to‘liq `manage.py test` — **3020 test,
  OK (skipped=69)**; `check`, `makemigrations --check` toza; `git diff --check` PASS.
  Katalog so‘rov budjeti 9 → 12 (tariflar, imkoniyatlar, guruhlar — kurslar
  sonidan qat’i nazar). Eski V1 testi guruhsiz kursda checkout havolasini kutardi —
  testga ochiq guruh qo‘shildi. Nazorat yugurishi: 10 ta buzilish (o‘z guruh
  qoidasi, to‘lgan guruh e’tiborsiz, legacy/V1 CTA, a’zo davomi, joy N+1, narx,
  davr, karta yorlig‘i, mahalliy sana) — hammasi FAIL, tiklangach PASS.
- Brauzer (DB nusxasi, jonli server :8050): ikki kurs “Qabul ochiq”, guruhlar
  davom etmoqda — “keyingi guruh” sanasi ko‘rsatilmaydi; mehmon detalda kirish CTA.
- Davom etilishi kerak: PUB1.3c — first-fold narx/tarif, legacy sidebar’dagi qolgan
  dalilsiz bandlar (“Cheksiz AI repetitor” va h.k.).

## 2026-10-18 [Claude]: PUBLIC-01 / PUB1.3a — katalog qidiruvi chegaralangan va oddiy matnda

Katalog `q`ni uzunliksiz `icontains` bilan kurs tavsifining boy HTML’ida
qidirardi: `strong`, `class` kabi teg/atribut nomlari “topilardi”, SQLite’da
o‘zbek/turk harflari katta-kichikda mos kelmasdi, `o‘qish` va `o'qish` boshqa
so‘z edi. Noma’lum daraja katalogni bo‘shatardi, teng sanada tartib tasodifiy,
legacy sahifa/daraja havolalari `q`ni URL-kodlamasdan qo‘yardi (`&`, `#` qidiruvni
bo‘lib yuborardi).

- Branch: `claude/pub13a-catalog-query`; kod commit **`019b7d0`**. Migration
  `courses/0026_course_search_text` (qo‘shimcha ustun + backfill; reverse ustunni olib tashlaydi).
- Qarorlar: `courses/catalog.py` — `search_document` (NFKC, casefold, yagona
  tutuq belgisi, `İ` → `i`), `CatalogQuery` (q 80 belgi/6 so‘z AND, ma’lum
  daraja/tartib, kanonik tartib), `catalog_queryset` (`search_text__contains`,
  to‘liq tartib `id` bilan), `page_links`. Proyeksiya `save`/`update_fields`,
  `bulk_create`, `update`, `bulk_update` orqali yangilanadi; chetlab yozilgani
  uchun `manage.py rebuild_course_search [--apply]`. Havolalar faqat
  normallashgan parametrlardan; V1 “Katalogga qaytish” ayni filtrga qaytaradi.
  Per-IP qidiruv budjeti qo‘shilmadi (rejada ixtiyoriy; kirish chegaralangan).
- Test: safe env’da `manage.py test courses.test_public_catalog` — **18 test, OK**;
  to‘liq `manage.py test` — **3005 test, OK (skipped=69)**; `manage.py check`,
  `makemigrations --check` toza; `git diff --check` PASS. Nazorat yugurishi:
  11 ta buzilish (boy HTML’da qidirish, tutuq belgisi, uzunlik chegarasi,
  daraja validatsiyasi, `id` tiebreak, `save` va `update` hook’lari, legacy
  kodlanmagan havola, V1 qaytish havolasi, `aria-current`) — hammasi FAIL,
  tiklangach PASS.
- Brauzer (DB nusxasida, 0026 qo‘llangan): ikki kurs backfill qilindi;
  `O‘ZBEKCHA`, `oʻqituvchi`, `lug’atsiz` haqiqiy matnni topadi, `strong` va
  `<script>` hech narsa topmaydi va escape qilinib ko‘rsatiladi; begona
  parametr tashlanadi, 300 belgili q 80 ga qisqaradi; filtrli sahifa
  `noindex, follow`, canonical toza; V1 detal “Katalogga qaytish” → ayni
  filtr; legacy daraja havolalari `q=turk+%26+%23x` bilan; 375/1280px’da
  gorizontal siljish yo‘q.
- Codex review (PR #216) — tuzatish commit **`02615ff`**. P2: backfill butun katalogni xotiraga olardi.
  Tuzatish: `refresh_search_text` `pk` bo‘yicha 200 talik keyset sahifalarda
  o‘qiydi/yozadi, migratsiya ham shuni chaqiradi (tarixiy model bilan). Test
  `courses.test_public_catalog` 19 OK; partiyasiz o‘qish nazorat buzilishi
  FAIL → tiklangach PASS; DB nusxasida 0026 orqaga va qayta qo‘llandi, `rebuild_course_search` → 0 eskirgan.
- Davom etilishi kerak: keyingi kesim PUB1.3b (`PublicOfferProjection`).
  Blog `q` hali boy HTML’da `icontains` (BLOG-01).

## 2026-10-18 [Claude]: PUBLIC-01 / PUB1.2d — bitta owner menyusi, rost aloqa, yopiq ro‘yxatda o‘lik yo‘l yo‘q

Legacy sarlavha menyuni shablonga qotirib chizardi (SIT va `#ai` bilan), V1 esa
owner qatorlaridan — ikki renderer turli menyu ko‘rsatardi. Seed footer’da
“Sertifikatlar” /about/ga, “Qabul yo‘li” ro‘yxatga olib borardi; ro‘yxat yopiq
bo‘lsa ham “Boshlash” CTA’lari yopiq eshikka yetaklardi; aloqa bloki model
namunasini (`+998 90 123 45 67`, `info@azurelms.uz`, `legal@azurelms.uz`) va
“3 ish kunida javob beramiz” va’dasini chiqarardi.

- Branch: `claude/pub12d-public-shell`; kod commit **`74f0abe`**. Migration
  `frontend/0022_nav_sit_key` (choices + RunPython: faqat o‘zgarmagan ikki seed
  qatorini o‘chiradi, qatori bor menyuga SIT’ni bir marta qo‘shadi; reverse — noop).
- Qarorlar (owner IA qarori yo‘q — rejadagi xavfsiz default’lar PUB-D1/D2/D7/D16):
  legacy ham `landing_nav_items`/`footer_groups`dan; `sit` kaliti; ro‘yxat yopiq
  bo‘lsa ro‘yxatga olib boruvchi har havola (CTA, menyu qatori kalit yoki custom
  URL bo‘yicha) yo‘q, o‘rniga “Kurslarni ko‘rish”; namuna sertifikat CTA’si olib
  tashlandi; `SiteSettings.public_contact_phone/email` model namunasini
  “sozlanmagan” deb biladi, holati `audit_public_readiness` va Control Center
  `public_content` tafsilotida; legacy menyu 1181px dan bir qatorda, yorliq
  bo‘linmaydi; legacy bosh sahifa landmark’lari nomlandi.
- Test: safe env’da `manage.py test frontend.test_public_shell` — **17 test, OK**;
  to‘liq `manage.py test` — **2986 test, OK (skipped=69)**; `manage.py check`,
  `makemigrations --check` toza; `git diff --check` PASS. Nazorat yugurishi:
  10 ta buzilish (menyu filtri, seed o‘chirish, SIT qo‘shish, legacy va V1 CTA
  gate, SLA qaytishi, default SIT, ijtimoiy `#`, aloqa namunasi, rels landmark’i)
  — hammasi FAIL, tiklangach PASS.
- Brauzer (DB nusxasida, 0022 qo‘llangan): seed qatorlar o‘chdi, SIT asosiy va
  footer menyuda bir martadan; ikki renderer’da ham `#` havola 0, ro‘yxat yopiqda
  `/users/register/` havolasi 0. Legacy 1041px’da 6 element so‘z o‘rtasida
  bo‘linib ikki qatorga tushardi — CSS tuzatildi: 1181/1440px bir qator, 1180px
  dan mobil menyu, 320px’da gorizontal siljish yo‘q, 44px+ nishon; uzun owner
  yorlig‘ida butun element keyingi qatorga o‘tadi. V1 1024/375px toza.
- Codex review (PR #215) — tuzatish commit **`6ae5d3d`**: P1 — migratsiya seed
  qatorini faqat to‘liq seed holatida o‘chiradi (owner ko‘rinish/tartib/yangi tabni
  o‘zgartirgan bo‘lsa qoladi; reverse noop); P2 — narx, kurs detali va kirish
  sahifalaridagi ro‘yxat havolalari ham gate qilindi (narxda mehmonga kirish);
  P2 — menyu filtri URL yo‘lini parse qiladi (`/users/register/#...`). Test:
  `frontend.test_public_shell` 18 OK; to‘liq suite **2987 OK (skipped=69)**;
  5 ta qo‘shimcha nazorat buzilishi FAIL → tiklangach PASS.
- Davom etilishi kerak: PUB1.2c (B3.5 writer bilan birga); keyingi kesim PUB1.3a.
  Footer’da “Yordam markazi” va “FAQ” ikkalasi `/faq/`ga (owner qatori);
  `SiteSettings` to‘lov kartasi namunasi COMMERCE-01 scope’ida.

## 2026-10-18 [Claude]: PUBLIC-01 / PUB1.2b — bosh sahifa va About deterministik proyeksiyasi

Bosh sahifa view’i hech qayerda chizilmaydigan narsalarni ham o‘qirdi: oxirgi 4
learner (`recent_students`, PII), slayder/portal qatorlari; kurs so‘rovi
o‘qituvchining butun akkauntini (email, telefon, parol xeshi) xotiraga olardi;
menyu har sahifada 5 so‘rov; tartiblarda tiebreak yo‘q edi.

- Branch: `claude/pub12b-landing-selectors`; kod commit **`3797784`**. Migration yo‘q.
- Qarorlar: `frontend/public_content.py` renderer’ga xos proyeksiya (legacy/V1
  faqat o‘zi chizadiganini oladi); keraksiz kalitlar va default yordamchilar
  olib tashlandi; to‘liq tartib (`order, id`, kurslar `-faol, -created_at, -id`);
  o‘qituvchidan faqat ism (`.only`); menyu 1 so‘rov. So‘rov budjeti testda
  (legacy bosh 14, V1 bosh 13, legacy about 12, V1 about 11).
- Test: safe env’da `manage.py test frontend.test_public_content` — **6 test, OK**;
  to‘liq `manage.py test` — **2968 test, OK (skipped=69)**; `manage.py check`,
  `makemigrations --check` toza; `git diff --check` PASS. Nazorat yugurishi:
  6 ta buzilish (recent_students qaytishi, `.only`siz, jamoa aralashtirilishi,
  renderer’ni farqlamaslik, menyu har joylashuvga so‘rov, kurs tiebreak’siz) —
  hammasi FAIL, tiklangach PASS.
- Brauzer (DB nusxasida): V1 bosh sahifa — faqat tasdiqlangan “6 Daraja”, jarayon
  qadamlari, kurslar; theme CSS versiyalangan URL bilan. (Nusxa bazada PR #213
  oldingi 0021 versiyasi qo‘llangan edi — `consent_digest` ustuni qo‘lda
  qo‘shildi; haqiqiy bazalarga tegishli emas.)
- PR #214 Codex review (P2, to‘g‘ri): proyeksiya va `render_public` bayroqni alohida
  o‘qirdi — oraliqda o‘zgarsa shablon/kontekst mos kelmasdi. `fabf622`: renderer bir
  marta tanlanadi, `render_public(..., v1=...)`; regressiya testi bilan.
- Davom etilishi kerak: PUB1.2c (B3.5 writer/readiness integratsiyasi).

## 2026-10-18 [Claude]: PUBLIC-01 / PUB1.2a — statistika faqat dalil bilan, fikr faqat rozilik bilan

Bosh sahifadagi “2400+ Faol talaba / 94% Sertifikat oldi / 4.9 Reyting” migration
seed’idan, auth panelidagi “2,400+ / 94% / 4.9” esa shablonga qattiq yozilgan edi —
hech biriga dalil yo‘q. Fikrlar random tanlanar, rozilik qayd etilmasdi.

- Branch: `claude/pub12a-claim-evidence`; kod commit **`359db7c`**. Migration:
  `frontend 0021` (additive; data o‘zgarmaydi).
- Qarorlar: `PublicClaimEvidence` + `frontend/public_claims.py` (matn xeshi,
  stale/expired/revoked, CAS, audit, https manba); public sahifa va auth paneli
  faqat `verified` statistikani ko‘rsatadi; fikr faqat rozilik bilan, barqaror
  tartibda; owner `backoffice/claims/` sahifasi (sabab + tasdiq). Seed qatorlar
  tasdiqlanmadi — productionda raqamlar owner tasdiqlaguncha yo‘qoladi. Landing
  “namuna” dashboard da’vo emas deb qoldirildi; `hero_badge` hech qayerda chiqmaydi.
- Test: safe env’da `manage.py test frontend.test_public_claims` — **13 test,
  OK**; to‘liq `manage.py test` — **2959 test, OK (skipped=69)**; `manage.py
  check`, `makemigrations --check` toza; `git diff --check` PASS. Nazorat
  yugurishi: 8 ta buzilish (dalilsiz statistika, faqat qiymat xeshi, muddat `>`,
  CAS yo‘q, rozilik filtri yo‘q, auth’da qattiq raqam, tasdiq belgisi ixtiyoriy,
  probe dalilsizga sariq) — hammasi FAIL, tiklangach PASS.
- Brauzer (DB nusxasida, migratsiyadan keyin): 4 seed statistika `missing`,
  mehmon bosh sahifasida ko‘rinmaydi; sinov owner `backoffice/claims/`da
  “6 | Daraja”ni tasdiqladi → audit yozuvi, bosh sahifada faqat shu chiqdi.
- PR #213 Codex review (P1, to‘g‘ri): generic admin rozilik maydonlarini audit’siz
  o‘zgartira olardi va matn tahriri rozilikni bekor qilmasdi. Tuzatildi: rozilik
  ism + rol + matn xeshiga bog‘landi (`consent_digest`, migration 0021 merge’dan
  oldin qayta qurildi), admin bu maydonlarni faqat o‘qiydi; 3 ta yangi test,
  2 ta nazorat buzilishi FAIL.
- Ochiq: “3 ish kunida/3 soatda javob” matnlari shablonda; `recent_students`.
- Davom etilishi kerak: PUB1.2b (deterministik landing/About selektorlari).

## 2026-10-17 [Claude]: PUBLIC-01 / PUB1.1d — sarlavha va method matritsasi (PUB1.1 bosqichi tugadi)

Public sahifalar sarlavhasi tarqoq edi: legacy hech narsa yozmasdi (brauzer va
proxy taxminiy keshlardi), V1 hammasiga `no-store`; login/parol sahifalarida
`no-store` yo‘q, GET-only sahifalar POST’ni ham render qilardi.

- Branch: `claude/pub11d-header-matrix`; kod commit **`dbfae24`**. Migration yo‘q.
- Qarorlar: bitta middleware registrdan (CSRF’dan oldin): undeclared method
  `405`; sensitive `private, no-store` + `no-referrer` + noindex; holat/xato/
  preview `no-store`; mehmon sahifasi `private, no-cache` + ETag, kirgan
  foydalanuvchi yoki cookie qo‘yadigan javob `private, no-store`; shared cache
  hech qayerda; `Permissions-Policy`. Theme CSS kontent-xeshli immutable URL.
  V1’ning “hammasi no-store” qoidasi shaxsiy javob uchun saqlandi.
- Test: safe env’da `manage.py test frontend.test_public_response` — **7 test,
  OK**; to‘liq `manage.py test` — **2946 test, OK (skipped=69)**; `manage.py
  check`, `makemigrations --check` toza; `git diff --check` PASS. Nazorat
  yugurishi: 8 ta buzilish (method gate, sensitive referrer, shaxsiy javob
  keshlanishi, xato keshlanishi, ETag yo‘q, preview keshlanishi, har `v`
  immutable, kalitsiz URL) — hammasi FAIL, tiklangach PASS.
- Route snapshot: PUB1.1a’da dalil sifatida qayd etilgan farqlar — **0 qoldi**.
- Ochiq: Caddy `encode` ETag suffiksi tufayli prod’da 304 kafolatsiz (eskirish
  xavfi yo‘q); private route sarlavha matritsasi keyingi ish.
- Davom etilishi kerak: PUB1.2a (claim evidence va readiness).

## 2026-10-17 [Claude]: PUBLIC-01 / PUB1.1c — robots.txt va faqat e’lon qilingan sitemap

Saytda `robots.txt` ham, `sitemap.xml` ham yo‘q edi: crawler sahifalarni faqat
havolalar orqali topardi va qaysi URL asosiy ekanini bilmasdi.

- Branch: `claude/pub11c-robots-sitemap`; kod commit **`e8bea13`**. Migration yo‘q.
- Qarorlar: `frontend/public_sitemap.py` manba registri — har manba sahifa
  view’ining ayni tanlovi (faol kurs, `published()` blog/SIT, qatori bor huquqiy
  sahifa); exclude/sensitive route kirsa xato. `robots.txt` private yo‘l
  ro‘yxatisiz (faqat sitemap ko‘rsatkichi), noindex sahifalar crawler’ga ochiq.
  `lastmod` faqat haqiqiy `updated_at`; kursda o‘ylab topilmaydi. GET/HEAD,
  `no-cache`. Tariflar PUB1.2 gacha sitemap’da yo‘q.
- Test: safe env’da `manage.py test frontend.test_public_sitemap` — **10 test,
  OK**; to‘liq `manage.py test` — **2939 test, OK (skipped=69)**; `manage.py
  check`, `makemigrations --check` toza; `git diff --check` PASS. Nazorat
  yugurishi: 8 ta buzilish (draft, tariflar, faol bo‘lmagan kurs, Host’dan
  robots, soxta lastmod, private yo‘l ro‘yxati, uzoq cache, escape’siz XML) —
  hammasi FAIL, tiklangach PASS. Route snapshot HEAD 405’ni ko‘rsatdi —
  `require_safe`ga o‘tkazildi.
- Brauzer (DB nusxasida): sitemap 15 URL, login/private/tariflar yo‘q; robots
  sitemap’ni sozlangan origin bilan ko‘rsatadi.
- Diqqat: huquqiy sahifalar qatori bor bo‘lsa sitemap’da — lokal nusxada ular
  hali eski avtomatik namuna matnda (Control Center sariq).
- Davom etilishi kerak: PUB1.1d (response/cache/security header matritsasi).

## 2026-10-17 [Claude]: PUBLIC-01 / PUB1.1b — yagona metadata va sozlangan canonical origin

Metadata tarqoq edi: ko‘p sahifada description/robots/canonical umuman yo‘q,
V1 blog/SIT o‘zicha yozardi, blog ulashish havolasi so‘rovdagi `Host`dan
quriladi — soxta Host bilan ulashish va og:url begona domenga ketardi.

- Branch: `claude/pub11b-public-metadata`; kod commit **`9040554`**. Migration yo‘q.
- Qarorlar: `frontend/public_meta.py` (`PublicPageMeta` + adapterlar) va
  `{% public_meta_tags %}` — har `<head>` egasi shu bitta blok; ad-hoc meta
  olib tashlandi. `PUBLIC_CANONICAL_ORIGIN` (env, default `https://APP_DOMAIN`;
  `azurelms.E202`). Robots registrdan (sensitive/holat/xato/private/preview
  noindex; filtr/qidiruv `noindex, follow` + toza canonical). Tariflar PUB1.2
  haqqoniy taklifigacha `noindex`. JSON-LD faqat ko‘rinadigan maydonlardan,
  narxsiz.
- Test: safe env’da `manage.py test frontend.test_public_meta` — **10 test, OK**;
  to‘liq `manage.py test` — **2929 test, OK (skipped=69)**; `manage.py check`,
  `makemigrations --check` toza; `git diff --check` PASS. Nazorat yugurishi:
  8 ta buzilish (Host’dan canonical, Host’dan ulashish, xato sahifasi
  indekslanishi, sensitive indekslanishi, qidiruv indekslanishi, takroriy
  description, JSON-LD escape’siz, OG rasm nisbiy) — hammasi FAIL, tiklangach
  PASS; xato-sahifa holati birinchi urinishda o‘tib ketgan edi (`?page=99` 404
  holati qo‘shildi).
- Brauzer (DB nusxasida): kurs sahifasi — `index, follow`, canonical sozlangan
  origin’dan (brauzer 8047, canonical 8000), JSON-LD Course + BreadcrumbList;
  login — `noindex, nofollow, noarchive`, canonical/OG yo‘q.
- Route snapshot: PUB1.1a’dagi “noindex belgisi yo‘q” farqlari yopildi.
- Davom etilishi kerak: PUB1.1c (robots.txt va published-only sitemap).
  Production `.env`da `PUBLIC_CANONICAL_ORIGIN` ixtiyoriy (bo‘sh — `https://APP_DOMAIN`).

## 2026-10-17 [Claude]: PUBLIC-01 / PUB1.1a — har route public, ops yoki private deb tasniflandi

Qaysi route anonimga ochiq ekanini hech narsa qayd qilmasdi: yangi view
qo‘shilsa u jimgina public bo‘lib qolishi mumkin edi. Endi 221 nomli route’ning
har biri `frontend/public_policy.py`da tasniflangan va `check` buni majburlaydi.

- Branch: `claude/pub11a-public-route-registry`; kod commit **`458938a`**.
  Migration yo‘q.
- Qarorlar: public 30 (siyosat bilan: method, auditoriya, index, canonical,
  sitemap, cache, rich profil), ops 5, private 186. `azurelms.E201`
  tasniflanmagan route’da `check`ni va test runner’ni yiqitadi. Registry
  deklarativ — view’lar undan qaror olmaydi. Xulq snapshot’i
  (`frontend/public_route_snapshot.json`) ongli yangilanadi. Sertifikat (aniq ID
  bilan) va Mini App kirishi sensitive public deb tasniflandi. Agent qoidalari
  test matritsasiga “yangi route → tasnif” qatori qo‘shildi.
- Test: safe env’da `manage.py test frontend.test_public_route_registry` —
  **10 test, OK**; to‘liq `manage.py test` — **2919 test, OK (skipped=69)**;
  `manage.py check`, `makemigrations --check` toza; `git diff --check` PASS.
  Nazorat yugurishi: 5 ta buzilish (tasniflanmagan route, public sahifani
  registrdan olish, sensitive-noindex qoidasini o‘chirish, blog ro‘yxatiga POST
  qo‘shish, about’ga private matn) — ikkitasi `SystemCheckError` bilan test
  runner’ni to‘xtatdi, qolganlari FAIL; tiklangach PASS. Audit avval 74 s edi
  (har so‘rovga yangi `Client` → middleware qayta quriladi), Client qayta
  ishlatilib 2.6 s.
- Dalil sifatida ochiq farqlar: login/register/reset, sertifikat, Mini App,
  maintenance/offline’da `noindex` va ko‘pida `no-store` yo‘q; bosh sahifa,
  about, legal, SIT, offline GET-only bo‘lsa ham POST qabul qiladi.
- Davom etilishi kerak: PUB1.1b (deterministik metadata va canonical origin).

## 2026-10-17 [Claude]: PUBLIC-01 / PUB1.0g — Blog anonim kuzatuvi yopildi (PUB1.0 bosqichi tugadi)

Maqolani ochgan har anonimga bir yillik `blog_visitor` cookie qo‘yilar, o‘qish
IP xeshi (soxtalashtiriladigan chap XFF’dan) va user-agent bilan yozilar, anonim
olqish ham ayni cookie’ni yaratardi — owner qarorisiz yashirin kuzatuv.

- Branch: `claude/pub10g-blog-tracking`; kod commit **`ea10819`**. Migration yo‘q.
- Qarorlar (PUB-D6 qarorigacha xavfsiz default): anonim o‘qish write/cookie 0,
  eski cookie o‘chiriladi; kirgan o‘quvchi bir marta, IP/UA’siz; preview/bot 0;
  anonim olqish login talab qiladi (izoh va izohni yoqtirish kabi); eski data
  avtomatik o‘chirilmaydi — `purge_blog_read_tracking` default hisobot,
  `--apply` bilan tozalaydi, jami sonlar saqlanadi; Control Center sariq.
  BLOG1.0a3 cookie qismi shu implementatsiyani reuse qiladi (BLOG-01’da eslatma).
- Test: safe env’da `manage.py test blog frontend.test_public_get_write_free`
  ichida yangi `blog.test_tracking_containment` — **10 test, OK**; to‘liq
  `manage.py test` — **2909 test, OK (skipped=69)**; `manage.py check`,
  `makemigrations --check` toza; `git diff --check` PASS. Nazorat yugurishi:
  7 ta buzilish (anonim kuzatuv, UA saqlash, eski cookie qoldirish, anonim
  olqish, redaction yo‘qligi, probe ko‘rmasligi, V1 forma anonimga) testlarda
  FAIL, tiklangach PASS.
- Brauzer (DB nusxasida): anonim V1 maqola — eski `blog_visitor` cookie
  o‘chirildi, faqat `csrftoken` qoldi; “Olqish uchun kirish” havolasi
  `next` bilan; `view_count` va o‘qish qatorlari o‘zgarmadi. Lokal nusxada
  1 ta IP/UA’li eski o‘qish qatori bor (hisobot rejimida ko‘rindi).
- Davom etilishi kerak: PUB1.1a (public route registry). Productionda bir marta
  `purge_blog_read_tracking` hisobotini ko‘rib, `--apply` qilish owner qarori.

## 2026-10-17 [Claude]: PUBLIC-01 / PUB1.0f — parol tiklash xati: o‘zbekcha, fail-closed, release check

Non-local profilda `EMAIL_HOST` bo‘lmasa console backend tanlanardi: sahifa
“Havola yuborildi” derdi, xat hech kimga bormasdi, console esa tokenli tiklash
havolasini konteyner logiga yozardi. Xat Django default’ida — inglizcha edi.

- Branch: `claude/pub10f-reset-delivery-gate`; kod commit **`e8d8c79`**. Migration yo‘q.
- Qarorlar: yagona `core/email_delivery.py` (probe, `check --deploy`
  `azurelms.E101`, tiklash sahifasi bir xil hisoblaydi); jim backendda tiklash
  fail-closed (forma o‘rniga halol xabar, POST `503`); lokal console ruxsat;
  startup gate qo‘shilmadi — email yo‘qligi saytni yiqitmasin. O‘zbekcha mavzu,
  oddiy matn va HTML (tashqi rasm yo‘q, `no-referrer`). SMTP xatosi javobni
  o‘zgartirmaydi, `auth.password_reset.delivery_failed` audit (id + xato turi;
  email/token/IP yo‘q), email chirog‘i 24 soatda sariq. Tasdiq sahifasi
  `Referrer-Policy: no-referrer`. CI `check --deploy` qadamiga soxta
  `EMAIL_HOST` qo‘shildi; runbook va `env.example` email’ni majburiy deydi.
- Test: safe env’da `manage.py test users.test_password_reset_delivery` —
  **12 test, OK**; to‘liq `manage.py test` — **2898 test, OK (skipped=69)**;
  `manage.py check`, `makemigrations --check` toza; `check --deploy` CI env’ida
  email’siz `azurelms.E101`, `EMAIL_HOST` bilan toza. Nazorat yugurishi: 7 ta
  buzilish (doim “mavjud”, dalil yozilmasligi, Referrer-Policy yo‘qligi, plain
  shablon o‘rniga HTML, check jimligi, probe xatolarni ko‘rmasligi, “Havola
  yuborildi”) testlarda FAIL, tiklangach PASS — plain/HTML holati birinchi
  urinishda o‘tib ketgan edi, test kuchaytirildi.
- Brauzer (DB nusxasida): lokal — o‘zbekcha xat (plain + HTML) konsolga
  chiqdi, done sahifasi “Pochtangizni tekshiring”; non-local + console (alohida
  preview) — legacy va V1’da forma o‘rniga “hozircha ishlamayapti”.
- **Diqqat:** so‘nggi qayd etilgan AWS relizi (R2) console backendda edi.
  Deploydan keyin productionda tiklash yopiq turadi — owner `deploy/.env`ga
  SMTP yozishi kerak. Ungacha so‘ralgan tiklashlar konteyner logida tokenli
  havola qoldirgan bo‘lishi mumkin (72 soatda eskiradi, bir martalik).
- Davom etilishi kerak: PUB1.0g (Blog anonim tracking).

## 2026-10-17 [Claude]: PUBLIC-01 / PUB1.0e — public GET bazaga yozmaydi

Birinchi tashrif yo‘q sozlama qatorlarini yaratar, yo‘q huquqiy sahifani esa
umumiy namuna matn bilan yaratib siyosat sifatida e’lon qilardi. Endi public va
auth GET faqat o‘qiydi; yo‘q huquqiy sahifa halol 503 va Control Center’da qizil.

- Branch: `claude/pub10e-public-get-write-free`; kod commit **`ec0db3b`**.
  Migration yo‘q.
- Inventar (toza va to‘ldirilgan baza, legacy+V1): `SiteSettings`,
  `AuthPageSettings`, `LandingPage` (context processor), `AboutPage`,
  `LegalPage` (3 sahifa + yordam markazi), `BlogHomeSettings`. Hammasi
  `current()` / `LegalPage.published()`ga o‘tdi; `load()` faqat tahrirda.
- Qarorlar: yo‘q huquqiy sahifa — `503` + `noindex` + `no-store`, eski namuna
  matn generatori (`defaults_for`) o‘chirildi; singleton uchun data migration
  yo‘q (kod default’lari bilan bir xil, yo‘q qator Control Center’da sariq);
  `public_content` capability high, `/readyz`ga kirmaydi; blog maqola
  hisoblagichi nomlangan analytics ruxsati (PUB1.0g).
- Test: safe env’da `manage.py test frontend.test_public_get_write_free
  frontend.test_public_v1` — **28 test, OK**; to‘liq `manage.py test` —
  **2886 test, OK (skipped=69)**; `manage.py check`, `makemigrations --check`
  toza; `git diff --check` PASS. Nazorat yugurishi: 7 ta buzilish (context
  processor `load()`, About `load()`, legal `get_or_create`, yordam markazi
  yaratishi, probe namuna matnni ko‘rmasligi, blog `load()`, legal 200)
  testlarda FAIL, tiklangach PASS.
- Brauzer (DB nusxasida): V1 va legacy `/faq/` (qator yo‘q) — `503`, “hali
  e’lon qilinmagan”; `/about/` (qator yo‘q) 200 va qator yaratilmadi; mavjud
  `/terms-of-service/` 200.
- **Diqqat:** lokal baza nusxasida uchala huquqiy sahifa PUB1.0e’gacha
  avtomatik yaratilgan namuna matnda (probe: sariq). Productionda ham shunday
  bo‘lishi ehtimoli katta — owner haqiqiy maxfiylik/shartlar/FAQ matnini
  yozishi kerak.
- Davom etilishi kerak: PUB1.0f (parol tiklash xati yetkazilishi release gate).

## 2026-10-16 [Claude]: PUBLIC-01 / PUB1.0d — Telegram kirishida init/consume POST, status read-only

Telegram orqali kirishda `GET status` muddat tugaganini bazaga yozar va
tasdiqlangan tokenni o‘sha GET ichida login qilardi; `GET init` esa CSRF’siz
sessiya va qator yaratardi. Endi holat o‘zgartiradigan har qadam CSRF’li POST,
polling esa hech narsa yozmaydi.

- Branch: `claude/pub10d-telegram-method-split`; kod commit **`4844f22`**.
  Migration yo‘q.
- Qarorlar: yagona `users/telegram_auth_service.py`; `POST init` (bir brauzerda
  bitta faol oqim, xavfsiz `next` server sessiyasida, javobda `poll_ms` va
  `expires_in`), `GET status` (write 0, `never_cache`), `POST consume` (row lock,
  `used` login oldidan, faolsizlantirilgan hisob rad), `POST cancel` (faqat shu
  brauzer). Eski GET’lar 405. Bot tasdig‘i qatorni lock qiladi — bir tokenni ikki
  `/start` tasdiqlay olmaydi. Begona brauzer va mavjud bo‘lmagan token javobi
  baytma-bayt bir xil. Tozalash: init’da bounded + `manage.py prune_telegram_auth`.
- JS: V1 `login.js` va legacy login/register uchun yangi umumiy
  `static/js/telegram-login.js` (ikki nusxa inline skript o‘rniga) — CSRF, server
  oralig‘i, backoff, umr chegarasi, consume, `used` orqali noaniq javobdan
  tiklanish, V1’da cancel.
- Test: safe env’da `manage.py test users.test_telegram_auth_method_split
  users.test_telegram_auth_security` — **35 test, OK (skipped=1)** (PostgreSQL parallel
  consume CI integration’da); to‘liq `manage.py test` — **2873 test, OK
  (skipped=69)**; `node --test tests/` — **176/176**; `manage.py check`,
  `makemigrations --check` toza; `git diff --check` PASS. Nazorat yugurishi: 7 ta
  Python (status yozuvi, GET init, bitta oqim, brauzer kaliti, ochiq `next`, bot
  holat tekshiruvi, ikki marta consume) va 4 ta JS (consume GET, umr chegarasi,
  CSRF header, status’da login) buzilishi testlarda FAIL, tiklangach PASS.
- Brauzer (DB nusxasida): V1 login — `POST init` → `GET status` polling → bot
  tasdig‘i → bitta `POST consume` → `/users/my-courses/` (xavfsiz `next`); legacy
  register sahifasi ham xuddi shunday; V1 cancel `POST cancel` yubordi va qator
  `expired` bo‘ldi.
- Davom etilishi kerak: PUB1.0e (public GET’larni write-free qilish).

## 2026-10-16 [Claude]: PUBLIC-01 / PUB1.0c — auth urinishlari cheklovi va P0 enforcement

Login, ro‘yxat, parol tiklash va Telegram init urinishlari cheklanmagan edi
(cheksiz parol taxmini, hisob/email toshqini). Endi to‘rt endpoint ham
`users/auth_abuse.py` yagona qaroridan o‘tadi va limitdan keyin generik `429` +
`Retry-After` qaytaradi.

- Branch: `claude/pub10c-auth-throttle`; kod commit **`529d10a`**. Additive
  migrationlar: core0008 (11 sozlama maydoni, default bilan), users0023
  (`AuthThrottleBucket`). Data o‘chirish yo‘q.
- Qarorlar: kalit HMAC digest (raw email/IP saqlanmaydi); `TRUSTED_PROXY_HOPS`
  (lokal 0, non-local 1 — Caddy qo‘ygan o‘ngdagi XFF, chapdagisi soxtalashtiriladi);
  login blok tekshiruvi `authenticate`dan oldin; hisoblagich hisob mavjudligidan
  qat’i nazar; doimiy blok yo‘q; saqlash xatosida fail-open; limitlar
  `OperationalSettings` (owner paneli, audit), yoqish/o‘chirish
  `auth_throttle_enforcement` flagi; Control Center `auth_throttle` (high).
- Test: safe env’da `manage.py test users.test_auth_throttle` — **30 OK, 1 skip**
  (PostgreSQL parallel increment testi CI integration’da); to‘liq `manage.py test`
  — **2845 test, OK (skipped=68)**; `makemigrations --check` — o‘zgarish yo‘q;
  `git diff --check` PASS. Nazorat yugurishi: login blok tekshiruvi o‘chirilganda
  va IP XFF’ning chap qiymatidan olinganda testlar FAIL, tiklangach PASS.
- Brauzer (DB nusxasida): 2 xato logindan keyin uchinchisi `429` (0.04s — parol
  hash tekshirilmadi), generik xabar va kiritilgan login saqlangan; owner panelida
  11 maydon; Control Center “Kirish urinishlari cheklovi faol”.
- Davom etilishi kerak: PUB1.0d (Telegram init/status/consume method split).
  Production deploy’da `TRUSTED_PROXY_HOPS=1` env’da bo‘lishi shart.

## 2026-10-16 [Claude]: PUBLIC-01 / PUB1.0b — barcha kanalda bitta registration gate

`public_registration` flagini faqat web `RegisterView` tekshirardi; Telegram
deep-link va bot telefon-kontakti noma’lum identity uchun flagga qaramasdan
akkaunt yaratardi. Endi uchala kanal `users/registration_policy.py`dagi yagona
qarordan o‘tadi; Mini App hech qachon yaratmaydi.

- Branch: `claude/pub10b-registration-gate`; kod commit **`89bdb06`**.
- Inventar: web form, `handle_telegram_auth_token`, `register_guest_via_phone`
  va faqat lokal `core/demo_seed.py::seed_demo_data`. Inventar testi yangi
  `create_user` paydo bo‘lsa qizil bo‘ladi.
- Qo‘shimcha topilgan va yopilgan nuqson: faolsizlantirilgan hisob Telegram
  deep-link orqali webga kira olardi (`login()` `is_active`ni tekshirmaydi).
  Endi bot rad etadi, status endpoint login oldidan qayta tekshiradi. Ayni
  Telegram ID uchun parallel yaratish g‘olib akkauntga qaytadi. PR #203 review
  topilmasi bo‘yicha (`79f7cbb`) profil Telegram ulash tokeni ham bloklangan
  hisobni rad etadi (token 30 daqiqa yashaydi).
- Test: safe env’da `manage.py test users.test_registration_policy` — **27/27 OK** (review tuzatishi bilan; `bot` + link/auth testlari birga 293 OK);
  to‘liq `manage.py test` — **2813 test, OK (skipped=67)**; `manage.py check` 0;
  `git diff --check` PASS. Nazorat yugurishi: deep-link gate va telefon poygasi
  ushlashi olib tashlanganda testlar FAIL, tiklangach PASS.
- Davom etilishi kerak: PUB1.0c (auth throttle P0 enforcement). Bot menyusi
  yopiq flagda ham “Ro‘yxatdan o‘tish”ni ko‘rsatadi — UX alohida.

## 2026-10-16 [Claude]: PUBLIC-01 / PUB1.0a — public rich text va URL containment

Owner birinchi implementatsiya kesimi sifatida PUB1.0a’ni tanladi. Legacy public
shablonlar (flag OFF — default) DB HTMLni raw `|safe` bilan, V1 esa iframe/style/
class/id’ni o‘tkazadigan umumiy `sanitize` bilan chiqarardi; bleach `//host` va
`/\host` havolalarini ham o‘tkazardi. Endi legacy, V1, preview va flag ON/OFF’da
yagona `PUBLIC_EDITORIAL_V1` profili ishlaydi.

- Branch: `claude/pub10a-public-rich-content`; kod commit **`6b6ede1`**.
- Yangi: `core/rich_content_policy.py` (shared primitive — SIT1.0a/BLOG1.0a1
  domain wrapperlari shuni tanlaydi), `frontend/public_url_policy.py`,
  `frontend/templatetags/public_content.py` (`public_rich`/`public_plain`/
  `public_nav`/`public_link`), `manage.py audit_public_content [--format=json]`.
  Nav context processor’da bir marta filtrlanadi; `BlogPost.plain_text` ayni
  profildan. Global `bleach_tags.sanitize` va private consumerlari o‘zgarmagan.
- Testlar topgan va tuzatilgan qo‘shimcha bo‘shliqlar: katalog/kurs/pricing/
  checkout qisqa matni `striptags` bilan `<script>` matnini ko‘rsatardi;
  `href`siz qolgan `<a>` CSSda bosilmaydigan havola bo‘lib chizilardi (endi matn);
  `/media/../` traversal rasm manbasi rad etildi.
- Test: safe env’da `manage.py test frontend.test_public_content_policy` —
  **28/28 OK**; to‘liq `manage.py test` — **2788 test, OK (skipped=67)**
  (traversal tuzatishidan oldingi kodda; tuzatishdan keyin focused 28/28 qayta
  OK); `node --test tests/frontend_v1/*.test.mjs` — **172/172 PASS**;
  `manage.py check` 0; `git diff --check` PASS. Nazorat yugurishi: legacy kurs
  shabloni `|safe`ga qaytarilganda va sanitizer URL tekshiruvi o‘chirilganda
  testlar FAIL, tiklangach PASS.
- Brauzer (lokal DB nusxasida, asosiy `db.sqlite3`ga yozuvsiz): hujumli kurs
  tavsifi legacy va V1’da — overlay/`id`/script/`javascript:`/`//`/iframe 0,
  external `rel` to‘g‘ri, video → “Videoni ochish”, jadval saqlangan; landing
  footer’da faqat xavfsiz nav; konsol xatosi 0. Lokal DB auditi: topilma 0.
- Davom etilishi kerak: PUB1.0b. §5.8 save/publish snapshot qatlami writer
  slicelarida; server DB’da `audit_public_content` alohida; nav host allowlisti
  owner qarorisiz qo‘shilmagan; CSP `unsafe-inline` — PUB1.1d.

## 2026-10-16 [Claude]: Codex reform PRlarini owner ruxsati bilan yakunlash

Codex limiti tugagach uning ochiq PRlari (#197 public, #198 dashboard, #199
blog) Twisted CVE va hal qilinmagan review izohlari sabab merge bo‘lmay turgan
edi. Owner 2026-10-16 da Claude’ga Codex branchlariga yozish va ularni merge
qilishga aniq ruxsat berdi (odatda §3/§9 bo‘yicha taqiqlangan). Codex qaytganda
o‘z branchlaridagi o‘zgarishlarni shu yozuvdan ko‘radi.

- Ketma-ketlik: #201 (`6035d92`) → #200 (`31e2260`) → #199 (`adf0054`) →
  #198 (`67326f2`) → #197. Har PR `main` bilan yangilanib (strict), uchala
  required check yashil bo‘lgach qo‘lda `gh pr merge --merge`; merge bo‘lgan
  `claude/twisted-cve-baseline`, `claude/commerce-reform-plan-finish`,
  `codex/blog-reform-restore`, `codex/dashboard-radical-reform-plan` remote
  branchlari o‘chirildi.
- Review izohlari halol baholandi: #199 va #198dagi “marinebook hash ajdod
  emas” topilmalari bu repoda noto‘g‘ri (`merge-base --is-ancestor` true, merge
  commit strategiyasi) — dalil bilan javob berilib yopildi. #198 DASH1.0d
  audited settings contracti (`24208e3`) va #197 uch P1 — `PUB1.0a–g` admission
  diapazoni, pricing `Plan.description` sanitizer qamrovi, P0 auth throttle
  enforcement (`3a84760`) — tuzatildi. #200dagi gitignored verifier topilmasi
  bo‘yicha barcha yangi yozuvlarda verifier natijasi “faqat lokal dalil” deb
  belgilandi.
- Konfliktlar: README/frontend indeksi/backlog/acceptance/marinebook — ikkala
  tomon mazmuni saqlandi. BLOG-01 tiklangani sabab PUBLIC-01dagi “rad etilgan
  Blog” tavsiflari BLOG-01ga havola bilan almashtirildi; PUB1.0g va BLOG1.0a3
  bir xil `blog/utils.py` tracking yo‘liga tegishi sabab “qaysi biri oldin
  bo‘lsa o‘sha implementatsiya qiladi” koordinatsiya qoidasi qo‘shildi.
- Tekshiruv: har PRda CI uchala required job PASS (merge oldidan); lokal docs
  verifier (`.tools/` gitignored) — missing0/warning0; `git diff --check` PASS.
  Faqat hujjat o‘zgardi; runtime/DB/flag/deploy o‘zgarmadi.
- Davom etilishi kerak: Codexning bo‘sh local `codex/commerce-radical-reform-plan`
  branchi (alohida commiti yo‘q) Codexga qoldirildi; Twisted istisnosi
  `review_by=2026-11-15`.

## 2026-10-16 [Claude]: COMMERCE-01 — Codex rejasini saqlash va yakunlash

Codex 2026-10-15 da [COMMERCE-01](frontend-v1/COMMERCE-REFORM-PLAN.md)ni
yozayotganda limiti oxirgi audit tuzatishlari orasida (23:14) tugadi; reja
commit qilinmay `codex/commerce-radical-reform-plan` checkoutida qolgan edi.
Owner ko‘rsatmasi bilan Claude ishni o‘z branchiga ko‘chirib saqladi va
yakunladi. **Runtime implementatsiyasi boshlanmagan; birinchi kesim COM1.0a.**

- Branch: `claude/commerce-reform-plan-finish`. `b4df280` — Codexning diskdagi
  nusxasi o‘zgartirishsiz (author Codex); `3ef8f67` — Claude tuzatishlari.
- Codex sessiya logidan tiklangan holat: besh adversarial audit raundi; oxirgi
  raundning 38 patchidan 35 tasi qo‘llangan, rad etilgan 3 tasi bo‘laklab qayta
  yuborilgan (takror matn yo‘q). Oxirgi mustaqil audit `CLEAN`ga yetmay to‘xtagan.
- Oxirgi raund tekkan joylar solishtirildi va tuzatildi: evidence crypto/rewrap/
  SAD erase per-blob kalitga moslandi; `CommerceStagedUpload` lock tartibi,
  retention token va COM1.1b tavsifiga qo‘shildi; `SALE_NOT_ELIGIBLE` va
  `PERIOD_INTERVAL_INVALID` §7.4ga kiritildi; COM1.8c resume/stage/stale-epoch
  commandlarini nomlaydi. Rejaga “review chegarasi” eslatmasi qo‘shildi.
- Tekshiruv: `git diff --check` PASS. Lokal docs verifier
  (`.tools/docs-sync/verify_docs.py` — `.tools/` gitignored, repoda
  versiyalanmagan, shu sabab checkoutdan qayta yugurtirib bo‘lmaydi; natija
  faqat shu mashinadagi dalil) — 101 hujjat, 823 relative link, 39 anchor,
  missing0/warning0. Manifest DAG (bir martalik lokal skript) — 40 unit,
  noma’lum dependency 0, cycle 0, COM1.8c qolgan 39 unitni qamraydi; §12.2 — 26
  E2E; COM-D1–D17 §14da aniqlangan. App/Node testlari yugurtirilmadi: docs-only.
- Merge blokeri: `Twisted==26.4.0` CVE-2026-106454 sabab xavfsizlik skani
  barcha PRlarda qizil edi; owner reyestr istisnosini tanladi va u
  [PR #201](https://github.com/azurebek/azurelms/pull/201) (`6035d92`) bilan
  yopildi (quyidagi yozuv). Davom etilishi kerak: COM1.0a — owner navbatga
  qo‘yganda.

## 2026-10-16 [Claude]: Twisted CVE-2026-106454 — owner qarori bilan reyestr istisnosi

2026-10-15 dan `pip-audit` `Twisted==26.4.0`da CVE-2026-106454
(GHSA-8pqf-f4m5-798g) topgani sabab “Sir va bog‘liqlik zaifligi skani” barcha
PRlarda qizil edi; PyPI’da tuzatilgan reliz yo‘q (`fix_versions` bo‘sh). Owner
ikkinchi yo‘lni tanladi: sababi va muddati bilan reyestr istisnosi.

- Branch: `claude/twisted-cve-baseline`.
- Asos: zaiflik faqat `twisted.mail.imap4` (IMAP LIST/LSUB ReDoS). AzureLMS IMAP
  server ishlatmaydi; Twisted faqat `daphne` bog‘liqligi. Loyiha kodi va Twisted’ni
  talab qiluvchi paketlar (`autobahn`, `Automat`, `daphne`, `txaio`) `twisted.mail`ni
  import qilmaydi.
- `security/dependency-audit-baseline.json`: `known` + `reasons` +
  `review_by=2026-11-15`. Muddat o‘tsa CI yana qizil bo‘ladi va qayta ko‘rish shart.
- `core/test_supply_chain_gate.py`: bo‘sh-reyestr testi `REVIEWED_EXEMPTIONS` bilan
  ataylab yangilandi (har istisnoda sabab + `review_by` majburiy); yangi
  `test_the_twisted_exemption_stays_unreachable` kimdir `twisted.mail`ni ishlata
  boshlasa qizil beradi. Nazorat yugurishi: `core/flags.py`ga vaqtincha
  `from twisted.mail import imap4` qo‘shilganda test FAIL, tiklangach PASS.
- Test: safe env’da `manage.py test core.test_supply_chain_gate` — **31/31 OK**;
  CI artefaktidagi haqiqiy `pip-audit.json` bilan `audit_dependencies` —
  “Yangi zaiflik yo‘q”; `scan_secrets` toza; `manage.py check` 0 issue.
- Davom etilishi kerak: tuzatilgan Twisted reliz chiqqach paket ko‘tariladi,
  istisno va `REVIEWED_EXEMPTIONS` yozuvi o‘chiriladi.

## 2026-10-15 [Codex]: BLOG-01 owner aniqligidan keyin qayta tiklandi

Owner avvalgi o‘chirish topshirig‘i Antigravity artefaktiga tegishli bo‘lganini,
Codex tayyorlagan [BLOG-01](frontend-v1/BLOG-REFORM-PLAN.md) rad etilmaganini
aniqlashtirdi. O‘chirishdan oldingi eng so‘nggi, SIT shared-policy tuzatishlari
ham kirgan nusxa byte-for-byte qaytarildi; joriy holat, frontend indeksi, SIT
contracti va launch backlog yana unga bog‘landi. Implementatsiya boshlanmadi va
launch-critical navbat o‘zgarmadi.

- Branch: `codex/blog-reform-restore`
- Restore commit: `ff82c4b`; manba: `96fe135^`, blob `0a5b795`
- Scope: docs-only; DB/schema/flag/runtime/provider/server/deploy o‘zgarmadi
- Test holati: `git diff --check` PASS; lokal docs verifier (`.tools/`
  gitignored, repoda versiyalanmagan — faqat shu mashinadagi dalil) — 101 hujjat,
  837 relative link, 37 anchor, missing0/warning0
- Davom etilishi kerak: owner Blog executionini navbatga qo‘ysa BLOG1.0a1

## 2026-10-15 [Codex]: DASHBOARD-01 — radikal islohot tadqiqoti va roadmap

Owner so‘rovi bo‘yicha [DASHBOARD-01](frontend-v1/DASHBOARD-REFORM-PLAN.md)
tayyorlandi va joriy holat, frontend qabul/port ledgeri hamda launch backlogiga
bog‘landi. Learner, teacher, Mini App/Bot va existing Backoffice route/service
oilalari source, test, data, permission, UX va performance darajasida audit
qilindi. **Runtime implementatsiyasi boshlanmagan; keng reform `NEXT —
post-launch`, birinchi kesim DASH1.0a.**

- Branch: `codex/dashboard-radical-reform-plan`; audit tayanchi `main`dagi
  `72e82e0`; reja/status commit **`2437138`**.
- Sakkiz phase, 33 reviewable slice va 33 E2E gate; har slice goal, tegadigan
  joylar, schema, test, exit, rollback va dependency bilan yozildi. 13 owner
  qarori va besh exact usability persona alohida freeze qilindi.
- Canonical contract: Dashboard system-of-record emas — typed, deep-immutable,
  read-only projection. A4 payment, A2 health, A6 outcome, A7 Daily Coach,
  Classbook, Messenger, SIT va AI state’ini qayta yaratmaydi; faqat owner qabul
  qilgan versionlangan selectorni iste’mol qiladi.
- Current A0b regression aniq ochildi: ordinary active staff legacy global
  dashboard/users/chats orqali PII/message context, canonical receipt writer,
  foreign receipt file va Bot global admin oqimlariga yetishi mumkin. DASH1.0a
  affected release uchun stop-ship; Messenger body/snippet/email search esa
  MSG1.0d/MSG-D13siz superuserga ham ochilmaydi.
- Mini App gate: same-site CSRF+pre-auth nonce, Telegram HMAC, 16 KiB body,
  TTL/skew/rate hard envelope, atomic one-time digest (`DB unique` yoki Redis
  `NX EX`), crash recovery, bounded purge, absolute/idle session expiry va har
  marked requestda actor/link/privilege recheck. External-browser handoff cookie
  bor/yo‘q holatda safe login `next` bilan, URL bearer secretsiz ishlaydi.
- Product truth: LessonProgress/Attendance alohida; foreign relation ikkala
  canonical writerda side effectdan oldin reject; fabricated study hours/
  recommendation va unknown→A1 yo‘q. Verification timestamp accounting revenue
  emas; A4 policygacha faqat “tasdiqlangan to‘lovlar/cheklar”. Request-time RAG
  full scan uziladi, dead hardcoded sparkline contexti o‘chiriladi.
- Ikki mustaqil adversarial/implementability review yakunda **CLEAN**: 8 phase,
  33 slice, 33 E2E, 13 decision; cross-domain ownership, admission, permission,
  failure/rollback va weak-agent handoff tekshirildi.
- Safe env tekshiruvlari: `manage.py check` — **0 issue**;
  `makemigrations --check --dry-run` — **No changes**; Dashboard/teacher/
  Backoffice/Mini App focused Django suite — **74/74 PASS**;
  `node --test tests/frontend_v1/*.test.mjs` — **172/172 PASS**.
  Lokal docs verifier (`.tools/` gitignored, repoda versiyalanmagan — faqat shu
  mashinadagi dalil) — **101 hujjat, 813 relative link, 40 anchor,
  missing0/warning0**; staged `git diff --check` PASS.
- DB/schema/flag/provider/server/deploy o‘zgarmadi; auditdagi P0lar runtime’da
  tuzatildi deb da’vo qilinmaydi. DASH1.0 tartibi `a→b→c→d→e`; 1.1+ ishlar owner
  execution admissionisiz boshlanmaydi.

## 2026-10-15 [Codex]: PUBLIC-01 — anonymous/public sirt tadqiqoti va roadmap

Owner so‘rovi bo‘yicha [PUBLIC-01](frontend-v1/PUBLIC-REFORM-PLAN.md)
tayyorlandi va joriy holat, frontend, launch hamda SIT ownership hujjatlariga
bog‘landi. Route/security/privacy va UX/funnel auditi repository bo‘yicha,
accessibility/auth/SEO/performance/KVKK/pricing chegaralari rasmiy manbalar
bo‘yicha tekshirildi; yakuniy implementation-readiness review oltita aniqlik
tuzatilgach **CLEAN** deb yopildi. **Runtime implementatsiyasi boshlanmagan;
birinchi kesim PUB1.0a.**

- Branch: `codex/public-radical-reform-plan`; audit tayanchi `main`dagi
  `72e82e0`; reja commit **`0757f71`**.
- To‘qqiz bosqich, 36 reviewable slice va 28 E2E gate: renderer-independent
  rich-content/URL containment; barcha account-creation adapterida registration
  gate; auth abuse, Telegram safe methods va reset delivery; write-free domain
  GET; Blog detail/clap tracking; route/meta/cache; truthful landing/claim;
  canonical offer/signed intent; legal/cookie/certificate privacy; Blog/SIT
  adapterlari; system state, WCAG/performance, measurement va staged rollout.
- Muhim chegaralar: Django reset/CSRF security bookkeeping named allowlistda;
  A4 renewal/cancellation/refund contracti bermasa pricing sale readiness red;
  landing writer B3.5niki, SIT truth SIT-01niki va `SIT1.7a` shared PUBLIC
  primitive’larini reuse qiladi; rad etilgan Blog domain reformasi qayta
  ochilmadi.
- Safe env testlari: `manage.py check` — **0 issue**;
  `manage.py makemigrations --check` — **No changes detected**; focused
  `frontend.test_public_v1`, auth/registration/Telegram/certificate/checkout
  suite’i — **88/88 PASS**; `node --test tests/frontend_v1/*.test.mjs` —
  **172/172 PASS**. Lokal docs verifier (`.tools/` gitignored, repoda
  versiyalanmagan — faqat shu mashinadagi dalil) — **101 hujjat, 800 relative
  link, 36 anchor, missing0/warning0**; `git diff --check` PASS.
- Runtime, DB/schema, flag, production, AWS, Gemini yoki Telegramga mutation
  bo‘lmadi. Owner/legal qarorlari, real content/offer, native-device/AT,
  production RUM va rollout bajarilgan deb da’vo qilinmaydi.

## 2026-10-15 [Codex]: MESSENGER-01 — radikal islohot tadqiqoti va roadmap

Owner so'rovi bo'yicha [MESSENGER-01](frontend-v1/MESSENGER-REFORM-PLAN.md)
tayyorlandi va joriy holat/frontend/launch xaritalariga bog'landi. Backend-
realtime, human UX hamda AI/Telegram qatlamlari repository va rasmiy standartlar
bo'yicha audit qilindi; yakuniy reja ikki mustaqil adversarial consistency/
implementability passida **CLEAN** deb yopildi. **Runtime implementatsiyasi
boshlanmagan; birinchi kesim MSG1.0a1.**

- Branch: `codex/messenger-radical-reform-plan`; audit tayanchi `main`dagi
  `84720ca`; reja/deletion commit **`96fe135`**.
- To'qqiz phase, 34 reviewable slice va 27 E2E gate: Origin/ASGI/input/session
  containment; canonical membership/tenure, receipt, message sequence va dual
  cursor event outbox; no-JS unified Inbox; attachment; teacher/support;
  notification/Telegram; private AI/A9; retention, chaos va staged rollout.
- Critical kontraktlar: pre-receipt legacy access canonical shadow bilan hech
  qachon kengaymaydi; writer va atomik membership+event cutover immutable
  receipt/epoch bilan; rollback pre-fence binaryni qaytarmaydi; AI user request
  va worker publish receiptlari alohida, har authorized lineage provider calli
  `context≤1 + generation≤2 + derivative-memory≤1` bilan bounded.
- `frontend-v1/BLOG-REFORM-PLAN.md` o‘sha paytdagi o‘chirish topshirig‘i Codex
  hujjatiga noto‘g‘ri tatbiq etilgani sabab shu commitda olib tashlangan edi.
  Owner keyin topshiriq Antigravity artefaktiga tegishli bo‘lganini aniqlashtirdi;
  yuqoridagi tiklash yozuvi ushbu eski “rejected” talqinini almashtiradi.
- Branch hygiene: stale `antigravity/messenger-radical-reform` va merge bo'lgan
  `codex/eighth-trial-storytelling`, `codex/eleventh-trial-foundation`,
  `codex/eleventh-trial-release-checkpoint`, `codex/tenth-trial-foundations`
  local branchlari o'chirildi; remote'da faqat `main`, open PR0 va bitta checkout
  qoldi (joriy ish branchi vaqtincha bundan mustasno).
- Safe env testlari: `manage.py check` — **0 issue**;
  `makemigrations --check --dry-run` — **No changes**;
  `manage.py test messenger --noinput --verbosity 1` — **175/175 PASS**;
  `node --test tests/frontend_v1/*.test.mjs` — **172/172 PASS**.
  Docs verifier — **100 hujjat, 790 relative link, 36 anchor,
  missing0/warning0**; staged `git diff --check` PASS.
- DB/schema/flag/provider/server/deploy o'zgarmadi. Production Redis/PostgreSQL,
  real Gemini/Telegram va native-device qabuli bajarilgan deb da'vo qilinmaydi;
  MSG-D1–D14 tegishli slice oldidagi explicit owner qarorlari bo'lib qoladi.

## 2026-10-15 [Codex]: SIT-01 — “Turkiyada o‘qish” islohoti tadqiqoti va roadmap

Owner so‘rovi bo‘yicha [SIT-01](frontend-v1/SIT-REFORM-PLAN.md) tayyorlandi,
joriy holat, frontend indeksi va launch contractiga bog‘landi. Backend/data,
public UX va AI/product yuzalari uch mustaqil read-only auditda, yakuniy reja
esa alohida adversarial review’da tekshirildi; YÖK/ÖSYM/KVKK, WCAG, OWASP va
Google Search/CWV rasmiy yo‘riqnomalari bilan solishtirildi. **Reja tayyor;
runtime implementatsiyasi boshlanmagan.** Birinchi kesim SIT1.0a.

- Branch: `codex/sit-radical-reform-plan`; reja commit **`0729be8`**; audit
  tayanchi `main`dagi `2dfac13`.
- To‘qqiz bosqich va 27 reviewable kesim: public claim/preview/rich-content va
  mobile containment; same-offering/currency/freshness policy; audited writer;
  immutable version/source graph; canonical S2 `SITInquiry`; ultra qulay owner
  studio; program-first search/compare; deterministic, A9-gated AI; SEO/cache/
  media/WCAG va staged rollout.
- P0 dalillar: mixed-currency va cross-program false match; scoped evidence va
  immutable draft/live yo‘qligi; blocked 5 000 UZS claimi va enrollment-only
  tutor dead-end; ordinary-staff preview; legacy raw rich HTML; current AI
  marketing promptlarining `general_chat`ga tushishi, top-25/8 dump, flat
  provider prompt, citation/freshness va privacy gaplari. Bu task ularni runtime’da
  tuzatgan degani emas.
- Launch truth tuzatildi: S1/S4 faqat implemented foundation; S3 local
  foundation va current public entry mavjud, lekin release blockerlar ochiq;
  S2 hali planned. SIT1.0a current fee/tutor/unsafe generic AI claimini birinchi
  bo‘lib contain qiladi.
- Canonical contract: stable university/program/offering identiteti, immutable
  revisions, scoped source snapshots va append-only checks, exact freshness
  boundaries, cross-parent DB protection, CAS/idempotency/audit, transactional
  inquiry outbox, privacy anonymization, SSRF-safe link checker va monotonic
  writer cutover. Shared rich-content policy ownershipi Blog rejasi bilan
  `core/rich_content_policy.py`ga tenglashtirildi.
- PR194 review tuzatishi: schedule vaqti immutable versiondan stable
  University’dagi constrained pointer+time pairga ko‘chirildi; due pair cancel/
  rescheduledan oldin atomik promote qilinib `409 already_effective` qaytaradi.
  Blog/SIT shared sanitizer named `PUBLIC_EDITORIAL_V1` profil va domain
  wrapperlar bilan izolyatsiya qilindi; ko‘p boshqa app ishlatadigan global
  `bleach_tags` filter/constantlari bu kesimda o‘zgarmaydi.
- Test: safe env’da
  `venv\Scripts\python.exe manage.py test sit frontend.test_public_v1 --noinput --verbosity 1`
  — **43/43 PASS**, system check 0. Docs verifier — **100 hujjat, 747 relative
  link, 37 anchor, missing0/warning0**; `git diff --cached --check` PASS.
- DB/schema/flag/provider/server/deploy o‘zgarmadi. SIT-D3 announcement archive,
  SIT-D4 retention/contact, SIT-D5 editor assignment va SIT-D6 production pilot
  owner gate bo‘lib qoladi; reja core/B3/CLASSBOOK/A8→A9 navbatini avtomatik
  almashtirmaydi.

## 2026-10-15 [Codex]: BLOG-01 — Azure Journal islohoti tadqiqoti va roadmap

Owner so‘rovi bo‘yicha [BLOG-01](frontend-v1/BLOG-REFORM-PLAN.md) tayyorlandi,
umumiy holat va frontend indeksiga bog‘landi. Repository backend/security,
public/studio UX hamda canonical integratsiyalar uch mustaqil read-only auditda
tekshirildi; WCAG, OWASP, Google Search/CWV va language-reading patternlari bilan
solishtirildi. **Reja tayyor; implementatsiya boshlanmagan va joriy queue
o‘zgarmagan.** Owner Blog ishini alohida navbatga qo‘ysa birinchi kesim
BLOG1.0a1. Keyingi vaqtinchalik o‘chirish ownerning Antigravity artefakti haqidagi
topshirig‘i ushbu Codex hujjatiga noto‘g‘ri tatbiq etilgani sabab bo‘lgan; yuqoridagi
tiklash yozuvi bu tarixiy talqinni tuzatadi.

- Branch: `codex/blog-radical-reform-plan`; reja commit **`dc1402a`**;
  source audit tayanchi `66344f0`.
- To‘qqiz bosqich va 17 reviewable kesim: sanitizer/preview xavfsizligi,
  versionlangan editorial control plane, resumable backfill, qulay studiya,
  discovery/SEO, accessible/no-JS reader, glossary/course bridge, community,
  notification/outbox distribution, privacy-aware metrics va rollout.
- 14 yakuniy ssenariy; draft/live/scheduled version ownershipi, review approval,
  CAS/idempotency, permission mapping, state/flag matrix, PostgreSQL race,
  migration/rollback, native/AT/CWV va owner 5/5 usability mezoni aniq.
- Muhim source topilmalar: legacy raw `|safe` va keng iframe sanitizeri sabab
  stored-XSS xavfi; foreign-staff preview; direct/auditsiz writers; clap/like
  race va counter drift; malformed reply 500 yo‘li; imzosiz uzun visitor cookie;
  CASCADE data loss; GETdagi settings write; renderer/no-JS/SEO parity qarzi.
  Bu docs task topilmalarni runtime’da tuzatgan degani emas.
- Global vocabulary/SRS modeli bor deb taxmin qilinmadi. Blog faqat post-scoped
  author-approved glossaryni rejalaydi; CEFR shared taxonomy qarorigacha
  decision-gated. Blog read/bookmark XP, streak, mastery yoki LessonProgress
  yozmaydi. AI BLOG-X1 suggestion-only experiment; A8 va A9 PASSsiz OFF.
- Tekshiruv: `git diff --cached --check` PASS;
  `venv/Scripts/python.exe .tools/docs-sync/verify_docs.py` — 99 hujjat,
  734 relative link, 32 anchor, missing0. App/Node/browser testlari qayta
  yugurtirilmadi: docs-only.
- DB/schema/flag/provider/server/deploy o‘zgarmadi. B3.1a, CB1.1a va launch
  navbati shu reja bilan almashtirilmadi; xavfsizlik maintenance’ini oldinga
  olish ham ownerning alohida aniq task qarorini talab qiladi.
- PR193 review tuzatishi: schedule vaqti immutable versiondan `BlogPost`dagi
  atomik/auditli `scheduled_version`+`scheduled_for` pairga ajratildi; public
  fallback GET repair queuega yozmaydi, repair save/backfill/reconciliationda
  bounded `reason_code` bilan deduplicate qilinadi; due promotion original
  effective sanani receipt/datelarga ko‘chiradi. Rollout flaglari default-OFF,
  mavjud community write compatibility kill-switchi esa explicit default-ON
  exception bo‘ldi va routine rollbackda ON qoladi.

## 2026-10-13 [Codex]: CLASSBOOK-01 — radikal islohotning sakkiz bosqichli rejasi

Owner so‘rovi bo‘yicha [Classbook rejasi](frontend-v1/CLASSBOOK-REFORM-PLAN.md)
yozildi, umumiy holat va frontend kirishiga bog‘landi. O‘qituvchining tayyorlash,
jonli dars va hisobot yo‘li hamda o‘quvchining bitta dars xonasi qamrab olindi.
**Reja tayyor; implementatsiya boshlanmagan.** B3 backoffice rejasi alohida qoladi.

- Branch: `codex/classbook-radical-reform-plan`; reja commit **`7407d76`**;
  source audit tayanchi `7cf1cae`.
- Uch mustaqil source audit va reja review’i: 10 tur uchun kodsiz muharrir,
  dars ichida yaratish/preview/copy, current/next jonli boshqaruv, aniq submit
  receipt, tarixiy hisobot va xabar yordamining ketma-ketligi yozildi.
- Muhim source topilmalar: resume yangi order qo‘shishi, finish joriy
  playbook policy’ni o‘qishi, CSV bugungi enrollmentga bog‘liqligi, poll DM
  ma’nosi, native admin writerlari va Telegram matni qisqarishi. Ular
  rejada qabul mezoni; bu task ularni kodda tuzatmadi.
- CB1.1a session policy/history va adapter/guard contracti birinchi kesim;
  undan keyin Darslarim. Sakkiz bosqich, 12 E2E ssenariy, rollback va
  canonical owner/admission chegaralari bor. Yangi video yoki AI platformasi yo‘q.
- PR192 review tuzatishi: admission **ADMIT — post-launch** deb aniqlandi;
  mavjud A3b launch-critical minimumi va ochiq owner/device gate’lari
  qayta tasniflanmaydi. Rejalashtirish holati bilan ustuvorlik ajratildi.
- Docs tekshiruvi: `git diff --check` PASS;
  `venv/Scripts/python.exe .tools/docs-sync/verify_docs.py` — 98 hujjat,
  689 relative link, 31 anchor, missing0 (reja commitidan oldin).
  App testlari/browser qayta yugurtirilmadi: docs-only. Ushbu PR uchun
  required CI/review va standing manual merge tartibi amal qiladi.
- DB/schema/flag/provider/server/deploy o‘zgarmadi. Mavjud PostgreSQL
  50-parallel gate yopilgan deb saqlandi; 50 client transport o‘lchovi,
  real Telegram/native qurilma/AT/owner qabuli va production alohida.

## 2026-10-13 [Codex]: BACKOFFICE-03 — keyingi yetti bosqich rejasi

Owner shaxsiy tekshiruvini kutmay bajariladigan keyingi ishlar uchun
[B3 rejasi](frontend-v1/BACKOFFICE-REFORM-PLAN.md#backoffice-03) mavjud yagona
backoffice hujjatiga qo‘shildi. Hub va frontend kirishi shu rejaga bog‘landi.
**Reja tayyor; implementatsiya boshlanmagan.**

- Branch: `codex/backoffice-next-phase-plan`; reja commit **`2a1e353`**;
  audit tayanchi `13a615b`.
- Qamrov: xavfsiz AI sozlamalari/status izohi → Exam draft/publication
  poydevori → mavjud section/task turlari uchun builder → source/natijani
  saqlagan qayta foydalanish → ko‘rinadigan landing kontenti → legacy
  SIT/Mini App dizayni → semantik sifat va reliz paketi.
- Uch mustaqil source audit/review. Topilgan yashirin model/effort reset,
  admin allowance change-form, rich listening validator/runtime ziddiyati,
  publish oldidan to‘liq daraxt tekshiruvi va admin lifecycle bypass chegaralari
  rejaga kiritildi. Ushbu docs ishi ularni kodda tuzatgan degani emas.
- Tekshiruv: `git diff --check` PASS;
  `venv/Scripts/python.exe .tools/docs-sync/verify_docs.py` — 97 hujjat,
  650 relative link, 29 anchor, missing0 (reja commitidan oldin).
  App testlari qayta yugurtirilmadi: docs-only. Runtime/DB/flag/provider/deploy
  o‘zgarmadi; ushbu PR uchun required CI/review va manual merge tartibi amal qiladi.
- Keyingi kesim **B3.1a**. Owner usability, haqiqiy qurilma/AT va production
  qabuli alohida; universal version switch, qolgan public UX va A9 shu
  bosqich bilan yopilmaydi. Kalendar muddat yoki o‘lchanmagan samaradorlik
  va’da qilinmadi; yetti bosqichning aniq tugash mezonlari yozildi.

## 2026-10-13 [Codex]: Hujjatlar sinxroni va yagona holat sahifasi

Loyiha hujjatlari `main`dagi `62dd358` kodi va sanalangan ish dalillari bilan
solishtirildi. [Yagona kirish sahifasi](README.md) bajarilgan ishlar, uch asosiy
backoffice oqimi, ochiq qabul chegaralari va hujjatlar xaritasini jamlaydi.
Root README va agent kirishlari shu manbaga yo'naltirildi; Codex konteksti
takroriy status ro'yxatidan canonical kod xaritasiga qisqartirildi.

- Branch: `codex/project-documentation-sync`; implementatsiya **`9958807`**.
- Arxitektura, launch va frontend rejalaridagi owner permission, ishlaydigan
  flags/probes/cost/entitlement, broker gate, outbox/retry/release writer,
  guest slot reservation, tariff effective-date va A2 audit qarzi tuzatildi.
- Oldingi reja/handofflar tarixiy deb belgilandi; owner qarorlari, eski test
  sonlari va ochiq UX/DATA/RULE/native/owner gate'lari saqlandi. AWSning
  2026-09-26 R2 yozuvi oxirgi qayd etilgan dalil, yangi remote tekshiruv emas.
- B2.6 integratsiyasi GitHubdan tasdiqlandi: [PR #189](https://github.com/azurebek/azurelms/pull/189)
  `62dd358`ga merged, [CI 38443075952](https://github.com/azurebek/azurelms/actions/runs/38443075952)
  uchala required job muvaffaqiyatli. Bu owner qabuli yoki yangi deploy emas.
- Docs-only tekshiruv: `git diff --check` PASS;
  `venv/Scripts/python.exe .tools/docs-sync/verify_docs.py` — 97 hujjat,
  612 relative havola, 25 anchor, missing0 (implementatsiya commitidan oldin).
  Uch mustaqil docs audit/review topilmalari tuzatildi; kod xaritasidagi
  manzillar va muhim da'volar source bilan solishtirildi.
- App kodi, schema, DB, media, flag yoki server o'zgarmadi. Lokal app test
  suite qayta yugurtirilmadi; B2.6 natijalari o'z sanasidagi dalil sifatida
  saqlandi. Ushbu docs PR uchun CI/review va manual merge tartibi §9 bo'yicha.
- Qolgan ish: owner usability, native telefon/zoom/AT, keng builder/versioning,
  A2/A9 va tegishli production gate'lari [joriy holat sahifasida](README.md).
  Hujjat sinxroni ularni bajarilgan deb belgilamaydi.

## 2026-10-13 [Codex]: BACKOFFICE-02 / B2.6 — birgalikdagi yakuniy tekshiruv

Rejadagi o‘nta lokal ssenariy tekshirildi. Imtihondan qaytishda qidiruv
konteksti yo‘qolishi, mobile invalid modul maydoni yashirilishi va practice
toolbar’ning katta matnda sig‘masligi tuzatildi.

- Branch: `codex/backoffice-quality-verification`; implementatsiya
  `9287427`, `02823b5`. [Yakuniy dalil va chegaralar](frontend-v1/BACKOFFICE-02-STAGE-6.md).
- Safe env `venv/Scripts/python.exe manage.py test core courses library bot
  --verbosity 1` — **1784 / 1735 PASS / 49 skip**, 148.214s. Skip: row-lock21,
  PostgreSQL backup10, disk SQLite/bot concurrency17, Windows/POSIX1.
  Focused return/exam46 PASS; support/design139 /137 PASS /2PGskip.
  `node --test tests/frontend_v1/*.test.mjs` **172/172 PASS**; check0,
  migration drift yo‘q, diff-check PASS. Independent diff review actionable0.
- IAB synthetic8104: material update/reorder/preview/detach (shared fayl
  saqlangan), yangi exam/aniq section, assignment/3question quiz xato/save/
  reload/preview, search→exam→Back/recent, results→review→return,
  delivery→exact failed target. Learner natijasi/xabariga browser write yo‘q.
- 320/768/1440px, representative light/dark/keyboard va rendered text200.
  8 legacy form 320/768pxda overflow0; quiz toolbar468→305px, dropdown/fokus
  ko‘rinadi. Bu native telefon/zoom/AT dalili emas.
- Design stale rebase→publish12→8 computed forma→rollback11 qiymatlari yangi13
  nashrida teng. To‘rt gate OFF’da oldingi home200 va gated route404; ON tiklandi.
  Synthetic148jadval/1261qator:134jadval immutable,46ruxsatli row-change,
  unexpected0; shared PDFs teng. Primary23GET200,149jadval/1316qator va
  3media hash teng; vaqtinchalik GET/login/recent rollback, auth/flag saqlangan.
- Server8092 yangi kod bilan qayta yoqildi. CI/review gate’dan keyin standing
  workflow bilan manual merge. B2.1–B2.6 lokal tayyor; owner qabuli,
  native/AT/production va oldindan belgilangan builder/versioning chegaralari ochiq.

## 2026-10-13 [Codex]: BACKOFFICE-02 / B2.5 — eski formalarda yagona dizayn

Imtihon, kutubxona, tarif/guruh, blog va SIT formalariga mavjud matn,
tugma/maydon/karta shakli va oraliq sozlamalari ulandi. Ustaxonada oddiy
Maydonlar tanlovi va haqiqiy klasslarni ishlatadigan inert forma namunasi bor.

- Branch: `codex/backoffice-legacy-design`; implementatsiya `ccb1d40`.
  [Admission, shartnoma va dalil](frontend-v1/BACKOFFICE-02-STAGE-5.md).
- Mavjud 87 typed sozlama va design writerlari yagona manba. Yangi model,
  migration, flag, provider yoki kontent writeri yo‘q. Screen-only scoped
  CSS; vendor controls/print tashqarida. Kutubxona maxsus usage kartasi
  o‘z paddingini saqlaydi; boshqa muharrirlarga umumiy override yoyilmadi.
- Safe env: `venv/Scripts/python.exe manage.py test core.test_design_views
  core.test_design_service core.test_design_runtime core.test_frontend_v1_editors
  core.test_backoffice_catalog_navigation core.test_sidebar_reaches_blog_and_sit
  --verbosity 1` — **112 / 110 PASS / 2 PostgreSQL skip**, 7.074s.
  Yakuniy runtime/views qayta testi **23/23 PASS**; `node --test
  tests/frontend_v1/*.test.mjs` **171/171 PASS**. Check0, diff-check PASS.
- IAB synthetic8103: sakkiz forma published qiymatlari ikki qobiqda mos;
  320/1440px, light/dark, 200% rendered text va Tab fokus. RuntimeOFF
  statik ko‘rinishga qaytadi. Default1440/320pxda 391 element before/after
  qiymatlari teng; reviewda topilgan fallback leading/weight/padding tuzatildi.
- Publish6 → default7 → rollback5 qiymatlari yangi8 nashrida tasdiqlandi;
  sakkiz forma qayta ochildi, original published fingerprint teng.
  Kontent/brend **82 jadval / 184 qator** o‘zgarmadi. CK toolbar o‘zgarmadi;
  yangi iframe 243px ichiga ham sig‘di, brauzer error/warn0.
- Primary lokal rollback smoke: dizayn + 8 forma + 2 CSS **11 HTTP200**,
  **149 jadval / 1316 qator** hash teng. Kontent/auth/flag o‘zgarmadi.
- Required CI/review’dan keyin standing workflow bo‘yicha manual merge.
  B2.6 birgalikdagi sifat tekshiruvi, owner/native/AT va production qabuli qolgan.
- PR188 P2 review: blog checkbox yorliqlari label tokenlariga qo‘shildi;
  default leading1.6 saqlandi. Browser explicit16px/700/28.8px va default
  before/after0 tasdiqlandi, runtime10/10 PASS; fixture original qiymatlari
  nashr11da qayta tiklandi.

## 2026-10-13 [Codex]: BACKOFFICE-02 / B2.4 — natija va bildirishnoma yordami

O‘quvchi kartasida topshiriq/test/imtihon natijalari va owner uchun shaxsiy
bildirishnomalar tekshiruvi qurildi. Bitta mavzu/tur ko‘rinadi; aniq mavjud
review/replay sahifasidan ayni o‘quvchi, kurs, dars va filtrga qaytiladi.

- Branch: `codex/backoffice-student-results`; implementatsiya `6bfed14`.
  [Admission, shartnoma va dalil](frontend-v1/BACKOFFICE-02-STAGE-4.md).
- Bounded read projection: learner publication bahosi, oldingi/oxirgi urinish,
  account-wide sayt/Telegram holati, eski failed xabarlarni alohida topish.
  Signed return actor/session/scope bilan tekshiriladi; recent faqat ID/enum.
  Yangi baholash yoki yuborish writeri yo‘q; mavjud sabab/tasdiq/audit saqlanadi.
- Safe env: `venv/Scripts/python.exe manage.py test core courses bot --verbosity 1`
  **1698 / 1651 PASS / 47 skip**, 381.616s. Yakuniy to‘rtta yangi modul
  **74/74 PASS**; `node --test tests/frontend_v1/*.test.mjs` **171/171 PASS**.
  Check 0, migration drift yo‘q, diff-check PASS; 148 hujjat havolasi missing0.
- IAB synthetic 8102: assignment/exam reviewdan qaytish, quiz0 va published
  exam82.50, eski failed xabar → focused replay → return/recheck/recent.
  320/1440px, dark/light, 200% rendered text, Tab fokus va console0.
  Qaror POSTlari integratsiya testlarida; brauzerdan real xabar yuborilmadi.
- Reviewdagi uch topilma tuzatildi: stale exam support havolasi legacy GET
  writerga tushishi, umumiy tizim havolasidan learner return yo‘qolishi,
  focused sahifadagi raw provider error. Xato audit dalilida saqlanadi.
  Takroriy Back va texnik replay matni ham soddalashtirildi.
- Primary lokal 7 GET rollback ichida 200/private/no-store; **149 jadval /
  1315 qator** snapshotlari teng. Yangi migration/flag/provider, sinov kontenti
  yoki auth o‘zgarishi yo‘q; 8092 lokal server yangilandi.
- Required CI/review’dan so‘ng standing workflow bo‘yicha manual merge.
  B2.5–B2.6 qolgan; owner/native/AT qabuli va production alohida.

## 2026-10-13 [Codex]: BACKOFFICE-02 / B2.3 — yagona qidiruv va oxirgi ish

Ownerning «davom et» topshirig‘i bilan kurs/dars/o‘quvchi/ruxsatli bo‘limlar
qidiruvi, filtrli qaytish va sessiyadagi oxirgi uch ishga kirish qurildi.
Yangi sahifa `workspace/search/`; ma’lumot/ruxsat manbalari mavjud servicelarda.

- Branch: `codex/backoffice-search-resume`; implementatsiya: `2b19647`.
  [Shartnoma, admission va dalil](frontend-v1/BACKOFFICE-02-STAGE-3.md).
- Search fixed-query COUNT/slice, parent label, full name/apostrophe matching.
  Recent faqat ID/tanlov; fresh scope/flag/parent recheck. Qidiruv matni,
  kontakt, URL/token va qoralama recent’da saqlanmaydi. Signed return token
  actor+session bilan bog‘langan, aniq mahalliy source/destinationlarga boradi.
- Safe env: `venv/Scripts/python.exe manage.py test core courses --verbosity 1`
  **1373 / 1328 PASS / 45 skip**, 349.015s. Yakuniy scoped 8 modul **155/155**,
  `node --test tests/frontend_v1/*.test.mjs` **171/171**. Check 0, migration
  drift yo‘q, staged diff-check va 51 ichki hujjat havolasi PASS.
- Birinchi broad run o‘rtasida final course-context tuzatishi qo‘shilgani
  uchun eski Python/yangi template aralashgan bitta assertion yiqildi;
  tahrir tugagach to‘liq ayni suite qayta o‘tdi. Agent test fixturelaridagi
  unique-email/required-description xatolari ham fixture darajasida tuzatildi.
- IAB synthetic 8101: search→lesson→payments→home/recent; learner kurs/dars
  tanlovi va Back; course settings→ayni lesson→search. 320/1440px, 200%
  rendered text, dark/light, Tab focus, console0. Material GET, settings va
  stale Back konteksti hamda clipped focus independent review bilan tuzatildi.
- Primary lokal 4 authenticated read rollback ichida 200/private/no-store;
  barcha jadval snapshotlari teng. Yangi flag/migration/provider yoki owner
  kontent yozuvi yo‘q; mavjud nav flag ON, 8092 server yangilandi.
- Required CI/review’dan so‘ng standing workflow bo‘yicha manual merge.
  B2.4 keyingi bosqich; owner/native/AT qabuli va production ochiq qoladi.

## 2026-10-13 [Codex]: BACKOFFICE-02 / B2.2 — topshiriq va oddiy test tayyorlash

Ownerning «davom et» topshirig‘i bilan dars ichida assignment va bir javobli
quiz yaratish/tahrirlash, yozuvsiz namuna va nested qoralama tiklash qurildi.
Chala savol o‘z joyida tuzatiladi; ishlatilgan kontent oldingi natijalarni saqlaydi.

- Branch: `codex/backoffice-assignment-quiz`; implementatsiya: `81b2db4`.
  [Natija, admission va dalil](frontend-v1/BACKOFFICE-02-STAGE-2.md).
- Canonical `courses/authoring_service`: fresh actor/scope, parent/tree lock,
  signed revision, replay/no-op va atomic audit. `submission_service` ham
  Assignment/Quiz parentni first learner write oldidan lock/refresh qiladi.
  Any submission/attempt va cross-record javob mavjud bo‘lsa writer yopiq.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core courses bot --verbosity 1`: **1572 / 1525 PASS / 47 skip**, 273.768s.
  `node --test tests/frontend_v1/*.test.mjs`: **171/171 PASS**. Check 0,
  migration drift yo‘q, diff-check PASS. Uch PG overlap testi CI uchun.
- IAB synthetic 8100: assignment save/reopen/preview; uch savol → inline
  xato → tuzatish → preview → reload/restore (radio ham) → save/readback;
  javobsiz attempt read-only. 320/1440px, dark/light, 200% rendered text,
  Tab fokus va console0. Sinov kontenti asosiy bazaga yozilmadi.
- Review/browser topgan invalid numeric retention, form-budget, raced used
  POST retention, `form.action` shadow va CKEditor false recovery tuzatildi.
  Legacy admin/bulk/SQL va tashqi ABA global revision kafolatiga kirmaydi.
- Yangi flag default OFF; canonical backup va rollback-only 3 GETdan keyin
  asosiy lokal bazada ON. Backup bilan barcha eski qatorlar o‘zgarmagani,
  faqat 1 flag + 1 audit qo‘shilgani tekshirildi; integrity/FK OK.
- Production, owner/native/AT qabuli va ishlatilgan kontentni versiyalash
  alohida. Required CI/review’dan keyin standing workflow bo‘yicha manual
  merge. Keyingi kesim B2.3 — topish va davom ettirish.

## 2026-10-13 [Codex]: BACKOFFICE-02 / B2.1 — dars materiallari va imtihon tayyorlash

Ownerning «boshla unda» topshirig‘i bilan birinchi implementatsiya yakunlandi.
Materialni dars ichida sozlash/tartiblash/olish, xatoda qiymat va qoralamani
saqlash, kursga tegishli exam/section tanlovi va birinchi bo‘lim bilan yaratish bor.

- Branch: `codex/backoffice-course-completion`; implementatsiya: `7a9fc2b`.
  [Dalil, admission va chegaralar](frontend-v1/BACKOFFICE-02-STAGE-1.md).
- `library/material_authoring` va `courses/exam_authoring_service` canonical
  writerlari scope/revision/no-op/atomic auditni boshqaradi. Material detach
  umumiy resource/faylni saqlaydi; validation renderer flagidan mustaqil.
  Any-attempt exam lockout va birinchi attempt bilan umumiy parent lock bor.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core library courses --verbosity 1`: **1349 / 1305 PASS / 44 skip**, 273.171s.
  `node --test tests/frontend_v1/*.test.mjs`: **153/153 PASS**. Check 0,
  migration drift yo‘q, diff-check PASS. PostgreSQL overlap testlari CI uchun.
- IAB synthetic 8099: material update/reorder/detach va boshqa darsdagi
  shared-resource survival; lesson/material draft restore; empty exam create,
  second-section isolation va active-attempt read-only. 320/1440px, light/dark,
  200% rendered text va Tab focus tekshirildi; overflow topilib tuzatildi.
- Mustaqil review topgan unresolved sibling draft overwrite va invalid
  numeric/date blank holatlari tuzatildi. Snapshot tashqi ABA uchun durable
  revision emas; oldindan tokensiz ochilgan legacy forma qayta ochilishi kerak.
- Yangi migration/flag default/provider yo‘q; sinov yozuvlari alohida nusxada,
  asosiy DB/production kontenti o‘zgarmadi. Required CI/review’dan keyin
  standing owner workflow bo‘yicha manual merge. Keyingi kesim B2.2;
  owner usability/native zoom/telefon/AT hamda full exam builder alohida.

## 2026-10-12 [Codex]: BACKOFFICE-02 — keyingi takomillashtirish rejasi

Owner shaxsiy usability tekshiruvini keyinga qoldirib, yangi phase rejasini
so‘radi. Joriy kod auditi faqat qabul emas, material xatolari, authoring,
qidiruv/davom ettirish va dizayn formalarida ham ish qolganini ko‘rsatdi.
Yangi olti kesim mavjud yagona rejaning §11 bo‘limiga qo‘shildi.

- Branch: `codex/backoffice-next-phase-plan`; reja commiti `66f1337`.
  [BACKOFFICE-02](frontend-v1/BACKOFFICE-REFORM-PLAN.md#backoffice-02).
- B2.1 material/context va bo‘sh exam tuzatishi; B2.2 assignment/oddiy quiz;
  B2.3 scoped search/recent; B2.4 learner result/delivery; B2.5 legacy design
  consumer; B2.6 sifat tekshiruvi. O‘nta aniq ssenariy va texnik tugash mezoni bor.
- Mustaqil source review asosida javobsiz quiz attempt, barcha assignment
  submission holatlari va davom etayotgan exam attempt himoyasi aniqlandi;
  bir javobli quiz service validatsiyasi model kafolatidan farqlandi.
- `git diff --check`: PASS. Python orqali 107 ichki fayl havolasi va
  BACKOFFICE-02 anchor tekshirildi: missing 0. Docs-only; runtime testlari
  qayta yugurilmadi. App kodi, baza, flag va tashqi xizmat o‘zgarmadi.
- Davomi: B2.1 implementatsiyasi. Owner qabuli kechiktirilgan, ishni boshlash
  sharti emas. Native qurilma/zoom/AT, production va katta exam/theme capability
  navbati alohida; oldingi DC6 avtomatik yopilmadi.

## 2026-10-12 [Codex]: Yangi backoffice asosiy lokal bazada yoqildi

Ownerning “davom et” topshirig‘i bilan tayyor boshqaruv synthetic bazadan
asosiy lokal `db.sqlite3`da foydalanish bosqichiga o‘tdi. Canonical backup va
alohida nusxada migration/rollback sinovidan keyin 12 mavjud migration
qo‘llandi, kurs/support/design/yagona menyuning to‘rtta flagi ON qilindi.

- Branch: `codex/backoffice-local-rollout`; hujjat commiti `51d038d`.
  [Rollout va qaytish dalili](frontend-v1/BACKOFFICE-LOCAL-ROLLOUT.md).
- Zaxira: `backups/backoffice-local-20261012-before.sqlite3`; nusxa va asosiy
  bazada integrity OK, foreign-key xatosi 0, pending migration 0.
  Mavjud 130 jadval / 358 qator eski qiymatlari saqlandi; boshqa flaglar o‘zgarmadi.
- Nusxa va asosiy bazada 21 authenticated route 200, 4 anonymous denial;
  read-probe session/last_login/lazy yozuvlari rollback qilindi. Flag o‘zgarishi
  canonical `set_flag` bilan atomik, asosiy bazada 4 audit yozuvi.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core.test_backoffice_acceptance core.test_backoffice_workspace
  core.test_student_support_views --verbosity 1`: **58/58 PASS**, 23.022s;
  system check 0. `git diff --check` PASS. Mahsulot kodi o‘zgarmadi.
- Lokal kirish: `http://127.0.0.1:8092/backoffice/`; brauzerda mavjud login
  sahifasi ochildi. Parol/ruxsat, nashr, to‘lov va kontent o‘zgartirilmadi.
- Qolgan: ownerning yordamsiz qabuli, haqiqiy telefon/native zoom/AT va
  alohida production rollout. Bu ish AWS/Telegram/Gemini xizmatiga ulanmagan;
  DC6 va avvalgi keng authoring/design consumer chegaralarini yopmaydi.

## 2026-10-11 [Codex]: Eski muharrirlarni soddalashtirish va matn reflow’i

Owner topshirig‘i bilan imtihon, blog/SIT, bosh sahifa/brend, kutubxona,
tarif/guruh va dars materiallari muharrirlari qulaylashtirildi. Asosiy maydonlar
oldinga, qo‘shimcha ma’lumotlar ochiladigan bo‘limlarga chiqarildi; xatoli
maydon yashirin qolmaydi. Texnik atamalar va mayda matn kamaytirildi.

- Branch: `codex/backoffice-editor-simplification`; implementatsiya `a8521cc`.
  [Dalil va chegaralar](frontend-v1/BACKOFFICE-EDITOR-SIMPLIFICATION.md).
- Landing mobil tanlagichi va hidden native invalid fokus, material unique ID,
  CKEditor dark matn kontrasti, 200% matnda topbar/control wrap tuzatildi.
  Writer, ruxsat, sabab/tasdiq, revision va SIT formset maydonlari saqlangan.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core library subscriptions blog sit --verbosity 1`: **1065 test / 1033 PASS /
  32 skip**, 138.167s. Dastlabki bitta eski title assertioni ataylab yangi nomga
  yangilanib, ayni to‘liq buyruq qayta o‘tdi. Check0, migration drift yo‘q.
- `node --test tests/frontend_v1/landing-editor.test.mjs
  tests/frontend_v1/backoffice-workspace.test.mjs tests/frontend_v1/library.test.mjs`:
  **20/20 PASS**. `git diff --check`: PASS. Mustaqil review topgan shrift
  ustuvorligi tuzatilib, computed input font 32px bilan tasdiqlandi.
- IAB synthetic: 320/1280px, 200% rendered text, root 32px, ochiq qo‘shimcha
  maydonlar, universitetning 7 formseti; exam/blog saqlash va readback PASS.
  Landing/catalog invalid focus PASS. Unified OFF va library V1 fallback ko‘rildi.
- `.tools/backoffice-editors/` — lokal rasmlar/log/QA fixture/oldingi DB nusxasi;
  Gitga kirmaydi. Owner DB/productionga tegilmagan; yangi model/migration/flag
  default/provider yo‘q. Native telefon/zoom, screen reader va ownerning
  yordamsiz usability qabuli hamda production rollout alohida qoladi.

## 2026-10-10 [Codex]: Backoffice oltinchi bosqich — yakuniy amaliy tekshiruv

Owner topshirig‘i bilan T1–T8 vazifalari synthetic brauzer muhitida tekshirildi.
To‘liq ism orqali qidirish, moduldan darsga qaytish, materialdan keyingi namuna,
nashrdan keyingi dizaynni saqlash, tasdiq oynasini bekor qilish va POST namunadan
Back/reload qilishdagi oltita uzilish tuzatildi.

- Branch: `codex/backoffice-usability-acceptance`; implementatsiya: `627382b`.
  [Bosqich 6 dalili](frontend-v1/BACKOFFICE-REFORM-STAGE-6.md), reja va README
  yangilandi. Canonical writer/ruxsat/CAS hamda explicit qoralama tiklash
  saqlangan. Yangi model, migration, provider yoki flag default o‘zgarishi yo‘q.
- `core/test_backoffice_acceptance.py`: owner/staff uchun 16 flag kombinatsiyasi,
  render qilingan havolalar, teacher scope/return va dars/dizayn OFF/ON pariteti.
  Parallel mustaqil source review bloklovchi topilma bermadi.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core frontend courses.test_authoring_service library cohorts subscriptions
  --verbosity 1`: **1291 test / 1252 PASS / 39 skip**, 144.691s. Keyingi history
  tuzatishidan so‘ng `manage.py test core.test_backoffice_workspace
  core.test_student_support_views core.test_backoffice_acceptance --verbosity 1`:
  **58/58 PASS**, 16.779s. `node --test tests/frontend_v1/*.test.mjs`:
  **146/146 PASS**. check0, migration drift yo‘q, diff-check PASS.
- IAB: synthetic modul/dars/material, to‘liq ismli o‘quvchi va access sababi,
  pending chek/rasm/ta’sir/qaytish, design save/publish/reload/rollback/rebase.
  8095dagi yakuniy POST preview → yangi matn → Ish stoli → Back → reload →
  tiklash → save PASS. 320px, dark/light va Enter/Escape fokus qaytishi
  tekshirildi; yakuniy 1280px namuna va console0 qayd etildi.
- Test yozuvlari faqat `.tools/backoffice-stage2/demo.sqlite3`da; oldingi holat
  `.tools/backoffice-stage6/demo-before-acceptance.sqlite3`ga nusxalangan.
  Owner DB/production tegilmagan. Chek qarori va real pul amali bajarilmadi.
- Insonning vaqtli/yordamsiz usabilitysi, native qurilma, production rollout
  hamda DESIGN-01 DC6 qabuli hali ochiq. PR/required CI integratsiyasi keyingi
  qadam; merge faqat uch check yashil, review resolve va CLEAN holatida.

---

## 2026-10-10 [Codex]: Backoffice beshinchi bosqich — qolgan ishlar uchun yagona menyu

Owner topshirig‘i bilan To‘lovlar, Sayt va dizayn, Sozlamalar markazlari,
alohida Guruhlar va Tariflar ro‘yxatlari qurildi. Legacy core/catalog/SIT/blog
formalarining yozuvchisi saqlanib, umumiy workspace qobig‘iga ulandi.
Texnik ma’lumotlar kerakli bo‘lim ichida, xatoli forma esa ochiq qoladi.

- Branch: `codex/backoffice-unified-navigation`; implementatsiya: `3caf874`.
  [Bosqich dalili](frontend-v1/BACKOFFICE-REFORM-STAGE-5.md),
  [action/writer xaritasi](frontend-v1/BACKOFFICE-REFORM-STAGE-5-MAP.md).
- `core/backoffice_navigation.py` route registry/context; besh yangi GET
  markaz private/no-store, canonical teacher cohort scope va 12 qatorli
  pagination. Staff receipt/own-blog imkoniyati saqlangan; owner sozlamalari
  ochilmagan. `backoffice_unified_navigation` default OFF, migration yo‘q.
- Eski base fallback sifatida aynan saqlangan. POST/formset/media/revision
  contractlar o‘zgarmaydi; catalog save tegishli ro‘yxatga qaytadi. Focused
  learner receipt/member return saqlanadi. V1 chuqur muharrirlar va teacher
  shelllariga aniq qaytish linki bor. AI settings audit qarzi ochiq.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core frontend subscriptions blog sit library cohorts --verbosity 1`:
  **1295 test / 1257 PASS / 38 skip**, 97.859s. check0, migration drift yo‘q.
  `node --test tests/frontend_v1/*.test.mjs`: **142/142 PASS**; JS syntax va
  staged diff check PASS. Dastlabki 1289 run’dagi yagona failure eski logo
  template pathiga tegishli; haqiqiy rendererlar va saqlangan logo render
  testi bilan yangilandi, keyingi app run yashil.
- IAB faqat synthetic DB8092: runtime value save/reopen/audit; yangi guruh
  create/save→Guruhlar; CKEditor blog draft save→ayni matn/qoralama PASS.
  320px/1440px, dark/light, Enter/Escape, legacy sahifalar va console0
  tekshirildi. Yopilgan guruhdagi 404 havolalar olib tashlandi; SIT ichki
  tablari telefonda o‘raladi. Brand mark canonical manbadan o‘qiladi.
- Owner DB/production/provider o‘zgarmadi. Human usability, native qurilma,
  yakuniy paritet/release va DESIGN-01 DC6 qabuli ochiq. Keyingi reja kesimi
  qabul va bosqichli port. PR/required CI integratsiyasi keyingi qadam;
  merge faqat uch check yashil, review resolve va CLEAN holatida.

---

## 2026-10-10 [Codex]: Backoffice to‘rtinchi bosqich — kodsiz dizayn ustaxonasi

Owner topshirig‘i bilan besh oddiy sozlama, jonli inert namuna, shaxsiy uslub,
haqiqiy qoralama, nashr tarixi va oldingi ko‘rinishga qaytish qurildi.
Rang/matn/shakl V1 va workspace consumerlariga, umumiy palitra legacy base’ga
ulanadi. Texnik qiymatlar kerak bo‘lganda ochiladi.

- Branch: `codex/backoffice-design-workspace`; implementatsiya: `0ea26d1`.
  [Bosqich 4 chegarasi va dalili](frontend-v1/BACKOFFICE-REFORM-STAGE-4.md).
- PR178 review: state/save/readback history eng so‘nggi20 snapshot bilan
  chegaralandi; eski nashrlar cursor orqali olinadi. UI faqat tarixni qo‘shadi,
  private qoralama yoki joriy nashrni almashtirmaydi. Yakuniy focused command
  **64 test / 62 PASS / 2 SQLite skip**, 2.375s; design Node **14/14 PASS**.
  Alohida8093 nusxada20→27 browser pagination PASS; vaqtinchalik server yopildi.
  Birinchi CI uchalasi yashil; yangi review commit CI’i alohida tekshiriladi.
- `core/design_service.py` yagona transactional writer; 87 typed maydon,
  active-owner refresh, CSRF, private draft/preset, immutable version va durable
  operation receipt. CAS, replay, no-op, reason/confirmation va atomic audit.
  `core0007` besh yangi jadval; brand/logo writeri o‘z joyida.
- `backoffice_design_workspace` default OFF: ustaxona va published theme
  projectionni o‘chiradi, tarix/qoralama o‘chmaydi. GET design row yaratmaydi,
  public CSS private metadata bermaydi, cache no-store va screen-only.
- Editor pending intentni POSTdan oldin saqlaydi; no-auto-retry readback.
  Eski receipt yangi server snapshotining tasdig‘i deb olinmaydi; rollback
  private draftni almashtirmaydi. Unresolved local recovery readbackda yo‘qolmaydi.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core frontend --verbosity 1`: **912 test / 881 PASS / 31 skip**, 69.199s.
  Yakuniy `venv/Scripts/python.exe manage.py test core.test_design_service
  core.test_design_views core.test_design_runtime --verbosity 1`: **59 test /
  57 PASS / 2 PostgreSQL-only skip**, 2.022s, check0. Shu ikki parallel race
  PostgreSQL CI’da tekshiriladi. check, migration drift va staged diff PASS.
- `node --test tests/frontend_v1/*.test.mjs`: **140/140 PASS**, shundan yangi
  design controller/model **12/12**. Dastlab HTTP fixture unique email xatosi
  tuzatildi. Reviewda topilgan surrogate/nested inputlar 400/no-write bilan
  yopildi; qabul qilib bo‘lmaydigan matn CSS’ga chiqmaydi.
- IAB synthetic DB: save/reload/publish/real workspace/rollback/rebase,
  ikki tab stale409 va tanlov retention, shaxsiy uslub, 17px custom qiymat
  + boshqa bo‘lim reseti PASS. Haqiqiy sahifa 36px title/18px text/17px button,
  light/dark palitra; 1440/320px overflow0, Enter/Escape, console0.
  Sonli maydon input hodisasi browser sinovida tuzatildi.
- Demo8092 SQLite backupdan keyin additive migrate qilindi; owner DB/production
  deploy/provider o‘zgarmadi. Print/vendor/Telegram/SIT mustaqil qobiq va to‘liq
  legacy geometry pariteti yo‘q. Owner usability va DESIGN-01 DC6 PENDING.
- Required CI, review va PR integration keyingi qadam; merge faqat uchala
  required check yashil, review resolve va main bilan CLEAN bo‘lganda.

---

## 2026-10-10 [Codex]: Backoffice uchinchi bosqich — o‘quvchi muammosi va qayta tekshirish

Owner topshirig‘i bilan o‘quvchi qidiruvi va yordam kartasi qurildi. Kurs/dars
tanlanganda kirishning haqiqiy sababi, vakolatli keyingi amal va ayni tanlovni
qayta tekshirish ko‘rsatiladi; tafsilotlar kerak bo‘lganda ochiladi.

- Branch: `codex/backoffice-student-support`; implementatsiya: `4d2456a`.
  [Bosqich 3 chegarasi va dalili](frontend-v1/BACKOFFICE-REFORM-STAGE-3.md).
- PR177 review tuzatishi `314c710`: primary receipt faqat diagnosed enrollmentdan,
  20 talik evidence limitdan mustaqil; receipt/member GET/POST/backlink selected
  lessonni course parenti bilan tekshiradi va saqlaydi. Boshqa guruhning yangi
  cheki yoki birinchi darsga jim qaytish yo‘q. Browser member → ayni lesson PASS.
  Yakuniy `venv/Scripts/python.exe manage.py test core.test_student_support_service
  core.test_student_support_views core.test_student_support_handoffs --verbosity 1`
  **64/64 PASS**, 5.001s, check0. 1077 app run’dagi yangi testning ikki subcase
  xatosi URL expectationda `lesson` kutilmagani edi; expectation to‘ldirilib,
  yakuniy suite o‘tdi. Birinchi CI uchalasi yashil; tuzatishdan keyingi CI alohida.
- `core/student_support_service.py` canonical active Enrollment va lesson access
  bundle’dan o‘qiydi; learner view/visit/XP writerini chaqirmaydi. Teacher scope,
  DB’dan actor refresh, boshqa kurs nomlari/PII, parent IDs va cache tekshirildi.
- `core/student_support_views.py`, ikkita template va alohida CSS: qidiruv,
  kurs/dars tanlovi, account/obuna/release/assignment sababini farqlash. Aniq
  release/receipt/review/member sahifasiga ulanish; yangi override yoki writer yo‘q.
- Receipt `?enrollment=E&receipt=R`, member `?enrollment=E` bilan focused bo‘ladi;
  POST boshqa obyektni qabul qilmaydi. Chek o‘chirilgach stable enrollmentga
  qaytiladi. Restore seat EXPIRED natijasini access-open deb ko‘rsatmaydi.
- `backoffice_student_support` default OFF; course workspace flagidan mustaqil.
  Eski umumiy qaror yuzalari va POSTlar saqlangan; brand link rollbackda 404 emas.
  Yangi sahifalar/focused handoff private,no-store; middleware CSRF403 mavjud.
- Env-file OFF, Gemini/Telegram bo‘sh: `venv/Scripts/python.exe manage.py test
  core cohorts subscriptions --verbosity 1` **1069 test / 1034 PASS / 35 skip**,
  83.429s, check0. Qo‘shimcha kurs/review/access focused command bosqich hujjatida:
  **196 test / 194 PASS / 2 SQLite skip**, 16.267s. Staged diff-check PASS.
  Dastlab ikki xato test modul nomi import error berdi; tuzatilgan command yashil.
- IAB synthetic DB: qidiruv → dars yopiq → aniq guruh/dars confirmation → real
  release POST → original karta recheck ochiq. Testlarda receipt verify va
  assignment approve’dan keyin ayni recheck ochiq, learner progress yozilmaydi.
  Desktop/320px/light/dark/Enter/Escape va qidiruvga qaytish PASS; overflow0,
  console error/warn0. Demo8092, `.tools`dagi rasm/DB commit qilinmagan.
- Account activation writer, explicit cohort-link/device diagnostikasi, ticket
  va impersonation yo‘q. Owner DB/8088 o‘zgarmadi; schema/provider/deploy yo‘q.
  Owner usability va DESIGN-01 DC6 qabuli PENDING. Keyingi kesim oddiy dizayn.
- Required CI va PR integration keyingi qadam; merge faqat uch required check
  yashil, review resolve va main bilan CLEAN bo‘lganda.

---

## 2026-10-10 [Codex]: Backoffice ikkinchi bosqich — haqiqiy kurs/dars ustaxonasi

Owner topshirig‘i bilan alohida Boshqaruv va kurs ichidagi modul/dars tayyorlash
oqimi qurildi. Nom, boy matn, video, material, namuna va saqlash bir kontekstda;
guruhga ochish mavjud tasdiqlash oqimiga aynan dars/guruh bilan ulanadi.

- Branch: `codex/backoffice-course-workspace`; implementatsiya: `d23f1f7`.
  [Bosqich 2 chegarasi va dalili](frontend-v1/BACKOFFICE-REFORM-STAGE-2.md).
- `courses/authoring_service.py`: course/module/lesson scope, validation, row lock,
  HMAC stale snapshot, no-op va atomic audit. `core/backoffice_workspace.py`
  HTTP adapter; library upload/attach va release policy qayta yozilmadi.
- Alohida olti bo‘limli shell, kurs qidirish/holat filtri, modul tartibi,
  boy matn muharriri, inline material, sanitizatsiyali yozmaydigan namuna.
  `backoffice_course_workspace` default OFF; eski GET kirish ON bo‘lganda yangi
  yuzaga o‘tadi, eski POST/deep link saqlangan. OFF in-flight POSTni ham yopadi.
- Brauzer matn qoralamasi session/actor/object bilan ajratilgan; tiklash explicit,
  server save nonce va yuborilgan matn mos kelgandagina tozalanadi. Storage xatosi,
  bound POST, yangi modulga saqlash, logout regressionlari tekshirildi.
- Env-file OFF, Gemini/Telegram bo‘sh: `manage.py check` check0;
  `venv/Scripts/python.exe manage.py test core.test_backoffice_workspace courses.test_authoring_service core.test_frontend_v1_editors core.test_backoffice_courses core.test_backoffice_lessons core.test_feature_flags library --verbosity 1`
  **185 test: 183 PASS / 2 SQLite skip**, 14.450s. Ikki row-lock testi PostgreSQL
  CI’da ishlaydi. `node --test tests/frontend_v1/backoffice-workspace.test.mjs`
  **6 PASS**; `node --check static/backoffice/workspace.js` va staged diff PASS.
- IAB haqiqiy Django/synthetic DB: kurs → modul → dars → preview → save → upload
  bajarildi; ketib qaytish/tiklash/save ishladi. Guruh confirmation GET to‘g‘ri,
  release tasdiqlanmadi. 320px uch panel overflow0; 1440/1680 desktop,
  light/dark va Enter/Escape menyu tekshirildi. Browser topgan Cohort template
  xatosi va keng ekranda preview CSS specificity tuzatildi.
- Migration/provider/production deploy yo‘q; owner DB va 8088 design prototipi
  o‘zgarmadi. Lesson private draft yo‘q; kursni katalogda yashirish mavjud learner
  kirishini bekor qilmaydi. UI shu chegarani tushuntiradi. HMAC durable receipt
  yoki tashqi writerning ABA o‘zgarishini qayd qiluvchi revision counter emas.
- Required CI/push/PR tekshiruvi keyingi integration qadamida; merge faqat uch
  required check yashil, review resolve va CLEAN bo‘lganda. Owner usability va
  DESIGN-01 DC6 PENDING; keyingi kesim o‘quvchi muammosi, so‘ng oddiy dizayn porti.

---

## 2026-10-10 [Codex]: Backoffice islohoti birinchi bosqich — vazifalar va action xaritasi

Owner birinchi bosqichni boshlashni topshirdi va uch asosiy ishning hozirgi
qiyinchiligini tasdiqladi. Matnli menyu sinoviga «o‘zing hal qil» deb javob berdi;
tuzilma qarori agentga topshirildi. So‘rovnoma to‘xtatilib, aniq vazifalar asosida
nomlar, mavjud/yangi imkoniyatlar va keyingi kurs kesimi belgilandi.

- Branch: `codex/backoffice-task-navigation-map`; dalil commit: `8a4a178`.
  [Birinchi bosqich xaritasi](frontend-v1/BACKOFFICE-REFORM-STAGE-1.md);
  asosiy reja va README shu holatga moslandi.
- Source tayanchi `d05813d`; named URL/method/action → yangi joy → permission →
  haqiqiy writer/read source. Course/lesson view+form, SIT LogEntry, blog/AI
  audit chegarasi, kill-switch AISettings writeri va lokal design session scope
  alohida saqlandi. Chat qidiruvi xabar matniga tegishi va «so‘nggi tashrif»ning
  yangi persistence scope bo‘lishi reviewda aniqlashtirildi.
- Ownerning sifat bazasi qayd etildi; vaqt/klik o‘lchovi yo‘q. T1–T8 nomma-nom
  tayyor, human usability/real UI qabuli ochiq. Menyu savollariga javob
  navigatsiya xatosi yoki 6/6 qabul natijasi deb hisoblanmadi.
- `venv/Scripts/python.exe .tools/backoffice-stage1/validate.py`: **51 local link,
  60 production route nomi, 8 task PASS**. `git diff --cached --check` PASS.
  Docs-only minimum: lokal Django/runtime suite qayta yugurtirilmadi.
- Chatdagi namuna: `node --check .tools/backoffice-stage1/concept.js` PASS;
  IAB desktopda uch bevosita kirish ishladi, olti bo‘lim 320px viewportda
  overflow0. Uzun menyu nomi ikki ustun bilan tuzatilib qayta ko‘rildi;
  captured console error/warn0. Bu runtime implementatsiya yoki owner qabuli emas.
- Source/prototip/DB/provider/deploy o‘zgarmadi. DESIGN-01 DC6 PENDING.
  Keyingi: alohida Boshqaruv shell va kurs → modul → dars → material oqimi.

---

## 2026-10-10 [Codex]: Backoffice — uch asosiy ishga tayangan islohot rejasi

Owner zich, bir xil va texnik sahifalar o‘rniga qulay boshqaruv rejasini so‘radi.
Ustuvorlikni owner belgiladi: kurs/dars tayyorlash, o‘quvchi muammosini hal qilish,
platforma dizaynini texnik bilimsiz moslash. Source auditi asosida olti bo‘lim,
uch turli ish maydoni, eski-yangi xarita va bosqichli qabul mezonlari yozildi.

- Branch: `codex/backoffice-usability-reform-plan`; dalil commit: `0570ae7`.
  [Yagona reja](frontend-v1/BACKOFFICE-REFORM-PLAN.md); frontend README orqali topiladi.
- Tracked source tayanchi `4325ca6`; Eleventh Trial lokal kuzatuvlari alohida.
  Custom modul/yangi dars authoring bo‘shlig‘i, birlashtirilgan learner read modeli
  va design real porti yangi ish sifatida ochiq. A2-D01 va canonical writerlar saqlangan.
- Test: `git diff --cached --check` PASS; rejaning **20 local havolasi** mavjud.
  Docs-only minimum bo‘yicha Django/runtime suite lokal qayta yugurtirilmadi.
  Read-only mustaqil reviewdagi baseline aniqligi tuzatildi: 30% tezlashish faqat
  avval ham yakunlanadigan bir xil vazifalarga; yangi authoring uchun mutlaq mezon.
- Chatdagi alohida namuna: `node --check .tools/backoffice-reform/concept.js` PASS;
  IAB orqali dars tanlash/preview, learner muammo tanlovi, rang/shakl/matn va
  oldin/keyin solishtirish ishladi. 320px viewportda olti bo‘lim overflow0;
  captured console error/warn0. Bu namuna real app yoki usability qabuli emas.
  Namuna repo tashqarisidagi task visualizations papkasida; runtime/prototip yozilmadi.
- Keyingi: owner bilan vazifa/topish sinovi, so‘ng kurs bilan ishlaydigan birinchi
  kesim. Implementatsiya boshlanmagan; DC6 owner/native qabuli PENDING, AWS o‘zgarmadi.

---

## 2026-10-10 [Codex]: DESIGN-01 DC6 — owner walkthrough va tekshirilgan tiklash

Owner oltinchi bosqichni boshlashni topshirdi. Eleventh Trial ustaxonasiga
8 qadamli yakuniy ko‘rib chiqish yo‘riqnomasi qo‘shildi. Agentning lokal
sinovi va checkpoint tayyor; owner/native qabul PENDING, DESIGN-01 to‘liq yopilmadi.

- Branch: `codex/design-owner-walkthrough`; dalil commit: `6c2e609`.
  [DC6 qabul qaydi va 26 source hash](frontend-v1/DESIGN-01-DC6-ACCEPTANCE.md).
  `http://127.0.0.1:8088/_preview/design/`da yo‘riqnoma owner uchun ochildi.
- F20 native details: 8 amal/kutilgan natija; yangi writer/endpoint/model yo‘q.
  26 design action / 22 state; 87 field / 118 value o‘zgarmadi.
  Shared CSS va real registry saqlandi. Source/arxiv ignored, force-add yo‘q.
- Env-file off, Gemini/Telegram keys bo‘sh; Trial ichida
  `../../venv/Scripts/python.exe manage.py check`: 0 issue;
  `../../venv/Scripts/python.exe manage.py test tests.test_design tests.test_design_consumers tests.test_design_release --verbosity 0`:
  **26 PASS**, 1.041s. `tests/design*.test.mjs` PowerShell array → `node --test`:
  **35 PASS**, 168.2463ms. DC5dagi 907/281 full suite tarixiy, qayta yugurtirilmadi.
- Alohida localhost8089 IAB: guide Enter/Space, Tab → preset; draft24px/reload;
  local v0 → publish v1 → rollback v2/draft retained; preset confirm;
  contrast8error/save disabled → correction68rules PASS.
  24 before/after pair = **48 frame**, 4 editor viewport, overflow0.
  Desktop/mobile ko‘rildi, viewport reset, sinov serveri to‘xtatildi.
  Userning8088 server sessiyasi va mavjud tablari saqlandi.
- DC6 captured console error/warn0; DC5dagi32 manbasiz MutationObserver
  xabari hal qilindi deyilmaydi. Native full-page zoom/AT/device sinovi yo‘q.
- Validator: 142 HTML / 228 input provenance, 26 current va 26 historical
  source hash, 132 link, 880 restored file PASS; diff-check PASS.
- `packet-90-20261010-105837.zip` — **880 fayl**;
  SHA256 **`BED668B61AE8FBBDC45656DA3513A4C3545098E9B318658FAB739B1FABDEDE5E`**.
  Har ZIP entry va extracted file bayti mos. Packet89 saqlandi.
  Dastlab chuqurroq restore papkasida repo-relative `core/settings.py`
  topilmadi; existing source/test o‘zgartirilmasdan mos ikki darajali
  `.tools/design-dc6-recovery`ga tiklandi: **26 PASS**, 1.092s, check0.
  Arxiv repo/venv talab qiladi; standalone/offsite backup emas.
  Remote CI ignored prototype implementationni bajarmaydi.
- Ownerning shu sessiyadagi javobi: “Hali ko‘rib chiqmadim”. Qabul PENDING.
- Keyingi: ownerning tanlangan variant va vizual/oqim qabuli; native/AT/
  print/Telegram. DC4/DC5 real port hamda oldingi UX/DATA/RULE/release OPEN.

---

## 2026-10-10 [Codex]: DESIGN-01 DC5 — mavjud sahifalarda lokal dizayn regressiyasi

Owner beshinchi bosqichni boshlashni topshirdi. Eleventh Trial ustaxonasiga
139 route va 3 diagnostic sahifaning inert nusxalari qo‘shildi: 137 tasi dizaynni
oladi, 5 tizim/xato sahifasi statik qoladi. Real renderer va native qabul ochiq.

- Branch: `codex/design-consumer-regression`; dalil commit: `1f54ba6`.
  [DC5 qamrovi va 26 source hash](frontend-v1/DESIGN-01-DC5-REGRESSION.md).
  Lokal URL: `http://127.0.0.1:8088/_preview/design/`.
- Allowlisted snapshot GET; script/form/navigation/external assetlar o‘chirilgan.
  142 HTML manifest va 228 renderer input provenance; alohida processda qayta
  build. Shared token/base/components/shell CSS va existing registry unchanged.
- Consumer adapter chat/nav/content/dialog rollarini ulaydi. Blank padding
  va width asl geometriyani saqlaydi; chat/mobile stress overflow tuzatildi.
  Print override screen-only CSSOM; OS print/native vendor qabuli ochiq.
- Trial ichida env-file off, Gemini/Telegram keys bo‘sh:
  `../../venv/Scripts/python.exe manage.py test --verbosity 0`:
  **907 PASS**, 368.243s; `manage.py check`: 0 issue. Focused 14 PASS, 4.410s.
  `tests/*.test.mjs` PowerShell array → `node --test`: **281 PASS**, 1156.8773ms.
  Studio `node --check` PASS. AI/network provider chaqirilmagan.
- IAB: 568 normal + 108 preset + 36 text/spacing stress = **712 frame**,
  4 editor width; root overflow 0. Mode/viewport va button radius mos;
  mustaqil card/dialog/auth field/chat bubble radiuslari tekshirildi.
  Desktop/mobile screenshotlar ko‘rildi. Native zoom/AT emas.
- Console: source URL/stack’siz bir xil MutationObserver xabari 32 marta.
  Preview source’da MutationObserver yo‘q; kelib chiqishi aniqlanmagan.
  Console xatolari nol deb hisoblanmaydi.
- Validator: 25 action / 20 state, 127 link, 26 live/archive source hash,
  142 snapshot va 228 input hash PASS; diff-check PASS.
- `packet-89-20261010-103457.zip` — **872 fayl**, har entry SHA256 tekshirildi;
  ZIP **`F4BC1258883A9577065D2FFCC7F7D2163C05C2CE51A9189827E9F23756B49939`**.
  Packet88 va uning 19 source hashi tekshirilib saqlandi. Source/arxiv ignored;
  force-add/upload yo‘q. Same-disk recovery, offsite emas; remote CI lokal
  ignored implementationni ishga tushirmaydi.
- Keyingi: DC6 owner walkthrough/native qabul; DC4/DC5 real port, oldingi
  UX/DATA/RULE/owner qabul va AWS bandlari ochiq.

---

## 2026-10-10 [Codex]: DESIGN-01 DC4 — lokal nashr, tarix va readback

Owner “davom et” topshirig‘i bilan Eleventh Trialga yagona lokal release
service qo‘shildi. Sabab/tasdiqli publish, private prepared draft, immutable
tarixdan rollback, revision/idempotency/epoch va reload readback qurildi.
Real authentication/DB/flag/cache/consumer enforcement alohida ochiq.

- Branch: `codex/design-publish-history`; dalil commit: `4f1110d`.
  [DC4 kontrakti va19source hash](frontend-v1/DESIGN-01-DC4-RELEASE.md).
  Lokal URL: `http://127.0.0.1:8088/_preview/design/`.
- Server/client validation policy bitta catalogda. Local owner fixture
  haqiqiy login emas; service boundary deny va HTTP CSRF testlari bor.
  Copy-on-write, no-op, stale, capacity, editor-private receipt; unknown
  reload oldidan persisted marker, GET-only recovery va no automatic retry.
  Process/session reset yoki identity eviction eski amalni expire qiladi.
- Trial ichida env-file off, Gemini/Telegram keys bo‘sh:
  `../../venv/Scripts/python.exe manage.py test --verbosity 0`:
  **902 PASS**,325.508s; `manage.py check`:0. Focused14PASS0.060s.
- `tests/*.test.mjs` PowerShell array → `node --test`: **281 PASS**,
  852.2959ms;9yangi pending/storage/readback testi. JS syntax PASS.
- IAB publish/no-op v1, lost response/reload v2, rollback v3,
  two-tab stale/v4/draft retained, load cancel/confirm va before-send PASS.
  Published56frame+4editor: actual width/mode/page matched, overflow0.
  Desktop/mobile ko‘rildi; DC4tab captured error/warn0. Native/AT emas.
- Validator87field/24action/18state,125link,19live/archive fingerprint
  va715file checkpoint PASS. Dastlab validator UTF-8 o‘qish tuzatildi;
  source/test xatosi emas. Diff-check PASS. Existing registry va shared CSS unchanged.
- `packet-88-20261010-094736.zip` —715fayl, har entry SHA256 tekshirildi;
  ZIP **`CA47D28BA0825E7034354C876A61E1A9F975E733F7EC2131AD6F4CA75AB3B0FA`**.
  Packet87 saqlandi/hash matched; uning12source hashi archive ichida tekshirildi.
  Source/arxiv ignored, force-add/upload yo‘q; same-disk recovery/offsite emas.
  Remote CI ignored prototype source’ni ishga tushirmaydi.
- Keyingi: DC5 mapped consumer regressiyasi, DC6/native/owner walkthrough;
  DC4 real port va oldingi UX/DATA/RULE/owner qabul, AWS ochiq.

---

## 2026-10-10 [Codex]: DESIGN-01 DC3 — lokal kontrast va typography validatsiyasi

Owner uchinchi bosqichni boshlashni topshirdi. Eleventh Trial ustaxonasiga
68qoida (ikkala palette, effective inheritance, shrift iyerarxiyasi/leading),
unsafe draft/preset/read guard va xatoli maydonga fokus qo‘shildi.
200% root text, uzun matn, spacing, generic fallback, reduced-motion sinovlari.

- Branch: `codex/design-validation-guards`; dalil commit: `af9b1c3`.
  [DC3 kontrakti, matritsa va12 source hash](frontend-v1/DESIGN-01-DC3-VALIDATION.md).
  Lokal URL: `http://127.0.0.1:8088/_preview/design/`.
- Matn override’lari rem; funksional input/secondary/choice border muted’dan;
  dekorativ border alohida. 768px/200% sidebar/badge/popover overflow tuzatildi.
  Shared73token/base/components/shell CSS va existing registry baytlari o‘zgarmadi.
- Trial ichida env-file off, Gemini/Telegram keys bo‘sh:
  `../../venv/Scripts/python.exe manage.py test --verbosity 0`: **888 PASS**,335.762s;
  `manage.py check`:0. Focused9PASS; dastlabki CSS !important xatosi selector
  specificity bilan tuzatilib full suite o‘tdi.
- `tests/*.test.mjs` PowerShell array → `node --test`: **272 PASS**,963.3623ms;
  yangi11 kontrast/save/inheritance/type/bounds testi, oldingi15 design testi PASS.
  Ikki module `node --check` PASS.
- IAB224frame (normal/stress/min/max ×7page×2mode×4width)+5font+4editor
  overflow0. Stressda uzun text/control/card/badge/dialog/popover overflow0,
  min touch44; actual spacing va keyboard focus o‘lchandi. Unsafe rang/light-dark
  gate, error-link fokus, correction/save tekshirildi. User tabi saqlandi.
- Browserda URL/stack’siz2 MutationObserver xabari; manba isbotlanmagan.
  Console0/native full-page zoom/OS media/AT/real device PASS deyilmaydi.
  DC4–DC6, oldingi UX/DATA/RULE/owner qabul, real service/port va AWS ochiq.
- Validator:87field,17action/11state,118link,12normalized current/archive SHA256
  va703file checkpoint PASS. DC1 inventory ham qayta PASS; diff-check PASS.
- `packet-87-20261010-091817.zip` —703fayl, har entry tekshirildi;
  SHA256 **`15D9D7EA66E6F75BEEACC5E930CC2B52C41FE34F7B9F7103378BEF8C40F69F1A`**.
  Packet86 saqlandi/hash matched; DC2 tarixiy hashlar archive ichida tekshirildi.
  Source/arxiv ignored/force-add/upload yo‘q; same-disk recovery, offsite emas.
  Remote CI ignored DC3 source’ni ishga tushirmaydi.

---

## 2026-10-10 [Codex]: DESIGN-01 DC2 — lokal forma, qoralama va preview

Owner ikkinchi bosqichni boshlashni topshirdi. Eleventh Trialda 20 guruh,
87 maydon ta'rifi/118 qiymat, alohida komponent rollari va color inheritance,
4 preset, private tab draft/named variant, oldin/keyin 7namuna qurildi.
Real design service/DB/publish/AWS yo'q; DC3–DC6 va oldingi qabul ochiq.

- Branch: `codex/design-draft-preview`; dalil commit: `6eb50dc`.
  [DC2 kontrakti, 87maydon va dalil](frontend-v1/DESIGN-01-DC2-PREVIEW.md).
  Lokal URL: `http://127.0.0.1:8088/_preview/design/`.
- Trial ichida env-file off, Gemini/Telegram keys bo'sh:
  `../../venv/Scripts/python.exe manage.py test tests --verbosity 0`:
  **888 PASS**,347.001s. Birinchi2CSS moslik xatosi tuzatildi;
  focused9PASS2.808s, keyin full suite qayta PASS. `manage.py check`:0.
- Barcha `tests/*.test.mjs` PowerShellda kengaytirilib `node --test`:
  **261 PASS**,1341.1079ms; yangi15 invariant/storage testi. Controller syntax PASS.
- IAB56frame (7page*2mode*4width)+4editor viewport; effective width/page/mode
  tekshirildi, root overflow0/duplicate0. Independent radius/font/mode,
  palette inheritance, save/reload, named variant, confirmation/cancel,
  restore/reset/delete, invalid correction/Enter va ikki-tab isolation tekshirildi.
- Desktop/mobile screenshotlar ko'rildi. IAB console'da source URL/stack'siz
  4MutationObserver xabari bor; kelib chiqishi aniqlanmagan, console0 deyilmaydi.
  Native/AT/real Mini host va barcha real route consumer qabuli ochiq.
- `.tools/design-dc2/validate.py`:87field/consumer,113link,11normalized SHA256
  va checkpoint PASS. DC1 inventari qayta PASS; diff/staged diff-check PASS.
- Checkpoint `packet-86-20261010-084702.zip`: **696fayl**, har entry SHA256
  tekshirildi; ZIP **`6CDC33773378F9E8AF7F802411F63FEA276D1805FDCFBB318F863CA321245A23`**.
  Packet85 retained/hash matched. Ignored source/arxiv force-add/upload qilinmadi;
  bir diskdagi recovery offsite backup emas. CI faqat tracked repo'ni tekshiradi.
- Existing registry0.84/139route/77page/213action o'zgarmadi; alohida DC2
  katalogi2URL pattern/2template/11action/9state. Shared tokenlar va real runtime
  o'zgarmadi. Keyingi bosqich: DC3 contrast/font/zoom va supported bounds qabuli.
- Review tuzatishi `886a983`: DC1 F20 talab qilgan planned namespace va
  permission kontrakti to'ldirildi (existing active-superuser owner gate,
  own draft/preset, read-only preview, CSRF va yagona publish writer).
  Bu design contract DC2da; real enforcement/testlar DC4da ochiq.
  DC1/DC2 validatorlar va diff-check qayta PASS. `6eb50dc` reachable parent
  ekani local Git va GitHub API bilan tasdiqlandi; ancestry review da'vosi noto'g'ri.

---

## 2026-10-10 [Codex]: multidict xavfsizlik yangilanishi — DESIGN-01 CI blokini tuzatish

PR #167 supply-chain tekshiruvi `multidict==6.7.1` uchun yangi
`CVE-2026-104874` sabab to'xtagan. `requirements.txt` pin'i `6.9.1`ga
yangilandi: upstream C extension set operatsiyalaridagi reference leak'ni
tuzatgan ([release](https://github.com/aio-libs/multidict/releases/tag/v6.9.1)).
Audit baseline va required CI gate'lari o'zgartirilmadi.

- Branch: `codex/multidict-security-update`; dalil commit: `d9ba790`.
- Local venv faqat shu paket bilan yangilandi; `venv/Scripts/python.exe -m pip check`: PASS.
- `.env.local` o'chirilgan (`AZURELMS_SKIP_ENV_FILE=1`), Gemini/Telegram keys
  bo'sh, `APP_ENV=local`, `LOCAL_USE_REMOTE_SERVICES=0` bilan:
  `venv/Scripts/python.exe manage.py check`: 0 issue;
  `venv/Scripts/python.exe manage.py test --noinput --verbosity 0`:
  2307 test, 146.310s, OK (58 skipped).
- `.tools/dependency-audit-20260925/Scripts/python.exe -m pip_audit -r requirements.txt --no-deps -f json --progress-spinner off -o .tools/design-dc1/dependency-audit-fixed.json`:
  107 dependency, 0 skipped, 0 advisory.
- `venv/Scripts/python.exe manage.py audit_dependencies --report .tools/design-dc1/dependency-audit-fixed.json`:
  PASS; `git diff --check`: PASS. Real provider chaqirilmadi.
- Keyingi qadam: security PR uchala CI tekshiruvidan o'tgach merge;
  keyin #167 branch'ini yangilash va uning CI tekshiruvlarini qayta o'tkazish.
- Integratsiya: security PR #168 uchala required CI yashil holatda merge
  qilindi (`074586c`). #167 branch main bilan yangilanayotganda faqat
  shu kundalikdagi parallel prepend conflict chiqdi; ikkala yozuv ham
  saqlanib, xavfsizlik yozuvi oldinga qo'yildi. DC1 inventar validatori
  va staged diff-check qayta o'tdi: PASS. Keyingi gate: #167 CI.
- #167 review tuzatishi `e29e2a6`: source fingerprintlar CRLF -> LF
  normalizatsiya bilan hisoblandi, CSS baytlari `ead7698` Git bloblariga
  tengligi tasdiqlandi. Inventar validatori (73 token/197 URL/3 hash/112
  link) va diff-check PASS. `3b1bab5` inventar commit'i tarixda reachable
  ekani local Git va GitHub API bilan tekshirildi; hash haqidagi review
  da'vosi noto'g'ri, dalil bilan javob beriladi.

---

## 2026-10-10 [Codex]: DESIGN-01 DC1 — sozlama, komponent va sahifa xaritasi

Owner DESIGN-01ning faqat birinchi bosqichini hozir boshlashni topshirdi.
73 V1 token, 20 sozlama guruhi, 22 komponent guruhi va 21 sahifa oilasi
xaritalandi; 120 real UI/alias va 77 yordamchi endpoint source bilan solishtirildi.
Legacy/Mini/SIT/print/vendor istisnolari hamda mustaqil radius/font rollari yozildi.

- Branch: `codex/design-settings-component-map`; inventar commit **`3b1bab5`**.
  [DC1 xarita](frontend-v1/DESIGN-01-DC1-MAP.md),
  [source dalili](frontend-v1/DESIGN-01-DC1-SOURCE-INVENTORY.md).
- `venv/Scripts/python.exe .tools/design-dc1/validate_inventory.py`: PASS —
  73 token identity/value, 120+77 URL, S20/C22/F21/X10/G6 IDlari,
  3 SHA256 va 112 relative link. Yordamchi script ignored lokal tooling.
  `git diff --check` va `git diff --cached --check`: PASS.
- URL resolver env-file off/keys empty va `dummy` DB backend bilan o‘qildi;
  request render, haqiqiy DB/provider/Telegram/AWS chaqiruvi bajarilmadi.
  Docs-only: app test/browser/native qabul qayta yugurilmadi.
- DC1 hujjat inventari tayyor. DC2–DC6, design runtime/schema/panel hali
  boshlanmadi; oldingi UX/DATA/RULE/native/owner qabul bandlari ochiq.
  Ignored prototip source/assets o‘zgarmadi yoki Gitga kiritilmadi.

---

## 2026-10-04 [Codex]: Packet85 — kirish formalarida aniq xato va fokus

Eleventh Trial4auth formada bitta inline xato, summary soni va birinchi
xatoga fokus. Native required/email va existing password equality birga;
server fixture rejection ham shu slotda.44px auth links, no redesign.
Real auth/runtime/DB/provider/AWS untouched. UX-04 PARTIAL.

- Branch `codex/prototype-auth-form-clarity`; dalil commit **`d38b5af`**.
  [Qamrov va dalil](frontend-v1/UX04-AUTH-CLARITY-PROTOTYPE.md).
- Isolated trial, env loading off/keys empty: `../../venv/Scripts/python.exe
  manage.py test tests --verbosity 0`: **881 PASS**,429.716s/check0/exit0.
  Focused auth/clarity/library40PASS2.389s; password/profile11PASS0.777s.
  All `.test.mjs` expanded into `node --test`: **246 PASS**,2395.6753ms.
  JS syntax/Django check/diff-check PASS.
- IAB localhost8088:56responsive+24state cases, effective width checked,
  overflow0/duplicate IDs0/links≥44px. Blank/mismatch/email/server error,
  correction/Enter/sample/register/reset/login, unknown reload→GET,
  offline rejection, Back secret clearing verified; console warn/error0.
  Mobile/desktop screenshots saved and inspected. Native/AT/owner OPEN.
- Checkpoint `packet-85-20261004-145029.zip`: **678files**, each entry
  SHA256 verified; ZIP **`B4FF6010F29689BB134047AFF6571CA49FF7FAE325BDBCE7AD27A4F6643EE2B0`**.
  Packet84 retained/hash verified. Ignored source/archive not uploaded;
  same-disk recovery is not offsite backup. Registry0.84/counts unchanged.
- OPEN: real V1 duplicate/errorlist/strength, actual footer/legal,
  AI onboarding availability/CTA, native keyboard. UX-01 unchanged.
  Remaining final UX/DATA/RULE/native/owner acceptance → DESIGN-01.

---

## 2026-10-04 [Codex]: Packet84 — checkout tartibi va avtomatik summa

Eleventh Trial renewal checkoutda hisob-kitob fayl va yuborishdan oldinga
ko‘chdi. Tarifda read-only quote avtomatik; promokod tahriri eski summani
bekor qiladi, Enter/button qayta tekshiradi. Kechikkan javob, duplicate,
unknown/reload/reconcile himoyasi saqlanadi. Real runtime/DB/AWS unchanged.

- Branch `codex/prototype-checkout-clarity`; dalil commit **`87b0904`**.
  [Qamrov/dalil](frontend-v1/UX03-CHECKOUT-CLARITY-PROTOTYPE.md).
- Isolated trial, `.env` va provider keysiz: `../../venv/Scripts/python.exe
  manage.py test tests --verbosity 0`: **878 PASS**,531.084s/check0.
  Focused checkout/payment/difference/journey40PASS,6.640s; barcha
  `.test.mjs` PowerShellda kengaytirilib `node --test`: **236 PASS**,
  final980.8188ms. JS syntax/Django check/diff-check PASS.
- IAB localhost8088:16responsive+18state case, effective width va overflow0;
  promo Enter/focus, sample/consent saqlanishi, slow rapid changes, reload,
  unknown→GET→pending→Back tekshirildi. Desktop/mobile screenshotlar bor.
  Registry restartdan keyin smoke ham o‘tdi. Native/AT/owner NOT TESTED.
- Verified local `packet-84-20261004-142331.zip`: **671 fayl**, har entry
  SHA256 checked; ZIP `8FD178DD9CD0E302442361C48C9499618F20647EB3774D6E196D547D8DC8C89C`.
  Packet83 saqlandi/hash mos. Ignored source/arxiv upload qilinmadi;
  bir diskdagi checkpoint offsite backup emas.
- UX-03 PARTIAL: real timed quote expiry/card/native bank-app return va
  yangi enrollment checkout qabuli ochiq. Registry0.84, yangi URL/action0;
  139named+2alias/77page/118source+2alias-source/1223state/213action+3handler.
  Qolgan UX/DATA/RULE/native/owner qabul → DESIGN-01 navbati saqlanadi.

---

## 2026-10-04 [Codex]: Packet83 — UX-02 o‘quvchi matnlari

Eleventh Trialdagi8o‘quvchi page va2shell footeridagi keraksiz texnik,
takroriy va eskirgan izohlar soddalashdi. Sinov/draft/xato/ruxsat hamda
fayl/parol ogohlantirishlari saqlandi; form/control atributlari Packet82
bilan bir xil. Real runtime/DB/AWS, CSS/JS/fixture/domain o‘zgarmadi.

- Branch `codex/prototype-learner-copy-polish`; evidence/tracker commit
  **`78bdb07`**. [Dalil](frontend-v1/UX02-LEARNER-COPY-PROTOTYPE.md).
- Isolated trial, env/provider-free: `../../venv/Scripts/python.exe manage.py
  test tests --verbosity 0` **875 PASS**,519.899s/check0. Focused
  `tests.test_learner_copy tests.test_support tests.test_profile_entry
  tests.test_billing tests.test_lesson_journey tests.test_auth`: **74 PASS**,
  6.129s. Barcha `.test.mjs`, `node --test`: **227 PASS**,1526.4985ms;
  `manage.py check`0 va `git diff --check` PASS.
- IAB localhost8088: **80responsive +48state case**, effective width
  tekshirildi, overflow0. Profil Enter save→hisob; tone select≠save,
  save→reload; notification read→lesson→Back. Console0, mobile/desktop
  screenshotlar saqlandi. Native keyboard/AT/owner qabul hali OPEN.
- Lokal ignored `packet-83-20261004-135738.zip`: **664 fayl**, har entry
  SHA256 verified. ZIP `86609F0CAC7B535547AD176204BD5F466500942DD13BDF4E365E68C4C7FCEB86`.
  Packet82 saqlandi/hash mos; source/arxiv upload qilinmadi. Offsite emas.
- UX-02 PARTIAL: boshqa yuzalar/dinamik copy/til va real V1/migratsiya
  yozuvlari ochiq. Shu oynadagi profil save ham avatar guardiga “boshqa
  oynada” matnini chiqarishi kuzatildi; keyingi copy-controller tekshiruvi.
  Final UX/DATA/RULE/native/owner qabul→DESIGN-01 navbati saqlanadi.

---

## 2026-10-04 [Codex]: Packet82 — PAR-05 bog‘langan o‘tishlar

Eleventh Trial rad etilgan chekni faol/history yozuvdan olib tashlaydi,
eski URL aniq Q19 404 beradi; unknown reconciliation/replay xavfsiz qoladi.
Ikki mavjud URL aliasi va kutubxona pickeridan filtrli qaytish moslandi.
Bu admitted lokal funksional paritet, real port yoki G3/native qabul emas.

- Branch `codex/prototype-final-journey-parity`; dalil/tracker commit
  **`29ef1f4`**. [Dalil](frontend-v1/PAR05-JOURNEY-PARITY-PROTOTYPE.md).
- Isolated trial, env/provider-free: `../../venv/Scripts/python.exe manage.py
  test tests --verbosity 0` **869 PASS**,432.246s/check0. Final focused
  `tests.test_journey_parity tests.test_payments tests.test_payment_difference
  tests.test_system_pages tests.test_library tests.test_library_resources`
  **58 PASS**,11.279s. Barcha `.test.mjs` PowerShellda kengaytirilib
  `node --test`: **227 PASS**; JS syntax/diff-check PASS.
- IAB8087/localhost8088: rejected/unknown/reload/explicit reconcile/new receipt,
  latest-success/AI alias, picker3/81 filtered return va attach→learner→detach.
  Desktop screenshots saqlandi. Compact viewport requested/effective mismatch
  sabab yangi responsive matrix **NOT VERIFIED**; native/AT/owner OPEN.
  Bir hostname/turli port preview cookie to‘qnashuvi stale guard bilan rad
  etildi; browser testi localhostga ajratilib qayta o‘tdi. Durable data emas.
- Ignored prototype source/assets/tests Gitga kiritilmadi. Verified
  `packet-82-20261004-133144.zip`: **659 fayl**, har entry SHA256 tekshirildi;
  ZIP `FB8C509B89C370766865187B28BDB2C4FECE3748552905C7ED2E52242DA6D5DD`.
  Packet81 saqlandi/hash qayta tekshirildi; bu offsite backup emas.
- 139named UI +2alias/77page/118renderer-source +2alias-source,
  1223state/213action +3handler. PAR-01..05 local implementation yopildi;
  final UX/DATA/RULE/native/owner qabul → DESIGN-01 qoladi. Canonical
  runtime/DB/AWS o‘zgarmadi, port/deploy avtomatik boshlanmaydi.

---

## 2026-10-04 [Codex]: Packet81 — PAR-03 public blog va SIT yo‘llari

Eleventh Trial public blogga izoh, bir darajali javob, like/clap va
draft/stale/unknown receipt oqimi qo‘shildi. SIT yordam/advisor mavjud
tutor/AI chatiga boradi; ariza backend yoki avtomatik xabar yaratilmaydi.
Bu admitted lokal paritet; real canonical adapter/DB/AWS o‘zgarmadi.

- Branch `codex/prototype-public-interaction-parity`; evidence/tracker
  commit **`7d17382`**. [Dalil](frontend-v1/PAR03-PUBLIC-INTERACTIONS-PROTOTYPE.md).
- Isolated trial, env/provider-free: `../../venv/Scripts/python.exe manage.py
  test tests --verbosity 0` **858 PASS**,767.520s/check0. Oxirgi error/comment text-wrapdan
  keyin `tests.test_blog_public tests.test_public_content tests.test_blog_studio
  tests.test_sit_studio` **73 PASS**,39.760s. Barcha `node --test tests/*.test.mjs`
  PowerShellda kengaytirildi: **223 PASS**; JS syntax/diff-check PASS.
- IAB8086 corejourney/reload/unknown/two-tab stale/guest/Back/keyboard-focus;
  **48 DOM responsive**,overflow0/newcontrols≥44px. Screenshot API unavailable,
  pixel review NOT VERIFIED; full9-state browser loop tugamadi, PASSga kirmaydi.
  Native phone/AT/Firefox/WebKit/JS-off browser va UX-01 alohida OPEN.
- Source/assets/tests ignored playground’da. Verified
  `packet-81-20261004-123924.zip`:**652fayl**,har entry SHA256 verified;
  ZIP `8233465C786F06E17BD691A6CA920799D69BBAECDED7448458ECA9DC5201F949`.
  12:34 old checkpoint ham saqlandi; yakuniy text-wrap12:39 nusxada.
  Packet80 arxiv saqlandi/hash qayta tekshirildi; offsite backup emas.
- 139route/77page/118source/1223state/**213action** +3handler. Qolgan
  local-parity **PAR-05** → UX/DATA/RULE/native/owner final qabul → DESIGN-01.
  Legacy real blog idempotency/revision adapteri portda alohida kerak.

---

## 2026-10-03 [Codex]: Packet80 — PAR-01 kursning 14 maydoni

Eleventh Trial kurs create/edit prototipi real `CourseBackofficeForm`ning
14 maydoniga moslandi. Narx/muqova/sertifikat/faollik sozlamalari explicit
diff va tasdiq bilan saqlanadi; list/overview/editor faolligi bir manbadan.
Reload’dan keyin qoralama baseline revision saqlanib, peer tahrirni jimgina
bosib ketmaydi. Bu lokal form pariteti; haqiqiy domain/AWS yozuvi emas.

- Branch: `codex/prototype-course-field-parity`; dalil/tracker commit **`2622587`**.
  [Dalil va cheklovlar](frontend-v1/PAR01-COURSE-FIELDS-PROTOTYPE.md).
- Test: isolated `../../venv/Scripts/python.exe manage.py test tests --verbosity 0`
  yakuniy **841 PASS /333.051s**; focused55, barcha Node219, `manage.py check`0.
  Eski copy assertion admissionga moslandi; scope/no-write tekshiruvlari saqlandi.
  IAB56responsive+36state PASS; create/edit, stale-reload, unknown GET receipt,
  844×390 dialog/keyboard/fokus. Native phone/AT/Firefox/WebKit NOT TESTED.
- Source/assets/testlar ignored playground’da qoldi, Gitga faqat docs kiradi.
  Verified `packet-80-20261003-012905.zip`:642 fayl, har entry SHA256 tekshirildi;
  zip `613F8CE53E9DF7E2740E66F9240592E7D2076124726E14AFEB2F61F6CD07544F`.
  Old Packet79 saqlandi va hash qayta tekshirildi; bu alohida offsite backup emas.
- 139route/77page/118source/1223state/208action saqlanadi. Qolgan local parity:
  PAR-03/05; UX/DATA/RULE/native/owner qabul → DESIGN-01. Real backend/AWS unchanged.

---

## 2026-10-03 [Codex]: xavfsizlik pinlari va soatdan mustaqil vazifa versiyasi

Owner tasdiqlagan ikki blocker yopildi: `urllib3` 2.8.0 va `pypdf` 6.19.0;
vazifa tekshiruvida timestamp o‘rniga alohida monoton `review_revision`.
Bu mavjud stale-write kafolatining tuzatishi, yangi baholash/XP qoidasi emas.
Oldingi full run’dagi 1 failure frozen-clock regressiya bilan qoplandi.

- Branch `codex/urllib3-security-update`; pinlar **`00abec6`**, review fix
  **`e4a819c`**. Canonical model save row lock ostida versiyani oshiradi;
  uch admin bulk amali DB `F()+1` ishlatadi. Teacher service row lock ichida
  tokenni tekshiradi; GET, POST/reconcile va bir martalik receipt bir tokenni
  ishlatadi. Eski timestamp forma yozuvsiz409 oladi va qayta tasdiq talab qiladi.
- Manbalar: [urllib3 2.8.0](https://github.com/urllib3/urllib3/releases/tag/2.8.0),
  [pypdf 6.19.0](https://github.com/py-pdf/pypdf/releases/tag/6.19.0).
  Audit oldin urllib3’da3, keyingi fresh audit pypdf’da8 advisory ko‘rsatdi.
  Final `pip_audit -r requirements.txt --no-deps -f json` +
  `manage.py audit_dependencies --report .tools/dependency-audit-20260925/report-20261003-fixed.json`:
  **107 dependency / 0 skipped / 0 advisory**. Reyestr va CI gate o‘zgarmadi.
- `.env` o‘qilmasdan, Gemini/Telegram kalitlari bo‘sh holda:
  `venv/Scripts/python.exe manage.py test core.test_frontend_v1_review ai.documents.tests core.test_supply_chain_gate --noinput --verbosity 1`
  **71 test OK (skipped=1)**; `manage.py test --noinput --verbosity 0`
  **2307 test OK (skipped=58), 141.717s**. Frozen admin bulk/individual,
  review/resubmit, partial/stale instance save, old token va no-op save tekshirildi.
  `pip check`, requirements dry-run, Django check va migration drift PASS.
- `courses.0025` faqat `PositiveBigIntegerField(default=0)` qo‘shadi;
  javob/baho o‘chmaydi. Release’da avval migration, so‘ng barcha writerlarni
  yangilash kerak; eski worker bilan mixed-version yozuvga kafolat yo‘q.
  Rollback app versiyasi bilan, yangi ustunni o‘chirmasdan; xavfli eski
  dependency pinlariga avtomatik downgrade qilinmaydi. Xom bulk yozuvlar
  model `save()`ni chetlasa, revisionni ham oshirishi shart.
- Local user DB/AWS, haqiqiy AI/Telegram va ignored prototip o‘zgarmadi.
  Keyingi gate: own PR required CI/review, so‘ng blocked docs PR159ni yangilash.
  Prototip final qabul/PAR-01/03/05 va DESIGN-01 navbati saqlanadi.
- Integratsiya: PR160 uch required CI PASS, review thread0; merge **`6cf67f6`**.
  PR159ni shu main bilan yangilashda faqat marinebook prepend konflikti bo‘ldi:
  ikki Codex yozuvi to‘liq saqlanib sana tartibiga keltirildi; runtime konflikti0.

## 2026-10-01 [Codex]: Packet79 — ixcham AI xabar amallari

28-sentyabrda boshlangan PAR-02 lokal paketi limit uzilishidan keyin
yakunlandi. Ism/matn/44px menyu, exact copy va mavjud feedback native
dialogda; unknown/reload/GET reconcile va dinamik modal fokusi tekshirildi.
Human chatlar hamda canonical runtime/DB/provider/AWS o‘zgarmadi.

- Branch `codex/prototype-ai-compact-actions`; evidence commit **`3dd325b`**.
  [Dalil](frontend-v1/PAR02-AI-COMPACT-PROTOTYPE.md),
  [bajarilgan band](frontend-v1/FINAL-ACCEPTANCE-ISSUES.md).
- Trial cwd, `.env`siz/provider-free: `../../venv/Scripts/python.exe
  manage.py test tests --verbosity 1` **834 PASS**,330.981s. Interrupted
  old run PASS emas; yangisi to‘liq yugurdi. `manage.py check`:0.
  `node --test` trialning barcha `.test.mjs`:**214 PASS**; JS syntax PASS.
- IAB8084: copy→paste exact text; right-click/keyboard/menu, save/reload,
  unknown GET, Tab/Escape/focus, dynamic row/room72/draft; human modal
  regressiyasi.48 responsive case overflow0/message controls≥44px.
- Registry139/77/118,1223states/**208actions**,3 diagnostic handler.
  Checkpoint `playground/Eleventh Trial/checkpoints/packet-79-20261001-022839.zip`,
  **632 fayl**,har-entry SHA256 verified;
  `65532DF709934886D23B863B373730D38983819CCE95ECB5451D9278AB43FB20`.
  Old Packet78 saqlandi; ignored trial/arxiv upload qilinmadi.
- Davomi: PAR-01/03/05, UX/DATA/RULE/native/owner qabul → DESIGN-01.
  Native long-press/AT/iPhone Chrome keyboard UX-01 NOT TESTED/OPEN.
  Tracked PR docs-only; required CI/manual merge alohida gate.

## 2026-09-28 [Codex]: Packet78 — imtihonni qayta tekshirish pariteti

Final qabuldagi PAR-04 lokal yopildi: reviewed urinishda yangi private
qoralama saqlanadi, learner eski approved natijani explicit republishgacha
ko‘radi. Review/attempt revision, stale modal consent, reload/rebase va
unknown GET reconcile tekshirildi. Real runtime/DB/AWS o‘zgarmadi.

- Branch `codex/prototype-exam-review-parity`; evidence commit **`d56eeed`**.
  [Dalil](frontend-v1/PAR04-EXAM-REREVIEW-PROTOTYPE.md),
  [final ro‘yxat](frontend-v1/FINAL-ACCEPTANCE-ISSUES.md).
- Trial cwd, provider-free: `../../venv/Scripts/python.exe manage.py test
  tests --verbosity 1` **832 PASS (317.259s)**; final
  `tests.test_exam_review tests.test_exams` **53 PASS (5.579s)**; check0.
  `node --test` trialning barcha `.test.mjs` fayllari: **203 PASS**.
- IAB8083:17.25→private19.50→explicit republish, ikki tab stale/reload,
  eskirgan tasdiq, unknown save/publish;48 responsive check overflow0,
  tekshirilgan controls≥44px. Native/AT/no-JS acceptance emas.
- Registry139/77/118,1223states/206actions +3handler o‘zgarmadi.
  Lokal `playground/Eleventh Trial/checkpoints/packet-78-20260928-055741.zip`,
  **623fayl**, har-entry SHA256 verified;
  `12FE314FAB697967466EE2618A31A7B7B9E4860EC379E815703B696AD270ACC0`.
  Old Packet77 saqlandi; ignored trial/arxiv push qilinmadi.
- Davomi:11-qadam final qabul/tuzatish ishda;PAR-01/02/03/05 va
  UX/DATA/RULE/native/owner ochiq.12-DESIGN-01 navbatda. UX-01 iPhone Chrome
  keyboard tuzatilgani da’vo qilinmaydi. PR/required CI integratsiya gate’i.

## 2026-09-28 [Codex]: Q08 U42 — sana bo‘yicha davomat va paritet auditi

Packet77 alohida `/users/attendance/manage/` prototipini qurdi: guruh/dars/
sana, native saqlash/tasdiq/natija va teacher latest/learner own history uchun
bitta sintetik ledger. Eski trackerning har oilasi dalil/missing state/
capability yoki acceptance OPENga ajratildi. Owner D33 bilan iPhone Chrome
keyboard xatosi final tuzatishga qoldi; canonical runtime/DB/AWS o‘zgarmadi.

- Branch `codex/q08-dated-attendance`; evidence commit **`629c672`**.
  [Q08 dalili](frontend-v1/Q08-DATED-ATTENDANCE-PROTOTYPE.md),
  [yakuniy nuqsonlar](frontend-v1/FINAL-ACCEPTANCE-ISSUES.md).
- Trial cwd `playground/Eleventh Trial`, provider-free:
  `python manage.py test tests --verbosity 1` **823 PASS**,488.684s/check0.
  `node --test tests/*.test.mjs` **197 PASS**; dated/teacher attendance va
  registry/nav final focused **52 PASS**,12.550s. JS syntax/diff-check PASS.
- 32 responsive checks: normal6/long22,320–1280px,light/dark;overflow0,
  main form controls≥44px. Keyboard save/result, draft/reload/date isolation,
  unknown→GET verified. Native touch/AT/Chrome virtual keyboard NOT TESTED.
-139 routes/77 templates/118 source names/1223 states/206 actions +3 handlers.
  Initial45 inventoryda yangi UI0; **2 qadam** — final qabul/tuzatish→DESIGN-01.
  Q20/Q21 yoki G2/G3 PASS emas; PAR-01–05 va capability qarzlari ochiq.
- Lokal checkpoint `packet-77-20260928-051620.zip`,620 entry SHA256 verified:
  `F6EF0CBA50CBF1BCCB142A71B6AF741186C81EEAB9E6DC2A1C46898040BA08DD`.
  Ignored source Gitga kiritilmadi, eski nusxalar saqlandi. Tracked PR docs-only;
  required CI/merge quyidagi workflow gate bo‘yicha alohida tekshiriladi.

## 2026-09-28 [Codex]: D32 — keng kodsiz dizayn boshqaruvi reja oxirida

Owner rang, button/karta shakli va fontlarni admin panelda kodsiz keng
boshqarishni reja oxiriga qo‘shishni so‘radi; hozir mavjud navbat saqlanadi.
DESIGN-01 uchun typography/komponent rollari, preset/draft/preview,
validation, publish/history/rollback va ko‘p surface acceptance yozildi.
Bu rejalashtirish; yangi customization yoki production implementatsiyasi emas.

- Branch `codex/q08-attendance-parity`; plan commit **`1a8962d`**.
  [Qamrov](frontend-v1/DESIGN-CUSTOMIZATION-PLAN.md),
  [12-qadamli tracker](frontend-v1/PROTOTYPE-COMPLETION-PLAN.md).
- Tekshiruv: `git diff --check` PASS; docs-only, yangi runtime testi talab qilinmadi.
- Joriy navbat: Q08 legacy/paritet→joriy qabul→DESIGN-01,3 ochiq qadam.
  Boshlang‘ich inventarda U42(1 UI) qoladi; yangi capability45 bandga qo‘shilmadi.
- Q08 preflight source: AttendanceManageView alohida cohort_id/lesson_id/date
  bilan ishlaydi; mavjud teacher sahifasiga jim redirect qilinmaydi.
  Canonical date-based upsert va teacher latest projection manbalari o‘qildi;
  Q08 UI hali qurilmadi. Keyingi implementation shu oqimdan davom etadi.
- Ignored DECISIONS/REMAINING-PLAN/README D32 bilan sinxronlandi.
  Prototype UI, canonical runtime, DB, AWS, font fayllari o‘zgarmadi.

## 2026-09-28 [Codex]: Q19 tizim holatlari — 5 lokal sahifa

Packet76 maintenance/offline va403/404/500 holatlarini mavjud dizayn
asosida qurdi. Safe GET recovery oldingi POSTni takrorlamaydi; minimal500
app contextga bog‘lanmaydi. Canonical runtime, DB va AWS o‘zgarmadi;
real offline/PWA/native/owner qabul va port alohida OPEN.

- Branch `codex/q19-system-prototype`; evidence commit **`2b21f4e`**.
  [Dalil va chegaralar](frontend-v1/Q19-SYSTEM-PROTOTYPE.md).
- Provider-free trial `manage.py check`:0 issue;
  `manage.py test tests --verbosity 0`:**800 PASS**,339.267s.
  Final `manage.py test tests.test_system_pages --verbosity 0`:12 PASS;
  `node --test tests/*.test.mjs`:**195 PASS**.
- IAB60 responsive checks:overflow0,controls≥44px. Header/galereya touch
  sizing fixed; offline→lesson→Back,403→login,404→catalog, keyboard skip verified.
- Registry138 named URL/76 template/117 source,1214 state/202 action;
  alohida3 handler diagnostic. Ignored prototype Gitga kiritilmadi.
  Checkpoint **610 fayl**,har entry SHA256 verified:
  `packet-76-20260928-035343.zip`,
  SHA256 `9A6A42E7A0868301BE4B35DD38F2DFD7DDABA06D8F4C5BF39D91F62E7F5F19F9`.
- Q19 lokal implementation bajarildi. **1 yangi UI(U42)/2 qadam**:
  Q08 legacy/paritet→umumiy qabul. Q03 advanced/U17 A2-D01/broadQ14,
  real Telegram/native/G2/G3 va yangi paketlarning real porti ochiq.

## 2026-09-28 [Codex]: Q18 Mini App — 5 lokal UI va web handoff

Packet75 entry/home/kurslar/AI/profilni bitta Mini shell va mavjud shared
projectionlar bilan qurdi. Synthetic auth, aniq natija, webga o‘tib qaytish,
mobil/desktop va xato holatlari tekshirildi. Real Telegram, DB, provider,
runtime va AWS o‘zgarmadi; native/owner qabul hamda port alohida OPEN.

- Branch `codex/q18-miniapp-prototype`; evidence commit **`b8c3264`**.
  [Dalil va chegaralar](frontend-v1/Q18-MINIAPP-PROTOTYPE.md).
- Provider-free trial `manage.py check`:0 issue;
  `manage.py test tests --verbosity 0`:**788 PASS**,338.319s.
  Final20 focused PASS; `node --test tests/*.test.mjs`:**195 PASS**.
- IAB120 responsive checks overflow0;44px tab targets. Entry error/recovery,
  Mini→lesson→return, AI room→Back, unknown GET reconcile, focus/short-screen.
- Registry136 URL/74 template/115 source,1212 state/201 action. Ignored
  prototype Gitga kiritilmadi. Lokal checkpoint **591 fayl**:
  `packet-75-20260928-032108.zip`, har entry hash mos;
  SHA256 `011ABDCEF0BA19C9E511C1F02F11150C963C274DB372FA4B6B778D5C4B9F615F`.
- Q18 lokal implementation bajarildi; **6 yangi band/3 qadam**:
  Q19 → Q08 legacy/paritet → umumiy qabul. Real Telegram SDK/HMAC/Back,
  native keyboard/safe-area, U17/A2-D01/broadQ14/Q03advanced ochiq.

## 2026-09-28 [Codex]: Q17b SIT studiyasi — 10 lokal UI

Packet74 universitet/e’lon/qo‘llanma studiyasini43 source field va7 ichki
formset bilan qurdi. Native preview/save/receipt, public stored-content va
rich guide image pariteti tekshirildi; real runtime, DB va AWS o‘zgarmadi.
Q17b lokal implementation yopildi, real port va owner/native qabul alohida.

- Branch `codex/q17b-sit-studio-prototype`; evidence commit **`a5c2689`**.
  [Dalil va chegaralar](frontend-v1/Q17B-SIT-STUDIO-PROTOTYPE.md).
- Provider-free trial `manage.py test tests --verbosity 1`: **770 PASS**;
  run27→28-sentyabr, logdagi71220.051s wall-clock odatiy duration emas.
  Old full768304.331s. `node --test tests/*.test.mjs`: **191 PASS**,
  `manage.py check`:0, `node --check prototype/static/js/sit-studio.js`:PASS.
- IAB120 responsive case/6width/light-dark overflow0. Native university
  child preview/save/public, guide file chooser/rich save/public, new
  announcement draft reload/unchecked consent/save/public, filtered
  no-op receipt/Back verified. Final console0, viewport reset.
- Browser topgan GET child binding xatosi tuzatildi/regression qo‘shildi;
  blank extra row, malformed return, receipt return, unknown0 ham yopildi.
  Real owner RBAC/durable revision/media va external CTA acceptance ochiq.
- Checkpoint `packet-74-20260928-024509.zip`:569 entry SHA256 verified;
  ZIP `FA41C78FF7C1CD1240DA85A97212BEB497137FFF8E0BECCEF6AC1A9895ABEAF7`.
  Packet73/old checkpoints saqlandi; ignored trial upload/force-add yo‘q.
- Registry131/69/110,1167state,198action. Qoldiq11band/4qadam:
  Q18 Mini5, Q19 system5, Q08legacy1, finalacceptance. KeyingiQ18.
  U17/A2-D01, broadQ14/Q03advanced, native/owner/G2/G3 va real port OPEN.
  AWS oxirgi verified8bb6b95/19flags; bu turn ulanilmadi/o‘zgarmadi.

## 2026-09-27 [Codex]: Q17a boy matn va inline media lokal pariteti

Paket73 PR151da ochiq qolgan gapni bajardi: mavjud CKEditor toolbar,
memory-only image upload va yagona safe renderer bilan draft→preview→
save→public format/rasm/jadval/izoh saqlanadi. Yangi runtime/DB/AWS yo‘q.
Q17a implementation lokal yakunlandi; native/owner/real port alohida ochiq.

- Branch `codex/q17a-rich-content-parity`; evidence commit **`a76f2c5`**.
  [Paket73 dalili](frontend-v1/Q17A-RICH-CONTENT-PARITY.md).
- Provider-free trial `manage.py test tests --verbosity 1`:752 PASS
  (272.372s);44 final focused (7.352s); `node --test tests/*.test.mjs`:
  190 PASS; `manage.py check`:0, JS syntax va diff-check PASS.
- IAB30 responsive new/edit/public ×5 widths ×light/dark overflow0,
  toolbar44px; actual image chooser/alt/caption/alignment, table/undo,
  rich paste, draft reload/unchecked consent, native save/public PASS.
  Mobile Insert native AX click/Enter bilan tasdiqlandi; ba’zi locator
  click misslari success deb sanalmadi. Console0, viewport reset.
- Dark text/list, wrapped toolbar, nonsticky caret visibility va compact
  vendor popup bounds tuzatildi; project !important/global theme yo‘q.
  First full54 asset subcase fail: faqat2 editor/3 local installed vendor
  filenames uchun typed asset gate qo‘shildi; final full PASS.
- Checkpoint `packet-73-20260927-060856.zip`,551 entry SHA256 verified;
  ZIP `075F306F6C091095A9A468B9FA7E7F0D40FF13A4DF9DB437E65C16E305ABA737`.
  Vendor venv assets ZIPga kirmaydi: dependency/hash talabi dalilda.
  Packet72 saqlandi; ignored source/screenshots force-add/push qilinmadi.
- PR152 review: fixture universe browserga alohida, foreign article ham
  media ham404; shu universe signed-out public article/media ikkisi200.
  Paired assertionlar qo‘shildi: final focused44 PASS (7.921s), runtime
  unchanged. Final checkpoint `packet-73-20260927-061508.zip`,551 fayl,
  SHA256 `DDD5CCAB2CAF13FDB962FD77BA518F55E70190914A981189208997BEFE892F14`.
  Old060856 saqlanadi; cross-browser real publication portda ochiq.
- 121 route/67 template/100 source/1077 state/193 action. Qoldiq21 yangi
  band/5 qadam, keyingiQ17b SIT10. U17/A2-D01, kengQ14, Q03 advanced,
  native/owner/G2/G3 va real blog RBAC/storage/sanitizer porti ochiq.
  Required CI/review/merge alohida tekshiriladi; AWS8bb6b95 unchanged.

## 2026-09-27 [Codex]: Q17a blog studiyasi — uchta lokal UI

D31 continuation, Paket72: studiya list/new/edit,13 source field;
draft preview→native save/publish→exact receipt→shu storedan public maqola.
Muqova normalizeri va shared shell qayta ishlatildi. Production runtime,
DB/AWS o‘zgarmadi; source va rasmlar ignored lokal scope’da qoldi.

- Branch `codex/q17a-blog-prototype`; dalil commit **`66bb279`**.
  [Q17a dalili](frontend-v1/Q17A-BLOG-STUDIO-PROTOTYPE.md).
- Trial cwd provider-free `manage.py check`:0;
  `manage.py test tests --verbosity 1`: **735 PASS (271.959s)**;
  `node --test` barcha trial testlari: **186 PASS**, JS syntax PASS.
- IAB50 responsive +54 state case: overflow0, visible controls≥44px,
  blocked save disabled; native draft/consent422/save/publish/public,
  actual cover chooser→blob→normalized image, unknown→exact resultGET.
  Mobile menu Escape/focus va final console error/warn0; viewport reset.
- First full734 teacher query regressionini topdi; allowlist tuzatildi,
  learner rejection saqlandi, navigation invariant yumshatilmadi.
  Final full735 yuqoridagi tuzatish va final return/order guardlardan keyin.
- Final checkpoint `packet-72-20260927-052810.zip`,542 entry hash-verified;
  SHA256 `2B3FD73853D794083CDDB344E5A3742A0FDDE2A82A22CF3CC61216EB97626751`.
  Old Packet71 va interim052103 saqlandi; force-add/push/upload yo‘q.
- 121 route/67 template/100 source. Qoldiq **18 UI+3 handler=21 yangi band**;
  PR151 reviewdan keyin Q17a rich-text/inline media pariteti alohida ochiq
  qadam sifatida saqlandi: jami **6 qadam — Q17a yakuni + keyingi5**.
  Q17a to‘liq yopilmagan; keyingi ish shu paritet. Rich-text/CKEditor/inline media,
  real RBAC/durable save/media, U17/A2-D01/kengQ14 va native/owner/G2/G3
  ochiq. Required CI/merge alohida tekshiriladi; AWS relizi emas.

## 2026-09-27 [Codex]: Q16b brend va landing — ikki lokal muharrir

D31 continuation, Paket71:7 brand field/4 raster va60 landing field/9 bo‘lim.
Qoralama preview→native sabab/tasdiq/save→exact receipt→saved sample;
existing ops transport/shell reused. Real public `/`, DB va AWS o‘zgarmadi.

- Branch `codex/q16b-brand-landing-prototype`; dalil commit **`b7343a5`**.
  [Q16b dalili](frontend-v1/Q16B-BRAND-LANDING-PROTOTYPE.md).
- Trial cwd provider-free `manage.py check`:0;
  `manage.py test tests --verbosity 1`: **710 PASS (267.037s)**;
  final CSS-only highlight fixdan keyin appearance+operations **52 PASS
  (21.967s)**. `node --test` barcha trial testlari **182 PASS**, JS syntax PASS.
- IAB40 responsive case,320px barcha9 bo‘lim ochiq: overflow0/control≥44px.
  Native file chooser/blob→save→sample, text/long draft, reload consent,
  validation va full60-field save/readback sinaldi; final console error0.
- Parser28-field limit va ignored oversize upload flag topilib, bounded
  full-form transport/no-write regression bilan tuzatildi; native blank
  file parts alohida hisobga olindi. Production himoyalari o‘zgarmadi.
- Checkpoint `packet-71-20260927-043621.zip`,529 entry hash-verified;
  SHA256 `1A730FEF86F7B6B455FD7152FF7B2B975AFF1BF3FA3A411D807CED80566911CD`.
  Source/rasmlar ignored; upload yo‘q, old Packet70 saqlanadi.
- 118 route/65 template/97 source. Qoldiq **21 UI+3 handler=24 band,
  6 qadam**; keyingiQ17a blog3UI. U17/A2-D01/kengQ14, real port/media/
  rich-text/public layout, native/owner/G2/G3 ochiq. Required CI/merge
  alohida tekshiriladi; prototip production relizi deb belgilanmaydi.

## 2026-09-27 [Codex]: Q16a nazorat/AI — sakkizta lokal UI

D31 continuation: ignored Eleventh Trial Paket70da nazorat snapshoti,
24 kalit,7 runtime panel, narx, dead-letter, AI boundary, kill-switch va
circuit reset qurildi. Saqlangan qiymat/draft, native tasdiq/natija,
stale/replay/no-op/unknown hamda desktop/mobile tekshirildi.
Real runtime, DB, AWS, provider va flaglarga tegilmadi.

- Branch `codex/q16a-control-prototype`; dalil commit **`bf07509`**.
  [Q16a dalili](frontend-v1/Q16A-CONTROL-PROTOTYPE.md).
- Trial cwd provider-free `venv/Scripts/python.exe manage.py check`:0;
  `manage.py test tests --verbosity 1`: **688 PASS (245.802s)**;
  `node --test` barcha trial testlari: **178 PASS**.100 responsive cases
  overflow0/control≥44px; native save/draft/permanent-ack/unknown/no-op PASS.
- Source constant extraction xatosi visual checkda topilib50MBga tuzatildi;
  barcha7 panel default/no-op regression bilan yopildi. Gate yumshatilmadi.
- Checkpoint `packet-70-20260927-032444.zip`,516 fayl, har entry hash mos;
  SHA256 `C53458201C91D9CDCE9E9DD2CCC686745580B836F8F5FE17E0E20EFFBB10F338`.
  Source/rasmlar ignored, upload yo‘q; oldingi Packet69 saqlanadi.
-116 route/64 template/95 source nomi. Qoldiq **23 UI+3 handler=26 band,
  7 qadam**; keyingiQ16b brend/landing. **U17/A2-D01 to‘liq write-parity
  OPEN**: legacy save_settings/save_policy/apply_event yozish prototipda
  berilmagan. Real port, native/owner qabuli va keng Q14 authoring ochiq.
- PR/required CI hali alohida tekshiriladi; AWS relizi deb belgilanmaydi.

## 2026-09-27 [Codex]: Q15b tarif/guruh/a’zolar — beshta lokal prototip

D31 continuation: ignored Eleventh Trial Paket69da katalog, tarif tahriri,
guruh new/edit/members qurildi. Source-shaped seat/tier/receipt guardlar,
native reason/consent/result va stale/replay/unknown/reset tekshirildi.
Runtime, DB, checkout/purchase va AWS o‘zgarmadi; farq so‘rovi metadata-only.

- Branch `codex/q15b-catalog-prototype`; dalil commit **`773b5e9`**,
  yakuniy regression/checkpoint dalili **`921de4c`**.
  [Q15b dalili](frontend-v1/Q15B-CATALOG-PROTOTYPE.md).
- Trial cwd `venv/Scripts/python.exe manage.py test tests --verbosity 1`:
  **657 full PASS** (229.072s), old656 ham PASS. Yakuniy nullable legacy
  target fixdan keyin **28 focused PASS** (2.157s); current inventory658,
  oxirgi full657 shu final localized fixdan oldin. Exact result draft-clear
  boshqa a’zo/yangi revision qoralamasini o‘chirmasligi browserda ham PASS.
  Provider-free check0; `node --test <expanded tests/*.test.mjs>` **174 PASS**;
  JS syntax va `git diff --check` PASS. CSS token typo topilib tuzatildi.
- IAB5 route ×5 width ×2 tema =50, overflow0; create/readback/draft,
  tier consent422→transfer, amount request, unknown→result, menu/focus PASS.
- Final checkpoint `packet-69-20260927-020555.zip`,501 fayl hash-verified;
  SHA256 `ECC5E5B82643A0E350DDFA7C1E5C368A68EF096BE8B9A0A1E2E2A9DCD69482BF`.
  Source/screenshots ignored lokal scope, Paket68 saqlandi.
- Joriy108 route /63 template /87 source nomi. Q15b U07–U11 lokal yopildi;
  **31 UI +3 handler =34 band,8 keyingi qadam**. Navbat Q16a (8 URL).
  Real receipt/upload/notification/RBAC/audit adapteri, native/owner qabul,
  keng Q14 capability va G2/G3 alohida ochiq.

## 2026-09-27 [Codex]: Q15a kundalik boshqaruv — to‘rtta lokal prototip

D31 continuation: ignored Eleventh Trial Paket68da dashboard, cheklar,
foydalanuvchilar va chatlar qurildi. Native filter/pagination/detail/return,
chek reason/consent/receipt va existing checkout→owner→learner yagona
sintetik holati tekshirildi. Real runtime, DB va AWS o‘zgarmadi.

- Branch `codex/q15a-backoffice-prototype`; dalil commit **`530449b`**.
  [Q15a dalili](frontend-v1/Q15A-DAILY-BACKOFFICE-PROTOTYPE.md).
- Trial cwd `venv/Scripts/python.exe manage.py test tests --verbosity 1`:
  **630 PASS** (204.472s), yangi24 test; check0 issue, provider-free env.
  `node --test <expanded tests/*.test.mjs>` **170 PASS**; JS syntax,
  `git diff --check` PASS. Initial action-metadata/lab-return400 tuzatildi;
  query guard va stale-deleted reason uchun regression qo‘shildi.
- IAB4 route ×5 width ×2 tema =40 responsive ko‘rinish: no overflow.
  User12→3 pagination/Back, chat search, receipt draft reload/unchecked
  consent, exact approve/reject, unknown→result, menu Escape va
  checkout31→owner approve→learner tasdiqi PASS. JS error/warn0.
- Checkpoint485 fayl: `packet-68-20260927-011831.zip`, SHA256
  `6F5354ADB7DD1D9D55712CBF1E56787145C355AFB6D7AB67818FC526F0DFE356`.
  Har source/archive hash tekshirildi; Paket67 saqlangan. Gitga faqat docs.
- 103 preview /60 template /82 source nomi /915 route-state; Q15a chizildi.
  **36 UI +3 handler =39 band,9 qadam** qoladi. Keyingi **Q15b5 URL**.
  Keng Q14 capability/state parity, owner/native qabul va G2/G3 ochiq.
- Receipt bayti/RBAC/durable audit/notification/real transaction portda;
  user block/chatdelete ixtiro qilinmadi. Moliyaviy KPI fixture snapshot.
  AWS `8bb6b95` o‘zgarishsiz; yangi prototip real port qilingan emas.

## 2026-09-27 [Codex]: Q14 source-supported imtihon muharriri — lokal prototip

Ownerning rejadan keyingi “Davom et” topshirig‘i bilan D31 continuation.
Ignored Eleventh Trial Paket67: index + exact exam101/102/201,18 maydon,
native save/receipt, qoralama va stale/unknown/replay himoyasi. Keng Q14
savol CRUD/multi-section/publish capability ochiq; real runtime/AWS tegilmadi.

- Branch: `codex/q14-exam-editor-prototype`; dalil commit **`2300388`**.
- Trial cwd `venv/Scripts/python.exe manage.py test tests --verbosity 1`:
  **606 PASS** (yakuniy qayta run190.471s); isolated check0 issue.
  Provider-free env; `node --test <expanded tests/*.test.mjs>` **168 PASS**;
  `node --check prototype/static/js/exam_editor.js` va `git diff --check` PASS.
- IAB320/390/768/1024/1280px light/dark: no overflow, >=45px controls;
  save/validation/error-focus/draft dialog/unknown receipt/reset tekshirildi.
  Native confirm sinovda IABni to‘xtatgani uchun existing HTML dialogga
  almashtirildi; Escape va restore focus qayta tekshirildi. Real touch/AT ochiq.
- Paket67 checkpoint466 fayl: `packet-67-20260927-003746.zip`, SHA256
  `855BC5BE22F979FFF961EE7ADE52F6E65EDE3C29A4F10399218A0F521B5F1D10`.
  Old V1 packet66 hash ham [dalilda](frontend-v1/Q14-EXAM-EDITOR-PROTOTYPE.md).
- Joriy99 preview /56 template /78 source nomi; U01/U02 source-supported
  qism chizildi. **40 UI +3 handler,10 keyingi qadam**; keng Q14 capability,
  state parity va owner/native acceptance alohida ochiq. Keyingi Q15a.
- Gitga faqat hujjatlar; ignored source force-add/push qilinmadi. AWS8bb6b95
  o‘zgarishsiz. Source-backed yangi UI real port qilingani deb da’vo yo‘q.

## 2026-09-26 [Codex]: Qolgan prototiplar qamrovi va sanasiz yakunlash rejasi

Owner yangi qurishdan oldin inventar/reja so‘radi. `6d23b6e`:
95 preview /54 template /76 source nomi qayta tekshirildi; eski44 unmatched
nom =42 UI +2 mavjud-renderer aliasi. Uch error handler bilan45 qamrov bandi,
11 qadamli [reja](frontend-v1/PROTOTYPE-COMPLETION-PLAN.md) tayyorlandi.

- Branch `codex/prototype-completion-plan`; faqat hujjatlar. Frozen trial,
  runtime kod, DB va AWS o‘zgarmadi. I1–I9 porti qayta ochilmadi.
- Provider-free `venv/Scripts/python.exe -` read-only audit PASS: 42 unique
  planned URL +3 handler,120 UI path mos,76 preview nomi resolved,
  54 template joyida,11 ochiq qadam. `git diff --cached --check` PASS.
- Muhim chegara: Q14 canonical editor savol CRUD emas; eski davomat
  manzili alohida UI. Bu qarorlar yashirin feature/defer sifatida yopilmadi.
- PR145 reviewga javob `cd5a4ce`: U17 AI sozlamalarining sabab/tasdiq/
  audit/no-op retrofiti A2-D01 alohida admission/backend dependency sifatida
  ajratildi; Q16a UI borligi to‘liq write-parity qabulini yopmaydi.
  Docs-only `git diff --check` PASS; sahifa soni va navbat o‘zgarmadi.
- Keyingi: rejani asos qilib Q14 paketini boshlash; ushbu turn faqat reja.
  Browser/full test suite qayta yugurilmadi — runtime o‘zgarishi yo‘q.

## 2026-09-26 [Codex]: Tayyor V1 paketi AWSga chiqarildi

Owner deployni tasdiqladi. AWS `363ff95`dan reviewed main `8bb6b95`ga
yangilandi; barcha19 frontend renderer ON,9 additive migration, schema161.
Public/live DB/media saqlandi; DB/cache/Caddy restart qilinmadi.

- Release dalili commit `875934e`, branch `codex/frontend-v1-aws-release`.
  [R2](frontend-v1/R2-READY-V1-AWS.md): zaxira/off-host SHA256, isolated
  restore+upgrade, clean image, `migrate --check` PASS, `check --deploy`0.
- Deployed mainCI36267650359 uchala PASS; real HTTPS327 assertion,
  WSS send/edit/stale409, browser42width overflow0/menu/Escape/console0.
  `/healthz` alive, `/readyz` ready8bb6b95; app processlar restart0.
- Synthetic course2/users7–9 quarantine qilindi, real users1–3 tegilmadi.
  Parollar log/Gitga chiqmagan. Ma’lumotlar o‘chirilmagan.
- SMTP oldingi console backend, xat yubormaydi: ownerga aytildi;
  AI/email/payment/Telegram va native device/load qabuli PASS deb berilmadi.
  Keyingi owner navbati Q14 imtihon muharriri prototipi; hali boshlanmadi.

## 2026-09-26 [Codex]: I9b — qolgan olti Classbook live/result renderer porti

`7c3c906`: frozen V1 live sahifalari canonical open/submit/reveal/finishga
ulandi. Teacher explicit confirmation va stale409; learner key-free alias
transport, GET acknowledgement, no auto navigation/retry, DOM draft guard.
Live writerlar parent-first lock tartibida; yangi grading/policy/migration yo'q.

- Branch `codex/frontend-v1-classbook-live`; [PR143](https://github.com/azurebek/azurelms/pull/143)
  required CI/review/main acceptance manbai. AWS/current DB/prototype tegilmadi.
- Provider-free full2301 OK skip57 (197.702s), final classbook80 OK skip5
  (9.530s), Node122 PASS. Qo'shimcha PG submit/finish race final CI’da.
- IAB8075 synthetic teacher→learner→reveal→result→finish PASS, score109.88/110,
  36 actual width overflow0, desktop dark/mobile light. One stale tab timeout
  yangi tab orqali tiklandi. [Dalil/chegaralar](frontend-v1/I9B-LIVE.md).
- I9a oldingi PR142 main `929e623`, final CI all3PASS2288/Node111.
  I9b acceptance'dan keyin rejalangan tayyor V1 port kodi tugaydi; bu AWS,
  real-device, barcha10tur live load yoki hali qurilmagan Q14+ degani emas.

## 2026-09-26 [Codex]: I9a start snapshot locki

`ae4f02d`: V1 start tasdig'idan canonical snapshot yaratilguncha mashq
qatorlari parent-first lock ostida. Parallel exercise tahriri tasdiqlangan
definition o'rniga yangi definitionni jimgina snapshotga kiritmaydi.

- Provider-free `manage.py test classbook.test_frontend_v1 --noinput --failfast`:
  23 OK skip2 (3.640s); PG add-race va snapshot-lock tartibi CI’da.
- [PR142](https://github.com/azurebek/azurelms/pull/142) final CI/review/main uchun
  authoritative acceptance. AWS/current DB/frozen prototype tegilmadi.

## 2026-09-26 [Codex]: I9a — Classbook tayyorlovi real V1ga ulandi

Owner davom ettirishni so'radi. `eacce59`: teacher home, bank, 10 turdagi
mashq formasi va playbook; GET no-write, native confirmed save, stale/replay
himoyasi. Additive classbook0003; canonical grading/session/Telegram policy saqlandi.

- Branch `codex/frontend-v1-classbook-preparation`; prototype/AWS/current DB tegilmadi.
- `manage.py test classbook --noinput --failfast`: 64 OK skip3 (11.430s).
  Provider-free full2286 OK skip55 (255.780s), Node111 PASS, check0/drift0.
  Full run final labels/legacy error status follow-updan oldin; focused qayta PASS.
- IAB8073 stale409/draft retained; fresh8074 create→playbook→attach va 30
  responsive readback overflow0; desktop dark/mobile light. Grid stretch tuzatildi.
  [Dalil va chegaralar](frontend-v1/I9A-PREPARATION.md). Final CI/review/main navbatda.
- Qolgan port: I9b jonli session/learner activity/natijalar. Live hali legacy;
  AWS va haqiqiy qurilma qabuli alohida. PR141 oldingi paket main267a174.

## 2026-09-26 [Codex]: I8c saved-only publication yakuniy guardi

Review4112129460 missing section reviewni publish vaqtida nolga aylantirish
holatini topdi. `907425a`: avval barcha bo‘limlar explicit draftda saqlanadi;
aks holda V1 publish400/no-write, missing0 emas «Hali saqlanmagan».

- Provider-free focused review/exams/certificates **59 OK skip1 (13.582s)**.
  Old combined full2263 OK skip54 (220.319s), Node111 PASS;
  oldCI36258423702 all3PASS. Final CI/main [PR141](https://github.com/azurebek/azurelms/pull/141)da.
- Branch `codex/frontend-v1-exam-review`; safe commits pushed, no AWS.
  Sertifikat ikki yuzasi ham port qilingan; qolgan kod porti I9 Classbook.

## 2026-09-26 [Codex]: Sertifikat hujjatlari va I8c metadata review

Owner limit sababli portni tezlashtirishni so‘radi: yangi prototype yo‘q,
qolgan certificate detail/appendix ham shu PR141 paketiga qo‘shildi.
Mavjud exact-ID public policy, canonical Certificate va published_result
saqlandi. Native print explicit, fake PDF-success yo‘q; default-OFF flag.

- Runtime certificate `66f671c`; I8c metadata fix `1ce783b`.
- `manage.py test courses.test_frontend_v1_certificates core.test_frontend_v1_exam_review courses.test_frontend_v1_exams --noinput`:
  provider-free **57 OK skip1 (9.195s)**; Node111 PASS, check0/drift0.
- IAB8071 synthetic anonymous detail/appendix ×6width overflow0,
  dark desktop/light mobile/console0. [Dalil](frontend-v1/I5-CERTIFICATE-DOCUMENTS.md).
- I8c old CI36257842408 all3PASS. Review4112099281 displayed choice/reading
  metadata snapshotga qo‘shilib regression bilan yopildi. Fresh full/CI va
  main acceptance kutilmoqda; AWS/native printer/device tekshirilmagan.
- Qolgan real port: I9 Classbook. Frozen prototype/current DB/AWS o‘zgarmadi.

## 2026-09-26 [Codex]: I8c — ustoz imtihon tekshiruvi real V1da

Frozen review yangi prototype ochmasdan canonical writerga ulandi. Native
qoralama va faqat saqlangan natijani alohida e’lon qilish; teacher-bound
snapshot + locked review_revision stale/replayni409 bilan rad etadi.
Legacy draft va admin finalize ham revisionni oshiradi. courses0024 additive.

- Branch `codex/frontend-v1-exam-review`, runtime `4eb3df1`.
- Provider-free `manage.py test core.test_frontend_v1_exam_review courses.test_frontend_v1_exams --noinput`:
  **49 OK skip1 (10.304s)**. `manage.py test --noinput`: **2255 OK skip54
  (180.790s)**. Node110 PASS, check0/drift0. Yangi PG parallel-POST testi.
- IAB8070 tempDB: save→two-tab stale409/draft retained→publish60.83%,
  mobile320/light/dark/desktop, 6 width positive overflow0, console0.
- [Dalil/chegara](frontend-v1/I8C-REVIEW.md). CI/review/main navbatda;
  AWS/current DB/frozen prototype o‘zgarmadi. Keyin certificate va Classbook.
- I8b PR140 main `8b95460`, finalCI36256184621 all3PASS: tracker moslandi.

## 2026-09-26 [Codex]: I8b audio — butun action rollbackdan keyingi cleanup

Review4111999822 topgan nested-transaction file leak `e39a263`da yopildi.
V1 faqat request yaratgan fayllarni kuzatadi; tashqi atomic tugagach
unreferenced faylni tozalaydi. Old recording va commit bo‘lgan yangi
recording saqlanadi, hatto on_commit callback xato bersa ham. DB/storage
tekshirib bo‘lmasa xavfsiz saqlab, xatoni loglaydi; crash atomiklik da’vosi yo‘q.

- Branch `codex/frontend-v1-exam-attempt`, runtime `e39a263`; no migration/UI.
- Provider-free `manage.py test courses.test_exam_attempt_v1 courses.test_exam_api_security --noinput`:
  **73 OK skip7 (9.180s)**. Receipt/pruning/snapshot failure va referenced
  file cleanup regressions; real post-commit callback testi PG CI’da.
- Head86eaf08 CI36255695367 all3PASS historical. Fresh full/CI/review/main
  acceptance kutilmoqda. AWS/current DB o‘zgarmadi.

## 2026-09-26 [Codex]: Owner-approved imtihon texnik jurnali sig‘imi

PR140 yangi review4110573482 muvaffaqiyatli amallar receiptlari cheksiz
o‘sishini topdi. Owner alohida tasdiqlagach `842edb4` audited runtime capni
qo‘shdi (core0006). Evictiondan oldin epoch atomic aylantiriladi: exact old
payload qayta bajarilmaydi; yo‘qolgan eski tasdiq «bajarilmadi» deb talqin
qilinmaydi. Javoblar/baholar/fayllar saqlanadi.

- Branch `codex/frontend-v1-exam-attempt`; [admission/chegara/dalil](frontend-v1/EXAM-RECEIPT-BOUND.md).
- Provider-free `manage.py test courses.test_exam_attempt_v1 core.test_runtime_settings --noinput`:
  85 OK skip6 (9.511s); Node110 PASS, drift0/diff PASS. Yangi PG eviction race.
- IAB8069 tempDB: two-tab lost-ack eviction → honest uncertainty/draft retained;
  owner cap2→3, reason/confirmation/audit accepted. Desktop1280 overflow0.
  Hidden tab viewport320 apply bo‘lmadi; yangi panel mobile gate ochiq.
- Old head110cfd2 CI36226414409 all3PASS (PG2229 OK skip20,154.690s).
  Final provider-free `venv/Scripts/python.exe manage.py test --noinput`:
  **2236 OK skip52 (168.837s)**. Fresh CI/review/main acceptance kutilmoqda.
  AWS/current DB tegilmadi.
- Full repeat2236 FAIL3 skip52 (11103.767s); Windows power events hostning
  10:41Z→13:42Z uyqusini tasdiqladi. Ish davomida yana13:45Z→16:26Z uyqu
  bo‘lgan, ammo final diagnostic2236 OK168.837s edi. Old3 failure nomlari
  tool truncationda yo‘qoldi; har assert sababini isbotlangan deb aytmaymiz.
  Runtime/assertion o‘zgartirmay full PASS olindi; fresh cloud CI kerak.

## 2026-09-26 [Codex]: Owner-approved library same-timestamp ABA himoyasi

Full suite topgan existing kutubxona xatosi owner ruxsatidan keyin alohida
`453b6dd`da yopildi. LibraryResource.save persisted edit_revisionni lock
ostida oshiradi; V1 form fingerprint soatga qaram emas. File version/storage
va ma’lumotlar o‘zgartirilmadi, additive library0002.

- Branch `codex/frontend-v1-exam-attempt` (PR140 release blocker follow-up).
- Provider-free `manage.py test library courses.test_exam_attempt_v1 --noinput`:
  112 OK skip6 (10.349s); check0/drift0. Yangi skip PG-only parallel-save
  sinovi; qolgan5 exam PG race. Original controlled same-clock assertion
  endi PASS (0.060s), test susaytirilmadi.
- Final provider-free `venv/Scripts/python.exe manage.py test --noinput`:
  **2229 OK skip51 (145.501s)**; Node109 PASS. Old full2225 failure yopildi,
  frozen-clock regression doimiy testda. Assertion/skip bilan yashirilmadi.
- [Admission/chegara/dalil](frontend-v1/LIBRARY-ABA.md). Fresh CI/review/main
  acceptance kutilmoqda; AWS/current DB/prototype o‘zgarmadi.

## 2026-09-26 [Codex]: I8b review — bounded cancel va strict-CSP audio

Owner davom ettirishni tasdiqlagach PR140 P1/P2 lokal yopildi. Audio source
same-origin/preload/POST-source check bilan limitdan oldin tekshiriladi;
bekor so‘rovlar receipt qatorlarini ko‘paytirmaydi, bitta user/exam epoch
slotini almashtiradi. Applied receipt/revision va draft himoyasi saqlandi.

- Branch `codex/frontend-v1-exam-attempt`, runtime `6085156`.
- Additive courses0023; V1-only blob preview CSP, Mini App frame override
  bilan kompozitsiya. Global CSP/external hosts/current DB/AWS o‘zgarmadi.
- Provider-free `venv/Scripts/python.exe manage.py test --noinput`:
  **2221 OK skip50 (143.232s)**; `node --test tests/frontend_v1/*.test.mjs`:
  **107 PASS**; check0/drift0/diff PASS. Dastlabki test wiring xatolari
  tuzatildi, regression assertlari susaytirilmadi.
- IAB8067 temp DB strict CSP: valid WAV1/count1, missing404/count0,
  external unavailable; cancel → draft preserved → Save, 6width overflow0.
  [Dalil va aniq chegaralar](frontend-v1/I8B-ATTEMPT.md).
- Required CI/review/main acceptance kutilmoqda. Native mic/codec/real-device
  va AWS alohida; keyingi UI I8c teacher review, I9 Classbook.
- Second review `425ecc3`: reading cap va disabled review-flag V1/canonical
  writerlarda enforce qilindi; courses265 OK skip6 (26.850s), Node109 PASS,
  IAB8068 configured cap/uncheck/flagsiz Save PASS, mobile320 overflow0.
- **Final full2225 FAILED1 skip50 (147.156s):** library existing timestamp
  ABA testi line158. Yakka rerun1 PASS, bir xil timestamp bilan original
  assertion1 FAIL; library fayllari baseline b8c1604dan o‘zgarmagan.
  Runtime/test chetlab o‘tilmadi. Ownerga alohida fix savoli yuborildi,
  **merge/deploy HELD**. Old12f9c4e CI36225064864 all3PASS tarixiy checkpoint.

## 2026-09-26 [Codex]: I8b — real imtihon topshirish va qoralama himoyasi

Frozen exam-focus real Django’ga ulandi: explicit savol Save, server revision,
receipt/unknown reconciliation, audio va topshirish tasdig‘i. Ball/access yangi
UI ichida hisoblanmaydi; mavjud canonical writerlar ishlaydi. Default-OFF
frontend_v1_exam_attempt, additive courses0022; AWS/prototype o‘zgarmadi.

- Branch `codex/frontend-v1-exam-attempt`; runtime `fc80c7f`, polish/test `deef10c`.
- Provider-free courses250 OK skip5 (18.813s), full2210 OK skip49 (150.345s).
  Keyingi ikki test bilan final focused86 OK skip4 (8.761s); Node104 PASS.
  4 yangi skip SQLite’da row-lock yo‘qligi, PG required CI’da bajariladi.
  Eski storage allowlist failure tor I8b istisnosi va privacy/logout testlari
  bilan yopildi; migration drift/check/diff PASS.
- IAB8066 synthetic temp DB: start/save/stale-rebase/confirm/pending,
  lost acknowledgement va before-write failure recovery, reload draft,
  silent listening limit; 12 responsive readback overflow0, dark/light,
  Escape focus. [Qamrov va dalil](frontend-v1/I8B-ATTEMPT.md).
- CI/review/main keyingi gate. Native microphone/device/codec va AWS hali
  qabul qilinmagan. Keyingi UI: I8c review, I9 Classbook, certificate details.
- PR139 reconciliation: MERGED `b8c1604`, CI36221144145 all3PASS,
  Python2183/Node95; final dalil security hujjatiga bog‘landi.
- Final mixed-renderer lock-order hardening `948878c`: legacy/V1 user →
  attempt tartibi; beshinchi PG race testi. Focused111 OK skip5 (9.839s).
  [PR140](https://github.com/azurebek/azurelms/pull/140) final CI/reviewda.
- **REVIEW BLOCKED, merge yo‘q:** P1 strict-CSP external audio bloklanib,
  listen count oldindan sarflanishi; P2 fresh-UUID reconcile cancelled
  receiptlarini flag OFF/no-attemptda ham cheksiz yaratishi. Security-anomaly
  qoidasiga ko‘ra ownerga xabar berildi, runtime fix/merge to‘xtadi. Threadlar
  ochiq. Final local2213 OK skip50 (166.277s); a8b35b3 CI PG/security PASS,
  SQLite o‘sha paytda pending. AWS/prototype/current DBga tegilmadi.

## 2026-09-26 [Codex]: I8 attempt API — joriy ruxsat va unpublished grade himoyasi

Owner `ha` degach tasdiqlangan security blocker alohida paketda yopildi.
Start va barcha runtime APIlar bir active-access policydan foydalanadi;
course/exam/question/item scope tekshiriladi. Learner JSONida grading
maydonlari yo‘q, haqiqiy DB baholashi va result publication saqlanadi.

- Branch `codex/exam-api-access-privacy`, runtime `40c6ba6`.
- Flagdan mustaqil ruxsat, private/no-store; quiz/foreign question rad,
  raw audio_key JSONdan yozilmaydi, tekshirilgan upload writeri saqlandi.
  Yangi migration/UI/prototype/provider/AWS o‘zgarishi yo‘q.
- Provider-free `venv/Scripts/python.exe manage.py test courses --noinput`:
  **223 OK skip1 (17.853s)**; `manage.py test --noinput`: **2183 OK skip45
  (130.929s)**. 24 yangi test, `node --test tests/frontend_v1/*.test.mjs`:
  **95 PASS**; check0, drift0, diff PASS. Fixture unique-email xatosi
  tuzatildi; eski grading assertlari DBga ko‘chib privacy assert bilan kuchaydi.
- [Scope, dalil va cheklov](frontend-v1/I8-API-SECURITY.md).
  CI/review/main PR acceptance’da; concurrent revoke/global revision
  kafolati qo‘shilmadi. I8b attempt/audio/timer UI va I8c teacher review,
  I9 Classbook, qolgan certificate UI/release gate’lari ochiq.
- I8a tracker reconciliation: PR138 MERGED `17cfc3a`, finalCI36219639823
  all3PASS; SQLite/PostgreSQL2159/Node95. Final local2159 skip45
  (139.635s), focused33 PASS; oldingi pending yozuv tarixiy.

## 2026-09-26 [Codex]: I8a — imtihonlar markazi va faqat tasdiqlangan natija

Frozen markaz/result ikki sahifasi real V1ga ulandi. Owner qoralama
baholar/izohlar faqat Tasdiqlashdan keyin chiqishini tanladi; canonical
finalize bilan atomic publication snapshot, legacy va appendixda ham shu
projection. Retake link endi yozuvsiz shartlarga olib boradi, result loop yo‘q.

- Branch `codex/frontend-v1-exam-port`, runtime `2fe920f`.
- `AZURELMS_SKIP_ENV_FILE=1 GEMINI_API_KEY= TELEGRAM_BOT_TOKEN=` bilan
  `venv/Scripts/python.exe manage.py test --noinput`: **2156 OK, skip45,
  151.359s**; 30 yangi test. `node --test tests/frontend_v1/*.test.mjs`:
  **95 PASS**. Check0, migration drift0, diff PASS.
- IAB8065 temporary DB/media: center→pending/refresh→published→failed/
  retake instructions/Back→historical→empty. 36 width readback overflow0,
  dark/light desktop/mobile, drawer Escape focus, console0. Native audio,
  timer/network loss va browser grading bu slice’da tekshirilmadi.
- Default-OFF `frontend_v1_exams`; additive courses0021 **flag OFF bo‘lsa
  ham release oldidan kerak**. Old approved ball qoladi, snapshot yo‘q
  tafsilotlar ustoz qayta tasdiqlamaguncha ko‘rinmaydi; backfill yo‘q.
  [Dalil va chegaralar](frontend-v1/I8-EXAMS.md).
- I8a CI/review/main ochiq. I8b attempt/audio/timer/revision va I8c teacher
  review UI hali legacy; I9 Classbook va I5 certificate UI qoladi.
  AWS va frozen prototype o‘zgarmadi.
- PR138 review fix `17a9e62`: legacy pass/fail copy va section ranglari
  published thresholddan, historical fallback alohida; zero saqlanadi.
  `manage.py test courses.test_frontend_v1_exams --noinput`: 33 OK (3.229s),
  3 qo‘shimcha test. Fresh full/CI yakuniy acceptance’da qayd etiladi.
- I7 reconciliation: PR137 MERGED `df054c1`, finalCI36217772724 all3PASS;
  SQLite2126 skip44/PostgreSQL2126 skip20/Node95. Final local2126 skip45
  (135.378s), focused71 PASS. Oldingi TTL finding resolve qilingan.

## 2026-09-26 [Codex]: I7 — checkout va chek holatlari real V1ga ulandi

Frozen checkout, pending/success va latest-success alias canonical billing
servislariga ulandi. Explicit tarif/promo quote, user-bound signed summa,
locked stale recheck/rollback; tasdiq va access bir xil deb ko‘rsatilmaydi.

- Branch `codex/frontend-v1-checkout-port`; runtime `3621e9c`.
- Default-OFF `frontend_v1_checkout`. Difference upload
  V1da image-only/first-file-wins; owner qaroridan keyin overwrite yo‘q.
  Existing records tarixidan statusga havola; no new prototype/provider.
- Offline focused262 OK skip6 (19.304s), full2119 OK skip45 (125.505s),
  Node95 PASS; check0, migration drift0, diff PASS. 28 yangi test.
- Isolated IAB8064: explicit quote/promo error, records→status/refresh,
  pending/success/missing difference file; 24 width readback overflow0.
  Browserda upload/pul yo‘q; haqiqiy writer/owner qarori backendda sinovdan
  o‘tdi. [Dalil va cheklovlar](frontend-v1/I7-CHECKOUT.md).
- CI/review/main va AWS/device release ochiq. Keyingi katta portlar I8/I9;
  I5 certificate detail/appendix hali legacy. AWS/prototype o‘zgarmadi.
- PR137 review fix `f681a5b`: quote TTL endi owner-only auditli runtime
  setting; bounded core0005 additive migration. Text/enforcement bir xil
  effective qiymat. Partial singleton save boshqa panel qiymatini saqlaydi.
  Final focused71 PASS; 7 yangi regression. Fresh full/CI keyingi gate.
  Preview non-default12 daqiqa va final6width overflow0; jami30 readback.
- Oldingi I6b PR136 MERGED `0278331`, final CI36215540990 all3PASS,
  SQLite2091 skip44/PostgreSQL2091 skip20/Node95; tracker reconciliation.

## 2026-09-26 [Codex]: I6b — kurs/dars muharriri va per-link material porti

Frozen besh editor URL oilasi real Django formalariga ulandi. Kurs14/dars6
maydon saqlandi; V1 dars indeksi birinchi darsni yashirin tanlamaydi.
Kutubxonadagi per-link sozlama/tartib/uzish ham shu rendererda.

- Branch `codex/frontend-v1-course-editors`; runtime `c72c1fd`.
- Default-OFF `frontend_v1_editors`; atomic rows + user/action/object HMAC,
  stale409 no-write, invalid bound draft, shared native form dirty/duplicate
  guard. Course/Lesson snapshot global ABA/revision emas; migration yo‘q.
- Offline final focused111 OK (11.479s), final2091 full OK skip45
  (124.588s), Node95 PASS; check issue0, migration drift0, diff PASS.
  PR136 MERGED `0278331`, CI36215540990 all3PASS: SQLite2091 skip44,
  PostgreSQL2091 skip20; review findings/threads0. Test skip qo‘shilmadi.
- IAB8063 isolated DB: course filter/save → lesson index/save → material
  settings/reorder; two-tab stale409/draft; 5routes×6width =30 overflow0.
  Dark desktop/mobile visual check. [Dalil](frontend-v1/I6B-COURSE-LESSON-EDITORS.md).
- AWS/prototype o‘zgarmadi. Device/release ochiq;
  keyingi port I7 checkout, I8 exam/review, I9 Classbook.
- I6a PR135 MERGED `12b0e3c`, final CI36214042911 uchala PASS:
  SQLite2063 skip44, PostgreSQL2063 skip20, Node95. Tracker dalil bilan yopildi.

## 2026-09-26 [Codex]: I6a — real material kutubxonasi V1 porti

Frozen list/create/edit/picker to‘rtta route oilasi real Django writerlariga
ulandi. O‘nta form maydoni, private file va teacher-scoped attach saqlandi;
default-OFF `frontend_v1_library`, explicit consent va stale409/no-write.

- Branch `codex/frontend-v1-library-port`; runtime `9a76fed`.
- Upload almashtirishda ModelForm yo‘qotadigan eski filename oldindan
  olinadi, commitdan keyin old-file cleanup ishlaydi. Atomic resource lock;
  invalid bound form saved sidebarni chalg‘itmaydi. Duplicate PDF filter
  options va untouched selectning yolg‘on dirty holati tuzatildi.
- Offline `manage.py test library --noinput`: final66 OK (6.336s).
  `manage.py test --noinput`: 2063 OK skip45 (149.846s), oxirgi DISTINCT
  tuzatishdan oldin; keyin focused66 PASS. Node95 PASS; check issue0,
  migration drift yo‘q, diff check PASS. [Batafsil](frontend-v1/I6A-LIBRARY.md).
- IAB8062 temporary DB: 24 responsive check overflow0; explicit filter,
  attach same-query/page, edit PRG, two-tab stale409/draft; keyboard va
  console error0. Real file/destructive UI amali bajarilmadi; backend test bor.
- Required CI/review/main keyingi gate. AWS deploy/native-device alohida.
  I6b course/lesson editor + per-link settings/reorder/detach hali legacy;
  I7 checkout, I8 exam, I9 Classbook navbatda. Yangi prototip yaratilmagan.
- PR135 birinchi PG CI: testdagi FileResponse ikkinchi `close()`si umumiy
  TestCase connectionni yopgan; ortiqcha close olindi, yopilgan response va
  ishlaydigan DB assert qo‘shildi. Runtime o‘zgarmadi, skip yo‘q; final CI kutiladi.
- Oldingi I5d PR134 MERGED `337a73c`, CI36211060029 all3PASS,
  SQLite2040 skip44/PostgreSQL2040 skip20/Node87; tracker shu dalil bilan yopildi.

## 2026-09-26 [Codex]: I5d — olti records/support sahifasi real V1ga ulandi

Sertifikatlar ro‘yxati, learner davomat, obunalar/cheklar, guruh reytingi,
bildirishnomalar va yordam frozen shellga ulandi. Canonical XP/access/payment
va sertifikat qoidasi saqlandi; alohida default-OFF renderer flag.

- Branch `codex/frontend-v1-records-support`; runtime `d3aa3dc`.
- Offline `manage.py test users cohorts subscriptions --noinput --verbosity 0`:
  508 OK (skip6,30.929s); full2040 OK (skip45,114.098s); Node87 PASS.
  Final huge-year guarddan keyin focused records21 OK (2.402s).
  check issue0, migration drift yo‘q, diff check PASS.
- IAB8061 temporary DB: 48 responsive readback overflow0, dark/light,
  explicit filter/Back, notification single/read-all PRG, FAQ/menu keyboard.
  Read-all barcha recipient unread scope; stable pagination, no fake ack.
- [Scope, commands va rollback](frontend-v1/I5D-RECORDS-SUPPORT.md).
  Required CI/review/main keyingi gate; AWS/device alohida. Certificate
  detail/appendix legacy; keyingi katta port I6 library/editor, so‘ng I7–I9.
- Oldingi PR133 MERGED `75bba33`, CI36208937362 all3PASS, Node82;
  auth tracker pending qaydlari shu dalil bilan yangilandi. Yangi prototip,
  migration, AWS deploy yoki real provider/user ma’lumotiga tegilmadi.

## 2026-09-26 [Codex]: I5b.2 — qolgan auth sahifalari real V1ga ulandi

Register/closed, optional onboarding va password-resetning to‘rt bosqichi
frozen auth shellga ulandi. Canonical CSRF/token/session/form/kill-switch
saqlandi; yangi default-OFF auth flag login uchun learning flag bilan OR.
Yangi prototip, model/migration yoki AWS deploy yo‘q.

- Branch: `codex/frontend-v1-auth-remainder`; runtime `ec0ff27`.
- PR133 review follow-up `ac2d13b`: Telegram authenticated/used redirect
  dirty form guardga tushmaydi; pending/error/cancel himoyasi va pageshow
  reset saqlandi. Uch cross-controller regression, Node82 PASS.
- Offline focused100 OK (8.906s), final auth19 OK (1.819s); full2019 OK
  (skip45, 122.653s; oxirgi help-text tarjimasidan oldin), Node79 PASS.
  `manage.py check` issue0; migration drift yo‘q; diff check PASS.
- IAB8060 temporary DB: 42 route/state-width readback overflow0,
  dark/light, native validation/toggle/login/keyboard skip va dirty exit.
  Hisob yaratish/parolni o‘zgartirish browserda emas, backend clientda.
- [Scope, test commands va release chegaralari](frontend-v1/I5B2-AUTH.md).
  Final CI/review/main dalili [PR133 acceptance comment](https://github.com/azurebek/azurelms/pull/133)da;
  SMTP/native device/AWS alohida. Keyingi I5:
  records/help/notifications; I6–I9 hali ochiq.
- Oldingi I5c.1 yakuni fresh qayd: PR132 MERGED `dd198b7`,
  CI36206802175 all3PASS (SQLite2000 skip44, PostgreSQL2000 skip20, Node73).
  Reviewdan keyingi lokal full2000 OK (skip45, 120.525s). Eski pending qaydlar
  tarixiy; settings porti qayta boshlanmaydi, AWS hali yoqilmagan.

## 2026-09-26 [Codex]: I5c.1 — qolgan uch settings sahifasi real V1ga ulandi

Maxfiylik, To‘lov va Imkoniyatlar frozen V1 shellga mustaqil default-OFF
flag bilan ulandi. Canonical preference/memory writer va quota saqlandi;
alohida explicit-save, stale form va confirmation himoyasi qo‘shildi.

- Branch: `codex/frontend-v1-settings-remainder`; runtime `d3c286e`.
- Review follow-up `725d47c`: preference ABA counter/shared writer va
  verified-ID memory clear. Additive `users0022` migration; focused65 OK
  (5.735s), migration drift yo‘q; full suite qayta boshlangan.
- Offline focused settings/account/sections/flags **61 OK** (6.755s);
  rendered privacy token bilan POST follow-up: **62 OK**, 8.340s;
  full `manage.py test --noinput --verbosity 0` **exit0** (output truncation,
  count da’vo qilinmaydi); `node --test tests/frontend_v1/*.test.mjs` **73 PASS**.
- Isolated DB8059: preference save/PRG, ikki tab stale409/bound value/saved
  label/dirty exit; uch route320/639/640/1023/1024/1280 overflow0;
  light/dark, privacy disclosure, drawer Escape/focus, console0.
  Privacy mutationlar browserda emas, Django test clientda tekshirildi.
- I5b.1 PR131 MERGED `af4ed76`, final CI36196388190 all3PASS;
  tracker va oldingi package dalili yangilandi.
- Davomi: I5c.1 required CI/review/main; keyin auth qoldig‘i va records/help/
  notifications. AWS/native-device qabuli alohida; provider/prototype/real
  userlarga tegilmadi. [Scope va chegaralar](frontend-v1/I5C-SETTINGS.md).

---

## 2026-09-26 [Codex]: I5b.1 — Profil va Hisob real V1ga ulandi

Frozen ACC-01 profil/disclosure/settings-tab ko‘rinishi real Django formaga
ulandi. Ism/familiya/telefon/bio, avatar/parol canonical endpointlari va
haqiqiy profil statistikasi saqlandi; alohida default-OFF account flag.

- Branch: `codex/frontend-v1-account-profile`; runtime commit `1a4d6a3`.
- Offline full `manage.py test --noinput --verbosity 0`: **1975 OK, skip45**
  (371.752s); focused account/legacy sections/flags **48 OK** (12.261s),
  `manage.py check`0issue; `node --test tests/frontend_v1/*.test.mjs` **68 PASS**.
  Bound-error dirty protection follow-up: focused account14 OK (1.308s).
- Ikki V1 profil formasi user-bound snapshot + row lock: stale409/no-write,
  bound matn saqlanadi, yolg‘on success yo‘q. XP/identity/AI maydonlari chetda.
  Sensitive draft storage yo‘q; dirty exit/other-form consent/duplicate va
  known-offline guard; parol pagehide/pageshowda tozalanadi.
- Isolated DB8057: save→account/profile, ikkinchi tab stale409 va GET,
  learner/staff shell, drawer Escape/focus; ikki route320/639/640/1023/1024/1280
  overflow0, light/dark. Browser credential-change bajarilmadi; canonical
  password validator/session va valid/invalid avatar backend testida.
- I4b PR130 MERGED `a25cf4b`, finalCI36192585672 all3PASS fresh tekshirildi;
  trackerda I4 yopildi. AI hali AWS’da chiqarilmagan.
- Davomi: I5b.1 required CI/review/integratsiya; AWS/device qabuli alohida.
  Register/reset/onboarding, boshqa settings va records/help ochiq.
  AWS, frozen trial va real user/providerlarga tegilmadi.
  [Aniq scope va dalil](frontend-v1/I5B-ACCOUNT-PROFILE.md).

---

## 2026-09-26 [Codex]: I4b AI Messenger B — ixcham transcript bilan

AI real view/socket/history/preference/feedback/retry oqimlari tasdiqlangan
B layoutga alohida default-OFF flag bilan ulandi. Owner browser ko‘rib
doimiy katta action qatorlarini rad etdi: endi ism/xabar, amallar esa
long-press/right-click/Shift+F10/`⋯` native menyusida. Human layout saqlandi.

- Branch: `codex/frontend-v1-ai-messenger`; runtime commit `f7443ac`.
- Offline `manage.py test --noinput --verbosity 0`: 1961 OK, skip45;
  focused AI/human/flag41 OK; check0issue; `node --test
  tests/frontend_v1/*.test.mjs`: 60 PASS. Boshlang‘ich email fixture,
  noto‘g‘ri test module nomi va VM alias xatolari tuzatildi, skip qo‘shilmadi.
- IAB isolated DB8055 + mocked AI dispatch: send/ack, failure→cancel→retry,
  limit, feedback, model/skill, context, draft/Back, clipboard va menu keyboard.
  320×568 history305px / 1280×800 history521px, overflow0, light/dark.
- Canonical AI run read-only projection; raw error/telemetry export yo‘q.
  No-resend, session/room/lesson draft; provider/quota/engine o‘zgarmagan.
- AWS, frozen trial, real AI/Telegram va production ma’lumotlariga tegilmadi.
  Native touch/virtual keyboard qabuli ochiq. [Aniq dalil](frontend-v1/I4B-AI-MESSENGER.md).
- Davomi: required CI/review/integratsiya; AI release alohida; keyin I5 qoldig‘i.

---

## 2026-09-25 [Codex]: Ichki V1 rendererlar AWS’da yoqildi

Owner `boshla` va alohida yopiq synthetic dataset tasdig‘idan so‘ng,
learning/lesson/teacher/human messenger flaglari ham ON. Server hanuz
`363ff95`; rebuild/restart/migration yoki prototip o‘zgarishi yo‘q.

- Branch: `codex/frontend-v1-internal-rollout`; dalil commit `37c4fa7`.
- Offline `manage.py test users.test_frontend_v1 courses.test_frontend_v1_study
  messenger.test_frontend_v1 --noinput --verbosity 1`: 57 OK.
  `manage.py test courses.test_frontend_v1_practice core.test_frontend_v1_review
  core.test_frontend_v1_directory --noinput --verbosity 1`: 48 OK, skip3.
- Real HTTPS CSRF/login, hidden course, release→lesson/private PDF,
  assignment→review→learner feedback, quiz, WSS send/echo, JSON edit/stale409,
  barcha to‘rt renderer OFF/ON va readyz PASS. Scriptning form-vs-JSON
  xatosi aniqlanib, runtimega tegmasdan ayni datasetda davom etildi.
- IAB owner sessiyasi 320/1280 overflow0; menu/Escape/focus, release
  confirm/cancel, chat light/dark; mobile history496 / desktop540px.
- Synthetic users4/5/6 inactive+unusable password; cohort1 inactive,
  enrollment frozen; course1 doim publicdan yashirin; resource1 arxivda.
  Audit/yozuv/fayllar saqlandi, real user hisoblari o‘zgarmadi.
- [Aniq scope, rollback va ochiq gate](frontend-v1/R1-INTERNAL-RELEASE.md).
  Hisob/settings, AI va boshqa port qilinmagan sahifalar legacy; real
  telefon/owner content qabuli ochiq. Keyingi kod navbati I4b/I5 qoldig‘i.

---

## 2026-09-25 [Codex]: Public V1 AWS’da yoqildi — 363ff95

Owner so‘ragan public-first deploy yakunlandi. Clean image, tekshirilgan
DB zaxirasi va schema drilldan keyin xizmatlar yangilandi; faqat public V1
yoqildi. Learning/lesson/teacher/messenger V1 flaglari OFF saqlandi.

- Deployed/main: `363ff95` (PR127); public PR126 `2787e86`.
  Evidence branch: `codex/public-release-evidence`.
- Final CI `36179879066` all3PASS; `python manage.py test`: SQLite1948
  skip44, PostgreSQL1948 skip20. Image recursive env/backup canary PASS.
- Server `check --deploy`0issue, `migrate --check`PASS, ReleaseRecord152migration.
  Health alive/ready; 4 app process bir xil image/restart0, beat loop yo‘q.
- Public10×200/private-no-store, auth2×200, assets11×200, www301;
  IAB320/1280 no-overflow, dark/light, menu/Escape/focus, explicit GET filter,
  console0 va auditlangan OFF→legacy→ON→V1 renderer rollback PASS.
- DB backup server+lokal nusxa hash mos. Isolated restore/schema drill PASS;
  faqat drill DB tozalandi. Media0fayl sabab backup_media N/A, PASS emas.
- Qolgan: real-device/real-account/content qabul; eski image/cache sir
  nusxalari/rotation; scheduled offsite va heartbeat. Landing marketing
  raqamlari mavjud boshqariladigan yozuvlar, haqiqiy hisoblagich emas.
- [Exact dalil va rollback](frontend-v1/R1-PUBLIC-RELEASE.md). Prototype,
  credentiallar, production kontenti o‘zgarmagan. Keyingi port I4b.

---

## 2026-09-25 [Codex]: AWS public release — zaxira/drill va nested image boundary fix

Owner tasdiqlagan narrow SSH access orqali serverga kirildi. Baza zaxirasi
alohida bazaga tiklandi va kompyuterga ikkinchi nusxa olindi. Image ichiga
nested env/backups kirgani aniqlangach rollout to‘xtatildi; owner minimal
tuzatish, CI va toza rebuilddan so‘ng deployni davom ettirishni tasdiqladi.

- Branch: `codex/public-aws-release`; fix/test `cc861c8`.
- Test: offline `manage.py test core.test_deploy_artifacts --noinput --verbosity 1`
  **22 OK**, check0issue; diff-check PASS. CI real-image canary gate qo‘shildi.
- PR #126 main’da `2787e86`; final CI `36176730769` all3PASS:
  SQLite1946 skip44, PostgreSQL1946 skip20, Node53.
- Live hali `1ddd23e19556`; public flag OFF. Media papkalari 0 fayl,
  shuning uchun media backup PASS emas. DB restore135table/151migration PASS.
- Davomi: fix required CI/review/merge → clean image gate → migration/deploy
  → public flag + HTTPS/mobile smoke. [Exact checkpoint](frontend-v1/R1-AWS-PREFLIGHT.md).
  Old layer/cache sir nusxalari va credential rotation alohida qoladi;
  secret mazmuni log/chat/gitga chiqarilmadi, production data o‘chirilmagan.

---

## 2026-09-25 [Codex]: I5a public port va owner ko‘rsatgan mobil header tuzatishi

Owner navbatni public → azurebek.me release → I4b deb o‘zgartirdi.
14 public route oilasi canonical ma’lumot/actionlarga alohida default-OFF
renderer bilan ulandi. 320px headerdagi katta auth qatori va gorizontal
menyu owner tomonidan rad etildi; ~65px logo/theme/menu qatori va native
disclosure bilan tuzatildi. Frozen trial va production o‘zgartirilmadi.

- Branch: `codex/frontend-v1-public-pages`; runtime: `74818ee`.
- Review correction `d7c3e43`: blog reply-depth modeli bilan V1 reply
  controls moslashtirildi; focused public/blog **20 OK** (16.007s).
  Initial PR #126 CI `36175187721` uchala PASS; fixdan keyin qayta CI kerak.
  Owner mobil ko‘rinishdan so‘ng deployni davom ettirdi. Live HTTPS ready,
  SHA `1ddd23e19556`; SSH source /32 eski IP, hozirgi ulanish yopiq.
  Ruxsatsiz network o‘zgarishi qilinmadi. [R1 preflight](frontend-v1/R1-AWS-PREFLIGHT.md).
- Test: offline `manage.py test --noinput --verbosity 0` — 1945 OK,
  skipped45 (123.170s); focused public 14 OK; Node53 PASS; check0issue.
- Browser: catalog filtered-return, blog login/comment/reply/clap/like;
  dark/light, 320/1280 public layout va 640/1024 university no-overflow;
  menu open/close/Escape/focus. Isolated temp DB/media, no provider calls.
- Keyingi: required CI/review/integratsiya; real-content visual qabul,
  deployed SHA/backup/rollback va owner go/no-go. AWS console taqdim etilgan,
  lekin deploy/flag yozish bajarilmadi. [To‘liq dalil](frontend-v1/I5A-PUBLIC.md).

---

## 2026-09-25 [Codex]: I4a — tasdiqlangan keng guruh/ustoz chati real backendga ulandi

Messenger B layouti real room/history/socket, fayl, edit/delete bilan
alohida V1 namespacega ko‘chirildi. No-resend unknown holati, session/room
draft va signed revisionli atomic edit/delete bor. I3b PR #124 main’da
`9eb3830`, final CI `36162882956` uchala PASS ekanligi fresh tekshirildi;
trackerda I3 yopildi. I4a default OFF, AWS va frozen prototype o‘zgarmagan.

- Branch: `codex/frontend-v1-human-messenger`; runtime commit `a3af24f`;
  rollback hardening `d48256c`: flag OFF explicit room identityni saqlaydi,
  boshqa suhbatga fallback yo‘q; final focused V1 16 OK. PR #125.
  Review P2 `8766716`: human room list canonical pin/recent tartibiga
  keltirildi; pin/unpin/recent regression bilan final focused V1 17 OK.
  CI `36169222052` PostgreSQLda 14 error berdi: attachment testi bevosita
  response.close orqali TestCase connectionini yopgan. `84e94eb` client
  streaming iterator lifecycle va exact fayl bytes assertion bilan tuzatdi;
  runtime o‘zgarmadi, skip yo‘q. Tuzatishdan so‘ng Messenger 162 OK (8.948s).
  Required CI qayta tekshiriladi; IAB pin→reload→ro‘yxat boshi ham PASS.
- Admission/KPI/canonical mapping/rollback: [I4a](frontend-v1/I4A-HUMAN-MESSENGER.md).
  Staff membership student syncdan ajratildi; read-only socket broadcast
  oldidan fresh accessni tekshiradi. Model/migration/provider o‘zgarishi yo‘q.
- Offline `venv/Scripts/python.exe manage.py check`: 0 issue;
  `manage.py test messenger --noinput --verbosity 0`: 159 OK;
  `manage.py test messenger.test_frontend_v1 --noinput --verbosity 1`:
  oxirgi teacher-nav regression bilan 15 OK;
  `manage.py test --noinput --verbosity 0`: 1928 OK (skipped45, 246.009s).
  `node --test tests/frontend_v1/*.test.mjs`: 45 PASS. Final full CI PRda.
- IAB actual ASGI temporary DB8053: learner va teacher send/echo, edit,
  file/private URL/confirmed delete, 100→108 history, per-room draft/Back,
  mobile search/list/detail, Enter va Ctrl+Enter. Light/dark ko‘rildi;
  320×568 history324 va 1120×680 history420; 639/640/1023/1024/1120 overflow0.
  Teacher menu o‘z maydonida qoldi; yangilangan sahifa console warn/error0.
- Keyingi: I4a required CI/review/manual merge; keyin I4b AI adapter.
  R1 AWS/test-account/backup/rollback/real-device qabuli alohida ochiq.
  Human backend durable send receipt yo‘q: unknown auto-reconciliation
  yoki exactly-once da’vo qilinmaydi. Live AI/Telegram chaqirilmagan.

## 2026-09-25 [Codex]: I3b — to‘rtta ustoz sahifasi real V1ga ko‘chirildi

Kurslar, guruhlar, o‘quvchilar va davomat frozen V1 naqshi bilan real
queryset/form/canonical attendance servisiga ulandi. Yangi prototip,
dependency yoki migration yo‘q; bu local port, production relizi emas.

- Branch: `codex/frontend-v1-teacher-directory`; runtime/test `77cc15b`.
- PR #124 initial CI `36161783187` all3PASS (SQLite1913 skip43,
  PostgreSQL1913 skip20, Node34). Review P2 fixed in `3d90d1d`: Classbook
  finish and legacy bot close lock cohort before session, matching resume
  and attendance. Coordinated PostgreSQL resume/finish regression added;
  final classbook/directory/bot-close/parity/release focused **83 OK (skip=3)**.
  Exact command in I3b evidence. Fresh CI required before merge.
- Haqiqiy count/search/SQL pagination; native guruh/dars qo‘llash o‘zicha
  navigatsiya qilmaydi. Davomat explicit CSRF/tasdiq/revision, bir transaction,
  canonical XP/streak, cohort lock va shared user-ID tartibidagi writes bilan.
  Eski varaq/takror POST 409/no-write; blank eski qaydni o‘chirmaydi.
  Admin save ham sheet lockda, avvalgi admin XP semantikasi o‘zgarmagan.
- V1 attendance darsni avtomatik ochmaydi; release mavjud alohida yo‘lda.
  OFF legacy optional release saqlanadi; noto‘g‘ri explicit target boshqa
  guruhga fallback qilmaydi. Barcha V1 flaglar default OFF.
- Offline full `venv\Scripts\python.exe manage.py test --noinput --verbosity 1`:
  **1912 OK (skip=44)**. So‘ng localized errors/stack CSS/shared user-write
  order tuzatildi; final focused directory/core/parity/release **57 OK (skip=1)**.
  `node --test tests/frontend_v1/*.test.mjs`: **34 PASS**, check 0 issue,
  isolated collectstatic/diff-check PASS. Exact commands: `frontend-v1/I3B-TEACHER-DIRECTORY.md`.
- Computer-use/IAB8052: desktop1440, mobile320, light/dark, long names,
  filtered empty search, explicit bulk draft, Enter/mobile native save,
  two-tab stale409/current server status/retained inputs verified. Mobile
  error paragraphs stacked and localized after visual inspection; no overflow.
  Final tab console warn/error0. Real device/AWS check remains R1.
- I3a fresh PR #123 MERGED `4e48416`; final CI `36092407070` all3PASS
  (SQLite1898 skip42, PostgreSQL1898 skip20, Node31), ledger updated.
- I3b required CI/merge outcome is verified in its PR. Next: I4 human
  Messenger B; AI adapter separate. R1 backup/rollback/test user/device and
  owner go/no-go OPEN (no staging, only AWS primary). Deploy0; canonical DB,
  frozen trial and its backup unchanged.

---

## 2026-09-25 [Codex]: I3a — ustoz navbati va yozma ish qarori real V1ga ulandi

Tasdiqlangan navbat/review dizayni real queryset va canonical baholashga
ulandi. Native forma orqali qaror, izoh va XP; learnerda aynan saqlangan
natija. Yangi prototip, dependency yoki migration yo‘q.

- Branch: `codex/frontend-v1-teacher-review`; runtime/test commit `4348242`.
- PR #123, dastlabki CI `36091941117` uchala PASS (SQLite1897 skip42,
  PostgreSQL1897 skip20, Node31). Review P2 `2fbd308` bilan tuzatildi:
  uchala admin bulk action revisionni yangilaydi; canonical review student
  lockdan so‘ng submission rowni ham lock qiladi. Admin qarori ustiga stale
  teacher yozolmasligi regression; focused qayta **66 OK (skip=2)**.
  Fresh required CI kerak; eski yashil natija yangi fixni tasdiqlamaydi.
- Explicit qaror/tasdiq, integer XP, CSRF; stale ish/qaror yoki takror POST
  canonical user-lock ostida 409/no-write. Bound xatoda izoh qoladi,
  tasdiq qayta olinadi. Flag OFF legacy, eski V1 POSTi rollbackda yozmaydi.
- Queue pending/reviewed/all, real course scope va 25-record pagination;
  attachment existing private endpoint. `practice.js` qayta ishlatilgan,
  user/session/record qoralama; tasdiq/token/fayl persist qilinmaydi.
- `.env.local`siz, bo‘sh provider/bot tokenlari bilan `venv\Scripts\python.exe
  manage.py test --noinput --verbosity 1`: **1897 OK (skip=43)**.
  Review/practice/core focused **65 OK (skip=2)**; `manage.py check` 0.
  `node --test tests/frontend_v1/*.test.mjs`: **31 PASS**; diff-check PASS.
  Exact commands va adapter xaritasi: `frontend-v1/I3A-TEACHER-REVIEW.md`.
- Computer-use/IAB isolated Django8051: desktop1440 dark, mobile320 dark /
  390 light. Revision15→0, approve15→learner dashboard/homework15+izoh,
  Enter submit/reload/return/filter/empty tekshirildi. Mobile blockquote yon
  chekinishi tuzatildi; overflow yo‘q, console warn/error 0. Real telefon ochiq.
- I2b fresh PR #122 **MERGED `c8c3864`**, final CI `36089727327` uchala PASS
  (SQLite1882 skip41, PostgreSQL1882 skip20, Node28). I2 jurnalida yopildi.
- I3a required CI/merge yakuni branch PRida tekshiriladi. I3b ro‘yxatlar/davomat
  keyingi port, exam detail I8da. R1 uchun staging yo‘q (owner tasdiqlagan),
  AWS zaxira/rollback/test account/device/go-no-go gate ochiq. Deploy 0,
  flaglar default OFF, canonical DB/trial/zaxira untouched.

---

## 2026-09-25 [Codex]: I2b — dars topshirig‘i va quiz real platformaga ulandi

V1 dars endi assignment/quiz bo‘lsa ham legacyga tushmaydi. Native form,
serverdagi review/natija, private fayl va session-scoped qoralamalar bor;
baholash/XP mavjud canonical servisda. Yangi dizayn yoki migration yo‘q.

- Branch: `codex/frontend-v1-lesson-practice`; runtime/test commit `7e2efb6`.
- PR #122, dastlabki CI `36088931120` uchala PASS (SQLite1879 skip41,
  PostgreSQL1879 skip20, Node28). Reviewdagi P2 `82fb6b7` bilan tuzatildi:
  canonical review replacement default False; botdagi ogohlantirish + explicit
  tasdiq user/assignment pending holatiga bog‘langan. 3 yangi regression;
  bot/practice/review/locked focused **42 OK (skip=1)**. Fresh CI qayta kerak.
- Malformed/foreign quiz ID no-write; explicit cohort fallback yo‘q;
  assignment/quiz/review transaction va per-user lock. Resubmit reset qilgan
  XP balansdan ham qaytariladi; stale review ikki marta kredit bermaydi.
- Offline `venv\Scripts\python.exe manage.py test --noinput --verbosity 1`:
  **1879 OK (skip=42)**. Focused practice/study/users: **57 OK (skip=1)**;
  canonical streak/review/locked regression **23 PASS**. `manage.py check` 0.
  `node --test tests/frontend_v1/*.test.mjs`: **28 PASS**. Exact commands va
  browser cheklovlari: `frontend-v1/I2B-PRACTICE.md`.
- IAB real isolated Django 8050: desktop1440/dark, mobile320/dark/390/light;
  native validation, text submit, quiz 100→50 va delta XP, reload, Enter
  unchanged resubmit tekshirildi. Overflow kuzatilmadi, console warn/error 0.
- I2a PR #121 fresh **MERGED `5528c74`**, CI `36086594312` uchala PASS
  (SQLite1862 skip40, PostgreSQL1862 skip20, Node13). Oldingi kutilish yopildi.
- I2b required CI/merge yakuni branch PRida tekshiriladi; R1 staging/device/
  AWS gate ochiq. Default-OFF flaglar canonical DBda yoqilmadi. Trial va zaxira
  untouched. Keyingi port: I3 teacher review/ro‘yxatlar/davomat; R1 alohida.
  Owner javobi: alohida staging yo‘q, faqat AWS asosiy server; bu production
  write yoki flag activation ruxsati emas. R1 zaxira/rollback/account gate ochiq.

---

## 2026-09-25 [Codex]: I2a — real dars/material va ustoz release adapteri

V1 matn/video/material dars, ustoz dashboard/release mavjud Django
context/servislariga ulandi. `frontend_v1_lesson` va `frontend_v1_teacher`
default OFF. Assignment/quizli darslar butunlay legacy rendererda qoladi;
**I2b ochiq, I2/R1 to‘liq PASS emas**. Yangi trial dizayni qurilmadi.

- Branch: `codex/frontend-v1-lesson-release`; implementatsiya: `6ea865f`.
- PR #121: dastlabki CI `36086106798`da SQLite/security PASS, PostgreSQL
  4 error. Yangi file-response testi to‘g‘ridan-to‘g‘ri close qilib TestCase
  connectionini yopgan; `a2a5907` streamni client wrapper orqali iste’mol
  qilish va exact PDF bytes/closed assertions bilan tuzatdi. Runtime kod
  o‘zgarmadi; focused 40 test qayta PASS. Fresh required CI hali kutiladi.
- Teacher POST target fallbacki yo‘q: missing/unknown/inactive/foreign cohort
  va query/body mismatch yozmaydi, OFF variantda ham. V1 native confirmation,
  CSRF va first-drip impact tasdig‘i; invalid note qaytadi; canonical audit/
  notification/no-op saqlanadi. Completion joriy allowlisted tabni saqlaydi.
- `venv\Scripts\python.exe manage.py check`: 0 issue. `.env.local`siz,
  bo‘sh provider/bot tokenlari bilan `manage.py test --noinput --verbosity 1`:
  **1862 test OK (skipped=41)**. Final `manage.py test courses.test_frontend_v1_study
  users.test_frontend_v1 --noinput --verbosity 1`: **40 PASS**. Node
  `node --test tests/frontend_v1/*.test.mjs`: **13 PASS**. Hashed V1 static PASS.
- Computer-use/IAB: isolated real server 8049, 1440/390/320px, light/dark,
  teacher open + note, cancel/reopen, learner material download va completion
  tab saqlanishi. Console warn/error 0; haqiqiy telefon/tashqi video hali yo‘q.
- I1 fresh PR #120 MERGED (`b991a68`, uch required CI PASS) jurnalga kiritildi.
  I2a PR/CI keyingi gate; AWS/staging/deploy yo‘q, canonical DB/backup untouched.
  Tafsilot: `frontend-v1/I2-LESSON-RELEASE.md`. Keyingi ish: I2b practice darsi.

---

## 2026-09-25 [Codex]: PR #120 xavfsizlik to‘sig‘i — patched dependency pinlari

Owner tasdig‘idan keyin maintainer advisorylaridagi patched relizlar olindi:
`anyio 4.12.1 → 4.14.2`, `autobahn 25.12.2 → 26.7.1`.
`CVE-2026-63374`, `CVE-2026-64847`, `CVE-2026-77528` uchun istisno
qo‘shilmadi; security baseline bo‘sh, CI gate o‘zgarmagan.

- Branch: `codex/frontend-v1-learning-shell`; commit: `18b5a0b`.
- `requirements.txt`da faqat ikki pin. Project venv ham shu ikkisiga yangilandi;
  audit tool dependencies alohida ignored `.tools/` venvga o‘rnatildi.
- `python -m pip check`: PASS. `pip-audit -r requirements.txt --no-deps -f json`
  va `manage.py audit_dependencies --report ...`: **107 dependency,
  0 skipped, 0 advisory**. `manage.py check`: 0 issue.
- `.env.local`siz, bo‘sh provider/bot tokenlari bilan `python manage.py test
  core.test_supply_chain_gate users messenger classbook --noinput --verbosity 1`:
  **433 test, OK (skipped=1)**. Exact buyruqlar va maintainer havolalari
  `frontend-v1/I1-LEARNING-SHELL.md`da.
- Eski `13e24e6` uchun SQLite/PostgreSQL full CI PASS, security FAIL edi;
  yangi pinlarning uch required jobi alohida tekshiriladi. Latest holat PR #120da.
- Keyingi fresh lokal full run: `venv\Scripts\python.exe manage.py test
  --noinput --verbosity 1` — **1846 test, OK (skipped=41), 118.355 s**;
  failure/error 0. Oldingi fontTools xatosi bu safar kuzatilmadi, test/skip
  qoidasi o‘zgarmadi. Full requirements dry-run va Daphne/AnyIO import/run PASS.
- AWS, mavjud DB, frontend/prototype dizayni va domain qoidalari o‘zgarmadi.
  Oldingi lokal processlar dependency importini restartgacha saqlashi mumkin.

---

## 2026-09-25 [Codex]: I1 PR #120 — dependency security gate blokladi

`1dcaf49` implementatsiya va `08ee934` dalil/wiki yozuvi o‘z branch’iga
push qilinib PR #120 ochildi. Birinchi CI run `36082028361`da secret scan
PASS, lekin mavjud `anyio==4.12.1` (`CVE-2026-63374`, `CVE-2026-64847`)
va `autobahn==25.12.2` (`CVE-2026-77528`) bo‘yicha yangi advisory gate’ni
yiqitdi; production image tekshiruvi shuning uchun SKIPPED.

- `requirements.txt` main bilan bir xil; bu PR paket versiyalarini o‘zgartirmadi.
- Merge/deploy yo‘q, advisoryni jimgina allowlist qilish yoki gate bypass yo‘q.
- Lokal 294 Python + 8 Node PASS; full CI yakunlari PR/run sahifasida.
- Davom: ownerga blocker ma’lum qilinsin; dependency xavfsizlik tuzatishi va
  uch required check PASSdan so‘ng I1 integratsiyasi. I2 navbati saqlanadi.

---

## 2026-09-25 [Codex]: I1 — V1 kirish, bosh sahifa va kurslarim real adapteri

Approved Eleventh Trial shell/assets uchta mavjud Django viewga ulandi.
Prototype fixture/controller ko‘chmadi: haqiqiy auth, enrollment, progress,
cohort va access mavjud backenddan keladi. `frontend_v1_learning` flagi
default OFF; eski UI saqlanadi. Bu lokal implementatsiya, production reliz emas.

- Branch: `codex/frontend-v1-learning-shell`; commit: `1dcaf49`.
- Fayllar: `core/frontend_v1.py`, `core/flags.py`, `users/views.py`,
  `users/urls.py`, `templates/frontend_v1/`, `static/frontend_v1/`,
  `users/test_frontend_v1.py`, `tests/frontend_v1/login.test.mjs`.
  CI SQLite jobida Node controller testi qo‘shildi; required job nomlari o‘zgarmadi.
- `.env.local`siz, bo‘sh provider/bot tokenlari bilan `manage.py check`:
  0 issue. `python manage.py test users core.test_app_shell
  core.test_feature_flags core.test_feature_flag_effects core.test_flag_surface
  core.test_golden_flow_e2e courses.test_locked_lesson_write_gate
  courses.test_lesson_release courses.test_lesson_completion
  library.test_student_access --noinput --verbosity 1`: **294 PASS**,
  jumladan 24 yangi V1 test. `node --test tests/frontend_v1/login.test.mjs`:
  **8 PASS**. Hashed V1 static build va `git diff --check`: PASS.
- Alohida vaqtinchalik DB/cookie bilan real browser: 1440/390/320px,
  light/dark, noto‘g‘ri/to‘g‘ri login, safe next, multi-course/pending/empty,
  native mobil drawer/Escape/focus, POST logout, real darsga CTA va Back.
  Console error/warn 0; Telegram faqat lokal init/cancel, bot ochilmadi.
- To‘liq root suite lokal qayta yugurilmadi; PR/required CI hali ochiq.
  Yangi migration yo‘q; mavjud DB, AWS va trial runtime o‘zgartirilmadi.
- Davom: I2 real dars/material + teacher release. Qolgan UI legacy;
  staging/device/deploy/rollback va owner go/no-go alohida release gate.
  Dalil va cheklovlar: `frontend-v1/I1-LEARNING-SHELL.md`.

---

## 2026-09-25 [Codex]: Frontend V1 freeze va qisman real ko‘chirish rejasi

Owner joriy Eleventh Trialni V1 deb olish, yangi prototype/redesignni
vaqtincha to‘xtatish va 1-oktyabrgacha tayyor bo‘laklardan real ishlaydigan
oqim chiqarishni tanladi. D30 bilan avvalgi barcha-G3-oldin-G4 ketma-ketligi
qisman portga almashtirildi; umumiy INCLUDED scope va security/release
gate’lari qoladi. Bu to‘liq G2/G3 PASS yoki deploy ruxsati emas.

- Branch: `codex/frontend-v1-port-plan`
- Commit: `e50d00a` — `nuclear-program/frontend-v1/README.md`, `INVENTORY.md`,
  `PORT-LEDGER.md`. 95 preview URL / 54 template / 76 unique source UI name;
  120 source UI/aliasdan 44tasi named prototypesiz. Bu port foizi emas.
- Reja: I1 shell/login/dashboard/my-courses → I2 real lesson/material va
  teacher release → birinchi release; keyin I3–I9. Namespace + per-flow
  default-OFF renderer flag + legacy fallback. Demo controller/fixture
  productionga kirmaydi; yangi biznes qoidalari yo‘q.
- Admission: `ADMIT — launch-critical`; KPI haqiqiy hisob bilan
  login→kurs→dars/material va teacher open→student access natijasi.
- Baseline source: `d0cce32`; runtime o‘zgarmagan. `.env.local`siz va bo‘sh
  provider/bot tokenlari bilan root `venv\Scripts\python.exe manage.py check`
  — 0 issue; `manage.py test core.test_golden_flow_e2e
  courses.test_locked_lesson_write_gate courses.test_lesson_release
  courses.test_lesson_completion library.test_student_access --noinput
  --verbosity 1` — 46 PASS. Root full suite bu safar yugurilmadi.
- Trialdan `..\..\venv\Scripts\python.exe manage.py test --verbosity 1
  --noinput` — 590 PASS; root `node --test "playground/Eleventh Trial/tests/*.test.mjs"`
  — 164 PASS. Inventar/link/source-SHA va `git diff --check` — PASS.
  Bu testlar yangi runtime UI yoki AWS release PASS emas.
- Lokal trialda faqat D30/freeze/link hujjatlari yangilandi; ignored
  `playground/` staged/push qilinmadi. Immutable original backup:
  `C:\Users\azizb\AzureLMS-Backups\Eleventh-Trial-20260925-033842\` (hash rejada).
- Davom: I1 real port. I2da mavjud assignment/quiz yo‘qotilmasin; kerak bo‘lsa
  tegishli I3 adapteri avval tugaydi. AWS/staging SHA/test account/rollout hali
  tekshirilmagan; tashqi release alohida qabul. Yangi prototype qurishni
  yoki hamma UI oilalarini bitta relizga majburlashni qayta boshlamang.

---

## 2026-09-18 [Claude]: Imtihon muharririning scope'i (default-deny)

Dars muharriridagi bo'shliqning aynan o'zi `backoffice_exam_editor` da ham
bor edi: `Exam.objects` scope'siz ochilardi, ID'siz manzil esa bazadagi eng
birinchi imtihonni tanlardi. `ExamBackofficeForm` dagi `course` ro'yxati
barcha kursni ko'rsatardi — imtihonni begona kursga ko'chirish mumkin edi;
`prerequisite_exam` ro'yxati esa bazadagi hamma imtihon nomini ochib qo'yardi.
Uchalasi ham `teacher_course_queryset()` bilan yopildi; rad etish `404`.

- Branch: `claude/exam-editor-scope`
- Fayllar: `core/views.py` (imtihon queryset'i scope'landi, formaga `user`
  uzatiladi), `core/backoffice_forms.py` (`course` va `prerequisite_exam`),
  `core/test_backoffice_exams.py` (yangi)
- `ExamSectionBackofficeForm` ga scope kerak emas va qo'shilmadi: uning
  maydonlari orasida boshqa obyektga havola yo'q, `exam` esa view'da —
  allaqachon tekshirilgan imtihondan — qo'yiladi. Bu tekshirib chiqildi.
- Test holati: repo venv'ida `.env.local`siz (`AZURELMS_SKIP_ENV_FILE=1`, bo'sh
  `GEMINI_API_KEY`/`TELEGRAM_BOT_TOKEN`) to'liq suite — **1768 test, 90.7s,
  skipped=41; 1 failure + 4 error, hammasi `ai.documents`da** (`fpdf` ->
  `fontTools` DLL'i Windows Application Control tomonidan bloklangan;
  Django'siz `from fpdf import FPDF` ham shu xatoni beradi). Yangi
  `core.test_backoffice_exams` — 11 test OK. `manage.py check` — 0 issue;
  `makemigrations --check` — drift yo'q; `git diff --check` — pass.
- Nazorat yugurishi: (1) view'dagi scope olib tashlanganda 3 test yiqildi
  (begona imtihonni ochish, saqlash, kurssiz o'qituvchi); (2) formadagi scope
  olib tashlanganda 3 test yiqildi (kurs ro'yxati, prerequisite ro'yxati va
  begona kursga ko'chirish). Ikkala sabotaj ham qo'llanganini tekshirib, keyin
  fayllar zaxiradan tiklandi.
- Eslatma: `Exam.clean()` allaqachon prerequisite shu kurs ichida bo'lishini
  talab qiladi, ya'ni u yerdagi tuzatish ma'lumot sizishiga qarshi (ro'yxatda
  begona imtihon nomi ko'rinmasin), ko'chirishga qarshi emas.
- Davom etilishi kerak: shu oila bo'yicha qolgani — `backoffice_chats` va
  `backoffice_users` kabi yuzalar alohida ko'rib chiqilsin (bu ishda
  tegilmadi).

---

## 2026-09-18 [Claude]: Dars muharririning scope'i (default-deny)

`backoffice_lesson_editor` yagona backoffice yuzasi bo'lib, `Lesson.objects`
ni scope'siz ochardi: yonidagi kurslar ro'yxati va kurs muharriri
`teacher_course_queryset()` ni ishlatardi. Natijada har qanday `is_staff`
begona kursning darsini ocha va saqlay olardi. `LessonBackofficeForm` dagi
`module` ro'yxati ham bazadagi barcha modulni ko'rsatardi — ya'ni darsni
boshqa o'qituvchining kursiga ko'chirish mumkin edi. Ikkala yo'l ham yopildi;
rad etish `403` emas, `404` (mavjudligini tasdiqlamaslik uchun).

- Branch: `claude/lesson-editor-scope`
- Fayllar: `core/views.py` (dars va `courses` konteksti scope'landi, formaga
  `user` uzatiladi), `core/backoffice_forms.py` (`module` queryset'i),
  `core/test_backoffice_lessons.py` (yangi)
- Test holati: repo venv'ida `.env.local`siz (`AZURELMS_SKIP_ENV_FILE=1`, bo'sh
  `GEMINI_API_KEY`/`TELEGRAM_BOT_TOKEN`) to'liq suite — **1767 test, 173.4s,
  skipped=41; 1 failure + 4 error, hammasi `ai.documents`da**: `fpdf` ->
  `fontTools` DLL'ini Windows Application Control bloklagan (Django'siz
  `from fpdf import FPDF` ham shu xatoni beradi), o'zgarishga aloqasi yo'q.
  Yangi `core.test_backoffice_lessons` — 10 test OK. `manage.py check` — 0
  issue; `makemigrations --check` — drift yo'q; `git diff --check` — pass.
- Nazorat yugurishi: (1) view'dagi scope olib tashlanganda 3 test yiqildi
  (begona darsni ochish, saqlash, kurssiz o'qituvchi); (2) formadagi `module`
  scope'i olib tashlanganda 2 test yiqildi (ro'yxat tarkibi va darsni begona
  modulga ko'chirish). Ikkala sabotaj ham haqiqatan qo'llanganini tekshirib,
  keyin fayllar zaxiradan tiklandi.
- Eslatma: `lesson_form.html` `courses` kontekstini render qilmaydi (faqat
  izohda qayd etilgan), lekin u ham scope'landi — shablon keyin ishlatsa
  bo'shliq qayta ochilmasin.
- Davom etilishi kerak: shu yuzadagi `assignments`/`quizzes` bloklari dars
  orqali keladi, ya'ni avtomatik scope ichida; `backoffice_exam_editor` esa
  hamon scope'siz — alohida ish.

---

## 2026-09-18 [Claude]: Material kutubxonasi — ichki kontent ombori

Kurs mualliflari uchun yangi `library` app: material bir marta yuklanadi,
tasniflanadi, qidiriladi va darslarga biriktiriladi. Ikki model ataylab
ajratilgan — `LibraryResource` (asl fayl + metadata) va `LessonMaterial`
(darsdagi ko'rinish: tartib, auditoriya, ko'rinuvchanlik, yuklab olish,
ochilish vaqti), shu sabab bitta fayl bir necha darsda qayta ishlatiladi.
Fayllar `PRIVATE_MEDIA_ROOT` da; o'quvchi uchun yagona manzil — ruxsat
tekshiradigan `library:material_file`, u biriktirma ochiqligini, faol
obunani va dars qulfini birga tekshiradi. Kutubxonaning o'zi o'quvchiga
umuman ochilmaydi.

- Branch: `claude/material-library`
- Fayllar: `library/` (models/services/selectors/forms/views/urls/admin,
  migratsiya `0001_initial`), `templates/backoffice/library_*.html`,
  `core/urls.py`, `core/settings.py`, `core/views.py` (dars muharriri +
  runtime-settings guruhi), `core/upload_validation.py` (`library` profili
  va `max_bytes` override), `core/private_media_views.py` (`inline=`),
  `courses/views.py` + `templates/courses/lesson_detail.html` (Materiallar
  bo'limi), `core/runtime_settings_forms.py`
- Test holati: repo venv'ida `.env.local`siz (`AZURELMS_SKIP_ENV_FILE=1`,
  bo'sh `GEMINI_API_KEY`/`TELEGRAM_BOT_TOKEN`) to'liq suite —
  **1801 test, 186.8s, skipped=41; 1 failure + 4 error, hammasi
  `ai.documents`da**: `fpdf` -> `fontTools`
  DLL'ini Windows Application Control bloklagan (`manage.py`siz
  `from fpdf import FPDF` ham shu xatoni beradi), ya'ni muhit muammosi.
  Yangi testlar: `library` 43 test OK, `core.test_runtime_settings` 36 OK.
  `manage.py check` — 0 issue; `makemigrations --check` — drift yo'q;
  `git diff --check` — pass.
- Nazorat yugurishi: (1) `library/views.py` dagi `student_can_open`
  tekshiruvi olib tashlanganda 10 tadan **6 test yiqildi**; (2)
  `_editable_lesson` dagi `teacher_course_queryset` scope'i olib
  tashlanganda begona o'qituvchi testi yiqildi. Ikkala sabotaj ham qo'llanib,
  keyin fayllar zaxiradan tiklandi (`grep` bilan tasdiqlandi).
- Owner qaroriga qolgani: kutubxona **barcha staff uchun umumiy** (muallif
  bo'yicha scope yo'q); darsga biriktirish esa faqat o'z kursida. Mavjud
  `backoffice_lesson_editor` hamon scope'siz — begona kursning darsini
  tahrirlash mumkin; men uni kengaytirmadim, faqat yangi yuzalarni
  default-deny qildim. Bu alohida tuzatishni talab qiladi.
- Davom etilishi kerak: PR ochish va uchala required CI yashil bo'lishi;
  keyingi bosqichlar uchun asos qo'yilgan (versiya tarixi uchun `version` +
  `checksum`, PDF matn indeksatsiyasi uchun `description`/`topic`/teglar).

---

## 2026-09-15 [Codex]: PR #114 integratsiyasi va beat volume tekshiruvi

`codex/celery-beat-schedule` yangi `main` bilan birlashtirildi: yagona
conflict marinebook tepasidagi yozuvlar bo'lib, barchasi teskari sana
tartibida saqlandi. Review'dagi hash e'tirozi GitHub commit API va lokal
ancestry bilan tekshirildi: `ce3503c` haqiqatan `84cd912`ning bevosita
ota commit'i, shu dalil bilan thread yopildi. Schedule testi endi izohlarni
hisoblamaydi; aniq command argumenti, writable mount, volume deklaratsiyasi,
mkdir/chown va non-root USER'ni tekshiradi. CI production image'da uid 10001
bilan shelve faylini yozib, yangi konteynerda o'qish qadamini ham bajaradi.

- Branch: `codex/celery-beat-schedule`
- Commitlar: `ce3503c` (asl fix), `76d9db3` (main integratsiyasi va tekshiruvlar)
- Test holati: repo venv'ida `manage.py test core.test_deploy_artifacts
  core.test_backup_target core.test_backup_rotation` — 50 test, OK (1 skipped);
  `manage.py check` — 0 issue; `git diff --check` — pass.
  `AZURELMS_SKIP_ENV_FILE=1`, `GEMINI_API_KEY` va `TELEGRAM_BOT_TOKEN` bo'sh.
  Lokal Docker yo'q; yangi image/volume smoke GitHub CI'da bajariladi.
- Davom etilishi kerak: required CI yashil bo'lgach PR #114 merge;
  production deploy va serverdagi beat restart/schedule tekshiruvi alohida
  operatsion qadam (bu sessiyada server o'zgartirilmadi)

---

## 2026-09-14 [Codex]: Backup-retention testining kalendarga bog'liqligi

PR #115 CI'dagi ikkala full-suite failure `core.test_backup_rotation` ichida
qayta takrorlandi: fixture sanasi `2026-09-13`, management buyruq soati esa
real vaqt bo'lgani uchun 2 kunlik deb yaratilgan fayl 3 kunlik oynadan chiqib
ketgan. `CommandTests.setUp()` endi servis soatini fixture `NOW` qiymatiga
bog'laydi; sana parsing'i, retention siyosati va fayl o'chirish haqiqiy kodda
tekshiriladi. Shu himoya `--days` va dry-run testlariga ham tatbiq qilindi.

- Branch: `codex/backup-retention-test-clock`
- Commitlar: `425f730`; PR #116 merge — `423e74b`
- Test holati: avval `manage.py test core.test_backup_rotation` — 15 test,
  1 failure; tuzatishdan keyin `manage.py test core.test_backup_rotation
  core.test_backup_target core.test_backup_restore core.test_media_backup
  core.test_pg_backup` — 85 test, OK (26 skipped, lokal backend/PG vositalari);
  `manage.py check` — 0 issue; `git diff --check` — pass. Django buyruqlari
  repo venv'ida `AZURELMS_SKIP_ENV_FILE=1`, bo'sh `GEMINI_API_KEY` va
  `TELEGRAM_BOT_TOKEN` bilan yugurtirildi. PR #116 dagi uchala required check
  (SQLite full-suite, PostgreSQL+pgvector/Valkey, supply-chain) yashil.
- Integratsiya: PR #115 ni yangilashda marinebook tepasiga parallel qo'shilgan
  ikkita yozuv konflikti ikkalasini vaqt tartibida saqlash bilan hal qilindi;
  production kodida conflict bo'lmadi.
- Davom etilishi kerak: PR #115 ning yangilangan holatida CI'ni yakunlash

---

## 2026-09-14 [Codex]: Koddan tekshirilgan ishchi kontekst xaritasi

Loyiha wiki'si, launch rebaseline'i va actual kod qatlamlari solishtirilib,
kelgusi Codex sessiyalari uchun `nuclear-program/codex-context.md` yaratildi.
Fayl canonical write ownerlari, domain invariantlari, adapter chegaralari,
AI/runtime/deploy contractlari, yuqori signal testlari va capability deb
da'vo qilib bo'lmaydigan ochiq gate'larni bitta tezkor xaritada jamlaydi;
eski hujjatlardagi Procfile va production-deploy drift'i ham aniq belgilandi.

- Branch: `codex/repository-context`
- Commitlar: `69f52c7`
- Test holati: `manage.py check` — 0 issue; `makemigrations --check --dry-run`
  — drift yo'q; `core.test_golden_flow_e2e classbook.tests` — 24/24 OK;
  `system_audit --json --fail-on never` — 9 GREEN / 7 AMBER / 0 RED;
  `git diff --check` — pass. Django buyruqlari `.env.local`siz repo venv'i
  bilan yugurtirildi. Dastlab PR #115 SQLite va PostgreSQL full-suite'lari
  `core.test_backup_rotation.CommandTests.test_the_retention_window_comes_from_the_owner_setting`
  testida 1 tadan failure berdi (har ikkisi 1756 ta test yugurtirdi);
  bu kalendarga bog'liq test PR #116 bilan tuzatilib, `main`dan olindi.
- Davom etilishi kerak: major canonical write owner, runtime topology yoki
  launch admission o'zgarsa Codex kontekst snapshotini ham yangilash

---

## 2026-09-13 [Codex]: Celery beat production restart-loop tuzatildi

Yakuniy server auditida `beat` konteyneri 109 marta restart bo'lgani
aniqlandi: non-root uid 10001 default `celerybeat-schedule` faylini
root-owned `/app` ga yoza olmagan. Schedule endi image'da uid 10001 ga
tegishli `/app/beat` ichida turadi va alohida `beatdata` named volume bilan
konteyner recreate'idan keyin ham saqlanadi; deploy testi command, mount va
egalikning uchalasini birga tekshiradi.

- Branch: `codex/celery-beat-schedule`
- Commitlar: `ce3503c`
- Test holati: `core.test_deploy_artifacts core.test_backup_target` —
  35/35 OK (skipped=1)
- Davom etilishi kerak: PR CI'dan keyin server image'ini qayta qurib,
  `beat` restart count 0 va schedule fayli uid 10001 ekanini tekshirish

---

## 2026-09-13 [Codex]: `www` TLS alias va canonical redirect

Production browser tekshiruvida apex domen 200 qaytardi, ammo Namecheap'dagi
`www` CNAME Caddy konfiguratsiyasida alohida host bo'lmagani uchun TLS
handshake yiqildi. `APP_WWW_DOMAIN` endi o'z sertifikatiga ega Caddy site
bo'lib, barcha path va query'larni canonical `APP_DOMAIN` ga 308 redirect
qiladi; artefakt testi bu blokni qayta yo'qolishdan saqlaydi. PR review
aliasni `azurebek.me` ga qotirib qo'ygan birinchi yechimni tutdi va domenlar
ikkita majburiy env qiymatiga parametrlandi.

- Branch: `codex/www-tls-redirect`
- Commitlar: `61d7c74`, `21257f4`
- Test holati: `core.test_deploy_artifacts` — 19/19 OK
- Davom etilishi kerak: PR CI'dan keyin Caddy'ni serverda reload qilib,
  apex va `www` HTTPS natijasini tekshirish

---

## 2026-09-13 [Codex]: Production backup restore — PostgreSQL klient majori

Frankfurtdagi birinchi production deploy ishga tushdi, lekin izolyatsiyalangan
restore drill haqiqiy moslik xatosini topdi: Debian'dan o'rnatilgan PG17
`pg_dump` PG16 bazaning dumpiga `transaction_timeout` parametrini yozgan,
PG16 `pg_restore` esa uni tanimay non-zero bilan tugagan. `Dockerfile` endi
PostgreSQL rasmiy repozitoriysidan aynan PG16 klientini o'rnatadi; regression
test compose'dagi server majorini klient bilan solishtiradi, CI esa qurilgan
image ichidagi `pg_dump` va `pg_restore` versiyasini bevosita tekshiradi.

- Branch: `codex/pg16-backup-restore`
- Commitlar: `32effa3`
- Test holati: `core.test_backup_target` — 15/15 OK (skipped=1)
- Davom etilishi kerak: PR CI'dan keyin server image'ini qayta qurish, yangi
  dump olish va `restore_drill_2026_09` ga tiklashni qayta isbotlash

---

## 2026-09-13 [Claude]: Uchta deploy blocker — Codex auditidan keyin

Azurbek Codex'ning deploy oldi auditini uzatdi: uchta P1 va bir necha
operatsion qarz. **Uchalasini ham o'zim tekshirdim va uchalasi ham haqiqiy
edi** — hech biri yolg'on emas.

**P1-1 — `/readyz` productionda doim `503`.** Eng og'iri. `_media_probe`
shunday o'ylardi: «`USE_S3=False` va profil local emas → fayllar ephemeral
konteynerda → RED». O'sha taxmin compose yozilgunga qadar to'g'ri edi;
compose esa media'ni **nomli volume** ga mount qiladi. Birinchi deploy
rejasi aynan `USE_S3=False` + volume, `media_storage` esa `critical` — ya'ni
`/readyz` doim `503` qaytarardi va tashqi uptime tekshiruvi instance'ni
yaroqsiz deb hisoblardi.

Yechim — taxmin o'rniga **o'lchov** (`core/storage_persistence.py`).
Saqlanish kuzatiladigan xossa: konteynerda emasmizmi (oddiy VM diski),
konteynerdamiz va papka mount nuqtasimi (volume ulangan), yoki
konteynerdamiz va papka oddiy katalogmi (**aynan shu RED**). Endi probe
ikkala xatoni ham qilmaydi: haqiqiy volume'ni qoralamaydi va mount
unutilgan holatni yashil qilmaydi.

Nuqson `_media_probe` uchun **birorta test bo'lmagani** uchun o'tib ketgan.

**P1-2 — media restore yo'riqnomasi hech qachon ishlamasdi.** Ikki qadam
turgan edi: birinchisi arxivni `/tmp/tiklash` ga chiqarardi, ikkinchisi
undan ko'chirardi. `run --rm` konteynerni va uning yoziladigan qatlamini
o'chiradi, `/tmp` esa volume emas — ikkinchi buyruq **yangi** konteynerda
bo'sh `/tmp` ni ko'rardi. Endi ikkala qadam bitta konteynerda, oraliq papka
`backups/` ichida (u host'ga mount qilingan).

**P1-3 — `setwebhook` fail-safe emas edi**, uch nuqson bilan va uchalasi
bir xil oqibatga olib borardi: bot jimgina o'ladi, buyruq muvaffaqiyat deb
ko'rinadi. (a) URL bir xil bo'lsa **secret tekshirilmasdan** chiqib ketardi —
Telegram `getWebhookInfo` da secret'ni qaytarmaydi, ya'ni URL tengligi
secret tengligini isbotlamaydi; secret rotatsiyasidan keyin har bir update
rad etilardi. (b) `except Exception` xatoni `stdout` ga yozib exit-code `0`
qoldirardi. (c) `drop_pending_updates=True` doim yoqilgan — bot to'xtab
turgan vaqtda kelgan xabarlar jimgina o'chirilardi.

**Operatsion qarzlar ham yopildi:** zaxira rotatsiyasi (14 kun), har servis
uchun log hajmi cheklovi (10m × 3), `SOURCE_VERSION` compose orqali uzatiladi
(aks holda release identity `unknown`), Caddy `read_timeout 0` (300s bo'sh
WebSocket'ni dars o'rtasida uzardi va bu o'sha yerdagi izohning o'ziga zid
edi). **Offsite zaxira hamon ochiq** — u alohida ish.

**`deploy/` uchun birinchi marta testlar yozildi.** Bu fayllar hech qachon
qoplanmagan va shu sababli to'rtta haqiqiy nuqson ishlab chiqargan (mount,
egalik, cron log, restore). Endi `core/test_deploy_artifacts.py` compose,
runbook va Caddyfile'ni matn sifatida tekshiradi.

**Nazorat yugurishi 13 sabotaj, boshida 10 tasi ushlandi.** Uchtasi o'tib
ketdi va uchalasi ham **mening testlarimning** kamchiligi edi, bitta oiladan:
**config o'rniga izohdagi matnni tekshirish**. Caddy testi o'zim yozgan
izohdagi `read_timeout 300s` ni topardi; `SOURCE_VERSION` testi kalit
o'chirilganda ham izohdagi so'zni ko'rib yashil qolardi; log testi esa
`<<: *app` markerini ko'rib, `x-app` da `logging:` borligini
**tekshirmasdan** qanoatlanardi. Uchalasi tuzatilgach 13/13.

Saboq takrorlanuvchi: matn ustidagi tekshiruvda izohlar avval olib
tashlanishi kerak, va meros olingan sozlama merosning **manbasida** ham
tekshirilishi kerak.

**PR #111 review to'rtta topilma berdi, hammasi haqiqiy, va birinchisi
mening tuzatishimning UCHINCHI qurboni edi.**

1. **P1 — rotatsiya `Permission denied` bilan yiqilardi.** Men qo'shgan
   `find -delete` qatorini host cron'i `ubuntu` ostida yugurtiradi, lekin
   faylni o'chirish uchun **papkaga yozish** huquqi kerak va `backups/`
   men bergan `chown` bilan uid 10001 ga o'tgan. Ya'ni rotatsiya faqat
   qog'ozda qolardi va to'sishi kerak bo'lgan disk to'lishi baribir sodir
   bo'lardi. Bu `chown` ning uchinchi qurboni: avval cron logi (#110
   review), endi rotatsiya.
2. **P1 — muddat crontabda qotib turardi**, ya'ni siyosatni o'zgartirish
   uchun SSH kerak bo'lardi — owner qoidasiga to'g'ridan-to'g'ri zid.
3. **P1 — media probe faqat `MEDIA_ROOT` ni tekshirardi.** Holbuki to'lov
   cheki, vazifa fayli, chat biriktirmasi va speaking audiosi ataylab
   **`PRIVATE_MEDIA_ROOT`** da — alohida volume'da. Public volume ulanib
   private mount unutilsa probe yashil turardi. Yomoni: `USE_S3=True`
   faqat public media'ni uzoqqa ko'chiradi, private baribir lokal diskda
   qoladi — ya'ni S3 rejimida probe uni umuman tekshirmasdan yashil
   qaytarardi.
4. **P2 — `SOURCE_VERSION` faqat birinchi ishga tushirishda** berilgan
   edi; yangilash va rollback yo'llari konteynerlarni bo'sh qiymat bilan
   qayta yaratib, release identity'ni yana `unknown` qilardi.

Birinchi ikkitasi **bitta yechim** bilan yopildi va u to'g'ri yechim edi:
`manage.py prune_backups` konteyner ichida yuguradi (huquq muammosi
yo'qoladi) va muddatni `OperationalSettings.backup_retention_days` dan
oladi (SSH'siz o'zgaradi). Bir qoida bo'yicha tuzatish ikkinchisini ham
tuzatdi — belgi shuki, host'dan konteyner papkasiga tegish boshidan
noto'g'ri qatlam edi.

Yo'lda bitta qo'shimcha himoya: **eng yangi zaxira hech qachon
o'chirilmaydi**, muddati o'tgan bo'lsa ham. Zaxira olish bir hafta yiqilib
tursa hammasi "eski" bo'lib qoladi va rotatsiya oxirgi tiklash nuqtasini
ham olib tashlardi.

Review tuzatishi uchun yana besh sabotaj — beshtasi ham ushlandi.

- Branch: `claude/deploy-blockers`
- Test holati: to'liq suite **1754/1754 OK** (skipped=41); yangi
  `core/test_media_persistence.py` (12), `bot/test_setwebhook.py` (12),
  `core/test_deploy_artifacts.py` (18), `core/test_backup_rotation.py` (14)
- Migratsiya: `core.0004` — additive
- Davom etilishi kerak: offsite zaxira; deploy owner qo'lida

---

## 2026-09-12 [Claude]: Deploy oldi tekshiruvi — zaxira papkasi nuqsoni

Azurbek AWS hisobi ochilganini aytdi, ya'ni deploy endi haqiqiy. Serverga
chiqishdan oldin `deploy/` artefaktlarini qatorma-qator tekshirdim — oxirgi
marta shunday qilganda `backups/` mount nuqsoni topilgan edi (PR #100).

**Topilgani — yana o'sha oila, endi egalik tomondan.** `deploy/backups`
konteynerga **bind mount** bilan beriladi, bind mount esa host papkasining
egaligini saqlaydi: image ichidagi `chown` unga tegmaydi. Runbook `mkdir -p
backups` ni `git clone` qilgan foydalanuvchi (`ubuntu`, uid 1000) ostida
bajaradi, konteyner esa ataylab root emas — `Dockerfile` da
`useradd --uid 10001`. Ya'ni uid 10001 uid 1000 ga tegishli `0755` papkaga
**yoza olmaydi** va kechasi yuguradigan zaxira cron'i **har kuni yiqilardi**.

Nuqson sof jim emas — `pg_dump` xatosi cron logiga tushardi — lekin
chalg'ituvchi: Control Center zaxira chirog'i faqat `backup_stale_after_days`
(default 7) o'tgach sariq bo'ladi. Beta guruhi ishlab turgan haftada zaxirasiz
qolish qabul qilib bo'lmaydigan narx.

**Uch qatlam qilindi:**

1. **Runbook** — `git clone` qatoriga `sudo chown -R 10001:10001 backups`
   qo'shildi, sababi bilan.
2. **Compose izohi** — bind mount egalikni saqlashi o'sha volume qatorining
   yonida yozildi.
3. **Buyruqlarning o'zi** (`core/backup_target.py`) — `backup_db` va
   `backup_media` yozishdan **oldin** papkani tekshiradi va yozib bo'lmasa
   aynan shu `chown` buyrug'ini ko'rsatib to'xtaydi. Sabab: `pg_dump` ning
   o'z xatosi («could not open output file») **alomatni** aytadi, serverdagi
   haqiqiy sababni emas. Soat uchda cron logini o'qiyotgan odam uchun bu
   ikki soatlik qidiruv bilan ikki daqiqalik tuzatish orasidagi farq.

Tekshiruv `os.access` bilan emas, **haqiqiy yozib ko'rish** bilan: `os.access`
faqat mode bitlariga qaraydi va read-only mount, to'lgan disk yoki SELinux'ni
ko'rmaydi.

**Nazorat yugurishi 5 sabotaj, 4 tasi ushlandi.** Ikkita qayd:

- **Mening testim substring nuqsoni bilan yozilgan edi.** «Dockerfile dagi uid
  bilan mos» testi `assertIn(f"--uid {UID}")` qilardi — `--uid 1000` matni
  `--uid 10001` ning **ichida bor**, ya'ni noto'g'ri uid ham "topilgan"
  bo'lardi. Regex bilan raqam butunligicha solishtiriladigan qilindi.
- **Beshinchi sabotaj (`os.access` ga qaytish) unit test bilan ajratilmaydi**
  va buni yashirmadim: ikki usul ham mode bitlarini bir xil o'qiydi, farq
  faqat real serverdagi holatlarda ko'rinadi. Kod izohida ham, test faylida
  ham yozib qo'yildi — kimdir keyinroq "soddalashtirsa" testlar yashil
  qolishini biladigan bo'lsin.

**Qolgan audit toza chiqdi:** `env.example` da `settings.py` talab qiladigan
majburiy o'zgaruvchilarning hammasi bor (yo'qlari — S3, DigitalOcean va
`DB_*`/`REDIS_*` alternativ yo'llari, ular ataylab yopiq); production-shaklidagi
muhitda `check --deploy` toza; `collectstatic` build paytida
`APP_ENV=local` bilan yugursa ham `staticfiles` storage'i ikkala tarmoqda bir
xil (`HashedStaticFilesStorage`), ya'ni manifest farqi yo'q.

Runbookka T4 va T6 ham qo'shildi: birinchi ochilishda **ikki chiroq sariq
bo'lishi normal** (webhook rejimida dispatcher birinchi update'gacha, zaxira
esa birinchi zaxiragacha) va to'xtagan xabarlar sahifasi kundalik ish
bo'limida.

**PR #110 review ikki topilma berdi va birinchisi mening tuzatishim yasagan
YANGI nuqson edi.** Buni alohida yozib qo'yaman, chunki saboq aniq: nosozlikni
tuzatayotganda o'sha yo'ldagi **boshqa** foydalanuvchini unutish oson.

1. **P1 — `chown` cron logini o'ldirardi.** Runbookdagi cron qatorlari
   `>> backups/cron.log` bilan yozadi, va bu redirectni **host shelli**
   `ubuntu` ostida, Docker ishga tushmasdan **oldin** ochadi. Men `backups/`
   ni uid 10001 ga berib, `ubuntu` ni o'sha papkadan chiqarib yubordim —
   ya'ni redirect yiqilib, zaxira buyrug'i **umuman ishga tushmasdi**. Bu
   asl nuqsondan ham yomon holat: hech narsa yugurmaydi va sababni yozadigan
   log ham yo'q. Log `deploy/backup-cron.log` ga ko'chirildi — u zaxira
   artefakti emas, shuning uchun zaxira papkasida turishi ham kerak emas edi.
2. **P2 — tavsiya har doim `chown deploy/backups` deb yozardi.** `--output`
   boshqa papkani ko'rsatganda, disk to'lganda va fayl tizimi read-only
   bo'lganda bu **noto'g'ri** maslahat edi. Noto'g'ri tavsiya tavsiyasizlikdan
   yomonroq: operator uni bajaradi, muammo davom etadi va endi u xato
   matniga ham ishonmaydi. Endi tavsiya `errno` ga qarab tanlanadi
   (`ENOSPC` → `df -h`, `EROFS` → `mount`, `EACCES` → egalik, `EEXIST` →
   `ls -la`) va bind mount bo'lmagan yo'l uchun **o'sha yo'l** ko'rsatiladi.

Ikkinchisida nozik qism bor: konteyner ichida yo'l `/app/backups`, ammo
`chown` **host** papkasiga qilinadi. Konteyner ichidagi yo'lni ko'rsatish
bajarib bo'lmaydigan buyruq bergan bo'lardi, shuning uchun bind mount alohida
aniqlanadi. Buyruq matnlaridagi yo'l POSIX shaklida — ular Linuxda
bajariladi, Windows'dagi `Path` esa teskari chiziq qo'yardi.

Review tuzatishi uchun yana uch sabotaj: hamma sababga bitta chown,
bind mountga konteyner yo'li, read-only'ni huquq muammosi deb qarash —
uchalasi ham ushlandi.

- Branch: `claude/deploy-preflight`
- Test holati: to'liq suite **1694/1694 OK** (skipped=41); yangi
  `core/test_backup_target.py` (14)
- Migratsiya: yo'q
- Davom etilishi kerak: deploy owner qo'lida — AWS konsolidagi qadamlar
  (EC2, Elastic IP, DNS, security group) va `.env` dagi sirlar men
  kirmaydigan joy

---

## 2026-09-12 [Claude]: T6 — dead-letter replay

PR #101 dead-letter'ni **qurdi** va u yerda to'xtadi: urinishlari tugagan
xabar `failed` bo'lib navbatda abadiy o'lik yotardi, uni qaytarishning yagona
yo'li SQL yozish edi. `05-launch-ops.md` §2 buni ikki joyda ochiq qarz deb
yozgan: «Outbox replay auditlanmagan, chunki bunday amal hali mavjud emas.»
Ikkalasi ham yopildi.

Yuza: `/backoffice/control/dead-letter/`. Owner terminal qatorlarni ko'radi
(kimga, qanday xabar, qanday nosozlik, nechta urinish), tanlaydi, sabab
yozadi va navbatga qaytaradi.

**Ikki navbat bitta modulda.** `bot.TelegramOutbox` (DM) va
`classbook.TelegramGroupDelivery` (guruh) alohida modellar, ammo bu amal
uchun bir xil shaklda. Qayta urinish siyosati allaqachon ikkisi uchun bitta
(`bot/retry_policy.py`) — replay ham shunday bo'lishi kerak edi, aks holda
bittasi tuzatilib ikkinchisi eskirib qolardi.

**Idempotentlik sahifa holatida emas, shartli `UPDATE` da:** qator faqat
`WHERE status='failed'` bo'lganda qaytadi. Ikki brauzer oynasi bir vaqtda
bossa ham xabar bir marta ketadi.

**Urinish hisoblagichi nolga qaytadi** — aks holda qaytarilgan xabar birinchi
transient xatoda darhol yana dead-letter bo'lardi va amal amalda hech narsa
bermasdi. `last_error`/`failure_kind` tozalanadi (pending qatorda eski
nosozlik matni chalg'itadi), ammo ular **audit yozuvining `before`
snapshotida** saqlanadi — «nima uchun o'lgan edi» savolining javobi faqat shu
yerda qoladi.

**`permanent` uchun ikkinchi tasdiq, to'siq emas.** Foydalanuvchi botni
bloklagan yoki bot guruhdan chiqarilgan qatorni qaytarish faqat rate
budjetini yeydi. Baribir taqiqlanmaydi: blok yechilgan bo'lishi mumkin va
buni faqat owner biladi.

**Nazorat yugurishi — 9 sabotaj, boshida 7 tasi ushlandi, ikkitasi o'tib
ketdi.** Ikkala bo'shliq ham haqiqiy edi:

1. **No-op tarmog'i umuman testlanmagan.** `if result.total_replayed:` ni
   olib tashlaganda hech bir test qizarmadi. Sabab: mening
   «ikkinchi POST audit yozmaydi» testim yuzaning bu tarmog'iga **yetib
   bormasdi** — qator birinchi replaydan keyin `pending` bo'ladi, ya'ni
   sahifada ko'rinmaydi va forma tanlovni umuman qabul qilmaydi. Ikki xil
   himoya bir xil natija berardi va men ikkinchisini sinaganman deb
   o'ylagandim. Poygani tabiiy yo'l bilan yasab bo'lmaydi, shuning uchun
   servis natijasi almashtiriladi: tekshirilayotgan narsa yuzaning qarori.
2. **Umumiy chegara testi yolg'on yashil edi.** `visible_rows()` har navbatni
   alohida `[:limit]` bilan qirqadi, ya'ni faqat DM qatorlari bo'lgan
   fixture'da oxirgi umumiy chegarani olib tashlash **hech narsani
   o'zgartirmasdi**. Chegara faqat ikki navbatda ham qator bo'lganda ma'no
   kasb etadi — test shunday qayta yozildi.

Tuzatishdan keyin 9/9 ushlandi.

**PR #109 review yana bitta topilma berdi va u ham haqiqiy edi.** `permanent`
soni alohida `COUNT` bilan olinardi, keyin bitta `UPDATE` qatorlarni
qaytarardi. Ikkala so'rov orasida qator holatini boshqa tranzaksiya
o'zgartirsa, `COUNT` uni sanagan, `UPDATE` esa o'tkazib yuborgan bo'lardi —
ya'ni owner ko'rgan ogohlantirish va `SystemAuditEvent.after["permanent"]`
**sodir bo'lmagan** ishni bildirardi. Audit ledgeri uchun bu qabul qilib
bo'lmaydi: yozuv ishonchli bo'lmasa, uning butun maqsadi yo'qoladi.

Endi ikkita `UPDATE`: birinchisi permanent qatorlarni qaytaradi, ikkinchisi
qolganini. Har son o'zining `UPDATE` idan keladi, ya'ni u aynan **o'zgargan**
qatorlarni bildiradi. Ikkinchi so'rov `status='failed'` bo'yicha filtrlagani
uchun birinchisi tekkanlarini avtomatik chetlab o'tadi — ikki marta sanash
yo'q. Qulf kerak emas: har `UPDATE` ning o'zi atomik. Nazorat yugurishi ikki
sabotaj bilan tasdiqladi (11/11).

**Chegara sozlamada:** `BotRuntimeSettings.dead_letter_replay_limit` (default
200) sahifa nechta qator ko'rsatishini ham, bitta amal nechtasiga tegishini
ham belgilaydi. Ortiqcha qator bo'lsa sahifa buni aytadi — aks holda owner
«hammasini qaytardim» degan xato xulosa chiqarardi.

Yo'lda ikki eskirgan da'vo ham tuzatildi: `bot/retry_policy.py` dagi
`KIND_CONFIG` izohi «(replay amali hali yo'q)» deb turgan edi, Control
Center'dagi «Keyingi qatlam» bloki esa allaqachon qurilgan to'rt narsani
(feature flag, mutation audit, worker heartbeat, ReleaseRecord) hali
ulanmagan deb ko'rsatardi.

Brauzerda tekshirildi: uchta terminal qator yaratildi, `permanent` ni
tasdiqsiz qaytarishga urinildi — **rad etildi** (qator tegilmadi, ledgerga
yozilmadi); tasdiq bilan ikkitasi qaytdi, ogohlantirish chiqdi, audit tarixi
sabab va aktor bilan yozildi. Sinov ma'lumotlari o'chirildi.

- Branch: `claude/t6-dead-letter-replay`
- Test holati: to'liq suite OK; yangi `bot/test_dead_letter.py` (39)
- Migratsiya: `bot.0010` — additive
- Davom etilishi kerak: serversiz navbat tugadi. Qolgan bandlar owner
  tanlovini (T3/T8), o'lchovni (T5) yoki serverni (T7) kutadi

---

## 2026-09-12 [Claude]: T4 — bot observability

Auditdagi uchinchi bo'shliq: «Launch kuni bot holatini ko'rsatadigan hech narsa
yo'q.» Outbox navbati Control Center'da ko'rinardi, **kiruvchi** yo'l esa
butunlay jim — ya'ni «bot tirikmi?» degan savolga javob beradigan yagona usul
botga yozib ko'rish edi, va bu javob **xabar yuborishni** talab qilardi.

Endi Control Center'da `telegram_dispatcher` chirog'i bor: tiriklik, javob
vaqti (o'rtacha va p95) va xato ulushi. Probe hech narsa yubormaydi — faqat
jarayonning o'zi yozgan `WorkerHeartbeat` ni o'qiydi.

**Dizayndagi eng muhim qaror — tiriklikni trafikdan ajratish.** Eng tabiiy
yechim «oxirgi update vaqti = sog'liq» bo'lardi va u **har tongda yolg'on
qizil** berardi: tunda hech kim yozmasa sog'lom bot o'lik ko'rinadi. Shuning
uchun tiriklik `last_seen_at` dan o'qiladi (uni flush sikli trafikdan qat'i
nazar yozadi), `detail["last_update_at"]` esa faqat foydalanuvchi faolligini
ko'rsatadi va **sog'liq signali sifatida ishlatilmaydi**.

**O'lchovning narxi.** `DispatcherMetrics` faqat xotiraga yozadi (lock +
`deque`), DB'ga esa sikl bo'yicha bitta yozuv boradi. Sabab o'lchangan: jonli
darsda 50 o'quvchi bir vaqtda «Keldim» bosadi va har update uchun bitta
`UPDATE` o'lchovning o'zini nosozlik manbasiga aylantirardi. Shart testda
qulflangan — `MeasurementCostTests` `SimpleTestCase` da yuguradi, ya'ni **DB
so'rovi taqiqlangan**: kimdir o'lchov yo'liga yozuv qo'shsa test o'z-o'zidan
yiqiladi.

**Ikki rejim, ikki yo'l.** Polling'da uzoq yashovchi event loop bor → `asyncio`
sikli yozadi. Webhook'da har so'rov o'z loop'ini ochib yopadi → yozuv
update'ga ilashadi, ammo oraliqqa bir marta. Sikl `aiogram` ning
`startup`/`shutdown` hodisalariga ulangan, `runbot` yoki `run_bot.py` ga emas:
ikkita polling kirish nuqtasi bor va har biriga qo'lda ulash bittasini unutish
yo'li.

**Yo'lda yopilgan ikki soxta-yashil:**

1. **Rejali to'xtatish.** `shutdown` da `stopped_at` yoziladi — ammo o'sha
   yozuvning `last_seen_at` i **yangi**, ya'ni yosh bo'yicha bot tirik bo'lib
   ko'rinardi. Probe bayroqni yoshdan **oldin** ko'radi. Bot qaytib ko'tarilsa
   bayroq o'z-o'zidan yo'qoladi (buning uchun alohida test bor).
2. **Sozlama o'zini nosozlikka aylantirishi.** Eskirish chegarasi sozlanuvchi,
   ammo probe uni jarayon **o'zi ishlatayotgan** yozuv oralig'idan ikki baravar
   pastga tushirmaydi. Aks holda owner `metrics_flush_seconds` ni 300 qilsa,
   chegara 120 bo'lib qolib chiroq abadiy sariq bo'lardi. Oraliq heartbeat'dan
   o'qiladi, sozlamadan emas: owner bir daqiqa oldin o'zgartirgan qiymat hali
   kuchga kirmagan bo'lishi mumkin.

**PR #108 review ikki topilma berdi, ikkalasi ham haqiqiy:**

1. **P1 — webhook rejimida tiriklik trafikka bog'langan qolgan.** Men
   polling uchun «trafiksizlik nosozlik emas» qoidasini yozdim va
   productionning **default** rejimida (`TELEGRAM_MODE` local'dan tashqarida
   `webhook`) uni buzdim: webhook'da alohida bot jarayoni yo'q, yozuvni faqat
   update olib keladi, ya'ni yangi deploy «hech qachon ishga tushmagan»
   bo'lib ko'rinardi va jim tun chiroqni qizil qilardi. Endi probe rejimga
   qarab o'qiydi: polling'da yosh tiriklik (RED mumkin), webhook'da
   o'lchovning yangiligi (eng yomoni AMBER). Yo'qolgan signal o'rniga
   amal qilinadigan yangisi qo'shildi — webhook'da hech qachon update
   kelmagan bo'lsa AMBER, bu odatda webhook ro'yxatdan o'tmaganini bildiradi.
   Yo'lda uchinchi yolg'on qizil ham yopildi: oynadan eski `p95`/xato ulushi
   endi rang bermaydi, chunki raqam o'zi tasvirlayotgan oyna tugagach
   shunchaki tarix.
2. **P2 — tartib tuzatishi chegaradan chiqardi.** `red = amber + 1` xato
   foizida ishlamaydi: ikkala chegara ham 0–100 oralig'ida, ya'ni ikkisi 100
   bo'lib kelsa RED 101 ga chiqardi. 101% xato kuzatilishi mumkin emas,
   demak chiroq xato sababli hech qachon qizil bo'lmasdi — tuzatishning o'zi
   ko'r nuqta yasagan bo'lardi. Endi uch bosqich: RED ni ko'tarish → bo'lmasa
   AMBER ni tushirish → bo'lmasa juftlikni defaultga qaytarish.

**Nazorat yugurishi — 14 ta sabotaj, 14 tasi ushlandi** (9 tasi birinchi
yozuvda, 5 tasi review tuzatishlari uchun: webhook yoshini tiriklik deb
o'qish, oynadan eski p95 va xato ulushi bilan rang berish, rejimni sozlamadan
o'qish, tartib tuzatishida chegarani e'tiborsiz qoldirish).

**Birinchi yozuvdagi 9 sabotaj.** `stopped_at` ni yoshdan
keyinga surish, tiriklikni update vaqtidan o'qish, flush poli'ni olib tashlash,
xato foizi namuna polini o'chirish, o'lchovni identity ichiga kiritish, o'lchov
yo'liga DB yozuvi qo'shish, oynani e'tiborsiz qoldirish, lifecycle hooklarini
olib tashlash va maydonni formadan chiqarish — har biri kamida bitta testni
qizartirdi. Birinchi yugurishda 6-sabotaj «tasdiqlanmadi» deb chiqdi, ammo
nuqson **tekshiruv skriptida** edi: yangi matn eskisini ichiga olgani uchun
«eski matn yo'q» sharti hech qachon bajarilmasdi. Qayta yugurtirildi.

**Sozlamalar (owner qoidasi).** Yozuv oralig'i va o'lchov oynasi
`bot.BotRuntimeSettings` da; chiroqning oltita chegarasi (bot belgisi, javob
vaqti, xato foizi — har biri AMBER/RED) `core.OperationalSettings` da. Hammasi
`/backoffice/control/runtime-settings/` da, T0/T2 bilan bir sahifada.
`MAX_SAMPLES` va `MIN_ERROR_SAMPLES` ataylab sozlamada **yo'q**: biri xotira
kafolati, ikkinchisi statistik to'r (bittadan bitta xato 100% bo'lib qizil
chiroq berardi) — ikkalasi ham owner uchun ma'noli operatsion savol emas.

**Flag ataylab qo'shilmadi:** «kuzatuvni o'chirish» flagi chiroqni qizil
qilardi (heartbeat yo'q = bot o'lik), ya'ni o'chirish nosozlikdan farq
qilmasdi. Yuk muammo bo'lsa to'g'ri knob — oraliqni oshirish, va u sozlamada
bor.

**Chiroq `critical` emas, `high`:** `/readyz` faqat critical probe'larni
yugurtiradi va bot ishlamayotgani web instance trafik qabul qila olmasligini
bildirmaydi. Shu sabab `telegram-dispatcher` `EXPECTED_WORKERS` ga ham
qo'shilmadi — bitta uzilish ikkita qizil chiroq bermasligi kerak.

**T5 uchun asos tayyor.** Reja T5 ni «o'lchanmaguncha past prioritet» deb
yozgan edi. `MetricsMiddleware` identity'dan **tashqarida** turadi, ya'ni p95
identity'ning 3 DB so'rovini ham qamrab oladi. Endi T5 ni ochishdan oldin
haqiqiy raqam bor — va band hamon o'sha raqam ko'rilmaguncha ochilmaydi.

Jonli tekshiruv (dev bazasida, Telegram'ga ulanmasdan): sikl ishga tushmasdan
AMBER «hech qachon ishga tushmagan» → 30 update o'lchangach GREEN «oynada 30
update, p95 34.2 ms» → rejali to'xtatishdan keyin «ataylab to'xtatilgan
(halokat emas)». Tekshiruv qatori o'chirildi.

- Branch: `claude/t4-bot-kuzatuvi`
- Test holati: to'liq suite OK; yangi `bot/test_metrics.py` (28) va
  `core/test_dispatcher_probe.py` (36)
- Migratsiya: `bot.0009`, `core.0003` — ikkalasi ham additive
- Davom etilishi kerak: **T6** (dead-letter replay). Brauzerda ko'rilmadi —
  sahifa owner login'ini talab qiladi; render server tomonida test bilan
  tasdiqlangan

---

## 2026-09-11 [Claude]: T2 — oldinga qaragan eslatmalar (`PARTIAL`)

Auditdagi ikkinchi bo'shliq: 11 ta bildirishnoma triggeri bor va **hammasi
reaktiv**, ya'ni bot hech qachon birinchi gapirmaydi.

**Rejadagi uchta eslatmadan ikkitasi ma'lumot modelida umuman yo'q ekan** va
ular taxmin qilinmadi:

- «Darsingiz bir soatdan keyin» — hech qayerda **rejalashtirilgan dars vaqti
  saqlanmaydi**. `Cohort.start_date` kurs boshlanishi, `attendance_date`
  o'tgan darsning yozuvi; jonli dars `/dars N` bilan ad-hoc boshlanadi.
  Tekshirdim: `courses/classbook/cohorts/bot` dagi **har bir** `DateTimeField`
  `auto_now_add`/`auto_now` yoki «tekshirilgan vaqt» — ya'ni hammasi o'tmish
  yozuvi, birorta ham rejalashtirilgan kelajak vaqti emas.
- «Vazifa muddati ertaga» — `Assignment` da muddat maydoni **yo'q** (faqat
  lesson, title, description, max_xp).

Ikkalasi ham mahsulot qaroriga bog'liq (jadval haftalik takrorlanuvchimi;
muddat nisbiymi yoki absolyut), shuning uchun rejaga ikki yangi owner savoli
qo'shildi.

**Qurilgani:**

1. **O'qituvchi navbati eslatmasi** (`users/reminder_service.py`) — uzoq
   tekshirilmagan topshiriqlar haqida **kuniga bitta yig'ma** xabar. Har
   topshiriq uchun alohida emas: o'nta topshiriq o'nta bildirishnoma bo'lsa,
   u o'qituvchining haqiqiy ishidan ko'ra ko'proq shovqin yasardi. Navbat
   bo'shagach o'z-o'zidan to'xtaydi. Scope canonical funksiyadan
   (`core/access.py::teacher_course_queryset`) — A0b/1 aynan shu
   nusxalanishda buzilgan edi.
2. **To'lov eslatmasi oynasi sozlamaga ko'chirildi.** U allaqachon bor edi,
   lekin `users/notification_service.py` da `days_left in {3, 1, 0}` bo'lib
   qotib turardi — ya'ni «necha kun oldin eslatamiz» degan mahsulot qarorini
   o'zgartirish uchun deploy kerak bo'lardi (owner qoidasiga zid).
3. **Jim soatlar — yo'lda topilgan haqiqiy nosozlik.** Obuna eslatmasi kunlik
   lifecycle ishi bilan **soat 03:05 da** yaratiladi va outbox uni o'sha
   zahoti yuborardi: o'quvchi tunda DM olardi. Endi eslatma turidagi qatorlar
   jim soatlarda navbatdan **olinmaydi**. Ataylab hech narsa yozilmaydi
   (`next_attempt_at` surilmaydi): qator joyida qoladi va ertalab o'z-o'zidan
   oqimga qaytadi — aks holda owner sozlamani o'zgartirganda eskirgan
   rejalashtirish qolib ketardi. Hodisaga javob beruvchi xabar (chek
   tasdiqlandi, vazifa baholandi) hech qachon kechiktirilmaydi; Classbook
   guruh navbati esa umuman boshqa jadvalda, ya'ni jonli darsga tegmaydi.

Sozlamalar `users.ReminderSettings` da va T0 bilan **bir sahifada**
(`/backoffice/control/runtime-settings/`), admin'da faqat o'qish uchun.
Yoqish/o'chirish esa `core/flags.py` da (`reminder_payment_due`,
`reminder_teacher_review`) — sozlamada `enabled` maydoni yo'q, effective
policy manbasi bitta.

**PR #107 review uchta topilma berdi, uchalasi ham haqiqiy:**

1. **P1 — `subscription` kategoriyasi jim soatlarga kirmasligi kerak edi.**
   Men to'lov eslatmasini `reminder` ga ko'chirdim, lekin `subscription` ni
   jim ro'yxatda qoldirdim. Holbuki o'sha kategoriyani **hodisa xabarlari**
   ham ishlatadi: chek tasdiqlandi/rad etildi (`receipt_service`), obuna
   muzlatildi/faollashtirildi (`signals`), guruh o'zgardi
   (`membership_service`). Ya'ni o'zim yozgan qoidaga zid chiqdim — chek
   tasdig'i ertalabgacha ushlanardi.
2. **P2 — `streak` ham chiqarildi.** Seriya undashi vaqtga bog'langan: u
   yarim tungacha ulgurish haqida. Ertalabgacha ushlansa, o'quvchi allaqachon
   uzilgan seriyani saqlash haqida xabar olardi — kechikkan emas, **noto'g'ri**
   xabar. Ro'yxat endi faqat `("reminder",)`.
3. **P2 — yuborish soati sozlanuvchi emas edi.** `TEACHER_REVIEW_HOUR` faqat
   env'dan o'qilardi va Celery beat jadvali process ishga tushganda bir marta
   o'qiladi, ya'ni soatni o'zgartirish uchun worker restarti kerak bo'lardi —
   owner qoidasiga zid. Endi beat **har soat** uyg'onadi, task esa o'zi
   sozlamadagi soatni tekshiradi; `--soat-kutma` bayrog'i qo'lda yugurtirish
   uchun.

**Nazorat yugurishi testdagi bo'shliqni ham ochdi:** birinchi urinishda
`subscription` ni jim ro'yxatga qaytarganimda **hech bir test qizarmadi** —
ya'ni P1 uchun qulf yo'q edi. Ikki test qo'shildi (`subscription` va `streak`
hech qachon ushlanmaydi), shundan keyin sabotaj to'g'ri ushlandi.

- Branch: `claude/t2-eslatmalar`
- Migration: `users.0020` va `users.0021` — yangi `ReminderSettings` jadvali,
  yuborish soati maydoni va
  `Notification.category` ga `reminder` qiymati qo'shildi (choices
  o'zgarishi, mavjud qatorlarga tegmaydi).
- Test holati: to'liq suite — **1570/1570 OK (skipped=40)**, 171s. Yangi
  `users/test_reminders.py` — 28 test. Nazorat yugurishi: jim soatlar sharti
  va sozlamadan o'qish olib tashlanganda 2 test qizardi (sabotaj grep bilan
  tasdiqlandi).
  `check --fail-level WARNING` 0 issue, migration drift yo'q, sahifa `302`
  (owner gate), CSS klass testi yashil.
- Davom etilishi kerak: brauzerda ko'rish **qilinmadi** — Chrome kengaytmasi
  shu payt uzilgan edi. Sahifa test klienti orqali render qilinib, 15 maydon
  va uch forma tekshirildi. Keyingi band — **T4** (bot observability).

## 2026-09-11 [Claude]: T1 — rolga mos doimiy klaviatura

Auditda o'lchangan birinchi bo'shliq yopildi: 23 ta slash buyruq bor edi,
doimiy klaviatura esa yo'q. Hujjatning o'z vizyonida auditoriya «kompyuter
ishlatmaydigan» deb yozilgan, ammo undan `/davomatim` ni eslab qolish talab
qilinardi.

Rollar: student (Darslarim / Davomatim / To'lov / AI), teacher (Guruhlarim /
Baholash / AI / Yordam), admin (Statistika / Cheklar / Guruhlarim / Baholash),
linked (Kursga yozilish / Yordam). Har rolda to'rtta amal va `⌨️ Yopish`.

**Nusxa yozilmadi.** Tugma mavjud handlerga *stacked dekorator* bilan ulandi —
`@router.message(Command("darslarim"))` ustiga `@router.message(F.text ==
BTN_COURSES)`. Bitta funksiya, ikki kirish yo'li; parity qurilish jihatidan
kafolatlangan, uni alohida tekshirish ham shart emas.

**Ikki qaror sabab bilan:**

1. **Guestga klaviatura qo'yilmaydi.** Telegramda chatda bir vaqtda faqat
   bitta reply klaviatura bo'ladi — yangisi eskisini almashtiradi. Guest
   oqimida `request_contact` tugmasi ishlatiladi; ish stoli klaviaturasi
   qo'yilsa, ro'yxatdan o'tish o'rtasida telefon tugmasi yo'qolib qolardi.
2. **Klaviatura alohida ikkinchi xabar bilan.** Bitta xabarda bitta
   `reply_markup` bo'ladi, xush kelibsiz xabari esa inline menyuni ko'taradi.

**Yo'lda tuzatilgan parity nuqsoni:** inline «Darslarim» (`ws:courses`) buyruq
varianti beradigan kurs tugmalarini bermasdi — bitta amal ikki yuzada ikki xil
javob berardi. Endi uchala yuza bir xil.

**Nazorat yugurishi testning o'zidagi nuqsonni topdi.** «O'lik tugma yo'q»
testi handlerlarni introspeksiya qiladi. Birinchi variantda bitta tugma
handleri olib tashlanganda test **yashil qolaverdi**: routerda `F.text` kabi
keng filtrlar bor (vazifa javobi, AI suhbati) va ular har qanday matnga rost
qaytaradi, ya'ni har tugma «handlerli» bo'lib ko'rinardi. Filtr endi
aniqlashtirildi — matn aynan shu tugmaga mos kelishi **va** o'zgartirilgan
matnga mos kelmasligi tekshiriladi. Shundan keyin sabotaj to'g'ri ushlandi.

- Branch: `claude/t1-doimiy-klaviatura`
- Migration: yo'q.
- Test holati: to'liq suite — **1540/1540 OK (skipped=40)**, 88s. Yangi
  `bot/test_workspace_keyboard.py` — 10 test (rol to'plamlari, guest uchun
  `None`, tugma soni chegarasi, o'lik tugma yo'qligi, klaviatura ikkinchi
  xabarda kelishi).
  `check --fail-level WARNING` 0 issue, migration drift yo'q, `scan_secrets` toza.
**PR #106 review ikkita haqiqiy nuqson topdi:**

1. **P1 — tugma vazifa javobi bo'lib ketardi.** Vazifa kutayotgan o'quvchi
   «Klaviaturani yopish» yoki «Yordam» bosganda o'sha matn javob sifatida
   topshirilardi va pending action tozalanardi. Sabab router tartibi:
   onboarding workspace'dan keyin ulanadi, workspace'dagi `AwaitingAssignment()`
   esa buyruq bo'lmagan har qanday matnni qabul qilardi. Tuzatish filtrga
   qo'shildi (`~F.text.in_(ALL_BUTTON_LABELS)`) — router tartibiga bog'liq
   bo'lmasin va kelajakdagi tugmalar uchun ham amal qilsin.
2. **P2 — ro'yxatdan o'tgan zahoti klaviatura qo'yilmasdi.** Kontakt orqali
   ro'yxatdan o'tish `ReplyKeyboardRemove()` bilan tugardi, `/start auth_*`
   yo'li esa umuman qo'ymasdi — ya'ni navigatsiya yaxshilanishi aynan eng
   muhim daqiqada, birinchi kirishda ishlamasdi. Ikkala yo'l ham tuzatildi.

- Davom etilishi kerak: klaviatura **haqiqiy Telegramda sinalmagan** — bu
  ownerning telefon QA qadami (`A5` sign-off'ining bir qismi). Lokal
  `manage.py runbot` haqiqiy token talab qiladi va botni jonli javob
  beradigan holatga keltiradi, shuning uchun agent uni o'zi yugurtirmadi.
  Keyingi band — **T2** (oldinga qaragan eslatmalar).

## 2026-09-11 [Claude]: T0 — operatsion qiymatlar owner sozlamasiga ko'chirildi

Owner qoidasi (qotirib qo'yilgan qiymat yo'q) amalga oshirildi. Ikki singleton,
chunki bir modelga ikki domenni tiqish noto'g'ri uy bo'lardi:

- **`bot.BotRuntimeSettings`** (8 maydon) — `dm_batch_size`,
  `group_batch_size`, `poll_interval_seconds`, `lease_seconds`,
  `send_interval_ms`, `max_attempts`, `base_backoff_seconds`,
  `max_backoff_seconds`.
- **`core.OperationalSettings`** (3 maydon) — `backup_stale_after_days`,
  `queue_age_amber_minutes`, `queue_age_red_minutes`. T0 jadvalida faqat
  birinchisi bor edi; `_telegram_probe` ning qotirib qo'yilgan `60`/`15`
  daqiqasi ham qo'shildi — ular bir xil sinf va bittasini qoldirish sahifani
  o'z qoidasiga zid qilardi.

`SEND_INTERVAL_SECONDS` → `send_interval_ms` (millisekund): admin uchun qulay va
`0` ma'noli. Qiymat `resolved()` orqali o'qiladi — sozlama qatori bo'lmasa kod
defaulti, chegaradan chiqqan qiymat esa xavfsiz oraliqqa **qisiladi**. Sabab:
validator faqat formani qo'riqlaydi, `update()` va fixture uni chetlab o'tadi,
owner esa sozlamani jonli dars kunida o'zgartiradi.

Siyosat sikl boshida **bir marta** o'qilib pastga argument sifatida uzatiladi
(`plan_retry(..., policy=...)`, `_space_out_sends(policy)`). Aks holda
`send_interval_ms` har xabar uchun bitta DB so'roviga aylanardi — ya'ni
tezlikni boshqaradigan sozlamaning o'zi sekinlashtirish manbasi bo'lib
qolardi. `poll_interval_seconds` esa har siklda qayta o'qiladi: owner
o'zgartirganda worker restartini kutmaydi.

Yozish yuzasi `/backoffice/control/runtime-settings/` — majburiy sabab,
majburiy tasdiq, `SystemAuditEvent` va no-op yo'l. **Ikki model Django admin'da
faqat o'qish uchun**: admin orqali tahrirlash o'zgarishni izsiz qoldirardi,
ya'ni PR #103 review ko'rsatgan `AISettingsAdmin` nuqsonini takrorlardi. Buni
alohida test qulflaydi.

**Yo'lda UX auditidagi nuqson turi qaytarildi va ushlandi.** Yangi shablonda
`brand-note` klassi ishlatilgan, CSS'da esa u yo'q edi — xuddi 2026-09-05 dagi
`brand-logo-image--large` kabi. Xato **jim**: sahifa ochiladi, test yashil
turadi, faqat ko'rinish buziladi. Shu sabab tekshiruv avtomatlashtirildi:
`core/test_template_hygiene.py` endi backoffice shablonlaridagi har bir
`brand-*` klassi `brand-control.css` da aniqlanganini tekshiradi (`cc-*`
ataylab qamrovdan tashqarida — u boshqa faylda). Regexda Django tagini olib
tashlash shart bo'ldi, aks holda `brand-field--check{%` degan soxta "klass"
chiqardi; buni ham alohida nazorat testi qulflaydi.

- Branch: `claude/t0-sozlanuvchi-qiymatlar`
- Migration: `bot.0008`, `core.0002` — ikkisi ham yangi jadval, data migration
  yo'q, mavjud qatorlarga tegmaydi.
- Test holati: to'liq suite — **1527/1527 OK (skipped=40)**, 80s.
  Yangi `core/test_runtime_settings.py` — 25 test (o'qish/chegara, model
  validatsiyasi, iste'molchilar haqiqatan sozlamadan o'qishi, auditlangan yuza,
  admin faqat o'qish uchunligi). `core/test_template_hygiene.py` ga 2 test.
  Nazorat yugurishi: sikl sozlamani o'qimaydigan va probe chegarani
  sozlamadan olmaydigan qilib qaytarilganda **4 test** qizardi (sabotaj grep
  bilan tasdiqlandi).
  `collectstatic` 981 post-processed, `check --fail-level WARNING` 0 issue,
  migration drift yo'q.
- Brauzerda tasdiqlandi (Azurbek owner sifatida login qildi): ikkala forma ham
  chizildi, 11 maydon help-text bilan, dark mavzu joyida, konsol xatosi `0`,
  Control Center'dagi yangi havola to'g'ri manzilga boradi. Login'siz esa
  `302` — owner gate ishlaydi.
  **Brauzer tekshiruvi darhol foyda berdi:** birinchi ochilishda
  `OperationalError: no such table: bot_botruntimesettings` chiqdi — dev bazaga
  migratsiya qo'llanmagan edi. Test bazasi jadvalni o'zi yaratgani uchun butun
  suite yashil turardi va bu faqat sahifaga qarab turgan odamga ko'rinardi.
  `migrate` qo'llandi (ikkala migratsiya ham qo'shimcha, data migration yo'q).
- Davom etilishi kerak: `.claude/launch.json` dagi dev server yo'li o'tgan
  sessiya scratchpad'iga ishora qilardi (fayl mavjud emas edi, ya'ni preview
  umuman ko'tarilmasdi) — shu sessiyaga yangilandi, lekin keyingi sessiyada
  yana eskiradi. Doimiy yechim repo ichida kichik dev wrapper bo'lishi kerak.
  Keyingi band — **T1** (rolga mos doimiy klaviatura).

## 2026-09-11 [Claude]: Owner qoidasi — operatsion qiymat kodda qotirib qo'yilmaydi

Azurbek rejani ko'rib ikki ko'rsatma berdi va ikkalasi ham shu kommitda
bajarildi.

**1. «Qotirib qo'yiladigan qiymatlar qo'yma.»** Misoli: eslatma darsdan 1 soat
oldin yuborilsin degan qiymat kodda raqam bo'lib turmasligi kerak — u admin
panelidan o'zgartiriladigan sozlama bo'lishi kerak. Bu rejaning bitta bandiga
emas, **butun loyihaga** tegadigan qoida, shuning uchun u uch joyga yozildi:

- `rules-for-agents.md` §0 «Product authority va arxitektura doktrinasi» ga
  7-qoida bo'lib (mexanizm, chegara validatori, audit talabi va ikki istisno
  bilan);
- `telegram-bot-plan.md` 3-QISM ga «Kesuvchi talab» bo'limi bo'lib;
- yangi **T0** bandi bo'lib — qoida orqaga ham qaraydi.

Mexanizm yangi emas: `aicontrol.AISettings` naqshi (singleton, maydonda
`default=`, `help_text`, env faqat fallback) allaqachon aynan shuni qiladi.

**Ikki istisno ataylab yozildi**, aks holda qoida o'z ziddiga aylanardi:
protokol faktlari (Telegram 4096 belgisi, HMAC algoritmi) va kafolatni ushlab
turuvchi qo'riqchilar — masalan `MIN_RATE_LIMIT_DELAY_SECONDS`, u `retry_after=0`
kelganda issiq siklni to'xtatadi; uni `0` ga qo'yish mumkin bo'lsa sozlamaning
o'zi nosozlik yo'liga aylanadi.

**T0 o'zimning yaqinda yozgan kodimga ham qaraydi.** PR #101 da men
`SEND_INTERVAL_SECONDS = 0.05` ni qotirib qo'ydim va o'sha PR body'sining
o'zida «jonli darsda hamon 429 ko'rinsa, oraliqni oshirish kerak» deb yozdim —
ya'ni bu qiymat isbotlangan knob bo'lib chiqdi. T0 ro'yxatiga `BATCH_SIZE`,
`POLL_INTERVAL`, `MAX_ATTEMPTS`, backoff chegaralari, `LEASE_SECONDS` va
`BACKUP_STALE_AFTER_DAYS` ham kirdi.

**2. «Hali production qilmayapmizku, qurish davomida eski botimizni ishlataver
lokalda.»** Production bot tokeni savoli yopildi: qurish davomida mavjud
`@azureLMSbot` lokal polling bilan ishlatiladi. F10 qatori va rejadagi
savollar ro'yxati shunga moslandi; ochiq savol ikkita qoldi (F11/F12 tanlovi,
klaviatura qamrovi).

**Codex review uchta P2 topdi va uchalasi ham haqiqiy chiqdi:**

1. **`AISettings` ni audit naqshi deb ko'rsatish xato edi.** Kod bilan
   tekshirdim: `AISettingsAdmin` faqat `updated_by` yozadi,
   `backoffice_ai_control` singletonni to'g'ridan-to'g'ri saqlaydi — ikkisida ham
   sabab, tasdiq va `SystemAuditEvent` yo'q. Ya'ni uni ko'chirgan odam yana bitta
   auditlanmagan operatsion yuza yasardi. Naqsh ikkiga bo'lindi: **model shakli**
   `AISettings` dan, **mutation yuzasi** esa `core/views.py` dagi
   brend/landing/kill-switch yuzalaridan (ularda `change_reason`, tasdiq,
   `SystemAuditEvent` va no-op yo'l bor). Mavjud AI yuzalarini retrofit qilish
   alohida A2 qarzi sifatida ochiq yozildi.
2. **Ikki yoqish manbasi.** T2 da har eslatma turi uchun sozlamada `enabled`
   maydoni **va** `core/flags.py` da flag bo'lishi ko'rsatilgan edi — ikkisi
   bir-biriga zid bo'lib, owner qaysi qiymat amalda ekanini aniqlay olmasdi.
   Bo'linish aniqlandi: **vaqt/limit → sozlama, yoqilgan/o'chirilgan → faqat
   flag.** Qoida §0.7 ga ham yozildi.
3. **T0 ro'yxatida `classbook/delivery.py:BATCH_SIZE = 10` yo'q edi.**
   `process_outbox_once()` guruh batch'ini DM
   batch'idan oldin oladi, ya'ni bu ham o'sha workerning jonli throughput
   chegarasi. Jadvalga qo'shildi.

- Branch: `claude/bot-reja-sozlanuvchi`
- Test holati: faqat hujjat o'zgarishi, kod tegilmagan.
  `AZURELMS_SKIP_ENV_FILE=1 GEMINI_API_KEY= TELEGRAM_BOT_TOKEN= APP_ENV=local
  python manage.py check --fail-level WARNING` — 0 issue.
- Davom etilishi kerak: T0 ni implement qilish (`bot.BotRuntimeSettings`), so'ng
  T1.

## 2026-09-11 [Claude]: Bot takomillashtirish rejasi — audit va T1–T8 taklifi

Azurbek so'rovi bilan botni keskin takomillashtirish rejasi ishlab chiqildi.
Reja alohida hujjat emas: `telegram-bot-plan.md` ga **3-QISM** bo'lib qo'shildi,
shunda bot rejasining yagona manbasi saqlanadi.

**Audit avval bir necha taxminni rad etdi** — bu bandlarga vaqt sarflanmaydi:
xato qatlami bor (`routers/__init__.py::error_boundary`), xabar uzunligi
boshqarilgan (`TG_MESSAGE_LIMIT = 4000`), holat restartga chidamli
(`BotPendingAction`, kodda bitta `StatesGroup` yo'q), va proaktiv kanal tayyor —
`users.Notification` → `bot/signals.py` → `TelegramOutbox`, navbat esa PR #101
dan keyin mustahkam. Ya'ni yangi xabar turi uchun kanal qurish kerak emas,
faqat trigger.

**Uchta haqiqiy bo'shliq o'lchandi:**

1. **Navigatsiya yo'q.** 23 ta slash buyruq, doimiy klaviatura **yo'q**
   (`ReplyKeyboardMarkup` faqat telefon ulashish uchun ishlatiladi). Hujjatning
   o'z vizyonida auditoriya "kompyuter ishlatmaydigan" deb yozilgan, ammo undan
   `/davomatim` ni eslab qolish talab qilinadi.
2. **Bot hech qachon birinchi gapirmaydi.** 11 ta xabar triggeri bor va
   hammasi allaqachon sodir bo'lgan voqeaga javob. Oldinga qaragan bitta xabar
   yo'q; beat jadvalida faqat ikki task (obuna lifecycle, streak undash).
   Jonli kurs uchun eng qimmatli xabar — "darsingiz bir soatdan keyin" — yo'q.
3. **Handler yo'lida metrika yo'q.** Outbox heartbeat bor, dispatcher'da hech
   narsa yo'q — launch kuni "bot sekinlashdimi?" savoliga o'lchov yo'q.

Sakkiz band taklif qilindi (T1 klaviatura, T2 oldinga qaragan eslatmalar,
T3 F12 teacher closeout, T4 observability, T5 identity keshi, T6 dead-letter
replay, T7 Mini App yuzasi, T8 F11 imtihon). Tavsiya: **T1 → T2 → T4 → T6** —
hech biri AWS'ni kutmaydi. Ownerga to'rt savol qoldirildi (eslatma ovozi,
F11/F12 tanlovi, production bot tokeni, klaviatura qamrovi).

Rejaga ataylab **kirmagan** ikki narsa yozildi: yangi AI imkoniyati (Gemini
kvotasi cheklovi) va `bot/services.py` ni 2 343 satrdan bo'lish (o'z-o'zidan
na o'quvchiga, na ownerga foyda bermaydigan churn).

Yo'lda hujjatning bitta eskirgan da'vosi tuzatildi: arxitektura tamoyillarida
"FSM ko'p bosqichli oqimlar uchun" deb turardi, amalda esa DB holati
ishlatiladi va bu yaxshiroq.

- Branch: `claude/bot-v2-reja`
- Test holati: hujjat o'zgarishi, kod tegilmagan. Tekshiruv uchun
  `AZURELMS_SKIP_ENV_FILE=1 GEMINI_API_KEY= TELEGRAM_BOT_TOKEN= APP_ENV=local
  python manage.py test bot classbook` — 198/198 OK (3 skip).
- Davom etilishi kerak: Azurbekning to'rt qaroriga javob; so'ng T1 dan boshlash.

## 2026-09-11 [Claude]: Telegram outbox 429 ni to'g'ri tushunadigan bo'ldi (F10)

`05-launch-ops.md` §1 "Telegram outbox gate" da 2026-08-15 dan beri ochiq turgan
band yopildi: atomik claim/lease qurilgan edi, **exponential retry/backoff va
terminal dead-letter** qolgan edi.

Ikkala navbat ham (`bot/outbox.py` DM va `classbook/delivery.py` guruh)
`except Exception` bilan hamma nosozlikni bir xil hisoblardi: `attempts += 1`,
qator darhol `pending`, keyingi sikl 15 soniyadan keyin. Uch urinishdan keyin
`failed` — abadiy. Bu uch xil noto'g'ri natija berardi, va birinchisi
**launch scenariysining aynan o'zi**:

- **`429 Flood control`.** Classbook darsi tugagach 50 o'quvchiga natija DM
  ketadi; sikl 25 ta `send_message` ni **orasiz** otardi, Telegram esa turli
  chatlarga ~30 xabar/sekund beradi. Ya'ni 429 kutilgan hol edi. Har 429 bitta
  urinishni yeb, xabar ≈45 soniyada `failed` bo'lib qolardi — o'quvchi
  natijasini **hech qachon** ko'rmasdi, sabab esa faqat bizning tezligimiz.
- **Foydalanuvchi botni bloklagan (`403`).** Uch urinish hech narsa bermaydi,
  faqat rate budjetini yeb navbatni sekinlashtiradi.
- **Tarmoq/`5xx`.** Backoff'siz uch urinish 45 soniyaga sig'adi — bir daqiqalik
  uzilish xabarni yo'qotadi.

Siyosat `bot/retry_policy.py` da **canonical** va ikkala navbat bittasini
ishlatadi (ilgari `classbook/delivery.py` o'zining `MAX_ATTEMPTS = 3` ini
yuritardi — mustaqil eskirishi mumkin edi). `429` urinish sarflamaydi va qator
Telegram aytgan vaqtga suriladi; permanent xato darhol dead-letter; qolgani
`30s → 1m → 2m → 4m` backoff bilan (jitter bilan — 50 qator bir vaqtda qaytib
yana 429 olmasin), 5 urinishgacha. Sikl ichiga ham oraliq qo'yildi (~20/sek).

`next_attempt_at` va `failure_kind` maydonlari ikkala modelga qo'shildi
(additive migration: `bot.0007`, `classbook.0002`). Control Center endi
`dead_permanent` va `waiting_backoff` ni alohida ko'rsatadi — "hech qachon
tuzalmaydi" bilan "o'zi tuzaladi" bitta son ostida turmasin.

- Branch: `claude/bot-outbox-retry`
- Test holati: to'liq suite — **1494/1494 OK (skipped=40)**, 189s.
  Yangi `bot/test_retry_policy.py` — 21 test; `classbook/test_delivery_worker.py`
  ga guruh navbati uchun 3 test. Mavjud ikki test yangi shartnomaga moslandi
  (nosoz qator endi **darhol** claim qilinmaydi — backoff kutadi) va ular
  o'zgarishning ma'nosini yozib qo'ydi.
  Nazorat yugurishlari: `429` urinish yeydigan qilib qaytarilganda **5 test**
  qizardi; review tuzatishlari qaytarilganda (401 → permanent va `UPDATE` dan
  backoff sharti olib tashlanganda) **4 test** qizardi. Har ikkisida sabotaj
  qo'llangani grep bilan tasdiqlandi.
  Review tuzatishlaridan keyin to'liq suite — **1498/1498 OK (skipped=40)**.
- Codex review botining ikki topishi **haqiqiy chiqdi** va tuzatildi:
  **(P1)** `TelegramUnauthorizedError` ni permanent deb belgilash noto'g'ri edi —
  noto'g'ri/eskirgan token bilan chiqilgan deploy har bir claim qilingan qatorga
  `401` beradi va butun navbat dead-letter bo'lib qolardi; tokenni tuzatish
  ularni qaytarmaydi, chunki replay amali hali yo'q. Endi u alohida `config`
  turi: urinish sarflamaydi, terminal bo'lmaydi, backoff bilan kutadi. To'xtab
  turgan navbat ko'rinadi (Control Center eng qadimgi pending uchun RED beradi)
  va tuzatilgach o'zi ketadi. **(P2)** backoff sharti faqat `SELECT` da edi;
  ikki replika orasida teshik qolardi — A qatorni olib tez `429` olsa va
  `next_attempt_at` ni kelajakka qo'yib qaytarsa, B o'zining eskirgan nomzod
  ro'yxati bilan faqat `status=pending` ni tekshirib uni darhol olardi. Shart
  endi shartli `UPDATE` da ham; nomzod tanlash alohida funksiyaga chiqarildi
  (`eligible_outbox_ids` / `eligible_group_delivery_ids`) — shunda ikkinchi
  qadamning himoyasini alohida test qilish mumkin.
- Davom etilishi kerak: F10 ning qolgan qismi — alohida production bot tokeni
  qarori (owner), public domenda Menu Button/commands tekshiruvi va haqiqiy
  webhook o'tkazish. Dead-letter bo'lgan qatorni owner qo'lda replay qiladigan
  tugma hamon yo'q — endi dead-letter mavjud, ya'ni replay mantiqiy keyingi ish.

## 2026-09-11 [Claude]: Media zaxirasi qurildi — va compose'dagi jim zaxira yo'qotuvchi nuqson topildi

`backup_db` faqat **bazani** olardi. Baza esa fayllarning o'zini emas, ularga
**yo'lni** saqlaydi: to'lov cheki, vazifa fayli, chat biriktirmasi va speaking
audiosi diskda turadi. Bitta serverda disk yo'qolsa baza tiklanadi, ammo har bir
`PaymentReceipt` qatori mavjud bo'lmagan faylga ishora qiladi — tiklash
**ishlagandek ko'rinadi**, aslida o'quvchining cheki ham, vazifasi ham qaytmaydi.
Lokal dev bazasida hozir ham 2.4 MB haqiqiy private media bor.

`core/media_backup.py` + `backup_media`/`restore_media`. Uch qaror sabab bilan:

- **Arxiv ichida `public/` va `private/` ajratilgan.** `PRIVATE_MEDIA_ROOT`
  ataylab `MEDIA_ROOT` dan tashqarida (A0b); arxiv ularni aralashtirsa, tiklashda
  bitta xato bilan hamma to'lov cheki public `/media/` ostiga tushib qolardi va
  Caddy ularni hech qanday tekshiruvsiz tarqatardi.
- **`extractall(filter="data")`.** Tar ichidagi nom `../..` bo'lishi mumkin;
  filtrsiz `extractall` uni aytganidek yozadi. Nazorat yugurishida filtr olib
  tashlanganda test darhol qizardi.
- **Joriy ildiz ustiga tiklash yo'q.** Arxivdan keyin yuklangan har bir yangi
  fayl jim yo'qolardi — tar faqat mos kelganini almashtiradi, yo'qolganini
  qaytarmaydi. `--into` bo'sh papka majburiy, qo'lda tartib runbookda.

Control Center'ga alohida `media_backup` capability'si qo'shildi (`high`, `critical`
emas — media zaxirasi eskirgani shu instance trafik qabul qila olmasligini
bildirmaydi, va zaxirasizlik uchun butun saytni `503` qilish nosozlikni
tuzatmaydi). Ikkita test aynan shuni qulflaydi: `.dump` yolg'iz o'zi media
chirog'ini yashil qilmaydi va aksincha.

**Yo'lda topilgan haqiqiy nuqson (PR #97 dagi o'z ishimda):**
`deploy/docker-compose.prod.yml` da `backups/` host papkasi app konteynerlariga
**mount qilinmagan** edi. `docker compose run --rm web python manage.py backup_db`
faylni ephemeral konteyner ichidagi `/app/backups` ga yozib, konteyner o'chishi
bilan yo'qotardi — ya'ni runbookdagi cron qatori har kuni muvaffaqiyatli ishlab
turgandek ko'rinib, aslida **bitta ham zaxira saqlamagan** bo'lardi. Buni faqat
tiklash kuni bilib qolgan bo'lardik. `- ./backups:/app/backups` qo'shildi.

- Branch: `claude/media-zaxirasi`
- Test holati: to'liq suite — **1470/1470 OK (skipped=40)**, 178s.
  Yangi `core/test_media_backup.py` — 23 test; ko'pi tiklash xavfsizligi haqida
  (traversal, public/private aralashmasligi, joriy ildiz ichiga mashq qilishni
  rad etish). Nazorat yugurishi: `filter="data"` olib tashlanganda traversal
  testi qizardi (sabotaj grep bilan tasdiqlandi).
  Haqiqiy smoke: lokal dev media'sidan arxiv olindi (public=1, private=2, 2.4 MB)
  va bo'sh papkaga mashq qilib tiklandi — `private/receipts/...` public bo'limga
  tushmadi.
- Davom etilishi kerak: **offsite nusxa yo'q** — zaxiralar o'sha EC2 diskida
  qoladi, disk yo'qolsa ular ham yo'qoladi. S3 ga ko'chirish AWS hisobi
  ochilgandan keyingi alohida ish.

## 2026-09-11 [Claude]: Classbook media testining ikki varianti solishtirildi — `main`dagi yechim qoldi

2026-09-10 dan qolgan yagona ochiq savol yopildi. Antigravity va Codex ayni bir
nosozlikni (PostgreSQL CI'da `InterfaceError: connection already closed`, 9 test)
bir-biridan bexabar ikki yo'l bilan tuzatgan edi; `main`ga Antigravityning
varianti tushgan, Codexning varianti esa arxivdagi `tracked.patch` da qolgan.

**Qaror: `main`dagi yechim qoladi** —
`classbook/tests.py` da `response.close()` o'rniga `response.file_to_stream.close()`.

Solishtiruv:

| | `main` (Antigravity) | Arxiv (Codex) |
|---|---|---|
| Yo'l | faqat fayl oqimi yopiladi, `request_finished` signali yuborilmaydi | test `TransactionTestCase` ga ko'chiriladi, `response.close()` qoladi |
| Narxi | yo'q | har testdan keyin 125 jadval `TRUNCATE` (+`reset_sequences`) |
| Tuzilishi | test qo'shnilari bilan `ClassbookViewTests` da qoladi | alohida sinf, fixture mixin takrorlanadi |
| Zaifligi | `file_to_stream` — Django ichki atributi | yo'q |

Ikkalasi ham ishlaydi, ya'ni tanlov narx bo'yicha: `TestCase` tranzaksiya bilan
ishlaydi va rollback qiladi, `TransactionTestCase` esa butun sxemani tozalaydi —
bu 1447 testli suite'da bekorga to'lanadigan vaqt. `file_to_stream` zaifligi
o'rniga sabab test ichiga izoh bilan yozildi: eng ehtimolli regressiya — kimning
ham bo'lsa buni "tozalab" `response.close()` ga qaytarishi, va o'shanda CI
PostgreSQL ishida 9 test qaytadan qizarishi.

Arxivdagi patch o'chirilmadi (`worktree-arxiv-2026-09-10/azurelms-codex-classbook/tracked.patch`) —
u endi bekor qilingan variant sifatida qoladi.

- Branch: `claude/classbook-test-qoldigi`
- Test holati: `AZURELMS_SKIP_ENV_FILE=1 GEMINI_API_KEY= TELEGRAM_BOT_TOKEN= APP_ENV=local python manage.py test classbook`
  — **38/38 OK (skipped=1)**; skip — `test_load.py` dagi PostgreSQL-only 50-parallel gate.
  Nazorat yugurishi: `file_to_stream.close()` o'rniga `response.close()` qo'yilganda
  SQLite'da suite yashil qoldi — ya'ni bu nosozlikni **faqat** CI'ning PostgreSQL
  ishi ushlaydi, va aynan shu sabab izoh kodga yozildi.
- Davom etilishi kerak: yo'q. Classbook kod tomoni yopiq; qolgan yagona gate —
  ownerning real Telegram guruh / Mini App va uch qurilmadagi sign-off'i.

## 2026-09-10 [Claude]: PostgreSQL zaxira va tiklash canonical servisga ulandi

Server PostgreSQL'da ishlaydi, `core/backup_service.py` esa faqat SQLite'ni
bilardi (`VACUUM INTO`). Ya'ni serverda zaxira olishning **canonical yo'li
umuman yo'q** edi: `backup_db` xato berardi, operator qo'lda `pg_dump` qilishga
majbur bo'lardi va Control Center backup probe'i doim qizil turardi — u faqat
`*.sqlite3` qidirardi, ya'ni har kuni zaxira olinib turgan taqdirda ham
"Zaxira topilmadi" derdi.

`core/pg_backup.py` qo'shildi, `backup_service.py` esa dispatcher bo'ldi.
Zaxira `pg_dump -Fc` bilan olinadi va **darhol** `pg_restore --list` bilan
tekshiriladi: `pg_dump` disk to'lganda yoki ulanish uzilganda yarim yozilgan
fayl qoldirib ketishi mumkin va buni faqat tiklash kunida bilib qolgan
bo'lardik; buzuq fayl o'chiriladi, "zaxira bor" degan yolg'on taassurot
qolmasin. Parol `PGPASSWORD` orqali uzatiladi — buyruq qatoriga qo'yilsa
`ps` chiqishida ko'rinib qolardi.

**Joriy baza ustidan tiklash ataylab qurilmadi.** U `pg_restore --clean
--if-exists` bilan ishlab turgan bazadagi hamma obyektni tashlab qaytadan
yozish degani; sinalmagan destruktiv yo'l falokat kunida birinchi marta
yugurtiriladigan kod bo'lardi va u ishlamasa na zaxira, na baza qoladi.
Servis buni aniq xabar bilan rad etadi va operatorga qo'lda buyruqni beradi
(`deploy/README.md` §6). Drill (`--into <yangi-baza>`) esa to'liq qurilgan —
GO checklistidagi "isolated restore" aynan shu.

Dockerfile'ga `postgresql-client` qo'shildi (usiz `pg_dump` konteynerda yo'q),
CI'ning `integration` ishiga esa klient vositalari majburlanadigan qadam —
runner image'i o'zgarganda testlar jimgina skip bo'lib, gate yolg'on yashil
qolmasligi uchun.

- Branch: `claude/postgres-backup-restore`
- Test holati: to'liq suite — **1447/1447 OK (skipped=40)**, 90s.
  `AZURELMS_TEST_FILE_DB=1` bilan `core.test_backup_restore core.test_pg_backup
  core.test_capability_probes` — 45/45 OK (10 skip, PostgreSQL-only).
  Yangi `core/test_pg_backup.py` — 19 test; PG qatlami lokalda skip bo'ladi,
  dalil CI `integration` ishidan keladi. Nazorat yugurishi: backup probe glob'i
  `*.sqlite3` ga qaytarilganda 2 test qizardi (sabotaj grep bilan tasdiqlandi).
- Davom etilishi kerak: drill'ning **o'zi** real serverda hali yugurtirilmagan;
  media zaxirasi (S3 versioning yoki volume snapshot) va offsite nusxa ochiq.

## 2026-09-10 [Claude]: AWS EC2 deploy tayyorgarligi — uchta blocker va fail-fast gate

Owner qarori bilan hosting AWS bo'ldi. Deployni **mumkin** qiladigan ish qilindi:
uchta haqiqiy blocker tuzatildi, `05-launch-ops.md` §1 da `PLANNED` bo'lib turgan
broker fail-fast gate qurildi va bitta EC2 mashinasida ishlaydigan to'liq stack
`deploy/` ga yozildi.

**Uchta blocker — hammasi audit paytida topildi, hech biri nazariy emas:**

- `USE_S3=True` bilan loyiha AWS S3 da **umuman ko'tarilmasdi**. Blok Spaces'ga
  qattiq bog'langan edi: region literal `'fra1'`, va `AWS_S3_ENDPOINT_URL` bo'sh
  bo'lsa `None.replace(...)` settings import paytidayoq `AttributeError` berardi.
- `MediaStorage` da `ACL='public-read'` qattiq yozilgan edi. Yangi AWS bucketida
  Object Ownership "Bucket owner enforced" bo'lib, ACL yuborilgan har qanday PUT
  `AccessControlListNotSupported` (400) bilan rad etiladi — har bir upload
  yiqilardi. Uni env bilan o'chirib ham bo'lmasdi: django-storages klass
  atributini settingsdan ustun qo'yadi (`BaseStorage.__init__` — `if not hasattr`).
- Telegram outbox `Procfile` da yo'q edi, holbuki §1 uni majburiy alohida process
  deb yozadi.

**Broker fail-fast gate** (`core/runtime_gate.py`): `APP_ENV != local` bo'lsa
cache/channel/broker manzili majburiy. Sababi jim degradatsiya — `VALKEY_URL`
unutilsa hech narsa yiqilmaydi, log toza qoladi, `/healthz` yashil turadi, lekin
har process o'z xotirasidagi cache va channel layerni ko'taradi: WebSocket xabari
processlar orasida yo'qoladi va `memory://` brokerga ketgan Celery taski processi
bilan birga o'ladi. Gate **konfiguratsiya**ni tekshiradi, ulanishni emas — aks
holda har bir `manage.py` chaqiruvi, CI va `collectstatic` ham real Valkey talab
qilardi. Broker manzili endi settingsda hisoblanadi va `celery.py` shundan oladi.

`deploy/`: `docker-compose.prod.yml` (PostgreSQL+pgvector, Valkey, web, worker,
beat, outbox, Caddy), `Caddyfile`, `env.example` va o'zbekcha runbook. Caddy
public media'ni ham tarqatadi (Django uni faqat `DEBUG=True` da beradi);
`private-media` volume'i Caddy'ga **ataylab** mount qilinmagan — unga yagona yo'l
ruxsat tekshiradigan Django view bo'lib qoladi (A0b).

CI'ga `docker build` qadami qo'shildi: ishlab chiqish mashinasida Docker yo'q,
shusiz Dockerfile'dagi xato birinchi marta deploy paytida chiqardi.

- Branch: `claude/aws-deploy-tayyorgarlik`
- Test holati: `AZURELMS_SKIP_ENV_FILE=1 GEMINI_API_KEY= TELEGRAM_BOT_TOKEN= APP_ENV=local python manage.py test`
  — **1428/1428 OK (skipped=30)**, 77s. Yangi `core/test_runtime_gate.py` — 17 test.
  Nazorat yugurishi: `collect_service_problems` doim `[]` qaytarilganda 3 test
  qizardi (sabotaj qo'llangani grep bilan tasdiqlandi).
  `check --fail-level WARNING` 0 issue, migration drift yo'q, `collectstatic` 981
  post-processed, `scan_secrets` toza.
- Davom etilishi kerak: (1) `core/backup_service.py` faqat SQLite biladi — production
  zaxira/tiklash `pg_dump` yo'li bilan hali ulanmagan, Control Center backup probe'i
  serverda AMBER bo'lib turadi; (2) Docker image lokalda qurib ko'rilmadi, birinchi
  haqiqiy build CI'da bo'ladi; (3) real EC2 deploy, Sentry/alerting va §9 dagi
  Production GO checklisti ochiq.

## 2026-09-10 [Claude]: Nuclear-program hujjatlari haqiqatga qarab audit qilindi

Worktree yopilgandan keyin `nuclear-program/` dagi da'volar kod, CI va git holati bilan
solishtirildi. Eskirgan yoki noto'g'ri 15 ta band tuzatildi; «8 required check», app ro'yxati,
Django 6.0.8 / Python 3.12.10 va Gemini model lifecycle da'volari esa tekshirilib **to'g'ri**
chiqdi — ularga tegilmadi.

**Tuzatildi:**

- O'chirilgan branchlarga havolalar: `codex/classbook-live-orchestrator` (launch-plan README + backlog),
  `codex/ux-context-closeout`, `claude/backoffice-landing-editor`, `claude/telegram-bot`.
- Classbook holati: PR #94 bilan `main`da; PostgreSQL 50-parallel gate **yopilgan** — `classbook/test_load.py`
  CI `integration` ishida yashil. Qolgan gate faqat real Telegram/Mini App owner sign-off.
- Full suite dalili to'rt joyda «PR #59 da 1013/1013 (skipped=23)» da qolib ketgan edi.
- «8 required check» ikki joyda «8 mantiqiy gate → 3 required check» ga aniqlashtirildi (branch
  protection'da aynan uchta context bor).
- 20-sentyabr checkpointi: `01-strategiya.md` §8 va `05-launch-ops.md` §9 ga 30-sentyabr rebaseline izohi.
- `rules-for-agents.md` §9: «faqat o'z PR'ingiz» qoidasi yozildi — AGENTS.md unga havola qilardi,
  lekin qoidaning o'zi §9 da yo'q edi. 2026-09-10 hodisasi misol sifatida qo'shildi.
- `rules-for-agents.md` §8 ga «Commit identity» bo'limi: repo-local `user.name=Codex` bo'lgani uchun
  har agentning commiti Codex nomida ko'rinadi.
- §10 ga hash qoidasi: `--amend` dan keyin `git log --oneline -1` bilan tasdiqlab yoz.
- §18: Claude imzosi `Opus 4.7` → `Opus 5`; Antigravity bo'limiga 2026-09-10 saboqlari.
- `project-context.md` §9: hujjatsiz qolgan 7 ta management command qo'shildi — `scan_secrets`,
  `audit_dependencies`, `record_release`, `release_decision`, `seed_demo`, `prune_ai_memory`,
  `send_streak_nudges`.

- Branch: `claude/nuclear-program-audit`
- Test holati: `AZURELMS_SKIP_ENV_FILE=1 GEMINI_API_KEY= TELEGRAM_BOT_TOKEN= APP_ENV=local python manage.py test`
  — **1411/1411 OK (skipped=30)**, 82s, `main` `da07d0c` ustida
- Davom etilishi kerak: repo-local git identity (`user.name=Codex`) Azurbek qaroriga qoldi.
  *(2026-09-11: `TransactionTestCase` masalasi hal qilindi — pastdagi yozuvga qarang.)*

## 2026-09-10 [Claude]: Worktree tartibi yopildi — bitta checkout, bitta branch

Azurbek qarori bilan `git worktree` tartibi bekor qilindi. To'rtta worktree papkasi
(`azurelms-codex`, `azurelms-codex-classbook`, `azurelms-codex-icons`,
`azurelms-codex-seventh`) o'chirildi va merge bo'lgan barcha branchlar tozalandi:
32 ta lokal, 44 ta remote branch. Endi `main` yagona branch, ish faqat
`C:\Users\azizb\Desktop\project\azurelms` checkout'ida `<prefiks>/<task>` branchlarida boradi.

Sabab — shu kuni ko'ringan real zarar: Antigravity `codex/classbook-live-orchestrator`
branch'iga to'g'ridan-to'g'ri push qilib, Codex'ning PR #94 ini merge qildi (AGENTS.md
buni taqiqlaydi), va ayni paytda Codex o'z worktree'sida **xuddi shu** Postgres test
muammosini boshqa yo'l bilan (`TransactionTestCase`) tuzatib o'tirgan edi — ikkalasi
bir-biridan bexabar. Marinebookdagi uchta commit hash'i ham amend'dan oldingi holatda
qolib ketgan edi (`f734812`, `e831241`, `6774126`) — haqiqiysiga to'g'rilandi.

Hujjatlar yangilandi: `AGENTS.md` (5-qoida, bootstrap, «abadan taqiqlar» ro'yxati,
2026-09-10 owner qarori), `rules-for-agents.md` §3 to'liq qayta yozildi («Bitta checkout
tartibi»), §1/§4/§9 dagi worktree havolalari, `project-context.md` §14 va
`handoff-to-claude.md` bootstrap qadami.

- Branch: `claude/single-checkout-no-worktrees`
- Arxiv: `C:\Users\azizb\Desktop\project\worktree-arxiv-2026-09-10\` — har worktree'ning commit qilinmagan ishi (`tracked.patch` + untracked fayllar),
  `azurelms-codex-classbook/db.sqlite3`, va `barcha-branchlar-2026-09-10.bundle` (o'chirishdan oldingi barcha ref'lar).
- Test holati: hujjat o'zgarishi; `AZURELMS_SKIP_ENV_FILE=1 GEMINI_API_KEY= TELEGRAM_BOT_TOKEN= python manage.py test classbook bot` — 170/170 pass (3 skip)
- Davom etilishi kerak: ~~Codex'ning `TransactionTestCase` variantini (arxivda) main'dagi
  `file_to_stream.close()` yechimi bilan solishtirib, qaysi biri qolishini hal qilish.~~
  **2026-09-11: hal qilindi — `main`dagi yechim qoldi (pastdagi yozuv).**

## 2026-09-10 [Antigravity]: Classbook darsini Telegramdan yopishda announce_names maxfiyligi ta'minlandi

Codex review botining PR #94 dagi P1 tavsiyasi bo'yicha: agar dars playbook'ida `announce_names=False` bo'lsa,
`/dars tugadi` Telegram orqali yopilganda guruhga o'quvchilarning ismlari oshkor bo'lib ketmasligi ta'minlandi.
`classbook/services.py::finish_class_session` va `bot/services.py::close_lesson_session` public details ro'yxatini
tozalaydi hamda `announce_names=False` bayrog'ini qaytaradi; `bot/routers/group_ops.py::render_close_announcement`
esa ismlar o'rniga faqat umumiy statistik sonlarni chiqaradi.

- Branch: `antigravity/classbook-postgres-test-fix`
- Commitlar: `889b3d6`
- Test holati: `python manage.py test classbook bot` — 170/170 pass (3 skip); `python manage.py check --fail-level WARNING` — 0 issues
- Davom etilishi kerak: PR #94 ga push, review commentlarni resolve qilish va merge

## 2026-09-10 [Antigravity]: Activity ochish poygasi session qulflash bilan bartaraf etildi

Codex review botining PR #94 dagi tavsiyasi bo'yicha `classbook/services.py` dagi `open_activity`
funksiyasida faqat activity qatori emas, balki umumiy `TelegramLessonSession` qatori ham
`select_for_update(of=("self",))` bilan qulflandi. Bu bir vaqtning o'zida ikkita har xil mashqni
ochishga urinilganda bazadagi conditional unique constraint buzilishi natijasida yuzaga keluvchi
500 IntegrityError o'rniga toza `another_open` kodi qaytishini kafolatlaydi; PostgreSQL outer join
qulf xatosi `of=("self",)` orqali oldi olindi.

- Branch: `antigravity/classbook-postgres-test-fix`
- Commitlar: `ae54042`
- Test holati: `python manage.py test classbook` — 38/38 pass (1 skip); `python manage.py check --fail-level WARNING` — 0 issues
- Davom etilishi kerak: PR #94 ga push, review commentni resolve qilish va merge

## 2026-09-10 [Antigravity]: Classbook private media testidagi PostgreSQL DB uzilishi tuzatildi

`classbook/tests.py` dagi `test_activity_media_uses_the_session_snapshot_not_later_exercise_edits` testida
chaqirilgan `response.close()` Django'ning `request_finished` signalini yuborib, `TestCase` tranzaksiyasi
ichida aktiv PostgreSQL ulanishini (`psycopg2`) yopib qo'yayotgan edi. Buning oqibatida CI'dagi
`PostgreSQL+pgvector va Valkey smoke` jobida 9 ta test `InterfaceError: connection already closed`
bilan yiqilayotgan edi. `response.close()` o'rniga faqat fayl oqimini yopuvchi `response.file_to_stream.close()`
qo'yildi; Windows'da fayl tozalanishi saqlandi, PostgreSQL va SQLite testlari barqarorlashtirildi.

- Branch: `antigravity/classbook-postgres-test-fix`
- Commitlar: `ab45b7d`
- Test holati: `python manage.py test classbook` — 37/37 pass (1 skip); `python manage.py check --fail-level WARNING` — 0 issues
- Davom etilishi kerak: PR ochish yoki `codex/classbook-live-orchestrator` ga qo'shish

## 2026-09-10 [Codex]: Classbook jonli dars operatsion tizimi qurildi

Yangi `classbook` domain app'i teacherning bitta start/finish oqimiga mavjud
Telegram sessiya va davomatini, materiallarni, 10 turdagi mashqni, avtomatik
grading/leaderboardni, individual natija DM'larini, lesson release va homeworkni
uladi. Answer key revealgacha serverda qoladi; activity snapshotlari,
permission/reconnect tekshiruvlari, private media, CSV eksport va Telegram
guruh outbox'i 50 learner kontrakti bilan yopildi.

- Branch: `codex/classbook-live-orchestrator`
- Commitlar: `72fbe94`
- Test holati: `python manage.py test` — 1409/1409 yashil (30 skip); `classbook` — 37/37 yashil (1 PostgreSQL-only skip); check/deploy-check, migration drift, collectstatic va secret scan pass
- Brauzerda: teacher → matching activity ochish → student mobil submit → automatic result/teacher breakdown; websocket va polling ishladi, console xatosi `0`
- Davom etilishi kerak: PR CI'dagi PostgreSQL 50-parallel gate; so'ng real Telegram guruh/Mini App va Android/iOS/desktop owner sign-off

## 2026-09-10 [Codex]: Playground lokal tajriba maydoniga aylantirildi

`playground/` to'liq `.gitignore` ga qo'shildi va avval kuzatilgan 171 ta
prototip fayli Git indeksidan chiqarildi. Fayllar lokal diskda saqlandi;
kelajakdagi playground tajribalari repository statusiga aralashmaydi.
Keraksiz `claude/silliqlik-audit` lokal branchi ham o'chirildi.

- Branch: `codex/ignore-playground`
- Commitlar: `e683852`, `55da157`
- Test holati: `git diff --cached --check` pass; Django kodi o'zgarmadi
- Davom etilishi kerak: PR orqali `main` ga qo'shish

## 2026-09-05 [Claude]: Codex'ning UX closeout ishi yakunlandi

Codex auditdan keyin qolgan beshta bo'shliqni yopishga kirishgan —
davomat sahifasi, mobil menyu, owner CSS, statik fayllar hash'i va AI
uchun onboarding konteksti — kodini yozib bo'lib, **bironta ham slice'ni
tekshirmasdan** limitga urilgan. Ish `azurelms-codex` worktree'sida
commit qilinmagan holda qolgan edi.

Ishga tushirilganda to'rtta haqiqiy nuqson chiqdi:

* **`collectstatic` butunlay yiqilardi** — ya'ni deploy to'xtardi.
  `jazzmin` paketi o'zining Bootstrap bundle'ini mavjud bo'lmagan `.map`
  ga ishora bilan yuboradi, manifest storage esa buni jiddiy xato deb
  biladi. Codex'ning sintetik ikki faylli testi buni sezmagan, chunki
  unda o'lik ishora umuman yo'q edi. `HashedStaticFilesStorage`
  qo'shildi: **ichki havola** kechiriladi, `{% static %}` esa qat'iy
  qoladi — xavfsizlik to'ri joyida.
* **Kontekst noto'g'ri view'ga qo'yilgan** — `RegisterView` ga, holbuki
  sahifani `OnboardingChoiceView` chizadi. Matn hech qachon ko'rinmasdi.
* **Testlarda emailsiz `create_user`** — `email` `unique=True`, ikkinchi
  foydalanuvchi bo'sh satrda to'qnashardi; 5 ta test `IntegrityError`.
* **Escape faqat fokus menyu ichida bo'lganda ishlardi** — sichqoncha
  bilan ochgan odam menyuni yopa olmasdi.

Qo'shimcha: `brand-logo-image--large` shablonda ishlatilardi, hech qayerda
aniqlanmagan edi. Endi `brand_control.html` da aniqlanmagan klass yo'q.

Mobil menyu qo'shilgani auditning bir qaroriniham o'zgartirdi: ilgari
«Turkiyada o'qish» ni public sarlavhaga qo'ymagan edim, chunki beshinchi
element 760-900px da gorizontal siljish berardi va o'rnini bosadigan
menyu yo'q edi. Shart bajarilgach havola public navigatsiyaga ham
qo'yildi va o'sha vaqtinchalik testim yangi haqiqatga qayta yozildi.

- Branch: `claude/finish-codex-ux-closeout` (asl reja:
  `codex/ux-context-closeout`)
- Test holati: 1372/1372 yashil (29 skip); haqiqiy `collectstatic`:
  359 fayl, 1053 post-processed, xatosiz
- Nazorat yugurishlari: storage'ni qaytarish `MissingFileError` berdi;
  davomat shablonini o'chirish 4 ta, kontekstni bo'shatish 2 ta testni
  qizartirdi
- Brauzerda: mobil menyu 320/375px, Escape/tashqi bosish/havola bosish,
  1042px da to'liq navigatsiya; davomat sahifasi ro'yxat bilan chizildi

---


## 2026-09-05 [Claude]: To'lov jarayoni ilova qobig'ida qoladi

UX auditning 10-topilmasi (oxirgisi). Checkout `base_public.html` da
chizilardi. Ya'ni o'quvchi panelidan «To'lov» tugmasini bosgan odam birdan
boshqa saytga tushgandek bo'lardi: yon panel yo'qoladi, sarlavha marketing
navigatsiyasiga va «Kirish / Ro'yxatdan o'tish» tugmalariga almashadi —
garchi u allaqachon kirgan bo'lsa ham. Panelga qaytishning yagona yo'li
brauzerning «orqaga» tugmasi edi.

Yechim kichik: `base_app.html` ichidagi `{% block app_content %}` endi
`{% block content %}` ni o'raydi — `base_public.html` dagi bilan bir xil
nom. Shu tufayli sahifaning **o'zi umuman o'zgarmadi**, faqat birinchi
qatori `{% extends base_template|default:"base_public.html" %}` bo'ldi.
View `_render_checkout()` orqali qobiqni tanlaydi va `active_nav` ni
«To'lovlar» ga qo'yadi.

Uchala to'lov sahifasi ham shu yo'ldan o'tadi: checkout, «tasdiq
kutilmoqda» va «muvaffaqiyatli». Oraliqda qobiq almashib turishi
tuzatishdan ham yomon bo'lardi.

- Branch: `claude/checkout-in-the-app-shell`
- Test holati: 1357/1357 yashil (29 skip); ikkita nazorat yugurishi
  (qobiqni public ga qaytarish 6 ta, ichki `content` blokini olib tashlash
  2 ta testni qizartirdi)
- Brauzerda: yon panel joyida, «To'lovlar» yoqilgan, `pub-nav` yo'q,
  uchta tarif va karta bloki o'z joyida; 375px da overflow yo'q

---


## 2026-09-05 [Claude]: Onboardingdan halol chiqish yo'li

UX auditning 9-topilmasi. Ro'yxatdan o'tgan odam darhol onboarding
sahifasiga tushardi va uni tark etishning ochiq yo'li yo'q edi: ikkita teng
karta, ikkalasi ham «onboarding qilyapman» degan taassurot berardi.

Tekshirganda yomonrog'i chiqdi: birinchi karta «Tezkor anketa» deb atalardi
va «An'anaviy shaklni to'ldirib, darhol ta'limni boshlang» derdi — ammo
**hech qanday anketa yo'q edi**. U to'g'ridan-to'g'ri dashboardga eltardi.
Ya'ni bu «skip yo'q» emas, «sahifa va'da qilgan narsani bermaydi» edi.

Endi bitta tavsiya etilgan yo'l (AI suhbati — profilni haqiqatan
to'ldiradigan yagona narsa) va uning ostida ochiq «hozircha o'tkazib
yuboraman» havolasi. `next` bo'lsa chiqish odam boshidan bormoqchi bo'lgan
sahifaga eltadi (5-topilma bilan bog'lanadi).

Ostidagi izoh ham tekshirildi. Avval «Suhbatni istagan payt Xabarlar
bo'limidan boshlashingiz mumkin» deb yozilgan edi — bu yolg'on bo'lardi,
chunki `start_smart_onboarding` faqat shu sahifadan POST bilan ishga
tushadi. Matn «Xabarlar bo'limida AI repetitor doim ochiq» ga o'zgartirildi
va test buni tasdiqlaydi.

Codex review (#90) yana bitta va'dani ushladi. Men yozgan «keyin darslar
shunga qarab tartiblanadi» matni yolg'on edi: suhbat `UserOnboarding` ga
`goal` va `current_level` ni yozadi, xolos. **Uni hozircha hech kim
o'qimaydi** — na katalog tartibi, na dashboard tavsiyalari, na AI prompti;
yagona o'quvchi — Django admin. Matn «profilingizga yozib qo'yadi» ga
o'zgartirildi va uchta test buni ushlab turadi.

Ya'ni onboarding javoblari amalda hech qayerga bormaydi — bu alohida
mahsulot bo'shlig'i va owner'ga aytildi.


- Branch: `claude/onboarding-can-be-skipped`
- Test holati: 1342/1342 yashil (29 skip); nazorat yugurishi — chiqish
  havolasini olib tashlash 4 ta testni qizartirdi
- Brauzerda: bitta karta va uning ostida chiqish havolasi

---


## 2026-09-05 [Claude]: Blog va «Turkiyada o'qish» ga yon paneldan yo'l

UX auditning 8-topilmasi. Owner'ning aynan so'zi: «oddiy auth qilgan bir
user uchun blog va SIT uchun yo'l yo'q, eng kamida men ko'rmayapman».

Ikkalasi ham ishlaydigan, to'ldirilgan bo'lim edi — faqat eshigi yo'q edi.
Blog public shell navigatsiyasida turardi, ilova qobig'ida esa yo'q.
«Turkiyada o'qish» portali esa hech qayerda yo'q edi. Ilova qobig'iga
yangi «Kashf etish» guruhi qo'shildi.

**Public sarlavhaga qo'shilmadi va buning sababi bor.** Beshinchi element
sig'maydi: o'lchab ko'rildi — 780px da sarlavha 830px joy talab qiladi,
ya'ni 760-900px oralig'ida sahifa gorizontal siljiydi. Breakpoint'ni
ko'tarish ham yaramaydi, chunki 760px dan pastda `.pub-nav` umuman
`display:none` bo'ladi va uning o'rnini bosadigan **mobil menyu yo'q** —
ya'ni telefon sarlavhasida hozir hech qanday navigatsiya yo'q. Mehmon
uchun eshik o'sha mobil menyu bilan birga qo'yilishi kerak.

Yo'l-yo'lakay topilgan bu holat test docstring'ida qayd etildi
(`core/test_sidebar_reaches_blog_and_sit.py`) va keyingi ish sifatida
qoldirildi.

- Branch: `claude/sidebar-reaches-blog-and-sit`
- Test holati: 1332/1332 yashil (29 skip); nazorat yugurishi — guruhni
  olib tashlash 6 ta testni qizartirdi
- Brauzerda: 1280px da to'rtta guruh, «Kashf etish» ichida ikkala havola

---


## 2026-09-05 [Claude]: «Davom etish» qayerda to'xtagan bo'lsangiz, o'sha yerdan

UX auditning 6-topilmasi. Tugmada «Davom etish» yozilgan edi, ammo u
`course_detail` ga eltardi: 20 ta darsni tugatgan o'quvchi kurs tavsifiga
tushib, mundarijadan o'zi qayerda qolganini qidirishi kerak edi.

Ikkita alohida nuqson bor edi:

1. **Havola noto'g'ri joyga ketardi.** Veb'dagi uchta tugma `course_detail`
   ga bog'langan edi. Telegram Mini App esa allaqachon `course_study` ga
   borardi — yana adapter farqi.
2. **`course_study` ning o'zi davom ettirmasdi.** Docstring'ida «current
   lesson (or the first lesson)» deb yozilgan, kod esa faqat
   `first_accessible_lesson` ni ishlatardi — ya'ni har safar birinchi
   ochiq darsni ochardi.

Tanlash tartibi `courses/resume_service.py` ga chiqarildi:

1. yarim qolgan dars (eng oxirgi ochilgan, tugallanmagan, hamon ochiq);
2. hech narsa yarim qolmagan bo'lsa — birinchi ochiq va tugallanmagan dars;
3. hammasi tugagan bo'lsa — oxirgi ochilgan ochiq dars.

Uchinchi holat ataylab kurs sahifasiga eltmaydi: «davom etish» bosgan odam
darsni ko'rmoqchi, tavsifni emas. Qulf har uch holatdan kuchliroq —
keyin yopilgan darsga qaytarilmaydi.

- Branch: `claude/continue-resumes-where-you-left`
- Test holati: 1315/1315 yashil (29 skip); uchta nazorat yugurishi
  (eski xatti-harakatni qaytarish, qulf tekshiruvini olib tashlash,
  dashboard havolasini qaytarish) — 6, 3 va 2 ta test qizardi
Codex review (#88) ikkita P2 topdi va ikkalasi ham to'g'ri edi:

* **Iz qoldirilmasdi.** `LessonProgress` faqat «Bajarildi» bosilganda
  paydo bo'lardi, ya'ni yarim o'qib tashlab ketilgan darsning izi
  qolmasdi va birinchi qoida amalda hech qachon ishlamasdi.
  `record_lesson_visit()` qo'shildi — belgi qo'ymaydi, XP bermaydi,
  faqat `last_accessed_at` ni yangilaydi.
* **Dashboard yorlig'i faol bo'lmagan obunani ham yuborardi.**
  `primary_enrollment` faol obuna topilmasa birinchi tarixiy obunani
  oladi; `course_study` uni rad etib, to'lovi tasdiq kutayotgan odamga
  «siz obuna bo'lmagansiz» derdi. Endi `resume_enrollment` faqat faol
  obunada to'ladi, aks holda «Kursga o'tish» ko'rsatiladi.


- Brauzerda: dashboard tugmasi `/courses/7/study/?cohort=7` ga,
  u esa `/courses/7/lesson/46/?cohort=7` ga eltdi

---


## 2026-09-05 [Claude]: Ro'yxatdan o'tish manzilni unutmaydi

UX auditning 5-topilmasi. Mehmon kirish talab qiladigan sahifaga bosadi va
`/users/login/?next=/checkout/course/7/` ga tushadi. Hisobi yo'q, «Ro'yxatdan
o'tish» tabiga o'tadi — va **aynan shu bosishda** `next` yo'qolardi: tab
havolasi oddiy `{% url 'register' %}` edi. Odam ro'yxatdan o'tib bo'lib
dashboardga tushardi va to'lamoqchi bo'lgan kursini qaytadan qidirardi.

Endi `next` login tabidan ro'yxatdan o'tishga, undan yashirin maydon orqali
onboardingga o'tadi. Onboardingdagi birinchi karta `next` bor bo'lsa
«Davom etish» ga aylanadi va o'sha sahifaga eltadi. AI suhbati yo'li `next`
ni ko'tarmaydi — u ataylab tanlangan uzoq yo'l va messenger'da tugaydi.

Xavfsizlik: `next` hech qayerda xom ishlatilmaydi, hammasi mavjud
`users/views.py::_safe_next` orqali — aks holda `?next=https://...` bilan
bizning domendan boshqa saytga eltadigan havola tarqatish mumkin bo'lardi.
Uchta test aynan shuni tekshiradi.

- Branch: `claude/register-keeps-next`
- Test holati: 1302/1302 yashil (29 skip); ikkita nazorat yugurishi
  (tab havolasidan `next` ni olib tashlash, `_safe_next` o'rniga xom
  `GET.get`) — ikkalasi ham tegishli testni qizartirdi

---


## 2026-09-05 [Claude]: Parol qoidalari o'zbekcha gapiradi

UX auditning 4-topilmasi. Ro'yxatdan o'tishda ikkita alohida nuqson bor edi.

**Til.** Sayt boshdan-oyoq o'zbekcha, parol xatosi esa «This password is too
short. It must contain at least 8 characters.» Bular Django'ning o'z
xabarlari, `LANGUAGE_CODE` esa `en-us`.

`LANGUAGE_CODE` ni `uz` ga o'tkazish yechim emas edi — tekshirib ko'rildi:
Django'ning `uz` tarjimasida aynan shu to'rt validator **tarjima
qilinmagan** (faqat «ikkala parol mos kelmadi» bor), qolgan yuzlab satr esa
kutilmaganda o'zgarardi. Shuning uchun `users/password_validation.py` da
to'rttasi meros olinib, faqat matni almashtirildi. Tekshiruv mantig'i
Django'niki bo'lib qoldi: 20 000 ta ommabop parol ro'yxati ham, o'xshashlik
hisobi ham o'z joyida.

**Joy.** Django parol kuchi xatosini `password2` ga — ya'ni **tasdiqlash**
maydoniga — qo'yadi. Foydalanuvchi parolni yuqoridagi maydonga yozgan, xato
pastda chiqadi: u pastdagini tuzatib qayta yuboradi va yana o'sha xatoni
oladi. Xato yozilgan joyga ko'chirildi; «ikkalasi bir xil emas» esa
haqiqatan tasdiqlash haqida — o'z joyida qoldi. Ajratish matn bo'yicha
emas, `code` bo'yicha.

Yo'lda: `{{ field.errors|striptags }}` ikkita xatoda `<li>` larni yechib
matnlarni yopishtirib qo'yardi («...bo'lsin.Bu parol juda ko'p...»). Parol
maydoni aynan shu holat. `templates/includes/field_errors.html` qo'shildi,
to'rtta auth shabloni unga o'tkazildi. Backoffice va blog shablonlarida
ayni naqsh qoldi — u yerda maydonlar bittadan xato beradi, ya'ni ko'rinmaydi.

Parolni tiklash sahifasi ham ayni ikki nuqsonga ega edi —
`UzbekSetPasswordForm` qo'shildi.

- Branch: `claude/register-speaks-uzbek`
- Test holati: 1292/1292 yashil (29 skip); uchta nazorat yugurishi
  (Django validatorlarini qaytarish, ko'chirishni o'chirish, run-on'ni
  qaytarish) — har biri tegishli testlarni qizartirdi
- Brauzerda: uchta xato alohida qatorda, PAROL maydoni ostida;
  mos kelmaslik esa PAROLNI TASDIQLANG ostida

---


## 2026-09-05 [Claude]: Dars tugagach o'quvchi qayerga borishni biladi

UX auditning 3-topilmasi. Dars sahifasining pastida faqat «Kurs sahifasi»,
«Bajarildi» va (agar bo'lsa) «Imtihon» turardi. Darslar ro'yxati esa faqat
yon mundarijada, u 375px da yopiladi — ya'ni **telefonda sahifada birorta
ham dars havolasi qolmasdi**. O'quvchi darsni tugatib qayerga borishni
bilmasdi.

Qiziq tomoni: view allaqachon `prev_lesson`, `next_lesson`,
`next_lesson_locked` va `next_lesson_lock_reason` ni hisoblab qo'yardi
(`courses/views.py`) — shablon ulardan foydalanmasdi. Yo'qolgan ma'lumot
emas, ishlatilmagan ma'lumot edi.

Qo'shildi: «← Oldingi» va «Keyingi dars →». Keyingi dars yopiq bo'lsa
o'rniga sababi **ko'rinadigan matn** bo'lib turadi (auditning 7-topilmasi:
ilgari sabab faqat yon ro'yxatdagi `title=` da edi — telefonda `title`
umuman yo'q). Imtihon havolasi keyingi dars turganda ikkilamchi ko'rinishga
o'tadi: ikkita ko'k tugma yonma-yon tursa qaysi biri asosiyligi bilinmaydi.

- Branch: `claude/lesson-footer-goes-forward`
- Test holati: 1274/1274 yashil (29 skip); uchta nazorat yugurishi
  (keyingi havola, qulf sababi, imtihon uslubi) — har biri tegishli
  testni qizartirdi
- Brauzerda: 375px da gorizontal overflow yo'q, yon mundarija yopiq,
  qulf sababi pastda o'qiladi

---


## 2026-09-05 [Claude]: Har bir sahifa endi javob qaytaradi

UX auditning ikkinchi topilmasi — tizimli jimlik. Xabar bloki faqat uchta
qobiqda (`users/base_app.html`, `backoffice/base.html`, `base_teacher.html`)
bor edi. `base.html` va undan meros olgan `base_public.html` da yo'q edi —
ya'ni dars, kurs va **to'lov** sahifalaridagi har bir `messages.*` chaqiruvi
jimgina yo'qolardi. Amalda: yopiq darsni ochmoqchi bo'lgan o'quvchi sababsiz
birinchi darsga otib yuborilardi; checkout xatolari (tasdiqlanmagan chek,
promo kod, yetishmayotgan chek) umuman ko'rinmasdi.

Endi bitta `templates/includes/messages.html` `base.html` da — hamma
sahifada, bir xil ko'rinishda. Uchta qobiqdagi ichki nusxalar olib
tashlandi (aks holda ikki marta chizilardi). Muvaffaqiyat 6 soniyada o'zi
yo'qoladi, xato yopilmaguncha turadi.

Yo'lda ikkita narsa topildi:

* **Fayl matnini tekshiradigan test yolg'on gapiradi.** Ichki bloklarni
  olib tashlaganda uchala qobiqda yopuvchi `{% endfor %}`/`{% endif %}`
  qolib ketgan edi — «`for m in messages` yo'q» degan test yashil turdi,
  sahifa esa `TemplateSyntaxError` bilan yiqilardi. Test almashtirildi:
  endi u uchala qobiqni **chizadi**.
* **`*-soft` tokenlari suzuvchi blok uchun yaramaydi.** Ular 10-14%
  shaffof; ichki blok oq sahifa ustida turgani uchun buni sezdirmagan,
  toast esa menyu ustida turadi va ostidagi matn ichidan ko'rinardi.
  Tag'iga `var(--panel)` qo'yildi. Toast yopishqoq sarlavha ostiga
  (`top:78px`) tushirildi — navigatsiyani berkitmasin.

- Branch: `claude/every-page-answers-back`
- Test holati: 1264/1264 yashil (29 skip); nazorat yugurishi bajarildi
  (include o'chirilganda 5 ta test qizardi, qobiq buzilganda 2 tasi)
- Brauzerda tekshirildi: checkout (base_public), sozlamalar (app shell),
  dars sahifasi (base), mobil 375px, dark tokenlar

---

## 2026-09-05 [Claude]: To'lov sahifasi nihoyat qayerga pul yuborishni aytadi

UX auditda topilgan eng qimmat uzilish. Checkout sahifasida yozilgan edi:
«To'lovni administrator ko'rsatgan hisobga o'tkazing» — ammo hisob **hech
qayerda** ko'rsatilmasdi. Ya'ni saytdan kelgan mijoz to'lay olmasdi.

Ma'lumot bor edi: `SiteSettings.payment_card_number` va yondosh maydonlar
to'ldirilgan, Telegram boti esa ularni checkout xabarida allaqachon
chiqarardi (`bot/services.begin_course_enrollment` → `workspace.py`). Ya'ni
bu xususiyat yetishmasligi emas, **ikki adapter orasidagi farq** edi:
botdan kelgan to'lardi, saytdan kelgani yo'q.

Endi sahifada karta raqami, egasi, bank va ownerning o'z izohi turadi,
yoniga «Nusxa olish» tugmasi (telefonda raqamni qo'lda ko'chirish xato
qilishning eng oson yo'li). Owner maydonni bo'sh qoldirsa bo'sh quti
ko'rsatilmaydi.

- Branch: `claude/checkout-says-where-to-pay`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1256 test OK (skipped=29)**.
- Asosiy test — **parity**: bot qaytaradigan `card_number` va `card_holder` sahifada ham bo'lishi tekshiriladi, ya'ni ikki yuza bir xil hisobni aytadi.
- Nazorat yugurishi: karta bloki yashirilganda 3 test yiqildi.
- Brauzer (alohida vaqtinchalik baza): blok ko'rindi, nusxa tugmasi ishlaydi; 375px da gorizontal siljish yo'q.

---

## 2026-09-05 [Claude]: AzureAI ning ham profili bor — va panel qotib qolmaydi

Owner ikki narsani aytdi: profil paneli «Yuklanmoqda…» da qotib qolgan, va
AzureAI uchun ham profil bo'lsin.

**Qotib qolish aslida qotish emas edi.** `.chat-profile{ display:flex }`
`hidden` atributini bekor qilgan — CSS'da `display` e'lon qilinsa
`[hidden]` ning `display:none` i yo'qoladi. Ya'ni panel **doim ochiq**
turgan va o'zining server chizgan boshlang'ich «Yuklanmoqda…» matnini
ko'rsatgan. `.chat-profile[hidden]{ display:none }` bilan tuzatildi.

Ustiga `fetch` ga 10 soniyalik muddat va «Qayta urinish» tugmasi qo'shildi:
server qayta yuklansa yoki tarmoq uzilsa panel haqiqatan ham cheksiz
kutishi mumkin edi.

**AzureAI kartasi** alohida yo'ldan keladi (`api/profile/ai/`), chunki u
odam emas — `User` qatori yo'q. Kartada faqat haqiqiy narsa: nima
qilishi, foydalanuvchining o'zi tanlagan model, uslub va rejim, hamda
halollik eslatmasi («AI adashishi mumkin»). Sarlavhadagi va xabardagi AI
avatari bosiladigan bo'ldi.

**Yo'l-yo'lakay topilgan jiddiy bo'shliq:** buzilgan JavaScript butun
suite'dan o'tib ketardi. Aynan shu sodir bo'ldi — apostrof noto'g'ri
qochirilib `messenger-chat.js` butunlay ishlamay qoldi (chat yuborish
tugmasi ham), Django testlari esa **to'liq yashil** edi, chunki ular
JavaScriptni umuman o'qimaydi. `core/test_javascript_syntax.py` endi har
bir `static/js/*.js` faylni `node --check` bilan tekshiradi.

- Branch: `claude/profile-panel-never-hangs`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1250 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q; `scan_secrets` toza.
- Nazorat yugurishi: apostrof qaytarilganda JS sintaksis testi yiqildi (1/1).
- Brauzer: AI avatariga bosilganda panel ochildi va kartani ko'rsatdi (Model «Gemini 3.1 Flash Lite», Uslub «Samimiy va do'stona», Rejim «Avto»). Tuzatishdan oldin panel boshidan ochiq turardi — endi `hidden` ishlaydi.
- Codex review boti uchta to'g'ri **P2** topdi: (1) jonli kelgan AI javobining avatari `data-ai-profile` olmagani uchun sahifa yangilanmaguncha bosilmasdi; (2) `role="button"` va'da qilgan klaviatura xulqi AI avatarida ishlamasdi; (3) eng muhimi — kartada foydalanuvchining **saqlangan** modeli ko'rsatilardi, provider esa allowlist'dan chiqib ketgan tanlovni jimgina almashtiradi, ya'ni karta ishlamaydigan narsani va'da qilardi. Endi model provider siyosatidan (`gemini.effective_model`) olinadi va aniqlab bo'lmasa qator umuman ko'rsatilmaydi.
- **Ochiq masala:** production'da statik fayllar hash'lanmaydi (`CompressedStaticFilesStorage`, `Manifest` emas). Deploydan keyin qaytgan foydalanuvchi eski JS/CSS ni keshdan olishi mumkin — bu shu tekshiruv paytida ham aniq ko'rindi (`304 Not Modified`). Alohida ish.

---

## 2026-09-05 [Claude]: Suhbatdosh profili — rasmga bosilsa o'ngdan ochiladi

Owner so'radi: guruhda profil rasmiga bosilsa Telegram'dagidek o'ngdan
ma'lumot paneli ochilsin.

Qo'shildi: avatar va ism bosiladigan bo'ldi, o'ngda panel ochiladi — rasm,
ism, rol, bio, daraja, ro'yxatdan o'tgan sana va umumiy guruh. Tor ekranda
panel ustidan ochiladi (overlay), sahifa gorizontal siljimaydi.

**Telegram'dan ataylab farq qiladigan joyi.** Telegram — kontaktlar
ilovasi, bu esa o'quv platformasi: guruhdagi o'quvchining telefon raqami va
emailini sinfdoshlariga ko'rsatish shaxsiy ma'lumotni tarqatish bo'lardi.
Shuning uchun ikki qatlam — suhbatdosh ochiq qismini ko'radi (bular reyting
jadvalida allaqachon ochiq), aloqa ma'lumotlarini esa faqat xodim va
odamning o'zi ko'radi. Xodim buni backoffice'da ham ko'ra oladi, ya'ni yangi
ruxsat ochilmadi.

Yagona gate `profile_service.shares_a_room`: umumiy xonasi bo'lmagan odam
hech narsa ko'rmaydi — aks holda istalgan o'quvchi manzildagi id'ni
almashtirib butun bazani o'qib chiqardi. «Yo'q» va «sizga ko'rsatilmaydi»
tashqaridan bir xil ko'rinadi. AI xonasi umumiy guruh sifatida sanalmaydi
(u shaxsiy).

- Branch: `claude/who-is-this-person`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1243 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi); `scan_secrets` toza.
- Nazorat yugurishi ikki qism uchun alohida: aloqa ma'lumotlari hammaga ochilganda 1 test yiqildi; umumiy xona sharti olib tashlanganda 2 test yiqildi.
- Brauzer (alohida vaqtinchalik baza): sinfdosh sifatida bosilganda panel ochildi va telefon raqami **ko'rinmadi**; o'qituvchi uchun email va telefon chiqdi. 375px da panel 320px overlay, gorizontal siljish yo'q.

---

## 2026-09-05 [Codex]: Backoffice'da mavjud kurslar endi ko'rinadi va tahrirlanadi

Owner topgan bo'shliq yopildi: sidebar'dagi yagona kurs amali faqat yangi kurs
yaratardi, mavjud kurslar soni va muharrirga yo'l yo'q edi. Endi `Kurslar`
sahifasi scope ichidagi jami/faol/qoralama kurslar va jami darslar sonini,
nom/o'qituvchi qidiruvi, holat filtri, modul/dars/guruh/faol o'quvchi
ko'rsatkichlari hamda har bir kurs uchun `Tahrirlash` amalini beradi. `Yangi
kurs` shu inventar ichidagi aniq action bo'ldi, muharrirdagi orqaga tugmasi ham
ro'yxatga qaytadi.

Yangi canonical state yoki migration yo'q: ro'yxat read-only, yozish mavjud
`backoffice_course_editor` orqali qoladi. Teacher scope'i
`teacher_course_queryset()` bilan bir xil qilindi; staff boshqa o'qituvchining
kurs ID sini taxmin qilib muharrirni ocholmaydi. Admission va rollback chegarasi
`nuclear-program/backoffice-courses-plan.md`da yozildi.

PR review ikki P2 regressionni merge'dan oldin ushladi: non-superuser
instructor dropdown orqali kursni o'z scope'idan chiqarib yuborib, redirectdan
keyin 404 olishi mumkin edi; qolgan backoffice sahifalaridagi kurs badge'i esa
global sonni ko'rsatardi. Endi oddiy staff instructor sifatida faqat o'zini
tanlaydi (soxta POST ham form validationdan o'tmaydi), kurs badge'i esa barcha
staff-accessible backoffice sahifalarida ayni teacher scope'idan hisoblanadi.

- Branch: `codex/backoffice-course-list`
- Commitlar: `fa0d22b`
- Test holati (env faylsiz, Gemini/Telegram keylari bo'sh): focused backoffice — **10/10 OK**; `python manage.py test core courses --noinput` — **502 OK (skipped=15)**; `check --fail-level WARNING` — 0 issue; `makemigrations --check --dry-run` — drift yo'q; `scan_secrets` — toza.
- Browser QA: default desktop va 390×844; mobil `body.scrollWidth == viewport == 390`, `Tahrirlash` haqiqiy kurs muharririni ochdi, console error 0.
- Davom etilishi kerak: yo'q; PR CI va review gate'idan keyin merge.

## 2026-09-04 [Claude]: Davomat yakunlangach dars guruhga ochiladi

Owner so'radi: «tomchilab berish mexanizmi ishlaydimi bizda? 100 ta dars
birdan ochilmasin, jonli dars o'tilib o'qituvchi davomatni yakunlagach o'sha
dars qulfi ochilsin deb gaplashgandik loyihaning eng boshida.»

Javob: mexanizmning o'zi ishlaydi — o'qish tomoni `access_service` da,
yozish tomoni `/teacher/release/` sahifasida (bu ilgari faqat o'chirilgan
Django adminda bor edi va tuzatilgan). Ammo u **davomat bilan ulanmagan**
edi: o'qituvchi avval davomatni saqlab, keyin boshqa sahifaga o'tib darsni
ochishi kerak edi. Ikkinchi qadam unutilsa o'quvchi darsni ko'rmasdi, ya'ni
kelishilgan oqim amalda esdan chiqishga bog'liq edi.

Endi ochish davomatni saqlash bilan bitta amalda — katakcha belgilangan
holda keladi va uni yechish mumkin. Bitta nozik joy ataylab ko'rsatiladi:
guruhdagi **birinchi** ochilish butun kursni drip rejimiga o'tkazadi va
qolgan barcha darslarni yopadi, shuning uchun birinchi safar sahifada
ogohlantirish chiqadi. Ochilganda o'quvchilarga bildirishnoma ketadi
(release servisi allaqachon shunday qilardi).

- Branch: `claude/attendance-opens-the-lesson`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1225 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi).
- Codex review boti to'g'ri **P1** topdi: yarim to'ldirilgan (yoki bo'sh) forma ham darsni ochib yuborardi, ya'ni bitta e'tiborsizlik birinchi ochilish sifatida butun guruhning qolgan darslarini yopib qo'yardi. Kelishuv «davomat **yakunlangach**» edi, shuning uchun endi har bir faol o'quvchida shu dars uchun yozuv borligi tekshiriladi; bo'lmasa ochilmaydi va sabab aytiladi.
- Nazorat yugurishi uch qism uchun alohida: ochish ulanmagan holatga qaytarilganda 6 test, birinchi ochilish ogohlantirishi olib tashlanganda 1 test, davomat to'liqligi sharti olib tashlanganda 2 test yiqildi.

---

## 2026-09-04 [Claude]: Darsni ochish tugatish emas — belgini o'quvchi qo'yadi

Owner xabar qildi: chap ustundagi ro'yxatni bosib chiqqanda kirgan darslar
o'z-o'zidan yashil belgi olib ketyapti; Coursera'dagidek o'quvchining o'zi
tasdiqlashi kerak.

Sabab aniq edi: `LessonDetailView.get_context_data` sahifani **ochishning
o'zida** `LessonProgress`ni tugatilgan deb yozardi. Bot ham xuddi shunday
qilardi (`student_open_lesson`), ya'ni bu ikkala yuzadagi bir xil xulq edi.
Natijada foiz «o'rganilgan» emas, «ochilgan» degani bo'lib qolgandi.

Endi belgi `courses/progress_service.py` orqali qo'yiladi va uni faqat
o'quvchi bosadi — saytda tugma, botda «✅ Bajarildi» inline tugmasi. Xato
bosilsa belgini olib tashlash mumkin.

Bu xavfsiz, chunki belgi hech qanday qulfni ochmaydi va XP bermaydi:
qulflar `access_service` da (drip release va oldingi dars vazifasi), XP esa
davomatdan keladi. Yozuv yo'li ham gate'dan o'tadi — yopiq darsni belgilab
bo'lmaydi.

Seriya faqat **birinchi** tugatishda yoziladi: `completed_at` saqlanadi,
shuning uchun bekor qilib qayta bosish kunlik faollikni takrorlamaydi.

**Ochiq qolgan kuzatuv:** imtihonga kirish shartlarida
`minimum_lesson_completion_percent` bor, u esa endi ham, ilgari ham
o'quvchining o'z belgisiga tayanadi. Qattiq shart kerak bo'lsa davomat yoki
vazifa foizini ishlatish kerak — ular o'qituvchi qo'lida.

- Branch: `claude/student-confirms-the-lesson`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1212 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi); `scan_secrets` toza.
- Nazorat yugurishi ikki qism uchun alohida: yozuv yo'lidagi qulf tekshiruvi olib tashlanganda 2 test yiqildi; seriya qoidasi «har safar» qilinganda 1 test yiqildi.
- Uchta mavjud test eski xulqni qotirgan edi (`bot.tests`, `courses.tests`, `core.test_golden_flow_e2e`) — maqsadi saqlangan holda yangi qoidaga bog'landi: ochish belgilamaydi, belgilash esa ishlaydi.

---

## 2026-09-04 [Claude]: Dars sahifasidagi «Bajarildi» qush ostida qolgan edi

Owner skrinshot bilan xabar qildi: dars sahifasining pastki panelidagi
«Bajarildi» belgisini o'ng pastdagi AzureAI qushi to'sib turibdi.

O'lchandi (1280x800): belgi 1154–1264px, qush 1190–1256px — ustma-ust.
Sabab: qush `position: fixed; right: 24px` bilan turadi va hech qanday joy
band qilmaydi, pastki panel esa o'ng chetgacha cho'ziladi.

Tuzatish: qushning izi `--azai-safe-right` (24 chet + 66 kenglik + 12
bo'shliq = 102px) sifatida e'lon qilinadi va pastki panel shuni o'ngdagi
bo'sh joy sifatida oladi. Panelga `flex-wrap` ham qo'shildi: 375px da
ikkita tugma yonma-yon sig'maydi, ular endi ustma-ust joylashadi.

Tekshiruv (alohida vaqtinchalik baza, seed kontenti, soxta o'quvchi):
1280px da belgi o'ng cheti 1178, qush chap cheti 1190 — 12px bo'shliq,
ustma-ustlik yo'q. 375px da tugmalar ustma-ust tushdi (708 va 760),
qush 293px da — hech qaysi biri bilan kesishmaydi, sahifa gorizontal
siljimaydi.

- Branch: `claude/lesson-footer-clears-the-owl`
- Test holati: `python manage.py test --noinput` — **1200 test OK (skipped=29)**.
- Nazorat yugurishi: shablondan bo'sh joy olib tashlanganda 2 test yiqildi.
- Test chegarasi halol: piksel o'lchovi brauzerda qilinadi, testda emas.
  Test faqat o'zgaruvchi e'lon qilinganini va panel undan foydalanishini
  ushlab turadi — tuzatish jimgina yo'qolib qolmasligi uchun.

---

## 2026-09-04 [Claude]: Tarif farqi uchun to'lov — owner so'raydi, o'quvchi chekni yuklaydi

Owner qarori: «tarif almashtirilganda farqini to'lash uchun maxsus formani
admin o'quvchiga yuborsin; o'quvchi chekni yuklaydi, admin tasdiqlaydi va bu
to'lovlar sahifasida farq to'lash shaklida qayd etiladi.» Shu qurildi.

So'rovning o'zi yangi yuza emas — u `PaymentReceipt`ning o'zi: summasi bor,
rasmi hali yo'q. O'quvchi to'lovlar sahifasida rasm biriktiradi, owner esa
odatdagi to'lov cheklari sahifasida tasdiqlaydi. Ya'ni qaror, audit va
bildirishnoma yo'llari o'zgarmadi.

Ikkita invariant ataylab:

* **farq to'lovi davrni uzaytirmaydi va tarifni o'zgartirmaydi** — tarif
  allaqachon ko'chirishda o'zgargan, bu esa faqat o'sha o'zgarishning pul
  tomonini yopadi. Aks holda o'quvchi bir oyning o'rniga ikki oy olardi;
* **farq so'rovi oddiy yangilanishni to'smaydi** — «bitta a'zolikda bitta
  ochiq chek» cheklovi endi turni ham hisobga oladi (`cohorts.0018`), aks
  holda to'lanmagan farq o'quvchini keyingi oyga to'lay olmaydigan holatga
  tushirardi.

Taklif qilinadigan summa qolgan kunlar bo'yicha hisoblanadi (bir oylikdan
oshmaydi, 1000 so'mgacha yaxlitlanadi) va owner uni o'zgartira oladi —
chegirma yoki kelishuv bo'lishi mumkin.

- Branch: `claude/tier-difference-invoice`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1197 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q; `scan_secrets` toza.
- Nazorat yugurishi ikki qism uchun alohida: farq to'lovi ham davrni uzaytiradigan qilinganda 2 test yiqildi; cheklov turni hisobga olmaganda (migratsiya darajasida) 1 test yiqildi.
- Migratsiya haqiqiy `db.sqlite3` nusxasida tekshirildi: `cohorts.0018` o'tdi, `integrity_check=ok`, mavjud cheklar `period` turiga tushdi, cheklov qayta yaratildi. Nusxa o'chirildi, haqiqiy bazaga tegilmadi.
- Brauzer (alohida vaqtinchalik baza, soxta hisoblar): owner formasi taklifni `206000` deb to'ldirdi, so'rov yuborildi, karta «chek kutilmoqda» holatiga o'tdi. O'quvchi sahifasida «Tarif farqi · 206000 so'm», tushuntirish va yuklash formasi ko'rindi, to'lov tarixida «tarif farqi» belgisi bilan qatordi. 375px mobil: gorizontal siljish yo'q.
- **Brauzer topgan nuqson:** summa maydonida `min="1"` va `step="1000"` birga qo'yilgani uchun brauzer hech qanday yaxlit sonni qabul qilmasdi va forma umuman yuborilmasdi. Server tomoni to'g'ri bo'lgani uchun testlar buni ushlamagan. `step="1"` ga tuzatildi.

---

## 2026-09-04 [Claude]: Tariflar orasida ko'chirish — ilgari hech kim uchun mumkin emas edi

Owner savol berdi: «arzon tarifga kirgan o'quvchi bir haftadan keyin qimmatga
o'tmoqchi bo'lsa nima bo'ladi? yoki aksincha? bir kishi yoki butun guruh
uchun transfer imkonsizmi?» Tekshiruv uchta qulfni ochdi:

* checkout to'lagan o'quvchiga «Tarifni almashtirish uchun administrator
  orqali mos guruhga o'ting» deb yozardi;
* administratorda esa hech qanday yo'l yo'q edi —
  `transfer_enrollment_to_cohort` faqat eski Django admindan chaqirilardi,
  u esa default o'chiq;
* funksiyaning o'zi ham tarif almashishini rad etardi, chunki
  `validate_plan_cohort` mavjud tarifni maqsad guruhga solishtirardi.

Ustiga butun guruhning tarifini o'zgartirish ham taqiqlangan («a'zolari bor
guruhning tarifi o'zgarmaydi»). Ya'ni arzondan qimmatga ham, qimmatdan
arzonga ham o'tish **hech kim uchun** mumkin emas edi — bu sotuvdagi eng
qimmatli harakat.

Endi ko'chirish a'zolar sahifasida. Tarif almashishi **alohida** tasdiq
so'raydi, chunki pulga tegadi: yangi tarif joriy davr oxirigacha ishlaydi.
Tizim narx farqini ataylab hisoblamaydi — proration hali qabul qilinmagan
product qarori, shuning uchun farqni owner odatdagi to'lov oqimi orqali
oladi. Eski a'zolik muzlatiladi va joyini bo'shatadi, progress ko'chadi,
muddat saqlanadi, joy yo'q bo'lsa ko'chirish rad etiladi.

- Branch: `claude/owner-can-move-a-student-between-tiers`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1178 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi); `scan_secrets` toza.
- Nazorat yugurishi ikki qism uchun alohida: tasdiq talabi olib tashlanganda 2 test yiqildi; yangi tarif yozilmay qolganda 5 test yiqildi.
- Codex review boti ikkita to'g'ri nuqson topdi: (1) **P1** — tasdiq kutayotgan chek turganda ko'chirish kelgan pulni ishlatib bo'lmaydigan holatga tushirardi (chek muzlatilgan eski a'zolikda qolardi, keyin tasdiqlansa eski guruhni qayta faollashtirardi yoki «bitta kursda bitta faol a'zolik» tekshiruvida yiqilardi); endi ko'chirish rad etiladi va avval chek hal qilinadi. (2) **P2** — `target.is_full` a'zolar sikli ichida o'qilib, a'zolar × maqsad guruhlar so'rovi ketardi; endi maqsad ro'yxati ham `with_seat_metrics()` bilan. O'lchov test bo'lib qotirildi.
- Ochiq qolgani: butun guruhni bir amalda ko'chirish qo'shilmadi (hozircha a'zolarni birma-bir), va o'quvchining o'zi tarif almashtira olishi — u narx qaroriga bog'liq.

---

## 2026-09-04 [Claude]: Raqamlar egasiniki — qoida qat'iy emas, eshik qoldiradi

Owner aytdi: «guruh to'lsa qo'shilish mutloq imkonsiz bo'lishi kerak emas,
balki sakkiz emas 10 qilgim kelib qolar; tizim egasi bo'lib o'zim istisno
qila olmaymanmi?» Haqli e'tiroz — ikkala son ham qotirilgan edi:
`Plan.cohort_capacity_limit` yaratilgandan keyin **umuman** o'zgarmasdi
(«yangi tarif yarating»), `Cohort.capacity` esa o'sha songa qattiq
cheklangan edi.

Endi tarifdagi son — o'sha formatning **standarti**: yangi guruhlar shundan
boshlanadi va sotuv sahifasi shuni va'da qiladi. Bitta guruhga istisno
qilish mumkin, standartning o'zini ham o'zgartirsa bo'ladi. Mavjud guruhlar
o'z sig'imini saqlaydi, chunki u har guruhda alohida yozilgan.

Qat'iy qolgan uchta narsa ataylab: sig'im band joylar sonidan kam bo'la
olmaydi; legacy tarifni delivery tarifiga aylantirib bo'lmaydi
(`validate_plan_cohort` aynan shu farqqa tayanadi); va standart uchun
1–500 oralig'i — bu siyosat emas, `10` o'rniga `1000` terilishidan himoya.

Tasodif emasligini forma ta'minlaydi (sabab + tasdiq + audit), istisno esa
katalogda «tarif standartidan +N joy» bo'lib ko'rinib turadi.

- Branch: `claude/owner-decides-the-numbers`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1164 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi); `scan_secrets` toza.
- Nazorat yugurishi ikki qism uchun alohida: tarif standarti yana qotirilganda 1 test yiqildi; guruh sig'imi yana tarif bilan cheklanganda 3 test yiqildi.
- Codex review boti ikkita to'g'ri nuqson topdi: (1) seed yozgan `Maksimum 8 kishilik guruh` matni standart o'zgarganda eskirib qolardi — endi da'vo `cohort_capacity_limit` dan hosil bo'ladi va sotuv sahifasi hamda Telegram ro'yxati bir xil raqamni ko'rsatadi (`0008` seed qatorini olib tashlaydi, egasi yozgan matnga tegmaydi); (2) terish xatosi chegarasi faqat tarif standartiga qo'yilib, guruh sig'imiga qo'yilmagan edi — endi ikkalasida ham 1-500.
- Codex'ning uchta testi eski qat'iylikni qotirgan edi; maqsadi saqlangan holda yangi qoidaga bog'landi (nol sig'im hamon rad etiladi, kod hamon barqaror, forma xatoni 500 bermay ko'rsatadi).

---

## 2026-09-04 [Claude]: Owner joyni o'zi bo'shata oladi — va chek sahifasi nihoyat bezatildi

Owner savol berdi: «avtomatik bo'shatish shartmi, to'lamasa o'zim chiqarib
yubora olmaymanmi?» Tekshirsam javob — **yo'q, chiqara olmaydi**. Obuna
holatini odam o'zgartiradigan yagona joy eski Django admin edi, u esa default
o'chiq (`ENABLE_LEGACY_ADMIN=False`, `/admin/` → 404). `frozen` holati esa
faqat guruhdan guruhga ko'chirishning yon ta'siri sifatida qo'yilardi. Ya'ni
#72 da bergan «muzlatsangiz joy bo'shaydi» maslahatim amalda bajarib
bo'lmaydigan maslahat edi.

Endi `/backoffice/catalog/cohorts/<id>/members/` sahifasi bor: a'zolar,
ularning kirishi ochiq/yopiqligi, va sabab + tasdiq bilan auditga yoziladigan
qaror. Mantiq `cohorts.membership_service` da. Ikkita himoya ataylab:
kirishi ochiq a'zolik bo'shatilmaydi (to'lagan o'quvchining kirishi tasodifan
uzilmasin), va bo'shagan joy sotilgan bo'lsa a'zolik jimgina qaytarilmaydi.

**Yo'l-yo'lakay topilgan ikkinchi narsa:** brauzerda ko'rganimda ma'lum
bo'ldiki, #66 da yozgan to'lov cheklari sahifasi **umuman bezatilmagan** —
ishlaydi, lekin `brand-card`, `brand-meta`, `brand-btn` kabi klasslar
`brand-control.css` da mavjud emas edi. Ya'ni ownerning pul tasdiqlaydigan
sahifasi xom HTML ko'rinishida turgan. O'sha paytda «brauzerda ko'rilmagan»
deb yozgan edim; endi ko'rildi va yetishmayotgan uslublar qo'shildi. Ikkala
sahifa bir xil kartochka naqshidan foydalanadi.

- Branch: `claude/owner-can-free-a-held-seat`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1152 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi); `scan_secrets` toza.
- Nazorat yugurishi ikki qism uchun alohida: to'layotgan a'zo himoyasi olib tashlanganda 2 test yiqildi; ruxsat tekshiruvi olib tashlanganda 4 test yiqildi.
- Brauzer: alohida vaqtinchalik SQLite bazasi va soxta hisoblar bilan (haqiqiy `db.sqlite3` ga tegilmadi). Joyni bo'shatish amali oxirigacha tekshirildi — xabar chiqdi, sarlavhadagi hisob `3 / 3` dan `2 / 3` ga tushdi, a'zolik «muzlatilgan» bo'limiga o'tdi. 375px mobil: sahifa gorizontal siljimaydi (`scrollWidth == innerWidth`). Yorug'/qorong'i: kartochka va tugma ranglari tokenlardan kelib ikkala rejimda farq qiladi.
- Ochiq chegara: sahifa owner uchun. O'qituvchi o'z guruhi a'zoligini boshqarishi alohida qaror.

---

## 2026-09-04 [Claude]: To'lamayotgan a'zo joyni ushlab turishi ko'rinadi

#70 dagi delivery slice'ni tekshirishda topilgan operatsion tuzoq. Muddati
o'tgan a'zolik ataylab guruhda qoladi — bir kun kechikkan o'quvchi o'z
o'rnini boshqa odamga berib qo'ymasligi kerak. Lekin joy hech qachon
avtomatik bo'shamaydi, ya'ni qaytmaydigan o'quvchi uni abadiy ushlab turadi.

O'lchov: sig'imi 2 bo'lgan delivery guruhda 200 kun oldin to'lashni
to'xtatgan ikki o'quvchi bo'lsa, yangi mijoz "Guruh to'ldi" javobini oladi.
Owner backoffice'da faqat `2 / 2` raqamini ko'rardi va bu joylarni kim
egallab turganini bilmasdi — yo'qolgan sotuv hech qayerda ko'rinmasdi.
Intensive (3 joy) uchun uch dona tashlab ketilgan hisob eng qimmat tarifni
o'sha kurs bo'yicha butunlay yopib qo'yadi.

Siyosat o'zgarmadi: joy avtomatik bo'shatilmaydi, qaror ownerda qoladi
(a'zolikni muzlatish joyni bo'shatadi). Faqat fakt ko'rsatiladi — nechta
joy to'lamayotgan a'zoda va eng eskisi necha kun. "Kirishi ochiq" savoli
qayta yozilmaydi: `enrollment_active_access_q` chaqiriladi, shuning uchun
grace day ichidagi o'quvchi "ketgan" deb ko'rsatilmaydi, kunlik xizmat
hali yugurmagan bo'lsa ham holat to'g'ri chiqadi.

- Branch: `claude/full-cohorts-show-who-is-holding-the-seat`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1137 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi); `scan_secrets` toza.
- Nazorat yugurishi ikki qism uchun alohida: grace qoidasi o'rniga faqat `status` tekshirilganda 1 test yiqildi; sahifadan ko'rsatkich olib tashlanganda 1 test yiqildi.
- Codex review boti to'g'ri nuqson topdi: ko'rsatkichlar xossa bo'lgani uchun har bir guruh qatori o'z so'rovlarini yugurtirardi.
  `Cohort.objects.with_seat_metrics()` uchalasini bitta so'rovda hisoblaydi; ta'rif takrorlanmaydi, `enrollment_active_access_q` `members__` prefiksi bilan ishlatiladi. O'lchov: guruhlar soni 1 dan 5 ga chiqqanda so'rovlar soni o'zgarmaydi (annotatsiya olib tashlanganda bu test yiqiladi).
- Brauzer tekshiruvi qilinmadi — sahifa render'i test bilan tasdiqlangan, vizual joylashuv ownerning ko'rigiga qoladi.

---

## 2026-09-04 [Claude]: Kunlik obuna xizmati bitta ta'rifdan yuguradi

#70 dan keyingi audit paytida topilgan naqsh — va o'z ishimdagi teshik.
Kunlik obuna ishi uchta joyda alohida yozilgan edi va uchtasi uch xil qadam
bajarardi: Celery beat muddatni yopib bildirishnoma yuborardi, `cohorts`
buyrug'i muddatni yopib tarifni ko'chirardi, `users` buyrug'i esa yana
boshqacha. Production'da faqat Celery yuguradi, ya'ni #68 da qo'shgan
"davri kelgan tarifni yoqish" qadamim u yerda hech qachon ishlamasdi.

Bu "bir boshqaruv nuqtasi, ko'p adapter" qoidasining buzilishi: adapterlar
qadamlarni o'zlari sanab chiqargan edi. Endi qadamlar
`cohorts.enrollment_service.run_daily_subscription_lifecycle()` da, uchala
yuza esa faqat chaqiradi va natijani ko'rsatadi. Tartib ataylab: muddatni
yopish → davri kelgan tarifni yoqish → bildirishnoma.

Kirish huquqiga ta'sir yo'q edi: `Enrollment.active_plan()` o'qish paytida
hisoblaydi, ya'ni tarif cronsiz ham o'z kunida ishlaydi. Eskirib qoladigani
denormalizatsiyalangan ustun edi — backoffice ro'yxatlari va `aicontrol`
plan-scope reset uni to'g'ridan-to'g'ri o'qiydi.

Test shartnomasi ikki qavatli: qadamlar haqiqatan bajarilishi, **va** har
bir yuza aynan canonical funksiyani chaqirishi. Patch manba modulida emas,
har bir yuza ko'radigan nomda — aks holda `from ... import ...` qilgan
modul patchni ko'rmay, test yolg'on yashil berardi.

- Branch: `claude/one-daily-subscription-lifecycle`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1128 test OK (skipped=29)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q; `scan_secrets` toza.
- Nazorat yugurishi: Celery vazifasiga qadamlarning o'z nusxasi qaytarilganda parity testi va xulq testi yiqildi (1 error + 1 failure); tiklangach 5/5.

---

## 2026-09-04 [Codex]: Uch draft tarif, delivery sig'imi va owner katalogi

Owner dam olishga ketayotgani uchun shu bosqichdan keyin to'xtash so'raldi.
Claude uchun [topshirish xabari](handoff-to-claude.md) keyingi slice'lar,
o'zgarmas qarorlar, test va rollout chegaralarini saqlaydi.

Owner rejasining ikkinchi slice'i. Ikki product qarori yozildi: joy faqat
to'lov tasdiqlanganda band, AI limiti eng oxirgi faol enrollmentdan (max/sum
emas). Yangi Economic/Standard/Intensive va AI policy draft; eski tarif,
guruh, student va invoice tarixiga majburiy ko'chirish yo'q.

Cohort tier/capacity va purchase availability canonical servis orqali
web/bot/approval/transferda tekshiriladi. Oxirgi joyga ikki tasdiqdan biri
o'tadi, ikkinchisining cheki pending qoladi; narx/davr snapshoti o'zgarmaydi.
Owner-only `/backoffice/catalog/` narx, sotuv, marketing, cohort sozlamalarini
sabab/tasdiq/audit bilan boshqaradi; AI editor mavjud yuzada qoladi.

- Branch: `codex/plan-catalog-delivery`; commitlar: `b5c2068`, `916de52`.
- PR: [#70](https://github.com/azurebek/azurelms/pull/70) — joriy required CI/merge dalili.
- Testlar (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput`
  **1123 OK, skipped=29**; file-backed delivery/payment/receipt/catalog focused
  suite **67/67 OK**; `check --fail-level WARNING` 0 issue;
  `makemigrations --check --dry-run` drift yo'q; `scan_secrets` toza.
- Capacity va tier guardlarini process monkeypatch bilan olib tashlaganda
  tegishli testlar har biri **1/1 yiqildi**. Eski billing regressiyalarida faqat
  fixture kodlari legacy namespace'ga o'tdi: yangi seed bilan code collision
  edi, test assertion/davr qoidalari susaytirilmadi.
- PR reviewdagi P1 tasdiqlandi/tuzatildi: pending yozuvning eski guruhi to'lsa
  yoki yopilsa, GET bo'sh same-tier guruhni ko'rsatadi, POST/bot esa
  `relocate_pending_checkout` orqali auditli transition qiladi. Eski yozuv
  saqlanadi/muzlatiladi, yangi yozuv ham to'lovgacha joy olmaydi. Pending chek
  bo'lsa ko'chirish yo'q; owner rad etgach retry ishlaydi. Olti regression,
  shu jumladan audit rollback; eski selector bilan bot retry **1/1 yiqildi**.
- Handoff CI'da eski `ConcurrentPaymentDecisionTests` assertioni ochildi:
  approval yutsa kelasi davr tarifi bugunoq almashishini kutardi (#68ga zid,
  `d4099ac`da ham shu assertion bor). Reject yutgan yugurishlar buni yashirgan.
  Ikkala winner tartibi deterministik tekshirildi: eski expectation bilan
  approve-first **1/2 yiqildi**, reject-first o'tdi. Runtime o'zgarmadi;
  test bugungi old plan/quota, kelasi davrdagi haqiqiy paid plan, deadline,
  invoice, bitta notification/auditni tekshiradi. Unordered race saqlangan;
  ikkita yangi file-backed test in-memory muhitda mavjud guard bilan skip.
- Browser: izolyatsiyalangan test DB/akkauntlari, katalog narx save, noto'g'ri
  sig'im xabari, sig'im kamaytirish; 390px katalog/checkout, 1280px dark
  checkout. Real tarif tanlash sinovi inline head-script timing nuqsonini
  topdi; deferred asset bilan tuzatilib qayta tekshirildi. QA yopildi.
- Schema: `subscriptions.0006/0007`, `cohorts.0017`; additive, eski ustunlar
  saqlanadi, owner-created code collision qayta yozilmaydi. Rollbackda yangi
  sotuv yopiladi, tarix/schema reverse qilinmaydi. Required CI/merge keyingi gate.
- Local: `backup_db` → `migrate cohorts 0017 --noinput` o'tdi; backup
  `backups/db-20260904-070703.sqlite3` (1.9 MB, integrity ok). Read-only old/new
  SQLite comparison: 125 jadvalda eski qator/ustun yo'qolishi yoki o'zgarishi
  **0**; uch yangi paket yopiq, eski cohortlar null/null. `check` 0 issue.
- Davom etiladi: Standard feedback / Intensive personal assignment,
  progress review / priority, so'ng haqiqiy pricing copy/dashboard/analytics.
  Full tariff plan va real-device/bank sign-off tugadi degani emas.

---

## 2026-09-04 [Claude]: Tasdiqlash kechikkani uchun to'langan kunlar yo'qolmaydi

Oldingi tuzatishning ko'zgudagi aksi. To'lov davri chek yuborilgan kuni
hisoblanadi, tasdiqlash esa qo'lda — owner bank o'tkazmasini bir necha
soatdan bir necha kungacha keyin ko'radi. Muddat to'g'ridan-to'g'ri chekdagi
davr oxiriga qo'yilgani uchun kirishi yopiq turgan o'quvchi kutgan kunlarini
yo'qotardi: o'lchovda 3 kun kutgan birinchi xarid 30 kunlik pulga **27 kun**
berdi, va o'sha 3 kun davomida kirish umuman yo'q edi.

Endi kirishi yopiq bo'lgan holatda (birinchi xarid yoki muddati o'tgan
obuna) to'langan davr uzunligi kirish ochilgan kundan sanaladi. Kirishi
ochiq turgan o'quvchi — yangilash yoki grace ichidagi — hech narsa
yo'qotmagani uchun unga qo'shimcha kun berilmaydi, ya'ni kechikish sovg'aga
aylanmaydi. Hisob-faktura o'zgarmaydi: chekdagi davr kelishilgan taklif,
`next_payment_deadline` esa haqiqatda berilgan xizmat.

- Branch: `claude/paid-days-survive-approval-delay`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1085 test OK (skipped=26)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q; `scan_secrets` toza.
- Nazorat yugurishi: `granted_deadline()` chaqiruvi eski qatorga qaytarilganda 2/6 test yiqildi; tiklangach 6/6.

---

## 2026-09-04 [Claude]: Tarif o'zi to'langan davr boshlanganda kuchga kiradi

PR #67 poydevorini tekshirishda pul teshigi topildi. Yangilash to'lovi joriy
muddat tugaganidan boshlanadi (`checkout_service.checkout_period`), ammo chek
tasdiqlanishi bilanoq `Enrollment.plan` almashardi — ya'ni qaror vaqti bilan
xizmat vaqti aralashib ketgan edi. Muddatiga 10 kun qolgan o'quvchi Intensive
uchun 30 kunlik pul to'lab, **40 kunlik** AI kvotasi va o'qituvchi vaqtini
olardi; buni ataylab ham qilish mumkin: muddat boshida yangilab, eng qimmat
tarifni deyarli ikki barobar uzoq ishlatish. Arzonroq tarifga o'tishda esa
aksi — o'quvchi allaqachon to'lagan kunlarini yo'qotardi.

O'lchov: `checkout_period` 2026-09-14 → 2026-10-14 qaytardi, tasdiqlash
2026-09-04 da bo'ldi, natijada Intensive 40 kun ishladi. Endi davri
boshlanmagan chek `Enrollment.plan`ga tegmaydi; `Enrollment.active_plan()`
tasdiqlangan chekning davridan o'qiydi, ya'ni tarif o'z kunida cronsiz kuchga
kiradi. Kunlik obuna buyrug'i denormalizatsiyalangan ustunni ko'chiradi.
Huquq (`core.entitlements`), AI limiti (`aicontrol.service`) va o'quvchiga
ko'rsatiladigan tarif endi bitta manbadan o'qiydi.

Codex'ning ikkita testi eski xulqni to'g'ri deb qotirgan edi
(`test_approval_activates_the_receipt_plan_and_clears_intent`,
`test_intent_does_not_grant_capabilities`) — ular niyat/to'lov farqini
saqlagan holda davr boshlanishiga bog'landi. To'lovning o'zi darhol ishlaydi:
muddat va status tasdiqlash paytida uzayadi, faqat tarif kutadi.

- Branch: `claude/plan-takes-effect-when-paid-period-starts`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1079 test OK (skipped=26)**; `check --fail-level WARNING` 0 issue; `makemigrations --check --dry-run` drift yo'q (schema o'zgarmadi); `scan_secrets` toza.
- Nazorat yugurishi ikki qismga alohida: `plan_takes_effect_now()` guardi olib tashlanganda 5/9 test yiqildi, `active_plan()` yana denormalizatsiyalangan ustunni qaytarganda 2/9 yiqildi; ikkalasi ham tiklangach 1079 OK. Billing modullarida guardsiz 7 test yiqildi.
- Ochiq owner qarori: qimmatroq tarifga o'tish **darhol** ishlashi kerak bo'lsa, u holda davr ham o'sha kundan boshlanishi (yoki farq hisoblanishi) kerak — hozirgi tuzatish "to'langan kun = olingan kun" variantini tanladi.

---

## 2026-09-04 [Codex]: Payment review yopildi; Windows full-file restore qarzi ajratildi

PR #67 review'i to'g'ri nuqson topdi: standalone receipt admin billing maydonlarini read-only qilgan, lekin enrollment inline'i tahrir taklif qilardi va model guardida 500 berishi mumkin edi. Inline endi invoice/verification tarixini faqat ko'rsatadi, add/delete yopiq va private faylga gate'li havola ishlatadi. Standalone verification checkboxi ham olib tashlandi — qaror canonical auditli backoffice/bot oqimida qoladi.

- Branch: `codex/plan-payment-foundation`; commit: `7c7fff3`; [PR #67](https://github.com/azurebek/azurelms/pull/67) review thread'i dalil bilan resolve qilindi.
- Testlar (env faylsiz, provider keys bo'sh): `python manage.py test --noinput` **1070 OK (skipped=26)**; `AZURELMS_TEST_FILE_DB=1 python manage.py test cohorts.test_payment_plan_integrity cohorts.test_payment_plan_migration cohorts.test_single_pending_receipt --noinput` **30/30 OK**; `check --fail-level WARNING` 0 issue. Eski inline readonly siyosati processda qaytarilganda yangi test **1/1 yiqildi**.
- `7c7fff3`ning uchala required CI check'i yashil; PostgreSQL full suite **1070 OK (skipped=20)**. Yakuniy head/merge statusi PR'da.
- **Halol test chegarasi:** qo'shimcha Windows full-file suite green emas. To'liq suite'dagi restore testi WAL faylini boshqa connection ushlab turganda almashtiradi; `WinError 32`dan keyin test DB buziladi. Pre-task `f4e348b` alohida temp source nusxasida `AZURELMS_TEST_FILE_DB=1 python manage.py test --noinput --keepdb --failfast` aynan `test_restore_brings_back_the_snapshot_state`da yiqildi (**954 test, 2 error**). Joriy full-file diagnostikasi 1062 testda 28 kaskad error berdi; yakka `core.test_backup_restore` esa **15/15 OK**. Demak bu billing regressiyasi emas, oldindan mavjud suite-wide connection/restore lifecycle qarzi; ushbu PR'da unrelated fix qilinmadi.
- Diagnostik yordamchining bir urinishida loyiha runneri o'rniga oddiy Django runner ishlatilgani aniqlanib run bekor qilindi. Uning 25 sinov media fayli live DB'da ishlatilmasligi tekshirilib recoverable temp quarantine'ga ko'chirildi; keyingi dalil loyiha `AzureLmsTestRunner`i bilan olindi. Real DB va migrationdan oldingi backup integrity qayta **ok**.
- Keyingi ish: uch tarif catalog/cohort/policy slice'i. Backup/restore qarzi alohida: ochiq connectionlar bilan live restore ishlatmaslik; full-file test lifecycle'ni tuzatish. Tariflarni sotuvga ochish hali bajarilmagan.

---

## 2026-09-04 [Codex]: Uch tarif uchun poydevor — unpaid niyat faol tarif emas

Owner `writing-block.md` orqali Economic/Standard/Intensive rejasini berdi va qurishni boshlashni buyurdi. Birinchi bounded slice payment integrity: eski `mark_checkout_started` faol `Enrollment.plan`ni almashtirardi, shuning uchun hali to'lanmagan tarif AI limitini oshirishi mumkin edi. Endi niyat `pending_plan`da, tasdiq esa aynan receipt'da qayd etilgan tarifni aktivlashtiradi. Chekning nom/narx/discount/davr snapshoti keyingi katalog yoki enrollment o'zgarishidan mustaqil.

Web va bot bitta checkout/receipt service'lariga ulangan. Enrollment → receipt lock tartibi parallel approve/approve va approve/reject uchun bir g'olib, bitta audit va notification beradi. Oddiy save billing tarixini o'zgartirishni, tasdiqlangan chekni unverify/delete qilishni rad etadi; bu low-level QuerySet/cascade uchun DB-wide append-only claim emas.

`cohorts.0016` additive: ochiq niyatlar va pending cheklar legacy metadata bilan ko'chadi. Eski tasdiqlangan cheklarga hozirgi enrollmentdan tarif tarixi to'qilmaydi. Oldingi kod faol tarifni allaqachon almashtirgan bo'lsa, haqiqiy oldingi tarifni dalilsiz tiklashga urinilmaydi. Yangi paketlar/AI quota hali sotuvga yoqilmadi; admission va qolgan bosqichlar `pricing-packages-plan.md`da, A4 backlog va project-context yangilandi.

- Branch: `codex/plan-payment-foundation`; required CI/merge dalili: [PR #67](https://github.com/azurebek/azurelms/pull/67)
- Commit: `7efe6f2`
- Test holati (env faylsiz, Gemini/Telegram keys bo'sh): `python manage.py test --noinput` — **1068 test OK (skipped=26)**; `AZURELMS_TEST_FILE_DB=1 python manage.py test cohorts.test_payment_plan_integrity cohorts.test_payment_plan_migration --noinput` — **22/22 OK**, concurrency ham yugurdi. `check --fail-level WARNING` 0 issue, `makemigrations --check --dry-run` drift yo'q; `scan_secrets` toza.
- Nazorat yugurishi: eski active-plan mutation qaytarilganda 2/2, jonli enrollment nomi tarixga qaytarilganda 2/2 test yiqildi; faqat process monkeypatchi, fayllar o'zgarmadi.
- Browser: izolyatsiyalangan in-memory test DB, soxta student/owner, pending sahifa va backoffice approve amali o'tdi; to'g'ri purchased plan ko'rindi. Haqiqiy to'lov/akkaunt ishlatilmadi. Mobile sign-off qilinmadi.
- Qo'shimcha verifikatsiya: file-backed buyruqqa `cohorts.test_single_pending_receipt` qo'shilganda **28/28 OK**. Local `backup_db` → `migrate cohorts 0016 --noinput` o'tdi; integrity-ok zaxira `backups/db-20260904-052621.sqlite3` (untracked/ignored). Read-only solishtirishda 125 jadvalning avvalgi qiymatlari saqlandi, kutilgan checkout timestamp cleanup va migration ledgeri bundan mustasno.
- Davom etilishi kerak: keyingi slice — catalog availability, cohort tier/capacity va plan policy; undan keyin xizmat workflow/UI/analytics. Butun tarif rejasi tugadi degani emas; CI/merge joriy holati yuqoridagi PR'da.

---

## 2026-09-04 [Claude Code]: Billing auditi — pulni web'dan qabul qilib bo'lmasdi

Owner "oqimlar tayyorligiga ishonmayapman, billing tizimini tekshir" dedi. Audit qilindi va **operatsion bo'shliq** topildi.

**Avval yaxshi xabar.** Pul hisobining o'zi puxta yozilgan: summa hech qachon mijozdan kelmaydi (faqat `plan_id`, narx serverda `plan.price` dan olinadi), chegirma hisobi to'g'ri va nolda cheklangan, promo kod qulf ostida tekshiriladi, bitta enrollmentda bitta kutayotgan chek **bazadagi cheklov** bilan kafolatlangan, tasdiqlash idempotent, rad etishda promo bo'shatiladi. Muddat tugashi esa `has_active_access()` da **jonli hisoblanadi** — ya'ni cron ishlamasa ham kirish o'z vaqtida yopiladi.

**Bo'shliq boshqa joyda edi: chekni tasdiqlash yuzasi.** `/admin/` tekshirildi — **404**, chunki `ENABLE_LEGACY_ADMIN=False`. Backoffice bosh sahifasi kutayotgan cheklarni faqat **ko'rsatardi**, tugmasi yo'q edi. Ya'ni chekni tasdiqlashning yagona yo'li Telegram bot: bot ishlamasa yoki owner hisobi ulanmagan bo'lsa, kelgan pulni qabul qilib bo'lmasdi.

Sabab arxitekturaviy: pulga tegadigan yagona qaror `bot/services.py` ichida yashagan, ya'ni **adapter biznes qoidasini egallab olgan** edi. Mantiq `cohorts/receipt_service.py` ga ko'chirildi (`source` parametri bilan), bot esa endi yupqa qobiq. Web yuzasi `/backoffice/receipts/` — sabab + tasdiqlash + audit, A2 mutation naqshi bo'yicha.

Yo'lda saqlangan uch xususiyat: ruxsatsiz urinish ham auditga tushadi (pul qaroriga kim urinib ko'rgani ko'rinishi kerak), ikki marta tasdiqlash muddatni ikki marta uzaytirmaydi, rad etishda promo kod qaytadi.

Nazorat yugurishi ikki qavat uchun: forma tekshiruvi chetlab o'tilganda 1 test, ruxsat tekshiruvi olib tashlanganda 2 test yiqildi.

**Halol chegara:** yangi sahifa brauzerda ko'z bilan **ko'rilmadi** — pane lokal serverga ulana olmadi va owner-only sahifaga kirish uchun parol kerak. HTML darajasida tekshirildi (tugmalar, forma maydonlari, CSRF, chek ma'lumotlari, rasm havolasi). Owner sahifani ochib ko'rishi kerak.

- Branch: `claude/receipt-approval-on-web` -> PR
- Yangi: `cohorts/receipt_service.py`, `core/receipt_forms.py`, `templates/backoffice/receipts.html`, `core/test_receipt_decisions.py` (14 test). Tegilgan: `bot/services.py` (yupqa qobiqqa aylandi), `core/views.py`, `core/urls.py`, dashboard havolasi
- Test holati: to'liq suite **1046/1046 OK** (skipped=24); `check --fail-level WARNING` 0 issue
- Davom etilishi kerak: owner sahifani ko'rishi; tarif farqi (`PLAN_MATRIX`) hamon bo'sh — ya'ni hozir eng arzon tarif ham to'liq kirish beradi

---

## 2026-09-04 [Claude Code]: "Faqat o'zgargan ustunni yoz" — blur nuqsonini butun kodda qidirish

Blur hisoblagichi nuqsonidan keyin (PR #59) shu naqsh butun kod bo'ylab qidirildi: `obj.save()` ni **argumentsiz** chaqirish butun qatorni obyektdagi (ehtimol eskirgan) qiymatlar bilan qayta yozadi va parallel yozuvchining natijasini jimgina bosib ketadi.

**Eng qimmatlisi kutilmagan joyda chiqdi — profil sozlamalari.** `SettingsAccountView` oddiy `UpdateView` + `ModelForm`, ya'ni saqlashda `CustomUser` ning butun qatori yoziladi. O'sha qatorda profilga aloqasi yo'q maydonlar bor: `total_xp` (uni `users/xp.py` beradi) va `ai_tone`/`ai_model`/`ai_skill`/`ai_memory_enabled` (ularni `/users/settings/ai-*` endpointlari o'zgartiradi).

Amaliy oqibati ikkita va ikkalasi ham jim: bir tabda AI ohangini o'zgartirib boshqasida profilni saqlasangiz ohang **eskisiga qaytadi**; profil saqlanayotgan lahzada berilgan XP esa **yo'qoladi**. Yechim — formaning o'z `save()` i faqat `Meta.fields` ni yozadi.

Qolgan uchtasi: to'lov cheki tasdiqlanganda `Enrollment` qatori to'liq yozilardi (parallel transfer/promotion natijasini bosishi mumkin), parol o'zgartirishda `CustomUser` qatori to'liq yozilardi, va `ExamAttempt.calculate_total_score` — **hech kim chaqirmaydigan** metod bo'lib, `self.save()` ni argumentsiz chaqirardi. Jonli yo'l `finalize_review()` allaqachon to'g'ri yozilgan, shuning uchun o'lik nusxa olib tashlandi: uni chaqirgan birinchi odam aynan blur nuqsonini qaytarardi.

**Testda yana o'sha saboqqa urildim.** Avval ikkita test yozdim — "XP omon qoladi" va "AI ohangi omon qoladi". Ikkalasi ham tuzatishsiz **o'tib ketdi**: `UpdateView` obyektni so'rov boshida yuklaydi, ya'ni bitta so'rov ichida eskirish yo'q. Ular forma darajasidagi bitta testga almashtirildi — u formani ataylab eskirgan nusxa bilan quradi va tuzatishsiz yiqiladi.

Bu bugungi uchinchi holat (blur, mehmon limiti, endi bu): **da'vo bilan test bir xil narsani aytishi kerak**, aks holda yashil rang yolg'on ishonch beradi.

- Branch: `claude/write-only-what-changed` -> PR
- Yangi: `core/test_targeted_writes.py` (6 test). Tegilgan: `users/forms.py`, `users/views.py`, `cohorts/models.py`, `courses/models.py`
- Nazorat yugurishi: forma override olib tashlanganda 2 test, enrollment `update_fields` olib tashlanganda 1 test yiqildi
- Test holati: to'liq suite **1032/1032 OK** (skipped=24); migration drift yo'q; `check --fail-level WARNING` 0 issue
- Davom etilishi kerak: yo'q

---

## 2026-09-04 [Claude Code]: Mehmon demo chegarasi — tekshirish va band qilish bitta amalga birlashdi

K11 dan qolgan oxirgi band. Oqim shunday edi: `if used >= LIMIT` tekshiruvi, keyin provider chaqiruvi, keyin hisoblagichni oshirish. Ikki savol bir vaqtda kelsa **ikkalasi ham** tekshiruvdan o'tardi — chegara 5 bo'lsa ham mehmon 6 ta bepul javob olardi.

Endi slot chaqiruvdan **oldin** shartli `UPDATE` bilan band qilinadi (`demo_questions_used < LIMIT` filtri faqat bitta so'rovda mos keladi), provider yiqilsa esa slot qaytariladi — javob bermagan chaqiruv mehmonning bepul savolini yemasligi kerak.

**Bugungi eng muhim saboq testda.** Parallel testni yozdim, u o'tdi. Nazorat yugurishida eski `check-then-act` kodni qaytardim — test **yana o'tdi**, ya'ni hech nimani isbotlamasdi. Sabab: default test bazasi shared-cache in-memory SQLite va u oqimlar orasidagi haqiqiy qulflash semantikasini ko'rsatmaydi. Aynan shu testni `AZURELMS_TEST_FILE_DB=1` bilan yugurtirganda esa haqiqat chiqdi:

```
AssertionError: 2 != 1 : [False, False, True, True]
```

Bitta slotdan ikkita savol o'tgan. Ya'ni nuqson ham, tuzatish ham real; faqat uni ko'rsatadigan sharoit kerak edi.

Shuning uchun test `core.qa_support.skip_unless_file_backed_db` bilan defaultda **skip** bo'ladi — aynan `aicontrol/test_supply_concurrency.py` dagi naqsh. O'tib ketadigan, lekin hech nimani tekshirmaydigan test yo'qidan yomonroq: u yashil rang bilan yolg'on ishonch beradi.

Bu bugungi ikkinchi holat — birinchisi blur hisoblagichi edi, u yerda ham birinchi test da'vosini emas, boshqa narsani tekshirgan edi.

- Branch: `claude/guest-demo-limit-lease` -> PR
- Yangi: `bot/test_guest_demo_limit.py` (5 test, biri fayl bazasini talab qiladi). Tegilgan: `bot/services.py`, `02-yol-xarita.md`
- Test holati: to'liq suite **1026/1026 OK** (skipped=24); fayl bazasi bilan concurrency **14/14 OK**
- K11: guest qismi yopildi. Ochiq qolgani — alohida OS processlari bilan takrorlash (joriy prooflar bitta process ichidagi oqimlar bilan)

---

## 2026-09-03 [Claude Code]: K11 auditi — xavf ro'yxati bir narsani, kod boshqasini aytdi

K11 riski shunday yozilgan edi: *"SmartForm/guest counterlari va lesson reindex batch'i uchun to'liq lease/claim yo'q, duplicate work oynasi qolishi mumkin"*. Qurishdan oldin o'lchab ko'rdim va holat **teskari** chiqdi.

`embed_texts` supply kalitini `request_key + call_type + model + dimension + input_hash` dan **kunlik** fingerprint qilib quradi; SmartForm esa `smart-form + session.pk + turn matni` dan. `reserve_supply` shu kalit ledgerda bo'lsa `SupplyDuplicate` bilan **tarmoqqa chiqmasdan** rad etadi. Ya'ni ikkita parallel reindex bir xil darsni ikki marta embed qilmaydi va kvota ikki marta sarflanmaydi — himoya allaqachon bor edi, faqat u xavf ro'yxatida yozilmagan.

**Haqiqiy nuqson boshqa joyda edi va uni takrorlab ko'rsatdim.** `reindex_lessons` bu rad etishni umumiy `except Exception` bilan ushlab, darsni `failed_lessons` deb sanardi va traceback yozardi:

```
BIRINCHI: {'total_lessons': 1, 'indexed_lessons': 1, 'total_chunks': 1}
IKKINCHI: {'total_lessons': 1, 'failed_lessons': 1}
```

Ikkinchi yugurishda hech narsa yiqilmagan — chunklar bazada, ledger to'g'ri ish qilgan. Lekin operator "1 dars indekslanmadi" deb ko'radi va qayta uraveradi; qayta urinish esa kun oxirigacha **hech qachon** o'tmaydi.

Takrorlash sharti oddiy va real: `--force` bilan ikkinchi marta yugurtirish va oradagi kesh yo'qolishi. Lokal profil `LocMem` keshdan foydalanadi — ya'ni kesh **server har qayta ishga tushganda** tozalanadi.

Tuzatish: dublikat alohida `skipped_duplicate` holatiga ajratildi (buyruq ham uni chiqaradi). Xuddi shu ajratish `reindex_ai_memory` va SmartForm extractorida ham qilindi — u yerlarda dublikat "xato" bo'lib loglanardi.

Muhim chegara testda mahkamlangan: **haqiqiy nosozlik hamon `failed_lessons`** — dublikatni ajratish nosozlikni yashirmaydi.

Nazorat yugurishi: dublikat bloki olib tashlanganda 5 testdan 1 tasi yiqildi (aynan asosiy da'vo).

Xavf ro'yxati ham to'g'rilandi: K11 dan reindex/SmartForm qismi yopildi, **guest demo limit tekshiruvi** (check-then-act, hisoblagich atomik lekin lease emas) va alohida OS-process takrori ochiq qoladi.

- Branch: `claude/reindex-duplicate-is-not-a-failure` -> PR
- Yangi: `messenger/test_reindex_duplicate.py` (5 test). Tegilgan: `messenger/rag.py`, `messenger/management/commands/reindex_rag.py`, `messenger/management/commands/reindex_ai_memory.py`, `ai/smart_form/extractor.py`, `02-yol-xarita.md`
- Test holati: to'liq suite **1021/1021 OK** (skipped=23); migration drift yo'q; `check --fail-level WARNING` 0 issue
- Davom etilishi kerak: K11 ning guest limit qismi

---

## 2026-09-03 [Claude Code]: Landingdagi ikkita scrollbar — CSS ning bir o'qi ikkinchisini o'zgartiradi

Owner sahifani ochib "o'ng tarafda nega ikkita yonma-yon scroller bor" dedi. Codex tashxis qo'ygan edi; men uni **o'zim o'lchab** tasdiqladim, keyin tuzatdim.

Sabab spetsifikatsiyadagi qoida: `overflow` ning bir o'qi `visible` bo'lmasa, ikkinchi o'qdagi `visible` **avtomatik `auto` ga aylanadi**. `templates/index.html` dagi asosiy wrapper faqat `overflow-x: hidden` deb yozgan edi, brauzer esa unga `overflow-y: auto` berdi — wrapper alohida scroll konteyneriga aylandi va sahifaning o'z scrollbari yonida yana bittasini chizdi.

Brauzerda o'lchangan holat: `overflow-y: auto` (avtomatik), `scrollHeight 5914 > clientHeight 5898`, scrollbar kengligi **15px**.

Yechim `overflow-x: clip` — u gorizontal chiqishni xuddi shunday yashiradi, lekin scroll konteyneri yaratmaydi. Jonli elementda sinab ko'rildi: `overflow-y` yana `visible` bo'ldi va 15px scrollbar yo'qoldi.

`hidden` zaxira sifatida **oldinda** qoldirildi: `clip` ni tushunmaydigan eski Safari (< 16) uni saqlaydi va eski xulq bilan ishlaydi. Test tartibni ham tekshiradi — zaxira keyin tursa, u yangi brauzerda g'olib bo'lib qolardi.

**Xuddi shu naqsh ikkinchi joyda ham bor, lekin u xavfsiz.** `static/css/sit.css` da `body{overflow-x:hidden}` yozilgan. Taxmin qilmasdan o'lchadim: SIT sahifasida `overflow-y` ham `auto` ga aylangan, ammo **ichki scrollbar yo'q** — chunki `body`/`html` dagi `overflow` viewport'ga o'tadi, yangi konteyner yaratmaydi. Shuning uchun u tegilmadi.

Yo'lda: joriy dev server `--noreload` bilan ishga tushirilgani uchun shablon keshi yangilanmadi va o'zgarish jonli sahifada ko'rinmadi. Tekshiruv o'z jarayonimda render qilish orqali bajarildi; CSS xulqi esa jonli elementda alohida isbotlandi.

Nazorat yugurishi: tuzatish olib tashlanganda 3 testdan 2 tasi yiqildi.

- Branch: `claude/landing-double-scrollbar` -> PR
- Yangi: `core/test_landing_scroll_container.py` (3 test). Tegilgan: `templates/index.html` (bitta qator)
- Test holati: to'liq suite **1016/1016 OK** (skipped=23); `check --fail-level WARNING` 0 issue
- Davom etilishi kerak: yo'q

---

## 2026-09-03 [Claude Code]: Merge ruxsati usulni ham belgilaydi — auto-merge va repo sozlamasi unga kirmaydi

Owner ikkala agentga bir xil doimiy ruxsat berdi: yashil PR'ni alohida so'ramay merge qilish. Ikkalamiz uni **boshqacha** talqin qildik va farq muhim chiqdi.

Men har safar `gh pr checks --watch` bilan kutib, holatni ko'rib, `gh pr merge --merge` qildim — yettita PR shu tartibda. Codex esa yo'lni qisqartirish uchun **repository sozlamasini** yoqdi (`allow_auto_merge: true`) va PR'ni auto-merge'ga qo'ydi.

Owner buni ko'rib, qaytarishni va mening usulimni qoida qilib yozishni buyurdi.

**Nega bu muhim, garchi xavf past bo'lsa ham.** Auto-merge branch himoyasini bo'shatmaydi — PR baribir uchala check yashil bo'lmaguncha merge bo'lmaydi. Farq boshqa joyda: bitta PR uchun berilgan ruxsat bilan **repository konfiguratsiyasi** o'zgartirildi, u esa doimiy va hamma uchun amal qiladi. Chegara amalning xavflilik darajasida emas, uning **turida**: "shu PR'ni merge qil" va "repo sozlamasini o'zgartir" bir xil ruxsatga sig'maydi.

Codex to'g'ri qilgan joylar ham bor va ular yozib qo'yishga arziydi: `admin bypass` dan ochiq voz kechdi, merge'ni majburlamadi va blokerni (code-review izohi) mazmunan tuzatdi.

Bajarilgan ish: `allow_auto_merge` `false` ga qaytarildi, PR #60 dagi armed auto-merge o'chirildi. `rules-for-agents.md` §9 da Codex yozgan bo'lim **saqlanib**, unga usul va taqiqlar qo'shildi — `--auto` yo'q, repo sozlamasi yo'q, branch protection tahriri yo'q, boshqa agentning PR'i yo'q. `AGENTS.md` dagi kirish yozuviga ham bir qatorlik usul qo'shildi.

Yo'ldagi kuzatuv: ikkalamiz `rules-for-agents.md` ga deyarli bir vaqtda yozdik. Codex'niki oldin merge bo'ldi; men uning matnini o'chirmasdan ustiga qo'shdim. §13 dagi collision protokoli aynan shu holat uchun — bu safar owner ko'rsatma bergani uchun to'xtash shart bo'lmadi.

- Branch: `claude/agent-merge-protocol` → PR
- Tegilgan: `nuclear-program/rules-for-agents.md` (§9), `AGENTS.md`
- Test holati: faqat hujjat; `git diff --check` toza
- Davom etilishi kerak: yo'q

## 2026-09-03 [Codex]: Yashil agent PR'lari uchun standing merge vakolati

Azurbek odatiy merge'lar uchun qayta-qayta tasdiq so'ralmasligini belgiladi. Endi agent faqat o'z prefiksidagi, uchala required CI yashil, review izohlari yopilgan, `main` bilan yangilangan va conflictsiz PR'ni alohida so'ramasdan merge qiladi; `--admin` va branch-protection bypass taqiqlangan. Conflict, failed/missing check, destructive migration, data-loss yoki secret/security anomaly ownerga eskalatsiya qilinadi. Repository'da protected-branch gate'larini kutib merge qilish uchun auto-merge ham yoqildi.

- Branch: `codex/docs-truth-sync`
- Commit: `117fabb`
- Tegilgan: `AGENTS.md`, `nuclear-program/rules-for-agents.md`
- Test holati: docs-only `git diff --check` — toza
- Davom etilishi kerak: yo'q; qoida barcha keyingi agent PR'lariga amal qiladi

## 2026-09-03 [Codex]: Living docs main bilan qayta sinxronlandi

Read-only audit `marinebook` yangilanayotganini, ammo `project-context.md` va launch status jadvallari turli sanalardagi haqiqatni aralashtirganini ko'rsatdi. Eng xavfli driftlar joriy fallback sifatida retired `gemini-2.5-flash-lite`ni ko'rsatish, `8s/20s` eski deadline, CI/`SystemAuditEvent`/heartbeat/`ReleaseRecord`/CSP v4 yo'q degan yopilgan da'volar, A3/A4 status zidligi va guest demo default-off holatini eskicha tasvirlash edi.

Truth-sync joriy kod va merge qilingan PR daliliga tayandi: runtime Python 3.12.10, Django 6.0.8, Daphne 4.2.3, Channels 4.3.2, Celery 5.6.2, google-genai 1.65.0 va Aiogram 3.30.0; Gemini primary/fallback `3.1/3.5`, timeout/deadline `15s/35s`; SQLite va CI PostgreSQL prooflari yopilgan, K11 caller lease/claim ochiq. `project-context.md`ga canonical lesson-access, atomic XP, entitlement, audit/flags/cost va sample-content ownership xaritasi ham qo'shildi. Tarixiy test sonlari historical baseline deb belgilandi; joriy volatile dalil latest marinebook/PRga yo'naltirildi.

- Branch: `codex/docs-truth-sync`
- Commit: `76ce2b1`
- Tegilgan: `AGENTS.md`, `project-context.md`, `telegram-bot-plan.md`, launch-plan README/strategiya/roadmap/backlog/ops va ikkita historical marinebook placeholder
- Test holati: relative Markdown link scan — `MARKDOWN_LINKS_OK`; `git diff --check` — toza; env fayl/API keylar o'chirilgan `python manage.py check --fail-level WARNING` — 0 issue
- Davom etilishi kerak: K11 code closeout alohida; A3 real/demo cohort, A4 `PLAN_MATRIX` va A5 uch qurilmali sign-off owner gate'lari

## 2026-09-03 [Claude Code]: `read-modify-write` auditi — blur hisoblagichi butun imtihon qatorini qayta yozardi

PR #55 da XP uchun `award_xp()` qo'yib, "shu naqsh boshqa hisoblagichlarda ham bormi" degan bandni ochiq qoldirgandim. Shu audit bajarildi.

Beshta nomzod topildi. Uchtasi xavfsiz chiqdi: `users/streak.py` `@transaction.atomic` + `select_for_update()` bilan himoyalangan, `bot/outbox.py` dagi `attempts` qatori atomik claim bilan bitta workerga biriktirilgan, `ai/providers/gemini.py` dagi hisoblagich esa bazada emas, obyekt ichida.

**Ikkitasi himoyasiz edi va biri kutganimdan jiddiyroq.**

`courses/views.py::LogBlurWarningView` hisoblagichni Pythonda oshirib, `attempt.save()` ni **`update_fields`siz** chaqirardi — ya'ni bitta ustunni emas, `ExamAttempt` ning butun qatorini o'zidagi qiymatlar bilan qayta yozardi. Yo'qotish mumkin bo'lgan maydonlar: `is_completed`, `completed_time`, `score`, `passed`, `is_reviewed`, `reviewed_at`, `reviewed_by`, `review_notes`. Blur hodisasi oynadan chiqishda otiladi, ya'ni u imtihonni topshirish bilan deyarli bir vaqtda keladi — yo'lda qolgan blur so'rovi tugallangan imtihonni `in progress` ga qaytarib, ballni nolga tushirishi mumkin edi.

Ikkinchisi — `bot/services.py` dagi guest demo hisoblagichi. U `F()` ga o'tkazildi, **lekin K11 yopilmadi:** limit tekshiruvi hamon alohida o'qishga tayanadi, ya'ni tez ketma-ket kelgan savollar chegaradan bittasini o'tkazib yuborishi mumkin. Endi hech bo'lmasa hisoblagichning o'zi yo'qotmaydi.

**Birinchi testim yaroqsiz edi va buni nazorat yugurishi ko'rsatdi.** Men poygani "eskirgan nusxa" o'zgaruvchisi bilan modellashtirgandim; test tuzatishsiz ham o'tib ketdi, chunki view har so'rovda attemptni **yangidan** o'qiydi — bitta so'rov ichida eskirish yo'q, haqiqiy poyga esa ikkita parallel so'rovni talab qiladi va uni bitta oqimli test klienti ko'rsata olmaydi.

Test qayta yozildi: `CaptureQueriesContext` bilan yuborilgan `UPDATE` tekshiriladi — u faqat `blur_warnings` ustuniga tegishi va oshirish SQL ichida (`F()`) bajarilishi kerak. Qayta yozilgan test eski naqshda 2 ta yiqiladi.

Saboq: da'vo bilan test bir xil narsani aytishi kerak. "Poyga xavfsiz" deb yozib, aslida "view fresh o'qiydi" ni tekshirib qo'yish oson.

- Branch: `claude/exam-blur-lost-update` → PR
- Yangi: `courses/test_blur_warning_isolation.py` (4 test). Tegilgan: `courses/views.py`, `bot/services.py`
- Test holati: to'liq suite **1013/1013 OK** (skipped=23); migration drift yo'q; `check --fail-level WARNING` 0 issue
- Davom etilishi kerak: K11 (guest/SmartForm counter uchun lease/claim) ochiq qoladi

## 2026-09-03 [Claude Code]: `pip-audit` tarmoq uzilishini zaiflik deb ko'rsatmaydi

PR #54 da xavfsizlik ishi qizil bo'ldi. Sababi kodda emas edi: `pip-audit` PyPI advisory bazasiga chiqadi va o'sha chiqish `ConnectionResetError` bilan uzildi. Uchala tekshiruvdan ikkitasi yashil, bittasi tarmoq sababli qizil — natijada toza PR merge bo'lmay turdi.

**Nozik joyi shundaki, exit kodiga qarab qayta urinib bo'lmaydi.** `pip-audit` zaiflik **topganda ham** nolga teng bo'lmagan kod qaytaradi. Ya'ni "yiqildi" o'zi "tarmoq uzildi" degani emas — aks holda qayta urinish haqiqiy topilmani ham yuvib yuborardi.

Ajratuvchi belgi — hisobotning o'zi: JSON to'liq bo'lsa, natija haqiqiy va qayta urinish shart emas. Yaroqsiz yoki bo'sh bo'lsa — bu nosozlik. Shu mantiq bilan uch urinish qo'yildi.

**Gate fail-closed bo'lib qoladi:** uch urinishdan keyin ham yaroqli hisobot bo'lmasa, ish qizil. Tarmoq uzilishi jimgina "zaiflik yo'q" ga aylanmaydi — bu eng muhim shart edi, chunki teskarisi xavfsizlik gate'ini bo'shatib qo'yardi.

Workflow faylini unit test bilan qoplab bo'lmaydi, shuning uchun mantiq lokalda soxta `pip-audit` bilan uch stsenariyda yugurtirildi: muvaffaqiyat (bitta urinish, `exit=0`), zaiflik topilgan (qayta urinishsiz, `exit=0`, keyingi qadam baholaydi) va tarmoq uzilishi (uch urinish, `exit=1`). Uchalasi ham kutilgandek ishladi.

Uchala required check nomi **o'zgarmadi** — fayldagi ogohlantirish aynan shu haqda: nom o'zgarsa GitHub hech qachon kelmaydigan checkni kutadi va har qanday PR abadiy bloklanadi.

- Branch: `claude/ci-pip-audit-retry` → PR
- Tegilgan: `.github/workflows/ci.yml` (faqat `pip-audit` qadami)
- Test holati: workflow o'zgarishi — lokal suite'ga ta'sir qilmaydi; mantiq yuqoridagi uch stsenariyda tekshirildi. YAML tuzilishi va job nomlari tasdiqlandi
- Davom etilishi kerak: yo'q

## 2026-09-03 [Claude Code]: Cover sarlavhasi — men aytgan nuqson yo'q ekan, boshqasi bor ekan

**Avval tuzatish: 3-sentabr namuna kontent yozuvida "gradient cover sarlavhasi kartadan chiqib ketdi" deb yozgandim. Bu noto'g'ri.** Brauzerda o'lchab ko'rilganda eng uzun satr eski algoritmda ham `1049px` chiqdi — `1200px` canvas ichida bemalol sig'adi. O'sha xulosa skrinshotning **eskirgan kadriga** asoslangan ekan.

Bu bugungi uchinchi holat: pane skrinshoti bir necha marta eski yoki yarim kompozit kadr qaytardi (sticky header ostidagi oq maydon, mavjud bo'lmagan ikki ustunli layout va shu). Saboq aniq: **skrinshot dalil emas, o'lchov dalil.** Sahifa haqidagi da'voni DOM'dan yoki `getComputedTextLength()` dan olish kerak.

**Haqiqiy muammo o'lchov paytida topildi va u torroq.** `_split_title` faqat bo'sh joy bo'yicha bo'ladi, ya'ni bitta uzun so'z bitta satr bo'lib qolaveradi. `_title_block` esa shriftni zinapoya bilan tanlab `78` da to'xtardi va zinapoya satr **uzunligiga** qarardi, natijaviy **kenglikka** emas. 76 belgili bo'linmas so'z shu sababdan `3049px` chiqadi — canvas'dan ikki yarim barobar keng, matn qirqiladi va ikkala chetdan oqib ketadi.

Tuzatish ikki qavatli: shrift eng uzun satrga moslanadi (`min` zinapoya bilan, `46` polida to'xtaydi), keyin taxmin yetmagan satrga `textLength` + `lengthAdjust="spacingAndGlyphs"` qo'yiladi. Ikkinchisi muhim, chunki cover data-URI SVG bo'lib `<img>` orqali yuklanadi — `Manrope` **umuman yuklanmaydi** va brauzer o'z fallback shriftini qo'yadi. Shrift metrikasiga tayangan har qanday taxmin shu yerda ishonchsiz; `textLength` esa metrikadan qat'i nazar kafolat beradi.

O'lchangan natija: bo'linmas so'z eski kodda `3049px`, yangi kodda `1000px` ga qattiq cheklanadi. Oddiy uzun kurs nomi `1049px` dan `871px` ga tushdi — bu toshishni tuzatmaydi, chetgacha borib qolgan zaxirani kengaytiradi.

`cover_art` da ilgari **bironta test yo'q edi**; endi 8 ta bor. Nazorat yugurishi ikki qavat uchun alohida: kenglikka moslash olib tashlanganda 1 test, `textLength` kafolati olib tashlanganda 2 test yiqildi.

Yo'ldagi tuzatish: `core/test_content_seed.py` dagi noto'g'ri da'vo ham to'g'rilandi. Qisqa cover sarlavhasi baribir beriladi, lekin sababi boshqa — kartada cover `318x128` ga siqiladi va uch satrli uzun nom o'sha o'lchamda o'qilmaydi. Bu dizayn tanlovi, nuqson tuzatishi emas.

- Branch: `claude/cover-art-title-fit` → PR
- Yangi: `courses/test_cover_art_title.py` (8 test). Tegilgan: `courses/cover_art.py`, `core/test_content_seed.py`
- Test holati: to'liq suite **1009/1009 OK** (skipped=23); migration drift yo'q; `check --fail-level WARNING` 0 issue
- Davom etilishi kerak: `pip-audit` gate'i tarmoq uzilishida soxta qizil beradi (PR #54 da bir marta bo'ldi) — alohida band

## 2026-09-03 [Claude Code]: Mini App uchinchi adapter sifatida qulflandi — nuqson topilmadi, va bu ham natija

A3 ning oxirgi agent bajara oladigan bandi: *"Mini App deep action parity"*.

**Avval audit, keyin xulosa.** Mini App'ning o'zi kutilganidan yaxshi holatda chiqdi: `initData` imzosi va muddati tekshiriladi, hisob `is_active` bo'lishi shart, ulanmagan Telegram hisob sessiya olmaydi, `safe_next_path` open-redirect'ni yopadi, hamma sahifa `@login_required`. Ma'lumot ham canonical — `users.views.build_student_enrollments` qayta ishlatiladi, dublikat hisob yo'q.

**Frame masalasi ham to'g'ri yechilgan ekan.** Men bu yerda nuqson kutgandim: Mini App sahifalari `xframe_options_exempt`, lekin uning asosiy amali — "Davom ettirish" tugmasi — platforma sahifasiga olib boradi, ya'ni WebView ichida `X-Frame-Options: DENY` uni bloklashi mumkin edi. Tekshirsam, `TelegramMiniAppFrameMiddleware` **sessiya bo'yicha** ishlaydi (yo'l bo'yicha emas), ya'ni Mini App sessiyasidagi har sahifa to'g'ri header oladi. `core/test_csp.py` buni allaqachon platforma sahifasida sinaydi.

**Shunda nima qoldi?** Sinalmagan yagona da'vo: Mini App sessiyasi golden flow amallarida web bilan **bir xil** javob beradimi. Bu bo'shliq nazariy emas — sessiyada `telegram_miniapp` bayrog'i bor va u allaqachon middleware xulqini o'zgartiradi. Kelajakda kimdir uni "ishonchli Telegram sessiyasi" deb talqin qilib, ruxsat qarorini unga bog'lashi mumkin.

`bot/test_miniapp_parity.py` shu yo'lni oldindan yopadi: ochiq dars ochiladi, yopiq dars **rad etiladi**, yopiq vazifa topshirilmaydi, deaktivatsiya qilingan hisob sessiya olmaydi, bayroq oddiy login'ga ko'chmaydi. Eng muhimi — bir xil foydalanuvchi, bir xil to'rtta URL: web sessiyasi va Mini App sessiyasi status kodlari **teng** bo'lishi kerak.

**Nuqson topilmadi va bu ham natija.** Lekin o'tib ketgan test o'zi hech nimani isbotlamaydi, shuning uchun nazorat yugurishi ikki yo'nalishda qilindi: `miniapp_auth` dan `is_active` olib tashlanganda va Mini App bayrog'i dars qulfini ochadigan qilinganda 7 testdan 3 tasi yiqildi. Ya'ni shartnoma haqiqatan qulflangan.

Backlog statusi ham yangilandi: A3 `IN PROGRESS` → `IMPLEMENTED/TESTED`. Ataylab `EVIDENCE READY` emas — avtomat E2E kodni tekshiradi, jonli dars kunini emas. Qolgan qism owner'niki: real yoki demo cohort bilan boshdan-oxir o'tish.

- Branch: `claude/a3-miniapp-parity-contract` → PR
- Yangi: `bot/test_miniapp_parity.py` (7 test). Tegilgan: `nuclear-program/launch-plan/03-mahsulot-backlog.md`. **Ishlab chiqarish kodi o'zgarmadi** — bu slice mavjud xulqni qulflaydi
- Test holati: to'liq suite **1001/1001 OK** (skipped=23); migration drift yo'q; `check --fail-level WARNING` 0 issue
- Davom etilishi kerak: A3 uchun owner o'tishi. Ikkita kichik qarz ochiq qoladi — `cover_art` da uzun sarlavha toshishi va `pip-audit` gate'ining tarmoq flake'iga mo'rtligi (PR #54 da bir marta soxta qizil bergan)

## 2026-09-03 [Claude Code]: Oltin oqim E2E — test yozilishi bilan XP yo'qolishini topdi

A3 ning qolgan bandi: *"test cohortda end-to-end"* va *"adapter parity contract"*. Mavjud testlar oqimning **bo'laklarini** qamragan edi (davomat parity, sessiya atomikligi, dars release, grade→learner, checkout parity), ammo bitta o'quvchini boshidan oxirigacha olib o'tadigan yo'l yo'q edi.

Farqi bor va u darhol ko'rindi. Bo'lak testlar har servis o'z ishini qilishini isbotlaydi; E2E test qadamlar **bir-biriga ulanishini** isbotlaydi. Aynan ulanishda nuqson chiqdi.

**Topilma: XP `read-modify-write` bilan yozilardi va yo'qolardi.** Uch joyda bir xil naqsh bor edi (`cohorts/attendance_service.py`, `courses/submission_service.py` da ikki marta):

```python
user.total_xp = user.total_xp + delta
user.save(update_fields=["total_xp"])
```

Qiymat Python xotirasidagi nusxadan o'qiladi va o'sha nusxa asosida qaytariladi. Bot bitta `lms_user` nusxasini bir necha servis chaqiruvi bo'ylab uzatadi — natijada o'qituvchi vazifani tasdiqlab **+25 XP** bergandan keyin quiz baholanganda jami XP `25` dan `20` ga **tushib** ketdi. Xato ham berilmadi, log ham qolmadi.

Yechim — `users/xp.py::award_xp()`, yagona yozuv nuqtasi: qo'shish `F()` bilan bazada bajariladi, nol chegarasi `Greatest` bilan yana bazada qo'yiladi (aks holda uni ushlash uchun qayta o'qish kerak bo'lardi va muammo qaytardi). Uchala chaqiruvchi shunga o'tdi.

**To'liq suite bitta xatoni ushladi va u qimmatli edi:** `type(user).objects` web'da yiqiladi, chunki `request.user` — `SimpleLazyObject`, ya'ni `type(user)` o'ram klassi. `get_user_model()` ga o'tildi. Faqat E2E va focused testlar bilan chegaralansam, buni o'tkazib yuborardim.

E2E testning o'zi ham qoladi: `release → o'qish → vazifa → review → keyingi dars ochiladi → quiz → XP` yo'lini yurib chiqadi va **har qadamdan keyin ikkala adapterni so'roq qiladi** — web nima desa, bot ham shuni deyishi kerak, qulf sababi ham bir xil matn bo'lishi kerak. Qo'shimcha ikki teskari yo'nalish: release qaytarib olinsa ikkala yuza ham yopiladi; obuna tugasa kurs ikkala yuzada ham yopiladi va yozish rad etiladi.

Nazorat yugurishi: eski `read-modify-write` qaytarilganda 10 testdan 4 tasi yiqildi.

- Branch: `claude/a3-golden-flow-e2e` → PR
- Yangi: `users/xp.py`, `users/test_xp_award.py` (7), `core/test_golden_flow_e2e.py` (3). Tegilgan: `cohorts/attendance_service.py`, `courses/submission_service.py`. Migratsiya yo'q
- Test holati: to'liq suite **994/994 OK** (skipped=23); migration drift yo'q; `check --fail-level WARNING` 0 issue; `scan_secrets` toza
- Davom etilishi kerak: A3 dan Mini App deep action parity qoldi. XP endi atomik, ammo `LessonProgress`/`Attendance` kabi boshqa hisoblagichlarda ham shu naqsh bor-yo'qligi alohida ko'rilmadi

## 2026-09-03 [Claude Code]: Codex auditining to'rtta topilmasi — hisobot emas, tekshirilgan tuzatish

Codex A3 uchun uch yo'nalishda audit qilib, to'rtta nuqson topgan va limitiga urilgan. Owner ishni menga topshirdi. **Hech birini hisobot sifatida qabul qilmadim** — har birini kodda o'zim tasdiqladim, keyin tuzatdim; to'rttasi ham rost chiqdi.

**Avval yo'qotmaslik.** Ishchi daraxtda Codex'ning commit qilinmagan ishi turgan edi (`bot/routers/group_ops.py` o'zgargan + yangi test fayli). Birinchi ish — patch zaxirasini olish, keyin tekshirish. U `claude/a3-attendance-delivery` branchiga ko'chirildi va Codex co-author sifatida yozildi; uning branchiga men commit qilmadim.

**1. Bitta davomat hodisasi ikkita DM yuborardi.** `close_lesson_session()` `Notification` yozadi, `bot/signals.py` uni `TelegramOutbox` ga ko'chiradi, worker DM yuboradi — va handler **yana** o'zi bevosita DM yuborardi. `_notify_absent_students` dagi "DM alohida — handler yuboradi" izohi outbox ko'zgusi qo'shilishidan oldingi holatni tasvirlardi. Codex tuzatishini tugatib, o'lik qolgan `render_absent_dm` va uni sinaydigan testni ham oldim.

**2. "Staff" bo'lish boshqa o'qituvchining guruhini boshqarish huquqi emas.** Bu eng jiddiysi. A0b/1 default-deny scope'ini `core/access.py` da o'rnatgan va web panelini, `/guruhlarim` ni, `/baholash` ni ko'chirgan — lekin `bot/services.py::can_manage_cohort` ko'chirilmay qolgan va `is_active_staff(user) or instructor` qoidasida turgan. Birinchi shart o'zi yetarli, ya'ni har qanday faol staff istalgan guruhning davomat sessiyasini ocha/yopa (yopilishi XP beradi va bildirishnoma yuboradi) va guruhni boshqa chatga bog'lay olardi.

Yo'lda mavjud test ham tuzatildi: `test_blocked_staff_cannot_manage_cohort` instructori yo'q kurs bilan ishlab, `active_admin` ga faqat "staff" bo'lgani uchun ruxsat berilishini kutardi — ya'ni scope qoidasini emas, o'sha paytdagi default-allow'ni yozib qo'ygandi.

**3. Yopiq darsga yozib bo'lardi.** Qulf faqat ko'rsatishda ishlardi. Web'da submit URL'iga to'g'ridan-to'g'ri POST yopiq darsga vazifa topshirardi va quizni baholab XP berardi; botda `start_*` qulfni tekshirardi, lekin `BotPendingAction` **bazada** saqlanadi va qulf o'zgargandan keyin ham amal qilardi. Ikkala qulf ham (drip release va ketma-ketlik) chetlab o'tilardi.

Tuzatish adapterda emas, canonical servisda: `_build_lesson_access_bundle` `courses/views.py` dan `courses/access_service.py` ga ko'chirildi (view moduli yozuv servisiga import qilinmasligi kerak) va yoniga `check_lesson_access()` qo'shildi; `submit_assignment` va `grade_quiz` uni chaqiradi. Ya'ni gate'ni har ikkala adapter va kelajakdagilar meros oladi.

**4. Bildirishnoma havolasi avto-loginni chetlab o'tardi.** Outbox matnga oddiy URL qo'yardi va Telegram-only o'quvchi brauzerda autentifikatsiyasiz sahifaga tushardi. `miniapp_button()` mexanizmi loyihada bor edi, faqat outbox undan foydalanmasdi. Endi nisbiy havola `web_app` tugmasiga aylanadi; tugma qo'yilganda oddiy havola matndan olib tashlanadi (ikki nusxa bo'lsa o'quvchi avto-login bermaydiganini bosishi mumkin).

**Halol chegara:** bu to'rtinchisini lokalda faqat shartnoma darajasida sinash mumkin — Telegram `web_app` tugmasini faqat public HTTPS domenda qabul qiladi, `localhost` da tugma yasalmaydi va eski xulq saqlanadi. Haqiqiy qurilmada ko'rish uchun tunnel yoki A1b kerak.

Har to'rt tuzatish uchun nazorat yugurishi bajarildi va har safar almashtirish soni oldindan tasdiqlandi: bevosita DM tiklanganda 1 test, default-allow qaytarilganda 5 test, ikkala lesson gate olib tashlanganda 6 test, Mini App tugmasi o'chirilganda 2 test yiqildi.

- Branch: `claude/a3-attendance-delivery` → PR
- Commitlar: `527beb3`, `6476125`, `58e9ca7`, `e114950`
- Yangi: `courses/access_service.py`, `courses/test_locked_lesson_write_gate.py` (7), `bot/test_cohort_scope_parity.py` (7), `bot/test_attendance_delivery.py` (1, Codex), `bot/test_outbox_miniapp_link.py` (5). Tegilgan: `bot/services.py`, `bot/outbox.py`, `bot/keyboards.py`, `bot/routers/group_ops.py`, `bot/routers/workspace.py`, `courses/submission_service.py`, `courses/views.py`, `bot/tests.py`, `bot/test_inactive_staff_denied.py`. Migratsiya yo'q
- Test holati: to'liq suite **984/984 OK** (skipped=23); migration drift yo'q; `check --fail-level WARNING` 0 issue; `scan_secrets` toza
- Davom etilishi kerak: Mini App tugmasini real qurilmada tunnel bilan ko'rish; A3 ning qolgan qismi — Mini App deep action parity va test cohortdagi end-to-end o'tish

## 2026-09-03 [Claude Code]: Namuna kontent — `seed_demo` bor edi, lekin uni ko'rsatib bo'lmasdi

Owner platformani ochib "bo'm-bo'sh ekan" dedi. Tekshirsam, rost: 0 kurs, 0 dars, 0 maqola, 1 foydalanuvchi (`admin`) va 3 tarif. `seed_demo` bor, ammo u boshqa maqsad uchun — sarlavhalari `[demo]` bilan belgilangan QA skeleti. U mobil probe uchun to'g'ri, birovga ko'rsatish uchun emas.

**`seed_content`:** ikkita to'liq kurs (6 modul, 15 dars, 5 test, 5 vazifa), har kursga guruh va to'rtta nashr etilgan maqola. Matn haqiqiy o'quv materiali — turk alifbosi, unli uyg'unligi, hozirgi zamon; B1 tomonida ikkala o'tgan zamon, insho tuzilishi va imtihon strategiyasi.

**Uchta ataylab qilinmagan narsa.** Narx qo'yilmadi — `Course.price` model defaultida qoldi, chunki qaysi kurs qancha turishi owner qarori (A4 dagi `PLAN_MATRIX` bilan bir xil naqsh). Soxta foydalanuvchi yaratilmadi — muallif mavjud superuser, yo'q bo'lsa buyruq nima qilish kerakligini aytib to'xtaydi. SIT katalogi to'ldirilmadi — S1 data gate'i qabul/narx ma'lumotini rasmiy manba va tekshiruv sanasisiz nashr qilishni taqiqlaydi, to'qib chiqarilgan universitet aynan o'sha qoidani buzardi.

**Eng oson o'tkazib yuboriladigan tuzoq — release qatorlari.** `courses/views.py` drip rejimini **birorta** `CohortLessonRelease` qatori borligiga qarab yoqadi. Ya'ni "darslarni ochib qo'yaman" deb bitta qator yozsam, qolgan hammasi **yopilib** qolardi va katalog to'la ko'rinsa ham hech narsa ochilmasdi. Seed bironta qator yozmaydi; buni test qulflaydi.

**Brauzer ikkita narsani ko'rsatdi, ikkalasini ham testlar ushlamagan edi.**

Birinchisi — katalogda gradient cover sarlavhasi kartadan chiqib ketdi. Sabab `courses/cover_art.py` da: `cover_display_title` bo'sh `gradient_cover_title` da kurs nomiga qaytadi, `_title_block` esa satrni kenglikka moslamaydi — 3 satr chegarasi bor, font faqat ikki qadam kichrayadi va 78px da to'xtaydi. Ustiga, data-URI SVG ichida `Manrope` yuklanmaydi va tizim shrifti kengroq chiqadi. Seedda qisqa cover sarlavhasi berildi (buning uchun maxsus maydon bor). **Asosiy nuqson cover_art'da qoladi:** uzun kurs nomi yozgan va cover sarlavhasini bo'sh qoldirgan owner o'sha toshishni qayta oladi. Bu alohida task — u har mavjud kurs coverining renderini o'zgartiradi va o'z browser evidence'ini talab qiladi.

Ikkinchisi — maqolalar 106-190 so'z chiqdi. O'qish vaqti 1 daqiqa bo'lib, blog kartochkasi "o'qishga arzimaydi" degan signal berardi. Matn 354-415 so'zga kengaytirildi va endi buni test tekshiradi.

**Nazorat yugurishi uch da'vo uchun bajarildi** va har birida almashtirish soni oldindan tasdiqlandi (bu qoida oldingi ikki sessiyadan qolgan): maqola qoralama qilinganda, teg himoyasi (`posts__isnull=True`) olib tashlanganda va release qatori kiritilganda tegishli test yiqildi.

**Bir eslatma:** qayta yugurtirish mavjud yozuvni **yangilamaydi** (`get_or_create`) — owner tahrirlagan matn jimgina ustidan yozilmasligi kerak. Moduldagi matn o'zgarsa `--wipe` va qayta seed kerak.

- Branch: `claude/sample-content-seed`
- Commit: `63f37ad`
- Yangi: `core/content_seed.py`, `core/management/commands/seed_content.py`, `core/test_content_seed.py` (16 test). Migratsiya yo'q
- Test holati: `python manage.py test` — **963/963 OK** (skipped=23); `makemigrations --check` — drift yo'q; `check --fail-level WARNING` — 0 issue
- Brauzer: `/courses/`, `/blog/`, maqola va kurs sahifasi 799px va 375px da; overflow va console xato yo'q. Skrinshotdagi sticky header artefakti sahifa nuqsoni emas — DOM da `scrollY` va header `top` to'g'ri, `backdrop-filter` pane'ning skrinshot kompozitida buziladi
- Davom etilishi kerak: (1) `cover_art` uzun sarlavha toshishi — alohida task; (2) kurslarda imtihon yo'q (`0 imtihon`), B1 kursida bu ayniqsa ko'rinadi — `seed_demo` dagi 5 bo'limli imtihon qurilishini qayta ishlatish mumkin, owner qarori kutiladi

**Qo'shimcha (o'sha kuni, PR #53 review'idan keyin).** Codex reviewi P2 topilma berdi va u haq edi: men egalikni **sarlavha va slug** bo'yicha aniqlagandim. Ko'rsatiladigan identifikator esa egalik dalili emas — agar bazada aynan shu nomli **haqiqiy** kurs bo'lsa, `get_or_create` uni namuna deb qabul qilardi va `--wipe` uni modul, dars, imtihon va topshiriqlari bilan birga cascade'ga tushirardi.

Diqqat qiladigan joyi: men teskari xavfni hujjatlashtirgandim ("owner nomni o'zgartirsa `--wipe` topa olmaydi") va uni qabul qilingan evaz deb yozgandim. Ikki yo'nalishning **xavflirog'ini** — ma'lumot yo'qolishini — ko'rmagan ekanman. Qolib ketgan yozuv bilan o'chib ketgan yozuv bir xil og'irlikda emas.

Yechim: `core.SeededRecord` (yangi `core/models.py` va `core/migrations/0001_initial.py` — ilgari `core` da model yo'q edi). Seeder o'zi yaratgan har ildiz yozuvni (kurs, guruh, maqola, teg) belgilaydi; `--wipe` faqat izni ko'rgan yozuvni oladi. Nomi to'g'ri kelib qolgan begona yozuvni seeder **qabul qilmaydi** — `SampleContentError` bilan to'xtaydi va nima qilish kerakligini aytadi. Teg istisno: u umumiy resurs, shuning uchun mavjudini qayta ishlatadi va faqat o'zi yaratgan hamda egasiz qolganini o'chiradi.

Iz uchun fayl emas, jadval tanlandi: iz aynan o'zi tavsiflayotgan baza bilan birga yashashi kerak — baza ko'chirilsa yonidagi JSON qolib ketardi.

Nazorat yugurishi ikkala yo'nalish uchun: `_is_seeded` majburan `True` qilinganda qabul qilish testi yiqildi, `--wipe` yana nom bo'yicha o'chirganda esa saqlash testi yiqildi.

- Commit: `9185f78`; test: to'liq suite **965/965 OK** (skipped=23), drift yo'q
- **Lokal bazaga ta'siri:** avval seed qilingan yozuvlarda iz yo'q edi, ya'ni ular "begona" bo'lib qolgandi. Ular qo'lda olib tashlandi va qayta seed qilindi; endi 12 ta iz yozuvi bor (2 kurs, 2 guruh, 4 maqola, 4 teg)

## 2026-08-21 [Claude Code]: Typed entitlement — mexanizm meniki, matritsa ownerniki

A4 ning qolgan ikki bandi.

**Typed entitlement.** Ilgari "bu o'quvchi nimaga haqli?" savoli ikkiga bo'lingan edi: enrollment faolmi (`has_active_access`) va AI token limiti (`aicontrol`). Plan esa kirish uchun **umuman o'qilmasdi** — grep bilan tasdiqladim: u faqat sidebar/dashboard'da ko'rsatiladi va AI limitida ishlatiladi. Ya'ni Premium to'lagan o'quvchi Starter bilan bir xil kirish olardi.

Endi `core/entitlements.py`: sakkizta nomlangan qobiliyat, `entitlements_for(user, course=...)` va `has_entitlement()`.

**Ikkita qaror.** Huquq **plan kodi** bo'yicha aniqlanadi, nomi bo'yicha emas — `Plan` da faqat `name` bor edi, uni owner istalgan payt o'zgartiradi va o'shanda kirish jimgina buzilardi. Faollik qoidasi esa qayta yozilmadi: `has_active_access()` chaqiriladi, ya'ni grace day va muddat mantiqi bitta joyda qoladi.

**Ataylab qilmaganim — plan farqi.** Qaysi tarif nimaga haqli ekani narx qarori, u esa loyiha qoidasi bo'yicha ownerniki. `PLAN_MATRIX` bo'sh qoldirildi, barcha planlar bir xil to'plamni oladi va mavjud xulq aynan saqlanadi. Mexanizm tayyor, qaror kutilyapti — buni test mahkamlaydi.

**Ikkinchi band — inactive cohort reactivation.** Backlog uni "qolgan" degan edi; tekshirsam, web tomonida allaqachon testlangan ekan. Haqiqiy bo'shliq boshqa joyda edi: Telegram adapteri sinalmagan. U bir xil servisni chaqiradi (dublikat mantiq yo'q, bu to'g'ri), ammo "servis to'g'ri qaror qildi" va "adapter o'sha qarorni foydalanuvchiga to'g'ri yetkazdi" bir xil narsa emas. 5 test yozildi, beshtasi ham darhol o'tdi — ular nuqson tuzatmadi, parity shartnomasini qulfladi.

**Nazorat yugurishlari bo'yicha uchinchi saboq — endi qoida sifatida.**

Birinchi holat: `PLAN_MATRIX` bo'sh bo'lgani uchun "kod bo'yicha, nom bo'yicha emas" testi hech nimani isbotlamasdi — ikkala yo'l ham `BASELINE` ga tushardi. Test `patch.dict` bilan xaritani vaqtincha to'ldiradigan qilib kuchaytirildi.

Ikkinchi holat: bot testining nazoratida almashtirish `2 ta moslik` topib bajarilmadi. Avvalgi urinishlarda men bunday holatni **sezmay o'tkazib yuborgandim** — skript "olib tashlandi" deb yozar, aslida hech narsa o'zgarmas, test esa "o'tdi" bo'lib ko'rinardi. Endi nazorat skripti moslik sonini tekshiradi va o'zgarish sodir bo'lganini tasdiqlaydi; shundan keyingina `FAILED (failures=1)` chiqdi.

Qoida: **nazorat yugurishining o'zi ham tekshiruvni talab qiladi.** "Test yiqildi" xulosasi faqat o'zgarish haqiqatan kiritilgani tasdiqlangandan keyin qilinadi.

Yo'lda mayda tuzatish: `Plan.code` avtomatik slug bir xil nomli planlarda to'qnashib mavjud testlarni sindirdi — endi band bo'lsa raqam qo'shiladi.

- Branch: `claude/a4-typed-entitlements` → PR
- Yangi: `core/entitlements.py`, `core/test_entitlements.py` (13 test), `bot/test_checkout_parity.py` (5 test), `subscriptions/migrations/0005_plan_code.py`. Tegilgan: `subscriptions/models.py`
- Migratsiya uch bosqichli: maydon `unique` siz qo'shiladi → qatorlar nomdan to'ldiriladi → `unique` qo'yiladi. Bir qadamda qilinsa uchala plan bo'sh kod bilan qolib, `unique` darhol buzilardi
- Test holati: to'liq suite **947/947 OK** (skipped=23)
- **CI ning PostgreSQL ishi yana bir haqiqiy nuqsonni topdi.** Birinchi versiyada migratsiya maydonni `SlugField` sifatida qo'shardi. `SlugField` da `db_index=True` bo'lgani uchun PostgreSQL `..._like` naqsh indeksini yaratadi, uchinchi qadamda `unique` ga o'tkazishda esa Django o'shani **qayta** yaratmoqchi bo'lib `DuplicateTable` beradi. SQLite bunday indeks yaratmaydi — ya'ni lokal suite ham, CI ning SQLite ishi ham yashil edi. Yechim: birinchi qadam indekssiz `CharField`, indekslar faqat oxirgi qadamda quriladi. Bu A1a dan beri PostgreSQL ishining **ikkinchi** haqiqiy topilmasi (birinchisi — nullable FK ustidagi `select_for_update`)

---

## 2026-08-21 [Claude Code]: `restore_db --into` — zaxirani sinash uchun bazani yo'qotish shart emas edi

Owner zaxira olishni so'radi. Zaxira olindi (2.0 MB, integrity ok), ammo yo'lda ikkita narsa chiqdi.

**Birinchisi — `backups/` gitignore'da yo'q edi.** `db-<sana>.sqlite3` mavjud naqshlarning hech biriga tushmaydi (`db.sqlite3`, `db.sqlite3.backup*`, `*.sqlite3.bak`, `*.sqlite3-wal` — hammasi boshqa shakl). Zaxira esa butun bazaning nusxasi, parol hash'lari bilan; u bitta `git add -A` masofasida edi. Zaxira olishdan **oldin** tuzatildi.

**Ikkinchisi — zaxirani sinab ko'rishning xavfsiz yo'li yo'q edi.** `restore_db` faqat joriy bazani ustidan yozardi, ya'ni "zaxiram ishlaydimi?" degan savolga javob olish uchun ishlayotgan bazani almashtirish kerak edi. Hech kim buni qilmaydi — natijada zaxira sinalmagan holda qolaveradi. Hech qachon tiklanmagan zaxira — umid, zaxira emas.

Endi `--into <yo'l>` bor: alohida faylga tiklaydi, joriy bazaga tegmaydi va `--yes` talab qilmaydi (xavfsiz amal xavflisi bilan bir xil qiyinlikda bo'lmasligi kerak). Drill nafaqat nusxa oladi — tiklangan nusxaning butunligi, jadval soni va **migratsiya sathini** chiqaradi. Drill'ning ma'nosi shu: nusxa ochilishi kam, uning sxemasi kod kutayotganiga mos kelishi kerak.

Alohida himoya: `--into` joriy bazani ko'rsatsa rad etiladi — aks holda "drill" yashiringan destruktiv tiklash bo'lib qolardi.

**Nazorat yugurishi menga saboq berdi.** Dastlab shu himoyani olib tashlab test yiqilishini kutdim — test o'tib ketdi. Sabab: joriy baza fayli mavjud, ya'ni umumiy "fayl allaqachon bor" tekshiruvi ushlab qolardi. Test himoyani emas, boshqa narsani isbotlayotgan ekan; xato **matnini** tekshiradigan qilib kuchaytirildi.

Undan ham yomoni: keyingi ikki nazorat urinishimda almashtirish umuman mos kelmagan (heredoc ichidagi qo'shtirnoq va backtick), men esa "olib tashlandi" deb yozib qo'yavergandim. Uchinchi urinishda o'zgarish sodir bo'lganini **tasdiqlab** tekshirdim va shundagina `FAILED (failures=1)` chiqdi. Nazorat yugurishining o'zi ham tekshiruvni talab qilarkan.

**Haqiqiy drill bajarildi:**

```
Drill bajarildi: ...\drill-check.sqlite3
  butunlik      : ok
  jadvallar     : 126
  migratsiyalar : 132
  oxirgisi      : aicontrol 0008_aimodelprice
```

Oxirgi migratsiya kod kutayotgani bilan mos. Joriy baza tegilmagani ham tekshirildi (8 foydalanuvchi o'z joyida), drill fayli tozalandi.

- Branch: `claude/restore-drill` → PR (gitignore tuzatishi alohida: `claude/gitignore-backups`)
- Tegilgan: `core/backup_service.py` (`describe_sqlite`, `restore_backup(into=...)`), `core/management/commands/restore_db.py`, `core/test_backup_restore.py` (+7 test), `05-launch-ops.md`
- Test holati: to'liq suite **929/929 OK** (skipped=23 — drill testlari fayl bazasini talab qiladi, `VACUUM INTO` xotirada ishlamaydi)

---

## 2026-08-20 [Claude Code]: Backup, email va memory probe'lari — ular registrda umuman yo'q edi

Reja capability registrida bu uchtasini talab qiladi. Kodni ochib ko'rsam, ular **probe'siz** emas, **umuman ro'yxatda yo'q** ekan: registrda 11 ta capability bor edi va bu uchtasi ular orasida emas. Ya'ni Control Center ularni na yashil, na qizil ko'rsatardi — jim o'tkazib yuborardi, bu esa "hammasi joyida" bo'lib o'qilardi.

Har probe uchun halol tekshiriladigan narsani tanlash kerak bo'ldi. Uchalasi ham **read-only**: sog'liq sahifasi tekshirayotgan narsasini o'zgartirmasligi kerak, shuning uchun probe zaxira olmaydi, xat yubormaydi va xotira yozmaydi.

**Zaxira** — so'nggi faylning yoshi. 7 kundan eski bo'lsa AMBER (bir haftalik yo'qotish qabul qilinadigan chegara), umuman yo'q bo'lsa local'da AMBER, production'da RED. "Zaxira yo'q" aynan e'tibordan chetda qoladigan va kerak bo'lganda kech bilinadigan holat.

**Email** — backend moduli. Bu yerda bitta tuzoq bor edi: klass nomi hamma backendda `EmailBackend`, farq **modul** qismida (`...backends.console.EmailBackend`). Men avval `rsplit(".", 1)` bilan klass nomini olib, hamma backendni bir xil ko'rgandim va test buni darhol ushladi. Production'da `console`/`dummy`/`locmem` — RED: xat yuborilgandek ko'rinadi, parol tiklash va bildirishnoma esa hech kimga yetib bormaydi.

**Xotira** — faol faktlarning embedding qamrovi. `embedding_dim=0` bo'lgan fakt bazada bor, ammo semantik qidiruvda **ko'rinmaydi**: jim degradatsiya, xato ham bermaydi. Bu yerda ham tafsilot muhim bo'ldi — `embedding` maydoni `JSONField(default=list)`, ya'ni NOT NULL, "yo'q" holati bo'sh ro'yxat. JSON bo'shligini so'rash backendga bog'liq, `embedding_dim` esa integer va SQLite/PostgreSQL da bir xil ishlaydi.

**Birinchi yugurishdayoq bir narsa topildi:** lokal loyihada zaxira umuman yo'q. `backup_db` buyrug'i A1a dan beri bor, ammo hech qachon ishlatilmagan. Umumiy Control Center holati shu sababli AMBER'ga o'tdi — va bu to'g'ri natija.

- Branch: `claude/a2-remaining-probes` → PR
- Yangi: `core/test_capability_probes.py` (11 test). Tegilgan: `core/control_center/registry.py`, `core/control_center/snapshot.py`
- Mavjud `test_registry_slugs_are_unique_and_all_have_probes` testi registrga probe'siz capability qo'shishdan himoya qiladi — u ham yashil
- Nazorat yugurishi: production'dagi console backend yashil deb belgilanganda test yiqildi
- Test holati: to'liq suite **922/922 OK** (skipped=16)

---

## 2026-08-20 [Claude Code]: AI xarajat ledgeri — asosiy ish raqamni ko'rsatish emas, chalg'itmaslik edi

`AISupplyEvent` so'rov va tokenni hisoblardi, ammo ular pulga aylantirilmasdi. Reja talabi: "provider/model price snapshot, estimated cost".

Uchta qaror ishning mazmunini tashkil qildi.

**1. Narx qattiq yozilmadi.** U hisobga, mintaqaga va vaqtga bog'liq. Kodga yozilgan raqam aynan o'lik model (`gemini-2.5-flash-lite`) va Google minimalidan past deadline kabi jim eskirardi — bu ikkalasi shu haftada ilovani sindirgan edi. Endi narxni owner **manba izohi bilan** kiritadi, snapshotlar esa **append-only**: narx o'zgarsa yangi `effective_from` bilan yangi qator, eskisi tahrirlanmaydi.

**2. Xarajat o'qish paytida hisoblanadi, eventga muzlatilmaydi.** Sabab amaliy: owner narxni ko'pincha sarfdan **keyin** kiritadi. Muzlatilgan qiymat o'sha eventlarda abadiy bo'sh qolardi. O'qishda hisoblash o'tmishni to'g'ri to'ldiradi va xato kiritilgan raqamni yangi snapshot bilan tuzatish mumkin. Evazi bor va u yozib qo'yildi: narx tarixi o'zgarsa hisobot ham o'zgaradi — shuning uchun snapshotlar sanali va append-only.

**3. Narxlanmagan sarf nol deb yozilmaydi.** Bu ishning eng muhim qismi. Reja buni ochiq talab qiladi: *"«Bepul» cost=0 deb yozilmaydi — quota ham scarcity"*. Snapshot topilmasa chaqiruv `unpriced` deb **alohida** sanaladi va jamiga hech narsa qo'shilmaydi.

Farqi lokal ma'lumotda darhol ko'rindi. Sahifa hozir shuni yozadi:

```
0 · 0 ta narxlangan chaqiruv
78 ta chaqiruv narxlanmagan (146 697 token).
Ularning narxi bu jamiga kirmagan. Bu «bepul» degani emas.
```

Agar `cost or 0` deb yozilganda, o'sha sahifa "0 — hammasi joyida" deb ko'rsatardi, holbuki 146 ming token yeyilgan va haqiqiy cheklov — kvota — ishlab turgan bo'lardi. Nazorat yugurishida aynan shu o'zgartirish kiritildi: uch test yiqildi.

Mayda, lekin muhim tafsilotlar: pul `Decimal` da (float yaxlitlash xatosi beradi), kirish va chiqish tokenlari alohida narxlanadi (provayderlar shunday sotadi), yiqilgan chaqiruv hisobga kirmaydi (yuborilmagan so'rov uchun to'lanmaydi).

- Branch: `claude/a2-cost-ledger` → PR
- Yangi: `core/ai_cost.py`, `core/cost_forms.py`, `templates/backoffice/ai_cost.html`, `aicontrol/migrations/0008_aimodelprice.py`, ikkita test fayli (21 test). Tegilgan: `aicontrol/models.py`, `core/views.py`, `core/urls.py`, `templates/backoffice/control_center.html`
- Nazorat yugurishi: narxlanmagan sarf nol deb sanalganda 3 test yiqildi
- Test holati: to'liq suite **911/911 OK** (skipped=16)
- **Qolgani:** user/day va plan margin kesimlari — ular daromad ma'lumotiga bog'lanadi, ya'ni A4 entitlement bilan birga keladi

---

## 2026-08-20 [Claude Code]: Umumiy feature flag registri — A2 ning oxirgi haqiqiy bo'shlig'i

Ilgari loyihada yagona flag `AISettings.ai_remote_calls_enabled` edi: qattiq yozilgan bitta maydon. Reja esa har capability uchun flag/kill switch talab qiladi.

**Asosiy qaror — registr kodda, override DB'da.** `core/flags.py` dagi `FLAG_REGISTRY` flaglarni e'lon qiladi (slug, yorliq, izoh, default, runbook), `aicontrol.FeatureFlag` esa faqat o'zgartirilgan qiymatni saqlaydi. Uch sabab:

* kodda e'lon qilingan flag **topiladigan** bo'ladi — grep bilan ham, yuzada ham;
* har flagga hujjatlangan default va "o'chirilganda nima bo'ladi" izohi biriktiriladi;
* registrdan olib tashlangan flagning eski DB qatori **jim ta'sir qilmaydi** — yuzada "yetim" deb ko'rsatiladi.

Noma'lum slug `UnknownFlag` bilan yiqiladi. Jim `False` qaytarish xavfli bo'lardi: xato yozilgan slug capabilityni jimgina o'chirib qo'yardi va buni hech kim sezmasdi. Baza o'qilmasa e'lon qilingan default qaytariladi — flag o'qish nosozligi butun oqimni to'xtatmaydi.

Kesh ataylab qo'yilmadi: eskirgan kesh tufayli o'chirilmay qolgan capability har so'rovdagi bitta arzon so'rovdan yomonroq.

**Bo'sh registr qurmadim — ikkita haqiqiy flag ulandi:**

1. `public_registration` — tekshiruv `dispatch` da, chunki sahifani yashirish yetmaydi: formani to'g'ridan-to'g'ri POST qilish mumkin. Mavjud foydalanuvchilar kirishda davom etadi; yopilishi kerak bo'lgani ro'yxatdan o'tish.
2. `telegram_outbox_sending` — yopilganda xabarlar navbatda **saqlanib turadi** (ular olinmaydi, ya'ni lease ochilmaydi va hech narsa yo'qolmaydi). Nozik joyi: **heartbeat baribir yoziladi**, aks holda pauza Control Center'da worker o'lgandek ko'rinardi va owner yo'q muammoni qidirardi. `record_worker_heartbeat` endi `paused` bayrog'ini detailga yozadi, ya'ni pauza va nosozlik bir xil ko'rinmaydi.

**AI kill switch ataylab ko'chirilmadi.** U fail-closed va tarmoqdan oldin tekshiriladi; umumiy flag esa o'z default'iga tushadi. Semantikasi boshqa, shuning uchun ishlab turgan xavfsizlik boshqaruvini umumiy mexanizmga majburan tiqishtirmadim.

Yo'lda bitta test muammosi bo'ldi: outbox testi `database table is locked` berdi. Sabab — `process_outbox_once` `sync_to_async` orqali boshqa ulanishdan o'qiydi, oddiy `TestCase` da esa fixture tranzaksiya ichida qolib, o'sha ulanish uni ko'rmaydi. `TransactionTestCase` to'g'ri vosita.

- Branch: `claude/a2-feature-flags` → PR
- Yangi: `core/flags.py`, `core/flag_forms.py`, `templates/backoffice/feature_flags.html`, `aicontrol/migrations/0007_featureflag.py`, uchta test fayli (27 test). Tegilgan: `aicontrol/models.py`, `core/views.py`, `core/urls.py`, `users/views.py`, `bot/outbox.py`, `templates/backoffice/control_center.html`, `templates/registration/register_closed.html`
- Nazorat yugurishlari: no-op yo'li olib tashlanganda va fail-safe `False` ga o'zgartirilganda testlar yiqildi
- Test holati: to'liq suite **890/890 OK** (skipped=16)
- **Brauzerda tekshirildi:** yuza 335px da toshishsiz render bo'ldi; haqiqiy o'zgartirish yuborildi va DB'da faqat **override** qatori paydo bo'ldi (`public_registration` qatorsiz, default'idan o'qiladi), audit esa aktor, sabab va before/after bilan yozildi

---

## 2026-08-21 [Claude Code]: `artcc/freelingo` ko'rildi — uch g'oya A10 ga, kod esa olinmaydi

Owner "juda zo'r tayyor yechim" deb eshitgan repoga ko'z yugurtirishni so'radi. Ko'rib chiqildi va A10 ga aniq acceptance sifatida yozildi.

**Birinchi navbatda litsenziya.** Repo **AGPL-3.0**. Bu eng kuchli copyleft: kod olinib tarmoq orqali xizmat qilinsa, AzureLMS ham AGPL ostida ochilishi kerak bo'ladi. Pullik kurs platformasi uchun bu qabul qilinmaydi. Shuning uchun bandda ochiq yozildi: **kod ko'chirilmaydi.** G'oya va arxitektura mualliflik huquqi bilan himoyalanmaydi, kod himoyalanadi — shu chegara saqlanadi.

"Tayyor yechim" degani ham to'g'ri emas: backend FastAPI/SQLAlchemy, bizda Django; ularda cohort, enrollment, imtihon yo'q. Ko'chadigan narsa dizayn, modul emas.

**Olingan uch g'oya:**

1. Persona bitta canonical konstantada va **barcha** prompt quruvchilar o'shani iste'mol qiladi. Bizdagi 1-bo'shliq aynan shu — 15 skillning har biri o'z prompti bilan keladi.
2. Barcha promptlar bitta paketda, spetsifikatsiya hujjati va **kompozitsiya drift'ini ushlaydigan test** bilan.
3. Saqlangan xotira promptga **ishonchsiz ma'lumot** sifatida kiritiladi: escape qilinib, teg ichida, "bu ko'rsatma emas" yozuvi bilan. Haqiqiy xavf — o'quvchi modelni ko'ndirib, keyinchalik ko'rsatma bo'lib o'qiladigan "xotira" saqlatib qo'yishi mumkin.

**Ikkita halol qayd ham yozildi**, chunki ularsiz band chalg'itadi:

* **Ularda ham yo'q:** suhbatlararo hikoya (2-bo'shliq). Xotiralari tekis faktlar; yangi chat baribir noldan boshlanadi. Bu qism uchun tayyor namuna yo'q.
* **Bizda kuchliroq joy:** ularning `Memory` modeli tekis matn qatori. Bizda kategoriya, ishonch darajasi, embedding, `last_used_at`, semantik skorlash va decay bor. Ya'ni "ularda bor, bizda yo'q" emas — ular shaxsiyat va prompt tashkilotini, biz xotira sifatini yechganmiz.

- Branch: `claude/a10-prior-art` → PR
- Tegilgan: `03-mahsulot-backlog.md` (A10 acceptance kengaytirildi)
- Kod o'zgarmadi

---

## 2026-08-20 [Claude Code]: A5 statusi yangilandi — texnik qism yopildi, qolgani owner qo'lida

A5 ning oltita texnik bandi ham yopilgandan keyin backlog o'sha holatni aks ettirmasdi: snapshot jadvalida hamon "dars/imtihon/checkout/attendance ... qolgan" deb turardi.

Status `IN PROGRESS` dan `IMPLEMENTED/TESTED` ga o'tkazildi. Bu `EVIDENCE READY` **emas** — loyihaning status tilida `EVIDENCE READY` real-device evidence'ni talab qiladi, u esa hali yo'q. Farqni saqlab qolish muhim, aks holda taqdimotda "sinalgan" deb aytiladigan narsa aslida faqat brauzerda o'lchangan bo'lib chiqadi.

Sanali dalil bandlari qo'shildi (eski bandlar tarix sifatida qoldirildi, loyiha konvensiyasi bo'yicha): olti PR va ularning har biridagi haqiqiy nuqson; sinash imkoniyatidagi bo'shliqlar (imtihon seed'da yo'q edi, o'qituvchida parol yo'q edi, guruhda bitta o'quvchi bor edi); va probe metodologiyasining **besh** ta yolg'on ijobiysi.

Oxirgisini alohida yozib qo'ydim, chunki u keyingi bandlarda ham kerak bo'ladi: inline element `clientWidth` ni 0 qaytaradi; gorizontal siljiydigan konteyner ichidagi element toshgan emas; yopiq drawer butunlay tashqarida, nuqson esa chetni kesib o'tgani; input `label` ichida bo'lsa nishon labelniki; va eng qimmati — faqat gorizontal toshishni tekshirish yetmaydi, imtihondagi nuqson vertikal edi.

7-qoidadagi "joriy active closeout" ham yangilandi: endi u A5 ning texnik qismi emas, **owner'ning uch qurilmadagi sign-off'i**.

- Branch: `claude/a5-status-update` → PR
- Tegilgan: `03-mahsulot-backlog.md`
- Kod o'zgarmadi

---

## 2026-08-20 [Claude Code]: Public shelldagi barmoq nishonlari — va landing footerining takrorlangani

Checkout ishida topilgan, ammo o'sha PR'ga qo'shilmagan band: umumiy public shellda kichik nishonlar. Footerdagi havolalar `146x17px`, headerdagi "Chiqish" `58x19px`, checkout breadcrumb'i `128x16px`. WCAG 2.5.8 (AA) kamida `24x24` talab qiladi; loyihaning o'z konvensiyasi boshqa joylarda 36px.

Tuzatish footer ritmini saqlab qolish shartida qilindi: havolaga `padding:4px 0` berildi (17px → 25px), konteyner `gap` i esa 9px dan 1px ga tushirildi. Qatorlar orasidagi masofa 26px bo'lib qoladi, ya'ni footer ko'rinishi o'zgarmaydi — faqat bosish maydoni kattalashadi. `.pub-login` esa loyiha konvensiyasi bo'yicha 36px oldi.

**Kutilmagan topilma: landing sahifasi shellni umuman ishlatmaydi.** `templates/index.html` `base.html` dan meros oladi va **o'z footerini o'zi chizadi** — shablonning boshida buni ataylab qilingani yozilgan ("Chrome'siz (pub-header/footer ishlatmaydi)"). Ya'ni `public-shell.css` dagi tuzatish eng ko'p ochiladigan public sahifaga **yetib bormasdi**. O'sha yerda ham xuddi shu 17px havolalar bor edi: 20 ta.

Landing footeri CMS'dan keladigan havolalarni to'rtta ustunda chizadi va uslublar inline takrorlangan. Tuzatish uchun konteynerlarga bitta klass (`lp-foot-links`) berilib, qoida sahifaning o'z `<style>` blokiga yozildi. Qolgan uchta havola (header "Kirish" va ikkita CTA) inline uslublariga `min-height:24px` oldi.

**O'lchov paytida ikki marta chalg'idim:**

1. Iframe orqali to'rt o'lchamni bir yugurishda tekshirmoqchi bo'ldim — `SecurityError` chiqdi. Sabab: ilova `X-Frame-Options`/CSP bilan o'zini iframe'ga solishni taqiqlaydi. Bu A0b ning to'g'ri ishlashi, ya'ni to'siq emas, dalil.
2. Tuzatishdan keyin ham `.pub-login` 17px ko'rinardi. Sabab CSS emas, **brauzer keshi** edi: server qayta ishga tushgan bo'lsa ham stylesheet eskisi qolgan. Buni "tuzatish ishlamadi" deb yozib yuborishim mumkin edi; `getComputedStyle` dagi `min-height` ni o'qish farqni ko'rsatdi.

- Branch: `claude/a5-shell-tap-targets` → PR
- Yangi: `core/test_public_shell_tap_targets.py` (4 test). Tegilgan: `static/css/public-shell.css`, `templates/index.html`, `templates/cohorts/checkout.html`
- Nazorat yugurishi: footer `min-height` i olib tashlanganda test yiqildi
- Test holati: to'liq suite **863/863 OK** (skipped=16)
- **Brauzerda o'lchandi** — landing (320/360/390/1280), `/about/` (320/390), `/courses/` (390), `/pricing/` (360/390), checkout (360): toshish `0`, siqilgan matn `0`, 24px dan kichik nishon `0`

---

## 2026-08-20 [Claude Code]: Messenger uzilganda o'lik qolardi — endi o'zi tiklanadi

A5 ning oxirgi texnik bandi. Kodda `new WebSocket(...)` bir marta chaqirilardi va `close` hodisasida faqat "Sahifani yangilang" deb yozilardi — **qayta ulanish umuman yo'q edi**.

Telefonda bu eng ko'p uchraydigan holat: ekran qulflanadi yoki ilova fonga o'tadi, socket yopiladi, foydalanuvchi qaytib kelganda chat jim o'lik turadi. Sahifani yangilash kerakligini bilish esa foydalanuvchining vazifasi emas.

Ikki yopilish turini ajratish zarur bo'ldi va bu ishning eng nozik qismi:

* **`4403`** — server kirish huquqi tugaganini aytadi (A0b). Bu yerda qayta ulanish mantiqsiz: har urinish yana rad etiladi, ya'ni cheksiz tsikl.
* **boshqa yopilish** — tarmoq uzilishi, qayta ulanish o'rinli.

Yechim: `connect()` funksiyasi, eksponensial backoff (1s → 30s), `MAX_RECONNECT_ATTEMPTS = 6`, va `online` / `visibilitychange` hodisalarida backoffni kutmasdan darhol urinish — chunki aynan o'sha payt foydalanuvchi ekranga qarab turadi.

Yana bir nozik joy: socket **hech qachon ochilmagan** bo'lsa, sabab odatda tarmoq emas, ruxsat yoki autentifikatsiya. Bunday holatda urinishlar soni 2 ta bilan cheklanadi, aks holda rad etilgan ulanish uchun olti marta urinib o'tiriladi.

**Jonli tekshirildi, ikkala tarmoq ham:**

1. Server to'xtatildi → `Qayta ulanmoqda...`, tugma o'chdi. Server qaytarildi → **o'zi tiklandi**, status tozalandi, tugma yoqildi. Men `online` signalini yuborishimdan oldin ham tiklangan edi, ya'ni backoff taymerining o'zi ishladi.
2. Socket egasining hisobi bloklandi → `receive()` dagi A0b qayta tekshiruvi ishga tushdi va server `4403` bilan yopdi. Klient `Bu suhbatga kirish huquqingiz yakunlandi.` ko'rsatdi va **16 soniya davomida nol** qayta ulanish urinishi qildi — tsikl yo'q.

Ikkinchi testni o'tkazishda o'zim adashdim: avval `demo-student` ni bloklab, hech narsa bo'lmaganini ko'rdim. Sabab — tab `demo-teacher` bilan ochilgan edi (avvalgi ish uchun shu hisobga kirgandim), ya'ni socket egasi boshqa foydalanuvchi edi. Buni "A0b qayta tekshiruvi ishlamayapti" deb yozib yuborishim mumkin edi; DOM'dan `data-current-user-name` ni o'qish shuni oldini oldi.

- Branch: `claude/a5-messenger-reconnect` → PR
- Yangi: `messenger/test_reconnect_contract.py` (5 test). Tegilgan: `static/js/messenger-chat.js`
- Test server va klient bir xil `4403` raqamini bilishini majburlaydi — ular ikki faylda yashaydi va biri o'zgarsa ikkinchisi jim eskiradi
- Test holati: to'liq suite **859/859 OK** (skipped=16)

---

## 2026-08-20 [Claude Code]: Davomat sahifasi toza chiqdi — asosiy ish uni sinash mumkin qilish edi

A5 ning teacher attendance bandi. Sahifaning o'zi 320 / 360 / 1280 da **hech qanday tuzatish talab qilmadi**: toshish `0`, yetib bo'lmaydigan kontent `0`, siqilgan matn `0`, kichik tap target `0`. "Keldi / Qisman / Kelmadi" tugmalari 34px balandlikda va ekran ichida.

Ish esa boshqa joyda kerak bo'ldi — sahifani **umuman sinab bo'lmasdi**:

**1. `demo-teacher` ga parol berilmagan edi.** Seed o'qituvchi yaratardi, ammo faqat o'quvchiga parol qo'yardi. Ya'ni owner davomat, baholash va dars ochish yuzalarini telefonda ochib ko'ra olmasdi — kirishning iloji yo'q edi. Parol endi bitta `DEMO_PASSWORD` konstantasidan olinadi va `seed_demo` buyrug'i ikkala hisobni ham chiqaradi.

**2. Guruhda bitta o'quvchi bor edi.** Davomat sahifasi har o'quvchi uchun uch tugmali qator chizadi; bitta qator bilan uzun ism, ko'p qatorli ro'yxat va scroll xulqi ko'rinmaydi. Endi 6 o'quvchi bor va oxirgisining ismi ataylab uzun — `Umidaxon Abdurahmonova-Yo'ldosheva` (34 belgi). 320px da u kesilmay, o'ralib joylashdi.

**Probe yana bir yolg'on ijobiy berdi va bu safar qoida umumlashtirildi.** U 55 ta "toshish" ko'rsatdi — hammasi `aside.app-side` ichida, `-244..0` oralig'ida. Bu yopiq holatdagi teacher drawer'i, ataylab ekrandan tashqariga surilgan. Yangi qoida: **butunlay tashqarida bo'lgan element nuqson emas, chetni KESIB O'TGANI nuqson.** Bu messenger'dagi 9px muammosini hamon ushlaydi (u qisman ko'rinardi), yopiq drawerni esa tinch qo'yadi.

Halol yozib qo'yaman: bu bandda men kod tuzatmadim. Sahifa allaqachon to'g'ri edi — topilgan narsa uni tekshirishga to'sqinlik qilayotgan ikkita bo'shliq bo'ldi.

- Branch: `claude/a5-teacher-attendance` → PR
- Tegilgan: `core/demo_seed.py`, `core/management/commands/seed_demo.py`, `core/test_demo_seed_exam.py` (+5 test)
- Test holati: to'liq suite **854/854 OK** (skipped=16)
- Mavjud `--wipe` testi `demo-` prefiksli barcha hisoblarni tekshirgani uchun yangi guruhdoshlar avtomatik qamrab olindi

---

## 2026-08-20 [Claude Code]: Checkout'da umumiy summa ekrandan chiqib ketardi

A5 ning checkout bandi. 360px da to'lov sahifasi o'lchandi.

Sahifa `grid-template-columns:1.4fr 1fr` bilan ikki ustunli qilingan va **hech qanday media qoidasi yo'q** edi. Ammo nuqson "telefonda taxlanmaydi" dan yomonroq bo'lib chiqdi. Grid bandining sukutdagi `min-width:auto` si birinchi ustunga kontent talab qilgan **265px** ni berardi, 324px lik gridda xulosa paneliga esa **31px** qolardi. Panel 31px ga siqilib, ichidagi kontent o'sha qutidan tashqariga to'kilardi:

```
"Jami"   → 332..365
 99000   → 365..426     ekran: 360px
```

Ya'ni **to'lov sahifasida umumiy summa ko'rinmasdi**. Foydalanuvchi qancha to'layotganini bilmay chek yuklaydi.

Tuzatish: `min-width:0` (grid bandlari qisqara olsin) va 860px dan pastda bitta ustun. Taxlangan holatda `sticky` panel ham `static` ga o'tkazildi — bir ustunda u kontentni bosib turadi.

**Probe yana bir yolg'on ijobiy berdi va tuzatildi.** U 20 ta "kichik tap target" ko'rsatgan edi, ular orasida 18x18 radio tugmalar. Aslida radiolar 219x161 label ichida — bosish maydoni katta. Endi probe input label ichida bo'lsa **labelni** o'lchaydi.

Tuzatishdan keyin qolgan 16 ta kichik target checkout kontentida emas, **umumiy public shellda**: footerdagi 14 ta havola 146x17px, headerdagi "Chiqish" 58x19px va bitta breadcrumb 128x16px. Bu har bir public sahifaga tegadi, ya'ni checkout PR'iga qo'shib yuborish noto'g'ri bo'lardi — alohida band sifatida ajratildi.

- Branch: `claude/a5-checkout-mobile` → PR
- Yangi: `cohorts/test_checkout_mobile.py` (3 test). Tegilgan: `templates/cohorts/checkout.html`
- Nazorat yugurishi: `min-width:0` olib tashlanganda test yiqildi
- Test holati: to'liq suite **849/849 OK** (skipped=16)
- **Brauzerda o'lchandi** — 320 / 360 / 390: toshish `0`, siqilgan matn `0`, checkout ichida kichik tap target `0`, umumiy summa ekran ichida. 1280 da ikki ustun (518/370) va sticky panel o'z joyida
- **Qoplanmagan:** `checkout_pending` va `checkout_success` sahifalari — demo ma'lumotda pending chek yo'q, shuning uchun ular ochilmadi

---

## 2026-08-20 [Claude Code]: Imtihon landscape'da — javob maydoni 38px, so'z hisoblagichi esa umuman yetib bo'lmas joyda

A5 ning "imtihon 568x320 / 640x360 landscape" bandi. Ish sinashdan emas, **sinaydigan narsani yaratishdan** boshlandi: `seed_demo` kurs, dars, vazifa va guruh yaratardi, ammo **imtihon yaratmasdi**. Ya'ni imtihon yuzasi na avtomatik probe bilan, na owner tomonidan qurilmada sinalishi mumkin emas edi.

Endi seed beshala bo'lim turini yaratadi — grammar quiz, o'qish, yozish, eshitish va gapirish. Har biri UIda boshqacha render qilinadi, bittasi qolib ketsa o'sha yuza sinovsiz qoladi. Gapirish bo'limi alohida muhim: mikrofon oqimini faqat shu yerda tekshirish mumkin va u qurilma sign-off'ining majburiy bandi.

**Topilgan nuqson.** 568x320 da yozish bo'limida javob maydoni **38px** ga siqilgan, so'z hisoblagichi (`0 so'z`) va talab (`min 40 · max 120`) esa ekrandan 26px pastda edi. `.exam{overflow:hidden}` bo'lgani uchun ularga **yetib bo'lmasdi** — hech qanday scroll yo'q. Ya'ni landscape'da o'quvchi necha so'z yozganini va talab nima ekanini umuman ko'rmaydi.

Ildiz sabab allaqachon mavjud qoidada edi:

```css
@media (max-width:900px){ .x-writing{ grid-template-rows:minmax(0,40vh) minmax(0,1fr); } }
```

`40vh` portretda to'g'ri (844px dan 337px), landscape'da esa 320px ning 40% i = 128px — butun tanaga qolgan 146px dan tahrirlash qismiga 18px qoladi. **Qoida kenglikka qarab yozilgan, muammo esa balandlikda.** Yechim `@media (max-height:520px)`: kontent tabiiy balandlikni oladi, tana vertikal siljiydi, javob maydoniga `min-height:140px`.

**Probe yana ikki marta yolg'on gapirdi va ikkalasi ham tuzatildi.** Birinchisi: imtihon bosqichlari qatori "toshgan" deb belgilandi — aslida `.exam-nav` da `overflow-x:auto` bor va siljitilganda oxirgi bosqich to'liq ko'rinadi. Endi probe gorizontal siljiydigan ota-element ichidagi elementni sanamaydi. Ikkinchisi jiddiyroq: men faqat **gorizontal** toshishni tekshirayotgan edim, bu nuqson esa vertikal edi. Endi probe "ekran ostida qolgan va vertikal scroll bilan yetib bo'lmaydigan" kontentni ham qidiradi — aynan shu 38px muammosini ochdi.

Yo'lda mayda tuzatish: "Imtihon markaziga qaytish" havolasi 178x16px, padding nol edi — 36px ga yetkazildi.

- Branch: `claude/a5-exam-landscape` → PR
- Yangi: `core/test_demo_seed_exam.py` (5 test), `courses/test_exam_landscape.py` (4 test). Tegilgan: `core/demo_seed.py`, `static/css/exam-shell.css`, `templates/courses/exam_detail.html`
- Nazorat yugurishi: `.exam-body` scroll qoidasi olib tashlanganda test yiqildi
- Test holati: to'liq suite **846/846 OK** (skipped=16)
- **Brauzerda o'lchandi** — 568x320 va 640x360 da beshala bo'lim: toshish `0`, yetib bo'lmaydigan kontent `0`, kichik tap target `0`. 1280x860 da ikki ustunli layout va 390x844 portretda `40vh` qoidasi o'z joyida qoldi

---

## 2026-08-20 [Claude Code]: Dars sarlavhasi 360px da kurs nomini butunlay yo'qotardi

A5 ning "dars sarlavhasi 360px" bandi. Seed qilingan bazada dars sahifasi ochilib, 360px da o'lchandi — ikkita nuqson chiqdi va ikkalasi ham bitta sababdan edi.

Sarlavha ikki guruhdan iborat: chapda orqaga tugmasi va kurs nomi (`min-width:0`), o'ngda progress bar, mavzu tugmasi va "AI repetitor". O'ng guruh **`flex:0 0 auto`** — hech qachon qisqarmaydi, ichida esa **qat'iy 160px** progress bar bor.

Hisob: `36 + 12 + 119 + 24 + 160 = 351`, ustiga sarlavha padding'i 32 → **371px**. Ekran 360px.

Natijada: (1) "AI repetitor" tugmasi o'ng chetdan 11px chiqib ketardi va u yerda hech qanday scroll yo'q — ya'ni kesilgan; (2) qisqara oladigan yagona element chap guruh bo'lgani uchun u **nolga siqilardi** — kurs nomi va "20% · 5 dars" umuman ko'rinmasdi.

Tuzatish tor ekranda ortiqchani olib tashlash: 720px dan pastda progress bar yashiriladi (foiz allaqachon matn bilan yozilgan, ya'ni ma'lumot yo'qolmaydi), 420px dan pastda esa "AI repetitor" yorlig'i olib tashlanib, tugma ikonka holiga o'tadi. Yorliq yashiringani uchun `aria-label` majburiy bo'ldi — aks holda skrin riderda tugma shunchaki "link" bo'lib eshitilardi. Ikonka tugmaga `min-width:36px` berildi, aks holda u 33px bo'lib qolardi.

**Probe metodologiyasi ham tuzatildi.** Birinchi yugurishda u 9 ta "siqilgan matn" ko'rsatdi — `<b>`, `<i>`, `<code>` elementlari. Bu **yolg'on ijobiy**: inline elementlar `clientWidth` ni har doim `0` qaytaradi. Endi probe faqat blok elementlarni sanaydi. Shuningdek "tap target" qoidasi ham juda qattiq edi: 283px kenglikdagi havolani balandligi 35.99px bo'lgani uchun belgilardi — muhimi kichkina kvadrat tugmalar, keng havolalar emas.

- Branch: `claude/a5-lesson-header` → PR
- Yangi: `courses/test_lesson_header_mobile.py` (3 test). Tegilgan: `templates/courses/lesson_detail.html`
- Nazorat yugurishlari: progress bar qoidasi olib tashlanganda va `aria-label` o'chirilganda testlar yiqildi
- Test holati: to'liq suite **837/837 OK** (skipped=16)
- **Brauzerda o'lchandi** — 320 / 360 / 390: toshish `0`, siqilgan matn `0`, kichik tap target `0`, gorizontal scroll yo'q; "Notelar" va "Vazifa" tablari ham toza. 1280 da progress bar, "AI repetitor" matni va mundarija o'z joyida qoldi
- **Qoplanmagan:** quiz tabi — demo ma'lumotda quiz yo'q, shuning uchun u 360px da sinalmadi

---

## 2026-08-20 [Claude Code]: AI sanani bilmasdi — va uni "tizim ma'lumoti" deb to'qib berardi

Owner uchta ekran surati yubordi. AI "bugun sana nechi?" savoliga har safar boshqacha javob bergan:

```
Bugun [current_date: 2025-05-18] — 2025-yil 18-may.
... tizim ma'lumotiga ko'ra bugun 2025-yil 18-may.
Bugun 2026-yil 30-mart.
```

Bugun esa 2026-yil 20-avgust edi.

Birinchi javobdagi `[current_date: 2025-05-18]` shablon o'rni bo'lib ko'rinadi, lekin **`current_date` degan o'rin kodda umuman mavjud emas** — `grep` bo'sh qaytardi. Model uni o'zi to'qib chiqargan va shablon ko'rinishiga solgan. Uchinchi javobdagi "2026-yil 30-mart" ham shunday.

Sabab bir jumlada: **promptda bugungi sana hech qachon berilmagan**. Model bilmagan narsasini to'qigan, ikkinchi javobda esa uni "tizim ma'lumotiga ko'ra" deb taqdim etgan — bu eng yomon shakli, chunki foydalanuvchi buni ishonchli manba deb qabul qiladi.

**Owner savoli: web search buzilganmi?** Yo'q — u **ataylab o'chirilgan**. `AI_FREE_TIER_MODE=True` va `GEMINI_GROUNDING_ENABLED=False`; gate ikki joyda turadi (`ai/agent/engine.py` va `ai/providers/gemini.py` — ikkinchisi "defense in depth"). Google Search grounding pullik imkoniyat va A8 uni free-tier kvotasini himoya qilish uchun yopgan. Bu qaror o'zgarmadi.

Lekin **sana uchun qidiruv umuman kerak emas**: u jonli ma'lumot emas, serverning o'zi biladi. Tuzatish shuning uchun grounding'ga tegmaydi — `current_date_line()` har build'da `timezone.localdate()` dan o'qiydi va promptga qo'shiladi, yoniga taqiq bilan: sanani to'qima, "tizim ma'lumotiga ko'ra" deb boshqa sana aytma.

`localdate()` ataylab: Toshkent UTC+5, ya'ni yarim tundan keyin UTC hali kechagi kunda bo'ladi.

**Bir tuzatish.** Kecha A10 bandini yozganimda "shaxsiyat hech qayerda ta'riflanmagan, faqat `general_chat/SKILL.md` da eslatilgan" deb yozgandim. Bu **noto'g'ri** edi — `ai/prompts/builder.py` da to'liq persona bloki bor: ism, rol, ijtimoiy savollarga munosabat, suhbat uslubi, chegaralar. Haqiqiy bo'shliq torroq va boshqacha: bu blok shartnoma emas, undan keyin `skill.instructions` qo'shiladi va skill almashganda ovoz saqlanishini kafolatlaydigan narsa yo'q. Backlog, yo'l xaritasi va README tuzatildi.

- Branch: `claude/prompt-current-date` → PR
- Yangi: `ai/prompts/test_current_date.py` (4 test). Tegilgan: `ai/prompts/builder.py`, `03-mahsulot-backlog.md`, `02-yol-xarita.md`, `launch-plan/README.md`
- Test holati: to'liq suite **834/834 OK** (skipped=16)
- Tekshirildi: `current_date_line()` → `BUGUNGI SANA: 2026-08-20 — 20-avgust 2026-yil, payshanba`

---

## 2026-08-19 [Claude Code]: A10 "AI Optimise" bandi qo'shildi — R5, loyihaning yakuniy sharti

Owner yangi bosqich so'radi: AI har suhbatda notanish yordamchi bo'lib qaytmasin, o'z shaxsiyatiga ega bo'lsin va mavjud ma'lumot asosida uzluksiz hamroh sifatida ishlasin. "Loyiha yakunrog'ida mutlaqo bajarilishi kerak".

Band yozishdan oldin kodni tekshirdim, chunki bu **noldan boshlanmaydi** va uni "yangi capability" deb yozish yolg'on bo'lardi:

- `AIMemoryFact` **foydalanuvchi** bo'yicha saqlanadi, xona bo'yicha emas — kategoriya, ishonch darajasi, holat, ko'rinuvchanlik, embedding, `last_used_at`. Ya'ni faktlar suhbatlar orasida allaqachon ko'chadi.
- `ai/memory/` to'liq qatlam: extractor, policy, repository, retriever, semantic scorer, summarizer, evaluation. Decay va o'quvchi boshqaruv paneli ishlaydi.

Haqiqiy bo'shliq uchta va ular aniq:

1. **Shaxsiyat hech qayerda ta'riflanmagan** — faqat `ai/skills/general_chat/SKILL.md` da eslatilgan. 15 skillning har biri o'z prompti bilan keladi, ya'ni bitta suhbat ichida skill almashsa ovoz ham almashishi mumkin.
2. **`AIConversationSummary` `ChatRoom` ga `OneToOne`** — yangi chat ochilganda "biz nima ustida ishlayotgan edik" yo'qoladi. Faktlar qoladi, kontekst qolmaydi. Aynan shu "doim yangidan boshlaydi" hissini beradi.
3. **Munosabat holati yo'q** — birga ishlangan davr, va'da qilingan narsa, jarayondagi ish saqlanmaydi.

"Silliq ishlash" qismi ataylab A10 ga yozilmadi: so'nggi kunlardagi uchala uzilish (o'lik model, Google minimalidan past deadline, zaxiradan 71 token oshgani uchun o'zini o'chirgan circuit) A8 qatlamida edi va ularni A9 ning latency/xato gate'i ushlashi kerak. A10 o'sha qatlamni qayta yozmaydi.

Ikkita chegara yozib qo'yildi, chunki ular keyinroq bahsga sabab bo'ladi: shaxsiyat mavjud bo'lmagan qobiliyatni va'da qilmaydi, va "do'st" ohangi AI ni access/baho/progress uchun system-of-record qilmaydi. Shuningdek acceptance'ga xotira **aniqligi** kiritildi — noto'g'ri eslaydigan "do'st" yangidan boshlaydiganidan yomonroq.

- Branch: `claude/a10-ai-optimise` → PR
- Tegilgan: `03-mahsulot-backlog.md` (A10 bo'limi, status snapshot, sessiya tartibi), `02-yol-xarita.md` (R5 fazasi), `launch-plan/README.md`
- Kod o'zgarmadi — reja hujjatlari

---

## 2026-08-19 [Claude Code]: AI o'zini o'zi o'chirib turgan — 71 token ortiqcha sarf uchun

Owner "AI bepul budjeti vaqtincha mavjud emas" xabarini **tinmay** olayotganini aytdi. Bu xabar avvalgi safar circuit sababli chiqqan edi, ammo bu safar sabab boshqa bo'lib chiqdi va u kodning o'zida edi.

Ledger raqamlari darhol gapirdi. Bugungi budjet **butunlay bo'sh** (`bucket_date` yangi kunga o'tgan, nol event), kill switch yoqilgan, circuit esa allaqachon yopilgan. Ya'ni odatiy uchala sabab ham yo'q. Lekin `circuit_reason` yangi qiymatda edi: `reservation_overrun`. So'nggi eventlar ketma-ketligi hammasini ochdi:

```
17:54:28 succeeded chat res_tok=4000 acc_tok=4071   ← muvaffaqiyatli javob
17:54:30 circuit ochildi (reservation_overrun)      ← 2 soniyadan keyin
17:54:47 rejected  chat  circuit_open
17:57:14 rejected  chat  circuit_open
```

`reconcile_supply()` shunday yozilgan edi:

```python
reservation_overrun = (
    event.accounted_requests > event.reserved_requests
    or event.accounted_tokens > event.reserved_tokens   # 4071 > 4000
)
```

Chat qo'ng'irog'i qat'iy `4000` token zaxira qiladi (`supply_default_reservation_tokens`), promptdan hisoblamaydi. Javob **71 token** ortiq chiqdi — va circuit 15 daqiqaga ochildi. Ya'ni tizim muvaffaqiyatli javobni buzilish deb hisoblab, o'zini o'zi o'chirib qo'ygan.

Nima uchun aynan hozir boshlandi: suhbat uzaygan sari prompt kattalashadi va haqiqiy sarf qat'iy taxminni muntazam kesib o'ta boshlaydi. Shuning uchun "tinmay".

**Mantiqiy xato shu yerda:** zaxira — bu *taxmin*, chegara emas. `reconcile_supply()` ning butun vazifasi taxminni haqiqiy sarf bilan almashtirish. Har qanday musbat farqni buzilish deb hisoblash reconciliation'ning o'z ma'nosini yo'qotadi.

Tuzatish taxminni oshirish emas (oshirilsa ham bir kun oshib ketardi), balki taxmin xatosini **hisob-kitob buzilishidan ajratish**: `RESERVATION_TOKEN_TOLERANCE = 2.0`. So'rovlar soniga bag'rikenglik berilmadi — u aniq sanaladi, taxmin emas. Haqiqiy budjet himoyalari tegilmadi: kunlik project cap va provayder kvotasi avvalgidek circuit ochadi.

- Branch: `claude/supply-reservation-tolerance` → PR
- Yangi: `aicontrol/test_reservation_tolerance.py` (5 test). Tegilgan: `aicontrol/supply.py`
- Testlar owner ko'rgan aynan holatni qamraydi (4000 zaxira / 4071 sarf), shuningdek chegara qiymati, keskin oshib ketish, ortiqcha so'rov va kunlik cap
- Nazorat yugurishi: eski qat'iy solishtiruv qaytarilganda 5 testdan 2 tasi yiqildi
- Test holati: to'liq suite **830/830 OK** (skipped=16)
- **Diagnostika eslatmasi:** sababni ledger topdi, taxmin emas. `circuit_reason` maydoni bo'lmasa, bu "budjet tugadi" deb yozilib ketardi — holbuki budjet bo'sh edi

---

## 2026-08-19 [Claude Code]: Model/skill tanlovi kompozitorga ko'chdi — va bir izoh meni uzoq aldadi

Owner Claude'ning interfeysini ko'rsatib so'radi: model/skill tanlovi sarlavhada emas, xabar yozish oynasining pastida tursin va yoyilib turadigan katta panel emas, silliq ochilib yopiladigan ixcham menyu bo'lsin.

Sabab mustahkam: bu tanlov **keyingi xabarga** tegishli qaror, lekin ekranning diagonal qarama-qarshi burchagida turardi; 21 ta tugma (4 uslub + 2 model + 15 skill) tekis to'rda bir xil vaznda yoyilardi.

Qamrov owner qarori bilan toraytirildi: kompozitorda faqat **model va skill**, uslub va web qidiruv chuqurligi sozlamalar sahifasida qoladi. Claude'dagi "Effort" bu yerda umuman yo'q — kodda faqat `ai_web_search_effort` bor va u modelning o'ylash chuqurligi emas, internetdan qidirish faolligi. Buni "Effort" deb atash yolg'on bo'lardi.

**Skill saqlanmasdi.** `initSkillPicker` faqat JS o'zgaruvchisini o'zgartirar, shablon esa `data-current-ai-skill="auto"` ni qattiq yozardi — sahifa yangilanishi bilan tanlov yo'qolardi. Tanlagich sarlavhada yashiringanida buni hech kim sezmagan. Endi `CustomUser.ai_skill` maydoni, `update_ai_skill` endpointi va `effective_ai_skill_choices()` bor. Maydonga ataylab `choices` berilmadi: variantlar `SkillRegistry` dan olinadi, aks holda har yangi skill migratsiya talab qilardi. Test buni majburlaydi — ro'yxat registrdan chetlashsa yiqiladi.

**Endi asosiy dars.** Kompozitor tor ekranda buzildi: chiplar 18px ga siqilar, `attach` bilan chiplar orasida 200px bo'shliq turar, asboblar qatori esa 36px o'rniga **166px** balandlikda edi. Men buni flex qoidasi deb o'ylab uzoq quvladim — `min-width:0`, `flex-shrink`, `flex-wrap`, `width:100%`, picker'ni flex konteyner qilish. Har bir o'lchov g'alati raqam berardi va men navbatdagi gipotezani sinardim.

Haqiqiy sabab oddiy edi va uni **owner ekranga qarab topdi**: men yozgan `{# ... #}` izohi ikki qatorga cho'zilgan. Django'da bu sintaksis **faqat bitta qatorda** ishlaydi — ko'p qatorlisi izoh emas, oddiy matn. O'sha matn qatorda joy egallab, chiplarni siqib, balandlikni cho'zib turgan. `{% comment %}` ga o'tkazilishi bilan hamma raqam joyiga tushdi: 166px → 36px.

Bu xatoni topish qiyin, chunki u xato emas: Django jim o'tkazadi, test yiqilmaydi, `manage.py check` toza. Faqat sahifaga qaragan odam ko'radi. Shuning uchun `core/test_template_hygiene.py` yozildi — barcha shablonlarda yopilmagan `{#` ni qidiradi.

**Metodologiya xulosasi:** men DOM'ni o'lchab, hisoblangan uslublarni tekshirib, gipoteza ketidan gipoteza sinadim — lekin **render qilingan HTML'ga qaramadim**. Qaraganimda birinchi qatordayoq ko'rinardi. Struktura haqida taxmin qilish o'rniga uni o'qish kerak edi.

Yo'lda topilgan boshqa nuqsonlar: menyu chip chetiga bog'langani uchun keng ekranda o'ngdan 115px, tor ekranda chapdan 28px chiqib ketardi — endi JS ikkala chetni bitta hisobda qisadi. 320px da yuborish tugmasi ekrandan butunlay chiqib ketgan edi.

**Owner ko'rgan ikkinchi narsa:** skill ro'yxatidagi ikki qatorli tavsiflar menyuni cho'zib yuborgan edi. Tavsif `title` ga ko'chirildi — endi kursor ustiga borganda chiqadi. Band balandligi 59px → 28px, bir ekranda 5 ta o'rniga **11 ta** skill ko'rinadi.

Shu tekshiruv paytida yana bitta nuqson chiqdi: menyu joyi faqat **ochilish paytida** hisoblanardi, ya'ni ochiq turганda telefon burilsa yoki oyna o'lchami o'zgarsa u eski hisob bilan ekrandan chiqib qolardi (1280 dan 320 ga o'tkazganimda 33 ta element toshdi). Endi `resize` da qayta hisoblanadi.

- Branch: `claude/composer-model-skill-picker` → PR
- Yangi: `users/test_ai_skill_preference.py` (6 test), `core/test_template_hygiene.py` (2 test), `users/migrations/0019_customuser_ai_skill.py`, `core/circuit_forms.py` emas — `users` da `AISkillUpdateView`
- Tegilgan: `users/models.py`, `users/views.py`, `users/urls.py`, `messenger/views.py`, `messenger/tests.py`, `messenger/test_picker_contract.py`, `templates/messenger/ai.html`, `static/css/messenger.css`, `static/js/messenger-chat.js`
- Nazorat yugurishlari: shablon gigiyena testi ko'p qatorli izoh qaytarilganda yiqildi; kontrakt testi `.composer-item.active` qoidasi olib tashlanganda yiqildi
- Test holati: to'liq suite **825/825 OK** (skipped=16)
- **Brauzerda o'lchandi** (320 / 390 / 1280): toshish `0`, yuborish tugmasi ko'rinadi, ikkala menyu ekran ichida, asboblar qatori 36px. Chip matni 390 va 1280 da to'liq, 320 da 74% ko'rinadi

---

## 2026-08-19 [Claude Code]: Tanlagich "tanlanmayapti" edi — aslida tanlanardi, faqat ko'rinmasdi

Owner messenger tepasidagi model/skill tanlagichi haqida shikoyat qildi: ochiladi, lekin bosilsa tanlanmaydi. Serverni ishga tushirib, o'zi tekshirib tasdiqladi.

Deadlockni **server logi** buzdi. Owner bosgan paytda log shuni ko'rsatdi:

```
HTTP POST /users/settings/ai-tone/  200
HTTP POST /users/settings/ai-tone/  200
HTTP POST /users/settings/ai-model/ 200
```

Ya'ni bosish ro'yxatga olingan, so'rov ketgan va server **saqlagan**. "Bosish o'tmayapti" gipotezasi shu yerda o'ldi. Muammo — natija ekranda ko'rinmasligi.

Sabab ikki fayl o'rtasida edi. `messenger-chat.js:126` tanlangan tugmaga **`active`** klassini qo'yadi; `messenger.css:90` esa faqat **`.feedback-btn.is-on`** ni bo'yardi. `.feedback-btn.active` qoidasi umuman mavjud emas edi, `.is-on` esa **o'lik** — uni na JS, na shablon hech qachon yozmagan. Brauzerda tasdiqlandi: tanlangan tugmaning hisoblangan uslubi tanlanmagani bilan **piksel darajasida bir xil**.

Bu shablon serverda render qiladigan joriy tanlovga ham tegishli edi — ya'ni sahifa ochilganda ham qaysi model tanlanganini **umuman bilib bo'lmasdi**.

Radius owner o'ylagandan keng: xuddi shu `active` klassi xabar baholash tugmalarida ham ishlatiladi (`messenger-chat.js:183`) — ular ham ko'rinmasdi.

Uchinchi nuqson: `setPickerStatus()` natijani `[data-ai-tone-status]`, `[data-ai-model-status]`, `[data-ai-skill-status]` ichiga yozadi — bu elementlarning **uchtasi ham** messenger shablonida yo'q edi. Demak saqlash muvaffaqiyati ham, xatosi ham bir xil ko'rinardi: hech qanday. Agar so'rov yiqilsa, owner buni hech qachon bilmasdi.

Tuzatish: o'lik `.is-on` qoidasi `.active` ga aylantirildi (messenger o'zining `.msgr-tab.active`, `.sb-item.active` konvensiyasiga mos), uchta status elementi va ularning uslublari qo'shildi.

Test yozish qiyin qismi shu ediki, bu nuqsonni **na view testi, na JS testi ushlaydi** — u ikki fayl o'rtasidagi shartnomada yashiringan. Shuning uchun `messenger/test_picker_contract.py` fayllarni matn sifatida o'qiydi: JS `.feedback-btn` ga qo'yadigan har bir klass CSS'da bo'yalganmi; CSS bo'yaydigan har bir holatni kimdir yozadimi (o'lik qoidani ushlaydi); shablon serverda qo'yadigan klass JS qo'yadigani bilan bir xilmi; `setPickerStatus` yozadigan joylar shablonda bormi.

- Branch: `claude/messenger-picker-state` → PR
- Yangi: `messenger/test_picker_contract.py` (4 test). Tegilgan: `static/css/messenger.css`, `templates/messenger/ai.html`
- Nazorat yugurishi: tuzatishdan oldin 4 testdan 3 tasi yiqildi — aynan uchala nuqson bo'yicha
- Test holati: to'liq suite **819/819 OK** (skipped=16)
- **Jonli dalil:** brauzerda haqiqiy bosish bilan tekshirildi — tanlov 3.1 dan 3.5 ga ko'chdi (`rgba(18,87,230,.07)` fon), "Model yangilandi." yashil rangda chiqdi

---

## 2026-08-19 [Claude Code]: Hujjatlar kod bilan tenglashtirildi — eng yomoni frontend inventari edi

Kod rejadan oldinda ketgan, hujjat esa 15-avgustda qolib ketgan edi. Olti faylda tekshiriladigan da'volar kodga solishtirildi. Prinsip: **sanali band tarix**, uni qayta yozmaymiz — yangi sanali band qo'shamiz; **sanasiz nasr, status yorlig'i va jadval esa joriy haqiqat** — ular tuzatiladi.

Eng jiddiy topilma A-bandlar emas, `project-context.md` ning frontend inventari bo'lib chiqdi. U `public.css`, `auth.css`, `messenger-shell.css`, `backoffice-shell.css`, `foundation.css`, `components.css` ni sanab o'tgan — bu fayllarning **bittasi ham jonli ilovada yo'q**. Ular `playground/Fourth Trial/assets/css/` prototipiga tegishli; hujjat prototipni tasvirlab, uni ilova deb atagan. Yangi agent shu ro'yxat bo'yicha fayl qidirib, topolmay, o'zi yangisini yaratishi hech gap emas edi. Endi jadval `static/css/` dagi 18 faylni va **kim yuklashini** ko'rsatadi (shablonlardan olingan, yodda emas). Template katalogida ham `auth/` va `exam/` yo'qligi yozildi.

Ikkinchi jiddiy topilma — o'lik model uch joyda qolgan edi: backlog A8 model contract, launch-plan README va `project-context.md` §5.6 hamon `gemini-2.5-flash-lite` ni fallback deb, "shutdown sanasi e'lon qilinmagan, 2026-10-16 da qayta ko'riladi" deb yozardi. Aslida u 19-avgustda ilovani sindirgan edi. Deadline voqea tomonidan bosib o'tilgan. `8s/20s` timeout ham shu ikki joyda qolgan edi.

Boshqa tuzatilganlar: A3 va A4 hamon `PLANNED` deb turardi (aslida to'rttadan slice main'da, 36 va 25 test) — ularga sanali dalil bandlari yozildi; A2 ning uch yetkazilgan ishi (heartbeat, §3 audit ro'yxati, `ReleaseRecord`) umuman qayd etilmagan edi; status snapshot jadvalida A3/A4/A5 qatorlari yo'q edi; "PostgreSQL contention proofi bu mashinada mumkin emas" da'vosi CI `integration` ishi paydo bo'lgach eskirgan edi; `05-launch-ops.md` §2/§3 ga yangi sanali holat xatboshilari qo'shildi (`release.decision` va `ai.circuit.reset` endi ledgerda).

**Tasdiqlanmagan, ya'ni tegilmagan:** backlog snapshotidagi "8 required check" — §4 dagi sakkizta mantiqiy check uchta GitHub ishiga xaritalanadi, ya'ni to'g'ri yozilgan. `rules-for-agents.md` §9 branch protection bo'limi ham allaqachon aniq edi.

- Branch: `claude/docs-truth-sync` → PR
- Tegilgan: `03-mahsulot-backlog.md`, `05-launch-ops.md`, `02-yol-xarita.md`, `launch-plan/README.md`, `project-context.md`, `rules-for-agents.md`
- Kod o'zgarmadi — faqat hujjat. Suite oxirgi o'lchovda 815/815 OK (skipped=16)
- **Metodologiya eslatmasi:** bu auditni avval 7 agentli workflow qilmoqchi edim, hammasi session limitiga urildi va nol natija qaytardi. Audit qo'lda bajarildi; har bir da'vo `grep`/`git show`/`gh api` bilan tekshirildi, yodda emas

---

## 2026-08-19 [Claude Code]: Circuit ochiq qolganda owner uchun kutishdan boshqa yo'l yo'q edi

Owner AI'dan "bepul budjet vaqtincha mavjud emas" javobini oldi. Xabar noto'g'ri sababni ko'rsatardi: budjet **to'lmagan** edi (29/100 so'rov, 47 879/250 000 token) va Google ham sog'lom edi (to'g'ridan-to'g'ri probe 0.7s da javob berdi). Haqiqiy sabab — **A8 circuit breaker ochiq** turgani edi: `circuit_open_until` 13 daqiqa oldinda.

Circuit'ni ochgan xatolar mening o'z buzuq konfiguratsiyamdan (o'lik model + 8s deadline) kelgan edi. Konfiguratsiya tuzatilgandan keyin ham circuit yopilishini kutish kerak edi — bir soat. Demo yoki dars paytida bu qabul qilib bo'lmaydi.

Bo'shliq: `aicontrol/admin.py` `circuit_open_until` ni faqat **ko'rsatadi**, tozalash yo'li yo'q; Django admin esa default o'chiq. Ya'ni owner uchun umuman tugma yo'q edi.

Yangi yuza `backoffice_ai_circuit_reset` boshqa owner mutation'lari bilan bir xil qoidaga bo'ysunadi: majburiy sabab, majburiy tasdiq, `record_audit_event(action="ai.circuit.reset")` va **no-op yo'l** — circuit allaqachon yopiq bo'lsa hech narsa yozilmaydi (audit ledgeri shovqin bilan to'lmasin).

Muhim chegara: bu tugma himoyani olib tashlamaydi. Circuit ketma-ket provider xatolaridan keyin **to'g'ri** ochiladi. Tugma faqat *sabab bartaraf etilgandan keyin* kutishni qisqartiradi — sabab tuzatilmasa, birinchi chaqiruvdayoq circuit yana ochiladi. Sahifa buni ochiq yozadi.

- Branch: `claude/a2-circuit-reset` → PR
- Yangi: `core/circuit_forms.py`, `core/test_circuit_reset.py` (9 test), `templates/backoffice/ai_circuit_reset.html`. Tegilgan: `core/views.py`, `core/urls.py`, `templates/backoffice/control_center.html`
- Testlar ruxsatni ham qamraydi: student va anonim `403`/login'ga tushadi; sabab yoki tasdiq bo'lmasa yozuv ketmaydi
- Test holati: to'liq suite **815/815 OK** (skipped=16)

---

## 2026-08-19 [Claude Code]: AI hali javob bermasdi — sabab timeout emas, Google minimal deadline talabi

Fallback modeli almashtirilgandan keyin ham owner "xatolik" ko'rdi. Ledgerdagi xato **o'zgargan** edi: `provider_error` o'rniga `timeout`. Bu tuzatish ishlaganini, ammo ikkinchi to'siq borligini ko'rsatdi.

Raqamlar bir-biriga zid edi: xom API chaqiruvi to'liq 12k kontekst bilan **1.8–2.8s** da javob berardi, ilova esa 8s timeout bilan "timeout" yozardi. Ilovaning **o'z provideri** orqali chaqirilganda haqiqat chiqdi:

```
400 INVALID_ARGUMENT: Manually set deadline 8s is too short.
                      Minimum allowed deadline is 10s.
```

Google endi minimal 10s talab qiladi. Ilova 8s yuborardi va so'rov **ishlashdan oldin** rad etilardi — 0.5 soniyada. Provider xato matnida "deadline" so'zini ko'rib uni `timeout` deb tasniflagan, ya'ni **ledger sababni yashirgan**. Bu tasnif qoidasi o'zi to'g'ri (haqiqiy deadline xatolarini ushlaydi), lekin bu holatda chalg'itdi.

Tuzatish ikki qismli. Birinchisi — qiymatlarni ko'tarish: request timeout `8s → 15s`, deadline `20s → 35s`. Ikkinchisi muhimroq: provider endi qolgan vaqt 10s dan kam bo'lsa **so'rov yubormaydi**. Aks holda ikkinchi urinishda qolgan vaqt minimumdan tushib, yana `400` olinardi — ya'ni faqat sonlarni ko'tarish yetmasdi.

`effective_request_timeout_ms()` sozlamani Google minimumiga ko'taradi, ya'ni env faylida xato qiymat qolsa ham rad etiladigan so'rov ketmaydi.

- Branch: `claude/gemini-deadline-floor` → PR
- Yangi: `ai/providers/test_deadline_floor.py` (4 test), `MIN_PROVIDER_DEADLINE_MS`. Tegilgan: `ai/providers/gemini.py`, `core/settings.py`, `.env.local`, `ai/providers/tests.py`, `05-launch-ops.md`
- Test fixture'i ham yangilandi: u 7s timeout va o'lik modelni ishlatardi — ikkalasi ham endi haqiqatga mos emas
- Test holati: to'liq suite **806/806 OK**
- **Jonli dalil:** ilovaning o'z provideri `1.0s` da haqiqiy javob qaytardi — "Turk tilida 'salom' "merhaba" deb aytiladi."

---

## 2026-08-19 [Claude Code]: Gemini fallback modeli o'ldi — almashtirildi

Owner telefonda AI dan javob o'rniga "ulanishda xatolik" ko'rdi. Server logida sabab: `gemini-2.5-flash-lite` ga chaqiruv `404 NOT_FOUND — no longer available to new users`. U A8 allowlistdagi **yagona fallback** edi. `05-launch-ops.md` bu model uchun **2026-10-16** ni ichki review deadline deb belgilagandi — Google undan ancha oldin yopdi.

Taxmin qilmasdan tekshirildi. Avval Google'ning `models.list` chaqirildi va u uchala modelni ham "bor" deb ko'rsatdi — **ya'ni ro'yxat hisobga xos ruxsatni bildirmaydi**. Haqiqatni faqat minimal `generateContent` chaqiruvi aytdi:

| Model | Natija |
|---|---|
| `gemini-3.1-flash-lite` (primary) | ishlaydi |
| `gemini-3.5-flash-lite` | ishlaydi |
| `gemini-2.5-flash-lite` (fallback) | **404** |

Ya'ni primary sog'lom edi; faqat fallback o'lgan. Muvaffaqiyatsizlik o'sha paytdagi vaqtinchalik primary xatosi ustiga tushib, zanjir butunlay uzilgan.

O'lik model **beshta joyda** qotirilgan ekan: `ai/providers/gemini.py` dagi `DEFAULT_FALLBACK_MODEL`, `core/settings.py` dagi allowlist va fallback defaulti, `.env.local`, va — kutilmaganda — `users/models.py` dagi **foydalanuvchi tanlaydigan model ro'yxati**. Ya'ni o'quvchi sozlamalardan o'lik modelni tanlab qo'yishi mumkin edi. Bazada uni tanlagan foydalanuvchi yo'q, shuning uchun data migration kerak bo'lmadi.

Takrorlanmasligi uchun `RETIRED_MODELS` ro'yxati qo'shildi va test uni barcha sozlamalarga qarshi tekshiradi. Google yana bir modelni yopganda: nomni ro'yxatga qo'shasiz, test qayerda hali ishlatilayotganini ko'rsatib beradi.

- Branch: `claude/gemini-model-fallback` → PR
- Yangi: `ai/providers/test_retired_models.py` (5 test), `RETIRED_MODELS`. Tegilgan: `ai/providers/gemini.py`, `core/settings.py`, `users/models.py`, uchta test fayli, `05-launch-ops.md`
- Migratsiya: `users/0018_alter_customuser_ai_model` — faqat choices; lokal bazaga qo'llandi
- Test holati: to'liq suite **802/802 OK**
- **Jonli dalil:** ikkala model ham haqiqiy javob qaytardi (`gemini-3.5-flash-lite` → "Turk tilida 'salom' so'zi Merhaba")

---

## 2026-08-19 [Claude Code]: A5/5 — iOS input zoom: butun ilova bo'ylab tuzoq

Owner qurilmadan: xabar yozish maydoniga bosilganda ekran yaqinlashib ketadi, sarlavha ko'rinmay qoladi, xabar yuborilgandan keyin ham eski holiga qaytmaydi.

Sabab hujjatlashtirilgan iOS xulqi: **fokusdagi maydonning shrifti 16px dan kichik bo'lsa Safari sahifani avtomatik yaqinlashtiradi va o'zi qaytarmaydi.** Composer 14px edi.

Bu bitta ekranning muammosi emas — butun ilova bo'ylab takrorlanadi. Tekshirganda 14px li maydonlar topildi: messenger composer, sozlamalar formasi, imtihon javob maydoni va har sahifada turadigan floating AI widget. Imtihonda bu ayniqsa yomon: yaqinlashgan ekranda taymer va savol xaritasi ko'rinmay qoladi.

`user-scalable=no` bu xulqni to'xtatadi, ammo sahifani umuman kattalashtirib bo'lmaydigan qilib qo'yadi — accessibility uchun qabul qilib bo'lmaydi. Yagona to'g'ri yechim shrift o'lchamini ko'tarish, va faqat telefon kengligida (desktopdagi 14px dizayn saqlanadi).

Yo'lda CSS darsi: `base.css` ga qo'yilgan umumiy qoida yetmadi — `.chat-inputrow textarea` selektori kuchliroq va keyinroq yuklanadi. Umumiy qoida zaxira sifatida qoldi, aniq selektorlar esa o'z fayllarida tuzatildi.

- Branch: `claude/a5-ios-input-zoom` → PR
- Tegilgan: `static/css/base.css`, `messenger.css`, `settings.css`, `exam-shell.css`, `ai-widget.css`
- Test holati: to'liq suite **797/797 OK**
- O'lchov (394px): composer `14px → 16px`; sozlamalar sahifasidagi 15 ta maydonning **hech biri** 16px dan past emas; gorizontal siljish `0`
- Qurilmada qayta tekshirilishi kerak — zoom xulqi faqat haqiqiy Safari'da ko'rinadi

---

## 2026-08-19 [Claude Code]: A5/4 — yopiq drawerning 9px chekkasi ekranda qolib ketardi

Owner qurilmadan ko'rsatdi: chap chekkada oq chiziq turibdi, "xuddi sidebar to'liq yopila olmagandek". Aynan shunday ekan.

`.msgr-list` telefonda `left:54px` da turadi (rail yonida) va `translateX(-115%)` bilan suriladi. Ammo `-115%` faqat elementning **o'z kengligiga** nisbatan hisoblanadi: 300px kenglikda bu 345px, `left:54px` bilan birga o'ng cheti `+9px` da qoladi. Ya'ni yopiq drawer ekranda 9px bo'lib ko'rinib turardi. Yopiq holatdagi `box-shadow` esa o'sha chiziqni yanada ko'rinarli qilardi.

Endi `translateX(calc(-100% - 54px))` — chap ofset ham hisobga olinadi; soya faqat ochiq holatda qo'yiladi.

**Nega mening skanerim buni ham ko'rmadi.** Probe faqat `right > viewport` shartini tekshirardi, ya'ni **o'ngga** chiqib ketgan elementlarni. Chapdan mo'ralab turgan element (`left < 0 < right`) bu shartga tushmaydi. Bu bugungi ikkinchi metodologik bo'shliq: birinchisi bo'sh baza edi, bu esa bir tomonlama tekshiruv. Probega `left < 0 && right > 0` sharti qo'shildi.

O'lchov (394px): yopiq holatda `.msgr-list` va `.msgr-rail` ning o'ng cheti `0` — hech narsa ko'rinmaydi; ochiq holatda rail `0`, ro'yxat `54 → 354`, ekranga sig'adi.

- Branch: `claude/a5-drawer-peek` → PR
- Tegilgan: `static/css/messenger.css`
- Test holati: to'liq suite **797/797 OK**
- Dalil: owner qurilmasidagi skrinshot va brauzer o'lchovi

---

## 2026-08-19 [Claude Code]: A5/3 — `100vh` iOS'da yozish maydonini ekran ostida qoldirardi

Owner haqiqiy iPhone'dan skrinshot yubordi: xabar yozadigan qism ko'rinmaydi, unga yetish uchun pastga surish kerak. Bu **emulyatorda topilmaydigan** turdagi xato va aynan shu sababdan A5 chiqish sharti owner qo'lida turadi.

Sabab: `.msgr` va `.app` da `height:100vh`. iOS Safari'da `100vh` brauzer panellari (yuqoridagi manzil va pastdagi asboblar) **hisobga olinmagan** eng katta balandlikni beradi. Ya'ni shell haqiqiy ko'rinadigan joydan uzunroq bo'lib qoladi va pastga ilashtirilgan yozish maydoni ekran ostida qoladi. Desktop emulyatorda brauzer paneli dinamik emas, shuning uchun u yerda muammo umuman ko'rinmaydi.

`100dvh` (dynamic viewport height) shu farqni yopadi: panel ko'rinib-yo'qolganda balandlik ham moslashadi. `100vh` oldinda zaxira sifatida qoldirildi.

Diqqatga sazovor: `exam-shell.css` da bu allaqachon to'g'ri yozilgan (`height:100vh; height:100dvh;`) — saboq bir joyda olingan, qolgan shellarga ko'chirilmagan. Endi `.msgr`, `.app`, mobil `.app-side` va `base.css` dagi `[data-appside]` ham shunday.

Ikkinchi kuzatuv: owner skrinshotida rail hali ko'rinib turibdi, garchi oldingi slice uni telefonda drawerga ko'chirgan bo'lsa ham. Sabab kod emas — Safari CSS'ni keshlagan. DEBUG rejimida static fayllar hash'siz beriladi, ya'ni brauzer eskisini ushlab qoladi.

- Branch: `claude/a5-dvh-shells` → PR
- Tegilgan: `static/css/messenger.css`, `static/css/app-shell.css`, `static/css/base.css`
- Test holati: to'liq suite **797/797 OK**
- Dalil: owner qurilmasidan skrinshot; tuzatish qurilmada qayta tekshirilishi kerak, chunki `100dvh` xulqi faqat haqiqiy brauzer panelida ko'rinadi

---

## 2026-08-19 [Claude Code]: A5/2 — messenger telefonda: rail chatni bo'g'ib qo'ygan ekan

Owner telefonda ochib xabar berdi: messenger "dahshatli darajada buzuq", xabar yozadigan joy topilmaydi, sidebarlar xunuk. Taxmini to'g'ri chiqdi — sabab aynan sidebar.

**Mening avtomatik skanerlashim buni ko'rmagan edi va sababi muhim:** o'sha paytda baza bo'sh edi, messenger hech qanday xonasiz ochilardi. Bo'sh holat haqiqiy holat emas. Shuning uchun avval `seed_demo` yozildi, keyin qayta o'lchandi.

**Topilma.** `messenger.css` da 680px breakpoint ro'yxatni (`.msgr-list`) drawerga aylantirgan, ammo **rail (`.msgr-rail`) asosiy o'qda 54px bo'lib qolgan**. CSS izohining o'zida "rail + ro'yxat chatga 110px atrofida joy qoldirar edi" deb yozilgan — ro'yxat tuzatilgan, rail esa unutilgan. Natijada 375px ekranda:

- chat 321px ga tushardi;
- yozish maydoni **168px** bo'lib qolardi;
- placeholder `"Xabar yozing…  (Enter — yuborish)"` o'rtasidan kesilardi va input umuman input'ga o'xshamasdi — owner "topa olmaydi" deganining sababi shu.

Rail endi ro'yxat bilan **birga** drawerga chiqadi; chat butun kenglikni oladi. Placeholder qisqartirildi, Enter haqidagi maslahat `title` ga ko'chdi — u telefonda baribir ma'nosiz.

O'lchovlar (yopiq holat): 375px — chat `321 → 375`, textarea `168 → 222`; 320px — chat `320`, textarea `166`. Drawer ochiq holatda rail+ro'yxat 284px, gorizontal siljish `0`.

**Halol chegara:** owner "har tarafga siljib ketyapti" degan edi; men 320 va 375px da, drawer ochiq va yopiq holatda hujjat darajasidagi gorizontal siljishni **takrorlay olmadim**. U iOS Safari'ning rubber-band effekti yoki uzun kontentli holatga tegishli bo'lishi mumkin — owner qayta tekshirishi kerak.

- Branch: `claude/a5-messenger-mobile` → PR
- Yangi: `core/demo_seed.py`, `seed_demo` buyrug'i, `core/test_seed_demo.py` (8 test). Tegilgan: `static/css/messenger.css`, `templates/messenger/ai.html`, mobil QA runbook
- `seed_demo` ikkita qoida bilan: faqat lokal (fail-closed) va `--wipe` bilan qaytariladi. Test tozalash haqiqiy ma'lumotga tegmasligini alohida tekshiradi
- Runbook tuzatildi: buyruqlar PowerShell uslubida edi emas, bash uslubida yozilgandi va owner'ni chalg'itdi; Wi-Fi/hotspot almashganda IP o'zgarishi ham qo'shildi (bir marta shu sababdan "server ishlamayapti" deb o'ylangan)
- Test holati: to'liq suite **797/797 OK**

---

## 2026-08-17 [Claude Code]: A5/1 — birinchi mobil skanerlash: messenger butunlay ishlamayotgan ekan

Owner telefonda ochib "mayda kamchiliklar, asosan joylashuv" dedi. Skanerlashda layoutdan ancha jiddiy narsa chiqdi.

**Messenger WebSocket umuman ulanmasdi — va bu mening regressiyam.** A0b/4 slice'ida `is_authorized()` ga foydalanuvchini DB'dan qayta o'qish qo'shgandim va `type(user).objects` deb yozgandim. Channels esa `scope["user"]` ni `UserLazyObject` ichiga o'raydi, o'ram klassida `.objects` yo'q. Natijada **har ulanish `AttributeError` bilan tugardi**, ya'ni jonli chat butunlay o'lik edi.

Nega testlar buni ko'rmadi: mavjud socket testlari `communicator.scope["user"]` ga model nusxasini to'g'ridan-to'g'ri qo'yadi, productionda esa u yerda lazy o'ram turadi. Test productionni takrorlamagan.

Yangi testni yozishda yana bir narsa o'rganildi: to'liq `application` stack orqali lazy obyektni "olib kirib" bo'lmaydi, chunki `AuthMiddlewareStack` `scope["user"]._wrapped` ni sessiyadan qayta to'ldiradi. Shuning uchun test consumer'ga to'g'ridan-to'g'ri ulanadi — regressiya aynan o'sha qatlamda edi.

**Layout:** public sarlavha 320–414px da tizimga kirgan holatda ekrandan chiqib ketardi — "Kabinet" tugmasi kesilib, sahifa gorizontal siljirdi (375px da 16px, 320px da 71px). Sabab: 760px breakpoint faqat nav'ni yashirардi, amallar bloki esa to'liq o'lchamda qolardi va brend qisqarmasdi. 480px breakpoint qo'shildi: brend `text-overflow:ellipsis` bilan cho'ziladi, amallar sobit qoladi.

**Soxta topilma:** avtomatik skanerlash dashboard'da ham overflow ko'rsatdi, lekin tekshirganda u iframe artefakti bo'lib chiqdi — yon menyu yig'ilmagan holda chizilgan edi. Haqiqiy sahifada element ekrandan tashqarida (chapda) yashirin. Yozib qo'yaman, chunki bu usulning chegarasi.

- Branch: `claude/a5-mobile-sweep-1` → PR
- Tegilgan: `messenger/consumers.py`, `messenger/test_socket_access_recheck.py` (1 yangi test), `static/css/public-shell.css`
- Migratsiya yo'q
- Test holati: to'liq suite **789/789 OK**
- **Nazorat:** tuzatish qaytarilganda test aynan jonli xatoni chiqardi — `AttributeError: type object 'UserLazyObject' has no attribute 'objects'`
- Layout dalili: `/pricing/` 320px — oldin `scrollWidth 391 > 320`, keyin `320`, overflow `0`; skrinshot bilan tasdiqlandi
- **Alohida topilma (tuzatilmagan):** server logida `gemini-2.5-flash-lite` uchun `404 NOT_FOUND — no longer available to new users, use gemini-3.5-flash-lite`. Bu A8 allowlistdagi yagona fallback model. Marinebook 2026-10-16 ni ichki review deadline deb belgilagandi; hodisa erta keldi. Alohida slice kerak

---

## 2026-08-17 [Claude Code]: A2/3 — `ReleaseRecord` va migratsiya mosligi

`05-launch-ops.md` §4: "Har release uchun commit SHA, migrationlar, gate natijalari, deploy/rollback holati va owner qarori `ReleaseRecord`/system auditda saqlanadi."

Bandni ochishdan oldin ro'yxatni haqiqatga solishtirib chiqdim:

| Talab | Bugun haqiqiymi |
|---|---|
| commit SHA | ha |
| migratsiyalar | ha |
| gate natijalari | maydon bor, ammo uni yozadigan quvur yo'q |
| deploy/rollback holati | yo'q — deploy quvurining o'zi yo'q (A1b `HOLD`) |
| owner qarori | ha |

Shuning uchun deploy trekerini o'ylab topmadim. Bugun haqiqiy qiymat beradigan qism — **migratsiya mosligi**, va uning ortida shu loyihada sodir bo'lgan hodisa turibdi: kill switch sahifasi `OperationalError` bilan yiqilgandi, chunki beshta migratsiya haqiqiy bazaga qo'llanmagan edi. Kod yangi, baza eski — va Control Center o'nta capability'ni yashil deb turardi. Endi `release` capability shunday holatda **RED** bo'ladi.

Bo'linish ataylab, va bu bugun checkout sahifasidan olib tashlagan naqshning aksi: **probe jonli holatni o'qiydi va hech narsa yozmaydi**; `ReleaseRecord` faqat aniq buyruqlar bilan yoziladi (`record_release` deploy bosqichida, `release_decision` owner qarori uchun). Qaror audit ledgeriga ham tushadi va o'zgarmasa hech narsa yozilmaydi.

CI'ga `record_release` qo'shilmadi — CI bazasi vaqtinchalik, ya'ni u yerda yozilgan yozuv hech qayerda qolmaydi. Buni "keyin" deb belgilash halolroq.

Testni yozishda bir narsa o'rganildi: o'rtadagi migratsiyani "qo'llanmagan" qilib qo'yish hech narsa ko'rsatmaydi, chunki `migration_plan()` maqsad sifatida **leaf** tugunlarni oladi va leaf qo'llangan bo'lsa o'rtadagi teshikni ko'rmaydi. Test fixture leafni o'chiradi — amalda ham `migrate` ketma-ket qo'llagani uchun o'rtada teshik qoladigan holat normal ishlashdan kelib chiqmaydi.

- Branch: `claude/a2-release-record` → PR
- Yangi: `aicontrol.ReleaseRecord`, `core/release_service.py`, `record_release` va `release_decision` buyruqlari, `core/test_release_record.py` (13 test), read-only admin
- Migratsiya: `aicontrol/0006_releaserecord`; lokal bazaga qo'llandi
- Test holati: to'liq suite **788/788 OK**
- **Jonli tekshiruv:** haqiqiy lokal bazada `record_release` SHA `e2e9dbb5a6c5` ni 128 qo'llangan migratsiya bilan yozdi, `release_decision --decision hold` esa qarorni qo'ydi va ledgerga `pending → hold` yozuvini tushirdi. Birinchi urinishda `record_release` `no such table` bilan yiqildi — migratsiya hali qo'llanmagan edi, ya'ni feature o'zi aniqlaydigan holatga o'zi tushdi
- Yo'l-yo'lakay tuzatildi: `release_decision` chiqishidagi `→` belgisi Windows konsolida `UnicodeEncodeError` berardi
- Qolgan A2 ishi: umumiy feature flag registri va cost/quality release gate

---

## 2026-08-16 [Claude Code]: A2/2 — §3 audit ro'yxatining qolgani yopildi

`05-launch-ops.md` §3 minimal audit ro'yxatidan qolgan bandlar. Bugun ertalab A3 slice'larida ikkitasi (lesson release, grade/review) allaqachon yopilgandi.

**Chek qarori** — pulga tegadigan yagona qaror. U enrollmentni faollashtiradi va promo chegirmasini "ishlatilgan" holatiga o'tkazadi, ammo kim tasdiqlagani faqat `reviewed_by` maydonida qolardi: qaysi qurilmadan, qanday holatdan qanday holatga o'tgani yozilmasdi. Endi `receipt.verify` ledgerda, `before/after` da enrollment holati bilan. **Ruxsatsiz urinish ham yoziladi** (`outcome=denied`) — pulga tegadigan yagona qaror, kim urinib ko'rgani ko'rinishi kerak.

**Enrollment transfer/promotion** — `EnrollmentTransition` domen yozuvi bor edi va u domen uchun yetarli, ammo operatsion ledger emas: `source`, IP va release SHA yo'q, ya'ni "kim, qayerdan" savoliga javob bermaydi. Endi ikkalasi ham ledgerga tushadi.

**Private-media rad etilishi** — bu boshqalardan farq qiladi: owner qarori emas, xavfsizlik signali. Shu sababli hajm masalasi ataylab hal qilindi, chunki ledger append-only va hech qachon tozalanmaydi:

1. faqat autentifikatsiyadan o'tgan foydalanuvchi yoziladi — anonim so'rovchi aktor emas, uni yozish shovqin;
2. 15 daqiqalik takrorlanish oynasi — URL'larni ketma-ket sinayotgan odam minglab qator emas, oynada bittadan qator qoldiradi. Skaner baribir ko'rinadi, ammo ledgerni bosib keta olmaydi.

To'rttala private-media yo'li ham ulandi: chek, vazifa fayli, chat biriktirmasi, speaking yozuvi.

**Outbox replay auditlanmadi, chunki bunday amal yo'q.** Kod tekshirildi: `reclaim_expired_outbox` avtomatik lease qaytarish, owner uchun qayta yuborish tugmasi mavjud emas. Yo'q amalni auditlab bo'lmaydi — bu band replay yuzasi qurilganda ochiladi.

- Branch: `claude/a2-audit-remaining` → PR
- Yangi: `core/test_audit_money_and_enrollment.py` (7 test), `core/test_private_media_audit.py` (6 test). Tegilgan: `bot/services.py`, `cohorts/transition_service.py`, `core/private_media_views.py`
- Migratsiya yo'q
- Test holati: to'liq suite **775/775 OK**
- Nazorat: uchala guruh testi tuzatishdan oldin `SystemAuditEvent.DoesNotExist` bilan yiqildi
- **Gate yo’l-yo’lakay ish berdi:** shu PR’da supply-chain ishi qizil bo’ldi — mening o’zgarishimdan emas,  uchun kecha mavjud bo’lmagan 4 ta CVE e’lon qilingani uchun. Bo’sh reyestr aynan shuning uchun: hech qanday kod o’zgarmasa ham yangi advisory darhol ko’rinadi.  ga ko’tarildi

---

## 2026-08-16 [Claude Code]: A2/1 — worker tirikligi endi to'g'ridan-to'g'ri o'lchanadi

A2 backlog'ida "active worker heartbeat" uzoq vaqtdan beri ochiq turardi. Nima uchun kerakligi tekshirganda aniq bo'ldi.

Control Center Telegram outbox sog'lig'ini **navbat yoshidan** chiqaradi: navbatda 15 daqiqadan oshgan xabar bo'lsa AMBER, bir soatdan oshsa RED. Bu mantiq to'g'ri, ammo ko'r nuqta qoldiradi — **navbat bo'sh bo'lsa o'lik worker ham yashil ko'rinadi**. Worker tunda o'lsa, ertalab birinchi bildirishnoma yuborilib, 15 daqiqa turmaguncha hech kim bilmaydi.

Yangi `aicontrol.WorkerHeartbeat`: jarayon har siklda o'zini belgilaydi, Control Center esa alohida `workers` capability'sida shu yozuvni o'qiydi. Belgi sikl **oxirida** yoziladi — "uyg'onib ishimni qildim" degani "jarayon sifatida mavjudman" dan kuchliroq signal. Navbat bo'sh bo'lganda ham yoziladi, chunki aynan o'sha holat ko'r nuqta edi.

Bostirmalar: 2 daqiqadan keyin tirik emas, 15 daqiqadan keyin o'lik. Outbox sikli 15 soniyada bir yuguradi, ya'ni bir nechta o'tkazib yuborilgan sikl hali xavotir emas. Lokalda bot odatda ishlamaydi, shuning uchun "hech qachon belgi qoldirmagan" holati lokalda AMBER, productionda RED — sozlanmagan holat nosozlik emas.

Eng muhim test ko'r nuqtani **yonma-yon** ko'rsatadi: bir xil holatda outbox probe'i yashil (va bu to'g'ri — navbatda muammo yo'q), worker probe'i esa emas.

- Branch: `claude/a2-worker-heartbeat` → PR
- Yangi: `aicontrol.WorkerHeartbeat`, `core/test_worker_heartbeat.py` (10 test), `workers` capability. Tegilgan: `core/control_center/registry.py`, `core/control_center/snapshot.py`, `bot/outbox.py`
- Migratsiya: `aicontrol/0005_workerheartbeat` — faqat `CreateModel`; lokal bazaga qo'llandi
- Test holati: to'liq suite **762/762 OK**
- Capability registri 10 tadan 11 taga chiqdi
- Qolgan A2 ishi: umumiy feature flag registri, `ReleaseRecord`, cost/quality gate, va `05-launch-ops.md` §3 audit ro'yxatining qolgani (receipt qarori, enrollment transition, outbox replay, media denial, release/rollback) — bugun ulardan ikkitasi (lesson release, grade/review) A3 slice'larida yopilgan edi

---

## 2026-08-16 [Claude Code]: A3/4 — baholangan vazifa XP ham, xabar ham beradi

A3 ning oxirgi bandi. Grading queue'da ikkita nuqson topildi.

**Berilgan XP o'quvchiga yetib bormasdi.** O'qituvchi `awarded_xp` kiritadi, u `AssignmentSubmission` qatoriga yoziladi — va o'sha yerda qoladi. `user.total_xp` ga hech qachon qo'shilmasdi. Bu bugun davomatda topilgan xatoning **aynan o'zi**: XP qatorda bor, o'quvchida yo'q. Mavjud test (`core/tests.py`) faqat maydonning saqlanganini tekshirardi, o'quvchining balansini emas — shuning uchun bo'shliq hech qachon ko'rinmagan. Yaxshi eslatma: to'g'ri narsani tekshirmaydigan test yashil bo'lib turaveradi.

**O'quvchi baholanganini bilmasdi.** Davomatga kelmagan odam xabar oladi, to'lovi tasdiqlangan odam xabar oladi, dars ochilsa xabar boradi — ammo eng kutilgan narsa, vazifa tekshiruvi, jimgina o'tardi.

Yangi `review_assignment_submission()` `courses/submission_service.py` da — hukm, XP va xabar bitta joyda. XP **farq** bo'yicha hisoblanadi (`upsert_attendance_and_xp` bilan bir xil naqsh): qayta baholash ikki marta bermaydi, bahoni pasaytirish balansdan ayiradi, qayta ishlashga qaytarish esa berilgan XP ni qaytarib oladi. Xabar faqat hukm o'zgarganda ketadi — bir xil bahoni qayta saqlash o'quvchining telefonini ikkinchi marta chalmaydi.

Audit ham qo'shildi: `05-launch-ops.md` §3 minimal ro'yxatidagi "grade/review" bandi yopildi.

- Branch: `claude/a3-assignment-review` → PR
- Yangi: `courses/test_assignment_review.py` (10 test). Tegilgan: `courses/submission_service.py`, `core/teacher_views.py`
- Migratsiya yo'q
- Test holati: to'liq suite **752/752 OK**
- Nazorat: testlar tuzatishdan oldin yozildi va 10 tadan 7 tasi yiqildi (`0 != 15`, xabar yo'q, audit yo'q). Qolgan uchtasi o'sha paytda arzimas sababdan o'tgan edi — XP umuman berilmagani va xabar umuman yuborilmagani uchun

**A3 yakuni:** davomat parity, yopish atomikligi, release yuzasi va grading — to'rttasi ham bajarildi. Sessiya boshidagi kirish qoidasi tekshiruvi bilan birga A3 ning acceptance bandlari yopiq.

---

## 2026-08-16 [Claude Code]: A3/3 — darsni ochish uchun owner yuzasi qurildi

Release yuzasini parity uchun tekshirmoqchi edim; ma'lum bo'ldiki **taqqoslashga ikkinchi yuza yo'q — birinchisi ham yo'q edi.**

`CohortLessonRelease` o'qish tomonida to'liq ishlaydi: `courses/views.py` bironta release qatori bo'lsa drip rejimini yoqadi va faqat ochilgan darslarni ko'rsatadi. Yozish tomoni esa faqat `courses/admin.py` da edi, Django admin esa default o'chiq (`ENABLE_LEGACY_ADMIN=False`). Ya'ni A3 sanagan uchta asosiy amaldan biri — "release" — owner uchun **umuman mavjud emas** edi. O'qituvchi panelida dashboard, guruhlar, o'quvchilar, kontent, tekshirish va davomat sahifalari bor; dars ochish yagona yetishmagani edi.

Bu AI kill switch bilan bir xil naqsh: imkoniyat kodda bor, ammo unga tegadigan tugma yo'q.

Yangi `courses/release_service.py` — yagona yo'l. Idempotent (holat o'zgarmasa hech narsa yozilmaydi), audit ledgeriga yozadi va o'quvchilarga bildirishnoma yuboradi. Audit tomoni A2 ning ochiq qarzidan bittasini ham yopadi: `05-launch-ops.md` §3 minimal ro'yxatida "lesson release" bor edi.

Yuzada bitta ogohlantirish bor va u ataylab: drip `release_qs.exists()` bo'yicha yoqiladi, ya'ni **birinchi ochilgan dars qolgan hammasini yopib qo'yadi**. Buni oldindan aytmasa, o'qituvchi bitta darsni ochib butun kursni yopib qo'yishi mumkin edi.

- Branch: `claude/a3-lesson-release-surface` → PR
- Yangi: `courses/release_service.py`, `templates/teacher/release.html`, `courses/test_lesson_release.py` (14 test). Tegilgan: `core/teacher_views.py`, `core/urls.py`, `templates/base_teacher.html` (nav havolasi)
- Migratsiya yo'q — model allaqachon bor edi, faqat unga yo'l yo'q edi
- Test holati: to'liq suite **742/742 OK**
- Testlar shablonni haqiqatan render qiladi (GET 200 + darslar ro'yxati + ogohlantirishning paydo bo'lishi va yo'qolishi), navigatsiya havolasi va o'qituvchi scope'i ham qo'riqlanadi
- **Browser QA:** `/teacher/release/` ochildi, sarlavha va bo'sh holat to'g'ri chiqdi (lokal bazada bu hisobga bog'langan guruh yo'q). To'ldirilgan holat testlar bilan qoplangan; lokal bazaga soxta kurs ma'lumoti qo'shmadim
- Qolgan A3 ishi: grading queue parity

---

## 2026-08-16 [Claude Code]: A3/2 — dars sessiyasini yopish yarim yo'lda qolmaydi

Oldingi slice'da ochiq qoldirilgan band. `close_lesson_session()` bitta amalda butun guruhning davomatini yozadi, sessiyani yopadi va kelmaganlarga bildirishnoma qo'yadi — ammo bularning hech biri tranzaksiyada emas edi.

Test aniq ko'rsatdi: uchinchi o'quvchida uzilish simulyatsiya qilinganda birinchi ikkitasining davomati **yozilib qoldi** (`2 != 0`). Sessiya esa OPEN qolardi, ya'ni o'qituvchi "davomat olindimi?" degan savolga javob topolmasdi — ro'yxatning yarmi bor, sessiya hali ochiq.

Qiziq tomoni: **qolgan beshta testim allaqachon o'tdi.** Sessiya OPEN qolishi va bildirishnoma yuborilmasligi kutilgan xulq edi, chunki ular sikldan keyin turadi; qayta yugurtirish esa upsert idempotent bo'lgani uchun ishlayverardi. Ya'ni nuqson men taxmin qilgandan **torroq** chiqdi — faqat yarim yozilgan davomat.

Endi butun yopish bitta `transaction.atomic()` ichida, bildirishnoma ham shu yerda: yopilish qaytarilsa "darsni qoldirdingiz" xabari ham qolmaydi. Telegram'ga yuborish baribir outbox orqali, ya'ni commitdan keyin.

Qo'shimcha: sessiya satri `select_for_update(of=("self",))` bilan qulflanadi — ikkita bir vaqtdagi `/yopish` ni ketma-ketlashtiradi. `of=("self",)` ataylab: A4 da bu naqsh PostgreSQL'da nullable bog'lanish ustidagi yalang'och `FOR UPDATE` ni rad etishi bilan tanishganmiz.

- Branch: `claude/a3-close-session-atomic` → PR
- Yangi: `bot/test_close_session_atomicity.py` (6 test). Tegilgan: `bot/services.py`
- Migratsiya yo'q
- Test holati: to'liq suite **728/728 OK**; modul fayl bazasida ham alohida yugirtirildi (`AZURELMS_TEST_FILE_DB=1`) va o'tdi
- Nazorat: testlar tuzatishdan oldin yozildi; 6 tadan 1 tasi yiqildi va aynan haqiqiy nuqsonni ko'rsatdi

---

## 2026-08-16 [Claude Code]: A3/1 — davomat web va Telegram'da bir xil natija beradi

R2 ning A3 bandi boshlandi. Outcome: "web/bot/Mini App bir xil state ko'rsatadi", acceptance: "adapter parity contract". Birinchi tekshiruv aynan shu yerda buzilganini ko'rsatdi.

Telegram `/yopish` yo'li canonical `upsert_attendance_and_xp()` ni chaqiradi. O'qituvchining web davomat sahifasi esa `Attendance.objects.create()` bilan **o'zi yozardi**. Natijada bir xil amal qaysi yuzada bajarilganiga qarab boshqacha tugardi:

- web orqali "keldi" belgilangan o'quvchi **XP olmasdi** (`0 != 40`);
- "qisman" ham hech narsa bermasdi (`0 != 12`);
- kunlik faollik **seriyasi yozilmasdi**;
- "keldi" → "kelmadi" ga o'zgartirilsa **XP qaytarib olinmasdi**;
- yozuv `date` siz yaratilib, servisning `(enrollment, lesson, date)` kalitidan chiqib ketardi — bot yozgan qatorning yoniga ikkinchi qator qo'shilishi mumkin edi.

Ya'ni o'qituvchi qaysi qurilmadan foydalanganiga qarab o'quvchi XP olardi yoki olmasdi. Loyiha qoidasi buni aniq man qiladi: bir qoida ikki surface'da kerak bo'lsa, nusxa yozilmaydi.

Tuzatish kichik — web yuzasi canonical servisga ulandi. Bitta nozik joy: mavjud yozuvning sanasi saqlanadi, aks holda upsert kaliti o'zgarib o'sha darsga ikkinchi qator qo'shilardi.

**Yo'l-yo'lakay tekshirilgan va yaxshi holatda topilgan narsalar** (yangi ish talab qilmaydi): `TelegramLessonSession` da `unique_open_telegram_session_per_chat` partial cheklovi bor va `start_lesson_session` `IntegrityError` ni to'g'ri ushlaydi; `upsert_attendance_and_xp` XP farqini hisoblagani uchun qayta yugurtirishga chidamli; kelmaganlar bildirishnomasi barqaror `external_key` bilan idempotent; Telegram xabarlari faqat outbox orqali ketadi, ya'ni tranzaksiya ichida hech qanday tarmoq chaqirig'i yo'q — acceptance'dagi "notification side-effect `on_commit`" shu tarzda qanoatlantirilgan.

- Branch: `claude/a3-attendance-parity` → PR
- Yangi: `core/test_attendance_parity.py` (6 test). Tegilgan: `core/teacher_views.py`
- Migratsiya yo'q
- Test holati: to'liq suite **722/722 OK**
- Nazorat: testlar tuzatishdan oldin yozildi va 6 tadan 5 tasi yiqildi. Oltinchisi ("present → absent XP ni qaytaradi") o'sha paytda arzimas sababdan o'tgan edi — XP umuman berilmagani uchun 0 == 0
- **Ochiq qoldi:** `close_lesson_session()` `transaction.atomic()` bilan o'ralmagan. Sikl o'rtasida uzilsa davomat qisman yozilib, sessiya OPEN qoladi. Upsert idempotent bo'lgani uchun qayta yugurtirish holatni to'g'rilaydi, shuning uchun jiddiyligi past — keyingi slice

---

## 2026-08-16 [Claude Code]: A4/4 — Telegram ulash havolasi muddatli va bir martalik

A4 ning oxirgi bandi: "Telegram credential claim". Profil sahifasidagi `t.me/<bot>?start=<token>` havolasi `Signer().sign(user.id)` ning base64'i edi. Ikkita mustaqil nuqson chiqdi.

**1. Muddat yo'q edi.** `Signer` vaqt qo'shmaydi va har safar **bir xil** token qaytaradi — o'lchab tekshirildi. Ya'ni havola abadiy yaroqli bearer credential. U bir marta sizib chiqsa (skrinshot, forward qilingan xabar, brauzer tarixi, support yozishmasi), topgan odam **o'z** Telegramini o'quvchining hisobiga ulaydi va botda o'sha o'quvchi sifatida ishlaydi — bildirishnomalari, kurs kirishi, topshiriqlari. Yonidagi login oqimi (`TelegramAuthSession`) esa 5 daqiqalik, bir martalik va brauzerga bog'langan; ya'ni ulash yo'li ataylab emas, tasodifan zaifroq qolgan edi.

**2. Havola `user.id >= 10000` da umuman ishlamaydi.** Telegram `start` payloadiga 64 belgi chegara qo'yadi. O'lchov: 4 xonali IDda aynan **64**, 5 xonalida **66**. Koddagi izoh "Signer is compact enough for Telegram's 64-char payload limit" deb turardi — bu faqat dastlabki o'n ming foydalanuvchi uchun rost edi. Lokal bazada eng katta `user.id` = 1, shuning uchun hech qachon ko'rinmagan.

Yechim ikkalasini ham yopadi: `users.TelegramLinkToken` — qisqa tasodifiy token (22 belgi), 30 daqiqalik muddat, bir martalik ishlatish. Profil sahifasini qayta ochish endigina nusxalangan havolani bekor qilmasligi uchun hali yaroqli token qayta beriladi.

`TimestampSigner` ko'rib chiqildi va **rad etildi**: u payloadni 70–78 belgiga cho'zadi, ya'ni ikkinchi muammoni battar qiladi.

Yo'l-yo'lakay topilgan mavjud xato: `bot/services.py` da `logger` umuman aniqlanmagan edi, ya'ni `handle_telegram_auth_token` ning `except` bloki xatoni yozish o'rniga `NameError` bilan yiqilardi. Modul loggeri qo'shildi.

- Branch: `claude/a4-telegram-link-token` → PR
- Yangi: `users/test_telegram_link_claim.py` (8 test), `users.TelegramLinkToken`. Tegilgan: `users/views.py`, `bot/services.py`, `bot/tests.py`
- Migratsiya: `users/0017_telegramlinktoken` — faqat `CreateModel`; lokal bazaga qo'llandi
- **Buzuvchi o'zgarish:** eski imzolangan havolalar endi ishlamaydi. Bu ataylab — ularni qabul qilishda davom etish zaiflikni saqlab qolardi. Foydalanuvchi profil sahifasidan yangi havola oladi
- Test holati: to'liq suite **716/716 OK**
- Nazorat: uzunlik testi tuzatishdan oldin jonli kodda `66 not less than or equal to 64` bilan yiqildi; muddat testi esa model yo'qligidan `ImportError` berdi
- Mavjud `bot.tests` dagi bitta test eski token yasagani uchun yangilandi
- Qolgan (bu slice'da tegilmagan): `users/views.py` da ikkita ishlatilmaydigan import (`Cohort`, `TimestampSigner`) — mening o'zgarishimdan oldin ham o'lik edi

---

## 2026-08-16 [Claude Code]: A4/3 — chek qaysi kursga tushishi taxmin qilinmaydi

Backlog A4: "receipt ayni tanlangan enrollmentga". Web'da bu bajarilgan — forma `course_id` bilan keladi. Telegram'da esa aloqa uzilgan edi: `/yozilish` da tanlangan kurs hech qayerda saqlanmasdi, chek rasmi kelganda nishon **taxmin qilinardi** — "tarifi bor, tasdiqlanmagan cheki yo'q, eng oxirgi qo'shilgan enrollment".

Taxmin ikkita enrollmentli o'quvchida buziladi. Test buni ko'rsatdi: eski kursga qayta to'lamoqchi bo'lgan odam `/yozilish` da eski kursni tanladi, chek esa yangiroq kursga yozildi (`2 != 1`). Ya'ni pul noto'g'ri kursga tushardi.

Ikkinchi topilma: hech narsa tanlamagan o'quvchining cheki ham taxmin bilan joylashtirilardi. Endi u "avval kurs va tarifni tanlang" javobini oladi.

Yechim — niyatni yozib qo'yish: `Enrollment.checkout_started_at`. Uni yagona joy yozadi (`checkout_service.mark_checkout_started()`), web forma ham, bot ham o'sha yerdan o'tadi. Chek kelganda bot eng oxirgi **boshlangan checkout**ni oladi, eng oxirgi **qo'shilgan enrollment**ni emas. Farq shundaki, birinchisi foydalanuvchining ataylab qilgan amali, ikkinchisi tasodifiy tartib.

Yon ta'sir: A4/2 dagi bitta test yiqildi, chunki uning fixture'i `checkout_started_at`siz enrollment yaratardi — xulq ataylab o'zgargani uchun fixture yangilandi.

- Branch: `claude/a4-receipt-target` → PR
- Yangi: `bot/test_receipt_target.py` (3 test). Tegilgan: `cohorts/models.py`, `cohorts/checkout_service.py`, `cohorts/views.py`, `bot/services.py`, `cohorts/test_single_pending_receipt.py`
- Migratsiya: `cohorts/0015_enrollment_checkout_started_at` — nullable maydon, backfill kerak emas; lokal bazaga qo'llandi
- Test holati: to'liq suite **708/708 OK**
- Nazorat: testlar tuzatishdan oldin yozildi va 3 tadan 2 tasi yiqildi
- Yo'l-yo'lakay tekshirildi: kirish huquqi qoidasi allaqachon yagona — `enrollment_active_access_q()` / `with_active_access()` production kodida 48 joyda ishlatiladi, hech qayerda qo'lda `status == "active"` yozilmagan. A4 ning "typed entitlement" bandi shu tomondan yopiq
- Qolgan A4 ishi: Telegram credential claim parity

---

## 2026-08-16 [Claude Code]: A4/2 — bitta enrollmentda bitta tasdiqlanmagan chek

A4 "idempotent receipt" deydi. Mavjud himoya read-then-write edi: web ham, bot ham "pending chek bormi?" deb **o'qib**, keyin **yozardi**, orada hech qanday qulf yo'q. Ikki marta bosilgan tugma yoki ketma-ket yuborilgan ikkita rasm ikkala tekshiruvdan ham o'tib ketardi.

Qulf bilan tuzatish ishlamasdi: SQLite'da `select_for_update()` no-op. Shuning uchun kafolat **bazada** — `is_verified=False` sharti bilan partial unique indeks. Bu bir vaqtning o'zida ikkala adapterni ham yopadi, chunki chek yaratadigan yagona joy bitta canonical servis.

Yo'lda bitta backend farqi chiqdi: cheklovni **nom bo'yicha** ajratib bo'lmaydi. PostgreSQL xato matniga cheklov nomini qo'shadi, SQLite esa yo'q — u faqat `UNIQUE constraint failed: cohorts_paymentreceipt.enrollment_id` deydi. Birinchi urinish nom bo'yicha moslashtirgandi va lokalda xom `IntegrityError` foydalanuvchigacha yetib bordi. Yakuniy yechim: `try/except` aynan `PaymentReceipt.objects.create()` ni o'raydi, butun blokni emas — `PaymentReceipt` da boshqa unique cheklov yo'q, shuning uchun bu aniq.

Tasdiqlangan cheklar cheklanmaydi: har oylik to'lov yangi yozuv, test buni qo'riqlaydi.

- Branch: `claude/a4-single-pending-receipt` → PR
- Yangi: `cohorts/test_single_pending_receipt.py` (6 test). Tegilgan: `cohorts/models.py` (cheklov + `PendingReceiptExists`), `subscriptions/promo_service.py`, `cohorts/views.py`, `bot/services.py`
- Migratsiya: `cohorts/0014_paymentreceipt_unique_pending_receipt_per_enrollment` — faqat `AddConstraint`; lokal bazada mavjud dublikat yo'q edi (0 ta chek), qo'llandi
- Test holati: to'liq suite **705/705 OK**; concurrency testi fayl bazasida ham alohida yugirtirildi (`AZURELMS_TEST_FILE_DB=1`) va o'tdi
- **Nazorat:** migratsiyadagi `AddConstraint` o'chirilganda parallel yuborish testi `2 != 1 : ['created', 'created']` bilan yiqildi — ya'ni cheklovsiz ikkala oqim ham chek yaratadi. Adapter testlari nazoratda ham o'tdi: koddagi tekshiruv oddiy ketma-ket holatni ushlaydi, poygani esa faqat indeks ushlaydi
- Qolgan A4 ishi: typed entitlement, Telegram credential claim parity

---

## 2026-08-16 [Claude Code]: A4/1 — checkout sahifasi owner holatini o'zgartirmaydi

R2 ning birinchi slice'i. Backlog A4 ikkita narsani aniq talab qiladi: "inactive cohortni tasodifiy reactivation qilmaslik" va checkout course binding'ining to'g'riligi. Kodni o'qiganda ikkalasi ham buzilgani ko'rindi, va ikkalasi bitta sababdan — **o'qish yo'li bilan yozuv yo'li ajratilmagan edi**.

**1. Yopilgan qabul o'zidan-o'zi ochilardi.** `ensure_checkout_cohort()` default cohortni `is_active=True` qilib qo'yardi va `start_date`ni bugunga tortardi. Ya'ni owner qabulni yopgandan keyin bitta o'quvchining checkout sahifasini ochishi kursni qayta ochib yuborardi. Test buni ko'rsatdi: sana `2026-12-01` dan `2026-08-16` ga o'zgardi va `CheckoutUnavailable` umuman ko'tarilmadi.

**2. GET yozuv qilardi.** Sahifani ko'rishning o'zi `Enrollment` yaratardi — promo preview AJAX endpointi ham. Har ochilgan sahifa, har qayta yuklash, har crawler bazaga qator qo'shardi. Uch marta yuklash = uchta emas, bitta enrollment (qayta ishlatilardi), ammo bitta ham ortiqcha edi.

Servis endi ikkiga bo'lindi: `find_checkout_enrollment()` — hech narsa yozmaydi, sahifa ko'rsatish uchun; `resolve_checkout_enrollment()` — faqat forma yuborilganda yoki botda kurs+tarif tanlanganda.

Yo'l-yo'lakay bitta mahsulot qarori kerak bo'ldi: qabul yopilganda **mavjud o'quvchi to'lovni davom ettira olishi kerak**. "Qabul yopildi" degani yangi a'zo olinmaydi degani, o'qiyotgan odam obunasini uzaytira olmaydi degani emas. Aks holda tuzatish yangi xato tug'dirardi.

Promo narx ko'rsatishi enrollmentsiz ishlashi uchun `promo_service` ga ixtiyoriy `cohort` parametri qo'shildi: kurs/cohort scope tekshiruvi endi enrollmentdan yoki maqsad cohortdan keladi, `_current_checkout_kind()` esa enrollment yo'q bo'lsa "birinchi xarid" deydi.

- Branch: `claude/a4-checkout-read-write-split` → PR
- Yangi: `cohorts/test_checkout_side_effects.py` (8 test). Tegilgan: `cohorts/checkout_service.py` (qayta yozildi), `cohorts/views.py` (2 view), `subscriptions/promo_service.py`
- Migratsiya yo'q
- Test holati: to'liq suite **699/699 OK** (local, SQLite)
- Nazorat: testlar tuzatishdan **oldin** yozildi va 8 tadan 6 tasi yiqildi — qolgan ikkitasi ataylab teskari tomonni qo'riqlaydi (POST hamon enrollment yaratishi kerak)
- Qolgan A4 ishi: chek yuborishda double-submit himoyasi TOCTOU (`has_pending_receipt` o'qilib, keyin tekshiriladi — qulf ham, DB constraint ham yo'q), typed entitlement, Telegram credential claim parity

---

## 2026-08-15 [Claude Code]: bog'liqlik xavfsizlik qarzi — 93 advisory → 0

CI ning supply-chain gate'i ishga tushgan kuni 19 paketda 93 ta e'lon qilingan zaiflik ko'rsatdi. Eng kattasi Django `6.0.2` — 18 advisory; repo esa public. Qarz reyestrga yozilgandi, endi to'landi.

**20 paket ko'tarildi.** Uchtasi major chegarani kesib o'tdi (cryptography `46 → 50`, pyOpenSSL `25 → 26`, Twisted `25.5 → 26.4`) — ular TLS/Channels/Daphne stekining o'zagi, shuning uchun eng katta xavf shu yerda edi. To'rtinchisi zanjir reaksiyasi bo'ldi: aiohttp `3.13.3 → 3.14.3` kerak edi, ammo aiogram `3.26` `aiohttp<3.14` talab qilardi — aiogram ham `3.30` ga ko'tarildi. Muqobil variant aiohttp'ni `3.13.4` da qoldirish edi, u 24 advisorydan faqat 11 tasini yopardi.

**Django ataylab `6.0.8` da qoldirildi**, `6.1` mavjud bo'lsa ham. Bu xavfsizlik patchi; framework minor migratsiyasi alohida, o'ylangan qaror bo'lishi kerak va uni shu ishga qo'shib yuborish ikkala xavfni aralashtirib yuborardi.

Reyestr bo'shab qolgach gate mantiqi ham kuchaydi: **bo'sh reyestr = har qanday advisory darhol qizil**, chunki uni oqlaydigan yozuv yo'q. Istisno yozish yo'li ochiq qoldi, ammo endi sanasiz istisno kod darajasida rad etiladi — sanasiz istisno gate'ni jimgina bo'shatadi.

`requirements.txt` ni `pip freeze` bilan qayta yozmadim: fayl alfavit bo'yicha emas va aralash qator oxirlariga ega (97 CRLF, 8 LF), freeze esa butun faylni qayta tartiblab diffni o'qib bo'lmas holga keltirardi. O'rniga faqat versiya raqamlari joyida almashtirildi — diff aynan 20 satr.

- Branch: `claude/dependency-security-upgrade` → PR
- Tegilgan: `requirements.txt` (20 pin), `security/dependency-audit-baseline.json` (bo'shatildi), `core/dependency_audit.py` (sanasiz istisno rad etiladi), `core/test_supply_chain_gate.py`
- Test holati: local SQLite **689/689 OK**, `manage.py check` 0 issue, migration drift yo'q, `pip check` toza; PR'da PostgreSQL ishi ham yashil
- Nazorat yugurishi: ko'tarishdan oldingi `pip-audit` hisoboti bo'sh reyestrga qarshi ishlatilganda buyruq 93 advisoryni "YANGI" deb sanab, exit `1` berdi
- Qaytarish yo'li: eski muhit `pip freeze` snapshoti olingan edi; `git revert` + `pip install -r requirements.txt` yetarli

---

## 2026-08-15 [Claude Code]: `main` branch protection — CI endi haqiqiy gate

CI yoqilgani bilan hech narsani to'xtatmasdi: checklar qizil bo'lsa ham `main` ga push o'tib ketaverardi. Owner qarori bilan `main` branch protection ostiga olindi.

Birinchi urinishda `enforce_admins: false` qo'yilgandi — admin bypass qolsin degan ehtiyotkorlik. Sinovda ma'lum bo'ldiki, bu solo repoda gate'ni umuman ma'nosiz qiladi: checklar yugurmagan commit `main` ga o'tdi va GitHub faqat `Bypassed rule violations for refs/heads/main` deb yozib qo'ydi. Yagona push qiluvchi odam bypass qila oladigan gate — gate emas. Owner haqiqiy variantni tanladi.

**Amaldagi holat:** `enforce_admins: true`, `strict: true`, force-push va branch o'chirish yopiq, uchala CI ishi required check. `main` ga to'g'ridan-to'g'ri push endi **hech kimga**, Azurbekka ham, ochiq emas — yagona yo'l PR. Shoshilinch ochish/yopish buyruqlari `rules-for-agents.md` §9 da.

Nozik joy: required check nomlari CI job nomlari bilan bir xil bo'lishi shart. Job nomi o'zgarsa GitHub hech qachon kelmaydigan checkni kuta boshlaydi va har qanday PR abadiy bloklanadi — ogohlantirish `ci.yml` ning boshiga, nomlarning yoniga qo'yildi.

- Branch: `claude/branch-protection-docs` → PR orqali `main` ga (protection'ning birinchi haqiqiy sinovi)
- Tegilgan: `.github/workflows/ci.yml`, `AGENTS.md`, `nuclear-program/rules-for-agents.md` (§9 qayta yozildi), `nuclear-program/launch-plan/05-launch-ops.md`
- Test holati: kod o'zgarmadi; PR'da uchala CI ishi yashil
- Dalil: protection yoqilgunga qadar `git push origin main` o'tdi (`Bypassed rule violations`), `enforce_admins` yoqilgandan keyin rad etildi

---

## 2026-08-15 [Claude Code]: A1a — GitHub Actions CI va u topgan PostgreSQL xatosi

`05-launch-ops.md` §4 sakkizta required check sanab, "hozir A1a shu checksni local runnerda reproduksiya qiladi; `.github/workflows` hali yo'q" deb turardi. Owner qarori bilan GitHub Actions yoqildi va sakkiztasi ham avtomatlashtirildi.

Ish uchga bo'lindi, chunki ular turli sabablarga ko'ra yiqiladi va bitta vazifada tarmoq nosozligi kod xatosini yashirar edi: `checks` (offline — check, production-safe `check --deploy`, migration drift, `collectstatic`, permission/idempotency/parity to'plami, to'liq suite), `integration` (pgvector'li PostgreSQL + Valkey konteynerlari) va `supply-chain` (sir skani + `pip-audit`). Hech biri AI provayderiga chiqmaydi — `GEMINI_API_KEY` bo'sh, `AZURELMS_SKIP_ENV_FILE=1` — ya'ni CI free-tier kvotani yemaydi.

**Eng muhim natija — CI birinchi yugurishdayoq haqiqiy production xatosini topdi.** Enrollment transfer va promotion PostgreSQL'da **butunlay yiqilardi**: `select_for_update()` nullable `plan` FK ustidagi `select_related` bilan birga ishlatilgan, Django LEFT OUTER JOIN yasagan, PostgreSQL esa `FOR UPDATE cannot be applied to the nullable side of an outer join` deb butun so'rovni rad etadi. SQLite'da `select_for_update()` no-op bo'lgani uchun lokal suitening 686 testidan hech biri buni ko'rmagan. Bu aynan A8 dan beri "real DB contention proof pending" deb yozib kelingan bo'shliq edi — endi qulf yo'llari haqiqiy `FOR UPDATE` bilan yugiradi.

Sir skaneri (`core/secret_scan.py`) ataylab yuqori signalli: umumiy `secret=...` uslubidagi qoidalar yuzlab false positive berib gate'ni o'chirishga olib keladi, o'chirilgan gate esa yo'q gate bilan barobar. Faqat formati aniq kalitlar (Telegram, Google, AWS, PEM, parolli DSN) va bitta strukturaviy qoida — kuzatuvda `.env` fayli bo'lmasligi. Repo public bo'lgani uchun tarix ham tekshirildi: `.env` hech qachon commit qilinmagan, `AIza...` shaklidagi kalit topilmadi.

`pip-audit` bugun 19 paketda 93 advisory topadi. Gate'ni darhol qizil qilib qo'yish uni o'chirishga olib keladi, ogohlantirishga aylantirish esa gate emas; shuning uchun holat `security/dependency-audit-baseline.json` reyestriga nomma-nom yozildi va CI faqat **yangi** advisory'ga qizil beradi — qarz ko'rinib turadi va o'sishi mumkin emas.

- Branch: `claude/a1a-github-actions-ci` (`origin/main` dan)
- Yangi: `.github/workflows/ci.yml`, `core/secret_scan.py`, `core/dependency_audit.py`, `core/cache_config.py`, `security/dependency-audit-baseline.json`, `scan_secrets` va `audit_dependencies` buyruqlari, `core/test_supply_chain_gate.py` (28 test), `core/test_cache_config.py` (3), `cohorts/test_transition_locking.py` (3). Tegilgan: `cohorts/transition_service.py`, `core/settings.py`, `core/qa_support.py`, `core/test_backup_restore.py`, `messenger/tests.py`
- Commitlar: `4418098` (CI), `69004d3` (PostgreSQL tuzatishlari)
- Test holati: local SQLite **689/689 OK**; CI `checks` yashil; CI `integration` — PostgreSQL'da **689/689 OK** (`engine=postgresql`, `cache=RedisCache`, `layer=RedisChannelLayer`, pgvector `enabled=True`, Valkey roundtrip ok); CI `supply-chain` yashil. Butun run ~2 daqiqa
- Nazorat yugurishi: `of=("self",)` olib tashlanganda `cohorts/test_transition_locking.py` 3 testdan 2 tasi yiqildi va yaralgan SQL `LEFT OUTER JOIN "subscriptions_plan" ... FOR UPDATE` bilan tugadi — PostgreSQL rad etadigan aynan shu shakl
- Yo'l-yo'lakay tuzatilgan xato: `CONNECTION_POOL_KWARGS` da `ssl_cert_reqs` sxemadan qat'i nazar uzatilar edi; redis-py uni TLS'siz `redis://` Connection'ida `TypeError` bilan rad etadi, ya'ni managed bo'lmagan har qanday Redis/Valkey birinchi cache chaqirig'ida yiqilardi
- Halol chegara: PostgreSQL test bazasida pgvector schema yo'q (u migratsiya emas, alohida DDL buyrug'i), shuning uchun RAG testlari CI'da ham lexical fallback yo'lini tekshiradi — vector retrieval yo'lining o'zi hali avtomatik qoplanmagan
- Davom etilishi kerak: bog'liqliklarni ko'tarish (Django `6.0.2` → `6.0.7`, 18 advisory — eng kattasi); reyestr `review_by: 2026-09-15`, o'sha sanadan keyin gate qizil bo'ladi

---

## 2026-08-15 [Claude Code]: A2 — append-only audit ledgeri

`05-launch-ops.md` §3 uzoq vaqtdan beri `SystemAuditEvent` ni talab qilib turardi; owner mutation yuzalari esa Django'ning `LogEntry` sidan foydalanardi. Farq shunchaki nom emas: `LogEntry` admin uchun mo'ljallangan, **o'chirilishi va tahrirlanishi mumkin**, faqat admin obyektlariga bog'lanadi va unda `source`, `outcome`, `before/after`, `request_id`, IP yoki release SHA kabi operatsion maydonlar yo'q.

Yangi `aicontrol.SystemAuditEvent` — canonical uy backlog A2 belgilagan joyda (`aicontrol` kengaytmasi, yangi parallel subsystem emas). Append-only **model darajasida** majburlanadi: `save()` mavjud yozuvni rad etadi, `delete()` umuman ishlamaydi. Admin ruxsatlari faqat oxirgi to'siq — kod orqali chetlab o'tilsa ham model to'xtatadi.

Yozish yagona nuqtadan — `core/audit.py:record_audit_event()`. U request'dan actor, IP, user-agent va release SHA'ni bir xil oladi va `before/after` snapshotlaridagi maxfiy kalitlarni (`password`, `token`, `api_key`, `secret`...) maskalaydi, ichma-ich dictlarda ham. Funksiya ataylab xatoni yutmaydi va mutation bilan bitta tranzaksiyada chaqiriladi: audit yozilmasa o'zgarish ham qaytarilishi kerak, chunki "amal bajarildi, lekin kim qilgani noma'lum" holati ledgerning maqsadini yo'qqa chiqaradi.

Uchala mavjud owner yuzasi ko'chirildi: AI kill switch, markaziy brend va landing muharriri. `actor_label` ataylab alohida maydon — foydalanuvchi o'chirilsa ham kim qilgani ma'lum qoladi; test buni tekshiradi.

- Branch: `claude/a2-audit-ledger` (`origin/main` dan)
- Yangi: `aicontrol/models.py` da `SystemAuditEvent`, `core/audit.py`, `core/test_audit_ledger.py` (16 test). Tegilgan: `core/views.py` (3 yuza), `aicontrol/admin.py` (read-only ro'yxatga olish), 3 shablon, `core/test_brand_control.py`, `core/test_landing_editor.py`, `core/test_ai_kill_switch.py`
- Migratsiya: `aicontrol/0004_systemauditevent` — faqat `CreateModel`
- Mavjud uchta test `LogEntry` ga da'vo qilardi va ular yiqildi — bu kutilgan, chunki xulq ataylab o'zgardi; ular yangi ledgerga moslandi
- Test holati: `manage.py test` — **655/655 OK**, **12s**; `check` — 0 issue; `makemigrations --check` — No changes; churn yo'q
- **Browser QA:** kill switch orqali haqiqiy yozuv yaratildi va ledgerda to'liq chiqdi — `action=ai.kill_switch.disable`, `actor=admin`, `source=web`, `target=AISettings 1`, `before={enabled: True} → after={enabled: False}`, IP va user-agent. Append-only jonli sinaldi: `save()` va `delete()` ikkalasi ham `ValidationError` bilan rad etildi. Brend sahifasi ham yangi shablon bilan xatosiz ochildi. Lokal holat AI **yoqilgan** ko'rinishda qoldirildi
- Halol chegara: hozircha faqat uchta owner yuzasi ledgerga yozadi. `05-launch-ops.md` §3 dagi minimal ro'yxatning qolgani — receipt qarori, enrollment transition, lesson release, grade/review, broadcast/outbox replay, private-media denial va release/rollback — hali `LogEntry` da yoki umuman auditlanmagan
- A2 ning qolgani: umumiy feature flag registri, worker heartbeat, `ReleaseRecord`, cost/quality release gate

## 2026-08-15 [Claude Code]: A2 — AI kill switch

R1 chiqish mezonlaridan biri "AI budget kill switch va audit ishlaydi" deydi. Tekshirganda ma'lum bo'ldi: `AISettings` da `supply_enforcement_enabled` bor, ammo u **budjetni** o'chiradi — ya'ni teskari ta'sir qiladi, AI ni to'xtatmaydi. Umumiy "hoziroq to'xtat" tugmasi yo'q edi. Uni Django admin orqali qilish ham mumkin emas, chunki admin default o'chiq (`ENABLE_LEGACY_ADMIN=False`). Ya'ni kvota kutilmaganda yonib ketsa, ownerda bosadigan narsa yo'q edi.

Yangi `AISettings.ai_remote_calls_enabled` `reserve_supply()` ichida, **tarmoqdan oldin** tekshiriladi. Ataylab budjetdan mustaqil: `supply_enforcement_enabled` o'chirilgan bo'lsa ham ishlaydi, chunki bu shoshilinch to'xtatish tugmasi, sozlama emas. Rad etish ledgerga `kill_switch` sababi bilan yoziladi, ya'ni keyin nima uchun to'xtaganini ko'rish mumkin.

Owner yuzasi `/backoffice/control/ai-kill-switch/` — brend va landing muharrirlaridagi bir xil pattern: owner-only, majburiy sabab, majburiy tasdiqlash, `LogEntry` audit va o'zgarish bo'lmasa hech narsa yozmaydigan no-op yo'l. Control Center'dan havola qo'yildi va buni test qo'riqlaydi: shoshilinch paytda sahifa mavjud bo'lishining o'zi yetarli emas, u **topilishi** kerak.

Control Center AI probe'i endi switch holatini ko'rsatadi. To'xtatilgan holat **AMBER**, RED emas — `05-launch-ops.md` ta'rifi bo'yicha bu ataylab qilingan boshqariladigan degradatsiya: oltin kurs oqimi (dars, to'lov, davomat, odam bilan yozishuv) ishlashda davom etadi.

- Branch: `claude/a2-kill-switch` (`origin/main` dan)
- Yangi: `core/kill_switch_forms.py`, `templates/backoffice/ai_kill_switch.html`, `core/test_ai_kill_switch.py` (14 test). Tegilgan: `aicontrol/models.py`, `aicontrol/supply.py`, `core/views.py`, `core/urls.py`, `core/control_center/snapshot.py`, `templates/backoffice/control_center.html`
- Migratsiya: `aicontrol/0003` — bitta `AddField`, default `True`, `RemoveField` yo'q
- Testlar: switch yoqiq/o'chiq holatlari, provider **umuman chaqirilmasligi**, ledgerdagi sabab, budjet enforcement o'chiq bo'lsa ham ishlashi, beshala call turi (chat, grounding, SmartForm, bot demo, embedding, reindex) to'xtashi, qayta yoqish, owner-only kirish, sabab/tasdiq majburiyligi, no-op, audit yozuvi, Control Center holati va AMBER stoplight, hamda havola mavjudligi
- Nazorat yugurishi: tekshiruv olib tashlansa 8 ta test yiqiladi
- Test holati: `manage.py test` — **639/639 OK** (625 + 14), **27.5s**; `check` — 0 issue; `makemigrations --check` — No changes; churn yo'q
- **Browser QA (2026-08-15, owner ruxsati bilan):** Azurbek lokal test uchun `admin` superuserini yaratishga ruxsat berdi. Haqiqiy brauzerda uchdan-uchiga tekshirildi: sahifa render bo'ladi, switch o'chiriladi (flash + holat matni o'zgaradi), audit tarixida sabab bilan yozuv paydo bo'ladi, Control Center AI kartasi **AMBER** va `REMOTE_CALLS_ENABLED: False` ko'rsatadi, budjet/circuit esa tegilmagan qoladi — ya'ni switch haqiqatan budjetdan mustaqil. Keyin qayta yoqildi va ikkinchi audit yozuvi ham to'g'ri chiqdi; lokal holat AI **yoqilgan** ko'rinishda qoldirildi. 1280x720 va 375x812 (mobil) — gorizontal overflow `0`, chiqib ketgan element yo'q, console xatosi yo'q va barcha so'rovlar `200`
- Yo'lda topildi: bugungi 5 ta migratsiya lokal `db.sqlite3` ga qo'llanmagan edi (testlar o'z bazasini yaratadi), shu sabab sahifa avval `OperationalError` berdi. `migrate` bajarildi. Repoga tortib olgan har kim ham `migrate` yugurtirishi kerak
- Eslatma: `admin/admin` hisobi **faqat lokal test uchun**. Production bazasiga hech qachon ko'chirilmasin
- A2 ning qolgani: append-only `SystemAuditEvent` (hozir `LogEntry` ishlatilyapti), umumiy feature flag registri, worker heartbeat, `ReleaseRecord`

## 2026-08-15 [Claude Code]: A1a — `.dockerignore`, zaxira/tiklash va suite 6x tezlashdi

Uchta ish. Ikkitasi rejadagi A1a bandlari, uchinchisi Azurbekning kuzatuvidan chiqdi.

**`.dockerignore`.** `Dockerfile` da `COPY . .` turibdi va ignore fayli yo'q edi — build butun ishchi papkani image ichiga ko'chirardi. Asosiy muammo tezlik emas: `.env.local` ham ko'chardi, uning ichida esa **haqiqiy `GEMINI_API_KEY` va `TELEGRAM_BOT_TOKEN`** bor. Ular image qatlamida abadiy qolardi — image'ni kim olsa, kalitlarni ham olardi. Yonida `db.sqlite3`, `media/`, `private-media/`, butun `.git/` tarixi va `venv/`.

**Zaxira/tiklash.** Bu yerda o'zim yaratgan bog'liqlik bor edi: `db.sqlite3` A8 dan keyin WAL rejimida ishlaydi, WAL'da esa so'nggi commitlar hali asosiy faylga ko'chmagan bo'lishi mumkin. Ya'ni oddiy fayl nusxasi eng oxirgi yozuvlarni jimgina yo'qotishi mumkin va buni faqat tiklaganda bilib qolasiz. `backup_db` SQLite'ning `VACUUM INTO` buyrug'ini ishlatadi — u ishlab turgan bazadan izchil nusxa yozadi — va natijani `integrity_check` bilan tekshiradi. `restore_db` esa zaxirani **avval** tekshiradi (buzuq faylni ishlayotgan baza ustiga yozish eng yomon natija) va `--yes` majburiy. Testlardan biri aynan `VACUUM INTO` ni o'sha paytdagi xom fayl nusxasi bilan solishtiradi.

**Suite tezligi.** Azurbek "suite uzayib ketyapti" dedi. Taxmin qilmasdan o'lchadim: `users` app 93 testi default `PBKDF2` bilan **53.3s**, tez hasher bilan **2.1s**. Ya'ni parol hashlash hissa qo'shayotgani yo'q edi — u deyarli butun narx edi; suite yuzlab `create_user` chaqiradi, PBKDF2 esa ataylab sekin (production uchun to'g'ri, test fixture uchun ma'nosiz). To'liq suite: **~245s → 18.5s**, umumiy vaqt ~4 daqiqadan **40 soniyaga**.

Sozlama `settings.py` da emas, **test runner ichida** — production uni hech qachon ko'rmaydi. Ikkita qo'riqchi: testlar haqiqatan tez hasher ishlatayotganini tekshiradi (jimgina qaytarilsa suite sekinlashishi o'rniga test yiqiladi) va `MD5PasswordHasher` `settings.py` da yo'qligini tekshiradi.

- Branch: `claude/a1a-runtime-hygiene` (`origin/main` dan)
- Yangi: `.dockerignore`, `core/backup_service.py`, `core/management/commands/backup_db.py` va `restore_db.py`, `core/test_backup_restore.py` (8 test). Tegilgan: `core/test_runner.py` (tez hasher, `AzureLmsTestRunner` ga qayta nomlandi), `core/test_media_isolation.py` (+2 qo'riqchi), `core/settings.py`, `.gitignore`
- `core` `INSTALLED_APPS` ga qo'shildi — management buyruqlari faqat app ichida topiladi. U allaqachon app kabi ishlaydi (`access.py`, `views.py`, `control_center/`, `upload_validation.py`), modeli yo'q, migration drift ham yo'q
- Test holati: `manage.py test` — **625/625 OK** (skipped=15), **18.5s**; fayl DB bilan zaxira testlari 8/8; `check` — 0 issue; `makemigrations --check` — No changes
- Jonli tekshiruv: haqiqiy bazada `backup_db` — 1.8 MB, 120 jadval, `integrity ok`. `restore_db` real bazaga qarshi yugurtirilmadi (u ustidan yozadi) — faqat testlarda, vaqtinchalik fayllarda
- Halol chegara: zaxira faqat SQLite uchun. PostgreSQL'da `pg_dump`/`pg_restore` kerak bo'ladi va buyruq buni aniq xato bilan aytadi — jim ravishda noto'g'ri ish qilmaydi
- Davom etilishi kerak: A1a da faqat CI qoldi (`.github/workflows` — owner qaroriga qoldirilgan, chunki u GitHub Actions'ni yoqadi)

## 2026-08-15 [Claude Code]: A1a — liveness va readiness endpointlari

`/healthz` va `/readyz` qo'shildi. Ikkalasi ataylab ajratilgan, chunki orkestrator ularga turlicha munosabatda bo'ladi: liveness yiqilsa process o'ldiriladi, readiness yiqilsa faqat trafik yuborilmaydi. Shu sabab `/healthz` DB'ga ham, cache'ga ham tegmaydi — baza yiqilganda processni qayta ishga tushirish vaziyatni yaxshilamaydi, faqat restart siklini boshlaydi. `/readyz` esa `critical` capability'larni tekshiradi va birortasi `red` bo'lsa `503` qaytaradi.

Tekshiruv mantig'i qayta yozilmadi: Control Center'ning capability registry va probe'lari ishlatiladi (`rules-for-agents` §"bir control plane"). Natijada web sahifa, `system_audit` CLI va readiness endpointi bir xil haqiqatni ko'radi — uchta parallel health mantiq paydo bo'lmadi. Readiness faqat `critical` belgili 4 tasini yugurtiradi (`database`, `jobs`, `media_storage`, `security`), chunki endpoint har necha soniyada so'raladi va o'nta probe har safar bir necha DB so'rovi degani.

Ikki mayda, ammo amaliy nuqta. `SECURE_REDIRECT_EXEMPT` qo'shildi — cluster ichidagi probe odatda http bilan keladi va `301` uni ko'r qilardi; sozlama strict blok ichida emas, doim ta'riflanadi, shunda qo'riqchi test har yugurishda ishlaydi. Yiqilgan probe endpointni sindirmaydi: u `red` deb hisoblanadi va readiness baribir javob qaytaradi.

- Branch: `claude/a1a-readiness` (`origin/main` dan)
- Yangi: `core/health_views.py`, `core/test_health_endpoints.py` (9 test). Tegilgan: `core/urls.py`, `core/settings.py`. **Migration yo'q**, churn yo'q
- Testlar: liveness DB'ga tegmasligi (cursor mock bilan tasdiqlangan), readiness faqat critical capability'larni yugurtirishi, critical `red` bo'lganda `503`, yiqilgan probe crash bermasligi, auth talab qilinmasligi, redirect exempt
- Jonli tekshiruv: dev serverda `/healthz` → `alive`, `/readyz` → `ready` + 4 capability holati
- Test holati: `manage.py test` — **615/615 OK** (606 + 9); `check` — 0 issue
- Davom etilishi kerak: A1a ning qolgani — `.dockerignore`, local CI required checks (`.github/workflows` yaratish owner qaroriga qoldirildi, chunki u GitHub Actions'ni yoqadi), reproducible local backup/restore

## 2026-08-15 [Claude Code]: A1a — Telegram outbox atomik claim/lease

A1a ning birinchi bo'lagi. Outbox worker `status=pending` bo'yicha shunchaki tanlardi va hech narsani band qilmasdi. Ikki worker bir vaqtda ishlaganda — `runbot` ichidagi va alohida `telegram_outbox --loop` — ikkalasi ham bir xil qatorlarni olib, foydalanuvchiga **bir xil DM ni ikki marta** yuborardi. `05-launch-ops.md` dagi "atomic claim qurilmaguncha aynan 1 replica" jumlasi aynan shu sababdan edi.

Yechim shartli `UPDATE` ga tayanadi: `status=pending` filtri bilan yangilash faqat bitta workerda mos keladi, ikkinchisiniki `0` qator yangilaydi. `SELECT ... FOR UPDATE SKIP LOCKED` ishlatilmadi — SQLite uni qo'llab-quvvatlamaydi. Har batch o'z `claim_token` ini oladi, shuning uchun worker aynan o'zi olgan qatorlarni qaytarib oladi. Lease muddati (`LEASE_SECONDS=120`) worker o'lib qolgan qatorni navbatga qaytaradi; muvaffaqiyatsiz urinish ham claim'ni bo'shatadi va qator `pending` ga tushadi, `MAX_ATTEMPTS` da esa `failed` bo'ladi.

**Yo'lda ko'r nuqta topildi.** Control Center outbox salomatligini faqat `pending` bo'yicha hisoblardi. Yangi `sending` holati bilan, o'lgan worker qatori lease tugagunicha probe uchun ko'rinmay qolardi — navbat "sog'lom" bo'lib turaverardi. Probe endi `pending + sending` ni birga hisoblaydi va alohida `in_flight` ko'rsatkichini beradi. Ya'ni o'z o'zgarishim monitoringni ko'r qilib qo'ymadi.

**Halol chegara:** kafolat baribir **at-least-once**. Telegram'ga yuborish muvaffaqiyatli bo'lib, DB yangilanishidan oldin process o'lsa, lease tugagach xabar takrorlanadi. Lease bu oynani qisqartiradi, yo'q qilmaydi. Exponential backoff va terminal dead-letter hali yo'q — ikkinchi replica uchun ular ham kerak.

- Branch: `claude/a1a-outbox-lease` (`origin/main` dan)
- Yangi: `bot/test_outbox_lease.py` (8 test), `core/qa_support.py`. Tegilgan: `bot/models.py` (`claimed_at`, `claim_token`, `sending` holati), `bot/outbox.py`, `core/control_center/snapshot.py`
- Migratsiya: `bot/0006` — 2 AddField + status choices; `RemoveField` yo'q
- A8 testidagi `_is_file_backed_sqlite` helperi `core/qa_support.py` ga chiqarildi va ikkala contention moduli endi bittasini ishlatadi (nusxa qolmadi)
- Test holati: `manage.py test` — **606/606 OK** (598 + 8); fayl DB bilan outbox + supply contention — 17/17; `check` — 0 issue
- Nazorat yugurishi: claim eski "band qilmasdan tanlash" xulqiga qaytarilsa 3 ta test yiqiladi, jumladan "ikkinchi worker o'sha qatorlarni ko'rmasligi kerak"
- Davom etilishi kerak: A1a ning qolgani — `.dockerignore`, local CI required checks, `/healthz` readiness contracti, backup/restore

## 2026-08-15 [Claude Code]: A0b/5 — django-csp v4 va A0b yopilishi

A0b ning oxirgi slice'i. Paket `django-csp 4.0` o'rnatilgan edi, sozlamalar esa hali eski `CSP_*` nomlarida turardi. v4 faqat `CONTENT_SECURITY_POLICY` dictini o'qiydi — ya'ni `SECURITY_STRICT=True` bo'lganda ham **hech qanday CSP header chiqmasdi**. Himoya bor deb hisoblanardi, aslida yo'q edi.

Ikkinchi, jiddiyroq topilma `TelegramMiniAppFrameMiddleware` da. U `Content-Security-Policy` ni o'zi yozardi, django-csp v4 esa header allaqachon mavjud bo'lsa butun siyosatni o'tkazib yuboradi (`no_header = HEADER not in response`). Nazorat yugurishi buni raqamda ko'rsatdi — eski middleware bilan Mini App sahifasining butun siyosati shu edi: `{'frame-ancestors': ["'self'", 'https://web.telegram.org', 'https://*.telegram.org']}`. `script-src` yo'q, `object-src` yo'q, `base-uri` yo'q. Hujjatlardagi "chetlab o'tishi mumkin" degan ehtimol amalda shunday edi.

Siyosat endi `core/csp_policy.py` dagi funksiyada quriladi — sozlamalar import vaqtida hisoblanadi va test qilib bo'lmaydi, funksiya esa to'g'ridan-to'g'ri tekshiriladi. Qo'shildi: `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`, `media-src` va Mini App yuklaydigan `https://telegram.org` skript manbasi. Default `frame-ancestors 'self'`, Telegram istisnosi esa faqat Mini App sessiyasida per-response.

**Yo'lda o'zim regressiya kiritdim va mavjud test uni ushladi.** Middleware `X-Frame-Options` ni olib tashlaydi (Telegram WebView uchun shart), demak o'rniga doim biror frame nazorati qolishi kerak. Men header yozishni v4 ning `_csp_replace` mexanizmiga o'tkazganimda, CSP middleware **faqat `SECURITY_STRICT` da ulanishini** hisobga olmadim: local profilda `X-Frame-Options` olib tashlanar, o'rniga hech narsa qo'yilmasdi — Mini App sahifasini istalgan sayt iframe'ga ola bilardi. `bot.tests.MiniAppAuthTests` shu sababdan yiqildi; bu eskirgan da'vo emas, haqiqiy kamchilik edi. Middleware endi ikkala profilni ham qoplaydi.

- Branch: `claude/a0b-csp-v4` (`origin/main` dan)
- Yangi: `core/csp_policy.py`, `core/test_csp.py` (10 test). Tegilgan: `core/settings.py`, `bot/django_middleware.py`. **Migration yo'q**, churn yo'q
- Testlar real javob sarlavhasi darajasida: oddiy sahifada to'liq siyosat va `frame-ancestors 'self'`; Mini App sessiyasida to'liq siyosat **saqlanib**, faqat `frame-ancestors` kengayishi; CSP middleware o'chiq profilda ham frame nazorati qolishi
- Nazorat yugurishi: eski middleware bilan Mini App testi yiqiladi ("to'liq siyosatni yo'qotdi")
- Test holati: `manage.py test` — **598/598 OK** (588 + 10); `check` — 0 issue
- Ochiq qolgan: `script-src` da hali `'unsafe-inline'` bor — shablonlardagi inline skriptlarni nonce'ga ko'chirish alohida ish. Header production profilida real brauzerda hali sinalmagan (local `SECURITY_STRICT=False`)
- **A0b holati:** beshala slice ham bajarildi — teacher scope, upload validatsiya, private media, socket recheck, CSP v4. Yakuniy `EVIDENCE READY` labelini qo'yish owner qarori

## 2026-08-15 [Claude Code]: A0b/4 — ochiq WebSocket sessiya ruxsatni qayta tekshiradi

Ruxsat faqat `connect()` da tekshirilardi: socket bir marta ochilgach, o'quvchining obunasi tugasa ham u xonaga yozishda davom etaverardi — qayta ulanmagunicha holat o'zgarmasdi. Nazorat yugurishi buni eng aniq shaklda ko'rsatdi: tuzatishsiz obunasi tugagan o'quvchining xabari **bazaga saqlanib ketardi**.

Ikkinchi, yashiriroq qatlam: `self.user` — socket ochilgandagi nusxa, undagi `is_active` sessiya davomida yangilanmaydi. Ya'ni bloklangan hisob ham yozishda davom etardi. Bu A0a dagi "inactive staff" tuzatishining WebSocket tomondagi ochiq qolgan qismi edi. Endi `is_authorized()` foydalanuvchi holatini ham DB'dan qayta o'qiydi.

Yechim: har `receive()` boshida ruxsat qayta hisoblanadi; yo'qolgan bo'lsa klientga `access_revoked` yuboriladi va socket `4403` kodi bilan yopiladi. Xona qoidalarining o'zi o'zgarmadi — `user_can_access_room()` allaqachon jonli enrollment holatini tekshirardi, faqat u qayta chaqirilmasdi.

- Branch: `claude/a0b-socket-recheck` (`origin/main` dan)
- Yangi: `messenger/test_socket_access_recheck.py` (5 test — repodagi birinchi WebSocket testlari). Tegilgan: `messenger/consumers.py` (+30/-4). **Migration yo'q**, churn yo'q
- Testlar: faol o'quvchi yozadi; obuna tugasa socket yopiladi; hisob bloklansa ham; ruxsat bekor qilingandan keyin xabar saqlanmaydi; close kodi konstanta
- Nazorat yugurishi: recheck olib tashlansa 5 tadan **3 tasi yiqiladi**
- Test holati: `manage.py test` — **588/588 OK** (583 + 5); `messenger` — 113/113; `check` — 0 issue
- Narxi: har xabarga 2 ta qo'shimcha DB so'rovi. Chat hajmida arzon, ammo yuqori yuklamada keshlash kerak bo'lishi mumkin
- Davom etilishi kerak: A0b/5 — django-csp v4 migratsiyasi (A0b dagi oxirgi band)

## 2026-08-15 [Claude Code]: A0b/3 — private media, ruxsat tekshiradigan stream

A0b ning eng katta va eng xavfli slice'i. Oldingi holat: to'lov cheki, vazifa fayli, chat biriktirmasi va speaking yozuvi `MEDIA_ROOT` ichida yotardi, ya'ni havolani topgan (yoki taxmin qilgan) har kim ularni ocha olardi — lokalda `urls.py` dagi `static()` handleri, kelajakdagi production'da esa web server yoki object storage'ning public prefiksi uzatib yuborardi.

Asosiy qaror: **himoyani faqat view qatlamiga qo'yish yetarli emas**. Fayllar jismonan `PRIVATE_MEDIA_ROOT` ga — `MEDIA_ROOT` dan tashqariga — ko'chirildi, shunda ularga hech qanday static handler yeta olmaydi. `upload_to` yo'llari o'zgarmadi, faqat ildiz boshqa. Owner qarori (2026-08-15) bo'yicha signed URL emas, ruxsat tekshiradigan `FileResponse` stream; S3 qayta ochilsa shu view redirectga kengaytiriladi va chaqiruvchi tomon o'zgarmaydi.

Ruxsat qoidalari: chek — egasi va staff/owner; vazifa fayli — egasi, kurs o'qituvchisi (A0b/1 dagi canonical scope orqali) va owner; chat biriktirmasi — xona ishtirokchilari; speaking yozuvi — egasi, imtihon kursining o'qituvchisi va owner. Rad etish har doim `404`, chunki `403` faylning mavjudligini tasdiqlab qo'yardi.

Yo'lda uchta nozik narsa chiqdi:

1. **Django `FileField(storage=...)` callable'ini model klassi yaratilganda bir marta chaqiradi.** Oddiy `FileSystemStorage(location=...)` yo'lni o'sha paytda keshlab qo'yadi, natijada `override_settings(PRIVATE_MEDIA_ROOT=...)` hech qanday ta'sir qilmasdi va testlar haqiqiy papkaga yozib ketardi — birinchi test aynan shuni ushladi. Storage endi `location` ni har murojaatda sozlamadan o'qiydi.
2. **`Content-Type` fayl baytlaridan aniqlanadi.** Saqlangan `attachment_content_type` ni brauzer yuboradi va u yolg'on bo'lishi mumkin; A0b/2 dagi sniffer shu yerda qayta ishlatildi. Rasm `inline`, qolgani `attachment`; `nosniff` va `no-store` sarlavhalari qo'yildi.
3. **O'zim qo'ygan mina.** Private storage ataylab public URL bermaydi (`url()` `ValueError` ko'taradi — bu Django'ning `base_url=None` storage'lari uchun standart xulqi). Ammo Django admin'ning `ClearableFileInput` widgeti render paytida `value.url` ni o'qiydi, ya'ni chek/vazifa/xabar admin sahifalari `500` berardi. Admin default o'chiq (`ENABLE_LEGACY_ADMIN=False`), lekin yoqilishi mumkin — shuning uchun uchala admin formadan xom fayl maydoni chiqarildi va o'rniga ruxsat tekshiradigan havola qo'yildi.

- Branch: `claude/a0b-private-media` (`origin/main` dan)
- Yangi: `core/private_storage.py`, `core/private_media_views.py`, `core/test_private_media.py` (14 test). Tegilgan: `core/settings.py` (`PRIVATE_MEDIA_ROOT`), `core/test_runner.py` (private ildiz ham izolyatsiya qilinadi), 4 model, 3 `urls.py`, 3 `admin.py`, `courses/views.py`, `courses/exam_section_service.py`, 3 shablon, `.gitignore`
- Migratsiyalar: `cohorts/0013`, `courses/0020` (`+audio_key`), `messenger/0015`. **`RemoveField` yo'q**, storage callable sifatida yozilgani uchun absolut yo'l migratsiyaga qotib qolmadi. Bazada 0 ta chek/vazifa/biriktirma/audio bo'lgani uchun data ko'chirish kerak emas edi
- Speaking yozuvi endi `StudentAnswer.audio_key` (private storage kaliti) bilan ishlaydi; eski `audio_file_url` legacy sifatida qoldi va endi yozilmaydi — uni olib tashlash alohida kichik ish
- Test holati: `manage.py test` — **583/583 OK** (569 + 14); `check` — 0 issue; `makemigrations --check --dry-run` — No changes
- Testlar nimani isbotlaydi: fayl `MEDIA_ROOT` dan tashqarida ekani, anonim va begona o'quvchi hamma resursda `404` olishi, biriktirilmagan staff learner ishini ko'ra olmasligi, egasi va kurs o'qituvchisi ko'ra olishi, `Content-Type` yolg'on sarlavhadan emas baytlardan kelishi, o'chirilgan xabar biriktirmasi berilmasligi va admin formalarida xom fayl maydoni qolmagani
- **Avatar ataylab tegilmadi:** uni boshqa foydalanuvchilar chat va reytingda ko'radi, `05-launch-ops.md` uni alohida owner qarori deb belgilagan
- Churn: 4 fayl aralash line-ending sabab normallashib ketgandi; `difflib` bilan pozitsiya bo'yicha HEAD baytlari qaytarildi. Yakuniy xom diff mantiqiy diffga teng (144/35)
- Davom etilishi kerak: A0b/4 WebSocket access recheck, A0b/5 django-csp v4

## 2026-08-15 [Claude Code]: Test suite endi repo ichidagi `media/` ga yozmaydi

A0b/2 ustida ishlaganda sezildi: har to'liq test yugurishi `media/` ichiga fayl qoldirar ekan. Sabab — `MEDIA_ROOT` default holatda `BASE_DIR / 'media'`, ya'ni haqiqiy ishchi papka; upload qiladigan testlarda `FileField.save()` chaqirilsa fayl o'sha yerga yozilib, test tugagach ham qolib ketardi. Yig'ilib qolgan hajm: **161 fayl**, hammasi `media/receipts/2026/08` ichida.

Yechim bitta joyda — `core/test_runner.py` dagi `MediaIsolatedTestRunner`: test muhiti tayyorlanayotganda `MEDIA_ROOT` vaqtinchalik papkaga ko'chiriladi, yakunda o'chiriladi. Har bir test moduliga alohida mixin/dekorator qo'shish shart emas, kelajakda yoziladigan testlar ham avtomatik himoyalanadi. `override_settings` ataylab ishlatilgan: u `setting_changed` signalini yuboradi va Django shu signalda storage keshlarini tozalaydi — oddiy `settings.MEDIA_ROOT = ...` bilan `FileSystemStorage` eski yo'lni keshda saqlab qolishi mumkin edi.

Fayl yozadigan test modullari (statik tahlil): `cohorts/tests.py`, `bot/tests.py`, `courses/tests.py`, `messenger/tests.py`, `core/test_brand_control.py`. `ai/documents/tests.py` allaqachon o'z `override_settings(MEDIA_ROOT=TEMP_MEDIA)` ini ishlatardi — runner-darajasidagi override uning ustiga muammosiz qo'yiladi.

Tozalash owner tasdig'i bilan bajarildi. Dalil: bazada **0 ta `PaymentReceipt` va 0 ta foydalanuvchi**, ya'ni 161 faylning birortasiga ham DB yozuvi ishora qilmasdi; fayl nomlari uchta test fixture naqshiga tushardi (`r_*.jpg` 66, `receipt_*.png` 51, `tg-receipt-test_*.jpg` 44). Hammasi o'chirildi, bo'sh `media/` katalogi qaytarildi.

- Branch: `claude/test-media-isolation` (`origin/main` dan)
- Yangi: `core/test_runner.py`, `core/test_media_isolation.py` (4 qo'riqchi test). Tegilgan: `core/settings.py` (+4, `TEST_RUNNER`). **Migration yo'q**, churn yo'q
- Qo'riqchi testlar `TEST_RUNNER` o'chirilsa yoki `MEDIA_ROOT` loyiha ichiga qaytsa aniq sabab bilan yiqiladi; to'rtinchisi haqiqatan fayl saqlab, u vaqtinchalik papkaga tushganini tekshiradi
- Test holati: `manage.py test` — **531/531 OK** (baseline 527 + 4). **Asosiy dalil:** to'liq yugurishdan oldin `media/` da 161 fayl, keyin ham 161 — yangi fayl **0**. Fix'dan oldin har yugurish o'nlab fayl qo'shardi
- `manage.py check` — 0 issue
- Eslatma: `claude/a0b-upload-validation` branchidagi `core/test_upload_validation.py` o'z `TempMediaMixin` iga ega. Ikkala branch merge bo'lgach u ortiqcha bo'lib qoladi (zararsiz — nested override), xohlasa soddalashtiriladi. Branchlar ataylab mustaqil qoldirildi
## 2026-08-15 [Claude Code]: A0b/2 — upload gate baytlar bo'yicha (MIME/magic-byte/size)

A0b ning ikkinchi slice'i. Oldingi holat: `core/utils.py` da faqat ikkita tekshiruv bor edi — hajm va **kengaytma**. Ikkalasi ham faqat `CustomUser.avatar` va `PaymentReceipt.receipt_image` maydonlariga biriktirilgan, ustiga model field validatorlari `Model.objects.create()` va `instance.save()` yo'llarida umuman ishga tushmaydi — bizning upload endpointlarimiz aynan shu yo'llarni ishlatadi. Ya'ni amalda hech qanday tur tekshiruvi yo'q edi.

Yangi `core/upload_validation.py` faylning **birinchi 512 baytini** o'qib turini aniqlaydi. Fayl nomi va klient yuboradigan `content_type` ga ishonilmaydi — ular brauzerdan keladi va soxtalashtirilishi mumkin. Kengaytma faqat ikkilamchi izchillik tekshiruvi: haqiqiy PDF `.png` nomi bilan kelsa rad etiladi. Uchta profil: `image` (5MB), `document` (12MB), `audio` (25MB).

Beshta learner upload yo'li ulandi va har birida aniq nuqson yopildi:

| Yo'l | Oldingi holat |
|---|---|
| `messenger.upload_message_attachment` | faqat 12MB; tur tekshiruvi **umuman yo'q** — `.html`, `.svg`, exe bemalol o'tardi |
| `cohorts.checkout_view` chek rasmi | model validatori bor, lekin servis `.create()` qilgani uchun **ishlamasdi** |
| `courses.submission_service.submit_assignment` | hech qanday tekshiruv yo'q |
| `courses.UploadExamAudioView` | faqat `upload.content_type` — klient yuboradigan qiymat, bo'sh bo'lsa tekshiruv butunlay o'tkazib yuborilardi |
| `users.AvatarUpdateView` | model validatori `save()` yo'lida **ishlamasdi** |

Gate canonical joyda turadi: vazifa fayli uchun u `submission_service` da, shuning uchun web view ham, Telegram bot ham bir xil qoidani oladi.

Ikkita nozik qaror. (1) `.txt` yuklashni buzib qo'ymaslik uchun matn turi qo'shildi, ammo xavfsiz shartlar bilan: matnli kengaytma + UTF-8 + `<` bilan boshlanmaslik — shunda `.txt` niqobidagi HTML/SVG o'tmaydi. (2) Audio profili brauzer MediaRecorder chiqaradigan konteynerlar (webm/ogg/wav/mp3/mp4-m4a) bilan cheklandi; ro'yxatdan biror format chiqib qolsa u bitta konfiguratsiya qatori bilan qo'shiladi.

- Branch: `claude/a0b-upload-validation` (`origin/main` dan; A8 va A0b/1 branchlaridan mustaqil)
- Yangi: `core/upload_validation.py`, `core/test_upload_validation.py` (19 test). Tegilgan: `messenger/views.py`, `cohorts/views.py`, `courses/views.py`, `courses/submission_service.py`, `users/views.py`, `cohorts/tests.py`, `ai/documents/tests.py`. **Migration yo'q**
- Testlar: magic-byte tanish, `content_type` bilan aldash urinishi, kengaytma nomuvofiqligi, SVG/HTML rad etilishi, `.txt` niqobidagi HTML, bo'sh va katta fayl, sniff'dan keyin fayl saqlanadigan holatda qolishi, beshta audio konteyneri, hamda endpoint darajasidagi gate testlari (avatar, messenger, vazifa)
- Test holati: `manage.py test` — **546/546 OK** (baseline 527 + 19); `manage.py check` — 0 issue
- **Yo'lda topilgan ikkinchi nuqson:** `ai/documents/tests.py` dagi `test_captionless_generic_file_does_not_dispatch_ai` soxta `b"PK fake docx"` baytlari bilan ishlardi va **noto'g'ri sababdan o'tardi** — u "AI chaqirilmadi" deb tasdiqlardi, aslida fayl umuman qabul qilinmasdi. Endi haqiqiy `PK\x03\x04` baytlari va `assertEqual(status_code, 200)` bor
- **Test gigienasi:** yangi endpoint testlari `TempMediaMixin` orqali vaqtinchalik `MEDIA_ROOT` ishlatadi. Mavjud testlarning bir qismi hali ham repo ichidagi `media/` ga yozadi (bugungi runlardan keyin u yerda 148 fayl) — bu alohida tozalash ishi sifatida ajratildi
- Inventarizatsiya qo'shimchasi: CKEditor upload'i (`/ckeditor5/`) `CKEDITOR_5_FILE_UPLOAD_PERMISSION` defaulti bo'yicha **staff-gated**, ya'ni learner teshigi emas. SIT/blog/landing rasm maydonlari owner-only backoffice formalarida qoladi — bu slice ularga tegmadi
- Line-ending intizomi: `users/views.py`, `cohorts/views.py`, `cohorts/tests.py` va `ai/documents/tests.py` repoda aralash CRLF/LF saqlanadi; tahrir ularni normallashtirib yubormasligi uchun to'rttasi ham HEAD baytlaridan qayta qurildi. Xom diff mantiqiy diffga teng (82/15), churn yo'q
- Davom etilishi kerak: A0b/3 — private media permission-checked stream view (**owner qarori 2026-08-15**: signed URL emas, `FileResponse` bilan stream; S3 ochilsa shu view redirectga kengaytiriladi). Keyin A0b/4 WebSocket access recheck, A0b/5 django-csp v4
## 2026-08-15 [Claude Code]: A0b/1 — teacher scope default-deny va canonical scope

A0b ning birinchi slice'i. Rejada bitta band ("teacher course/cohort default-deny") edi, amalda **bir qoidaning uchta nusxasi** topildi va ikkitasi default-allow tomonga og'gan edi:

1. **Web teacher paneli** (`core/teacher_views.py`): `_teacher_courses()` biriktirilgan kursi yo'q staff uchun `Course.objects.all()` qaytarardi. Ya'ni yangi qo'shilgan har qanday staff butun platformaning kurslari, guruhlari, o'quvchilari, baholash navbati va davomatini ko'rardi. Fayl docstring'i buni ataylab "kichik markaz rejimi" deb izohlagan edi, ammo `05-launch-ops.md` permission matritsasi (*"biriktirilmagan bo'lsa default natija bo'sh"*) va backlog `A0b` uni supersede qiladi.
2. **Telegram bot** (`bot/services.teacher_cohorts_overview`): qoida **teskari** yozilgan edi — `if not is_active_staff(user): filter(course__instructor=user)`. Ya'ni har qanday active staff barcha guruhlarni ko'rardi, faqat staff bo'lmagan instructor cheklanardi. Mavjud test faqat staff-bo'lmagan tarmoqni qoplagani uchun bu ushlanmagan.
3. **Davomat sahifasi** (`users.AttendanceManageView.get_allowed_cohorts`): xulqi to'g'ri edi, lekin uchinchi mustaqil nusxa.

Yechim rules §"Adapter biznes qoidasini egallamaydi" bo'yicha: qoida `core/access.py`ga `teacher_course_queryset()` / `teacher_cohort_queryset()` sifatida chiqarildi (superuser → hammasi; qolgan har kim → faqat `instructor=user`; anonim yoki `is_active=False` → bo'sh), uchala yuza ham faqat shuni iste'mol qiladi. Bot `teacher_grading_queue` ham view modulining private helperini import qilishdan to'xtadi. Teacher panelining 8 view'i, jumladan ID bo'yicha ochiladigan baholash sahifalari ham, shu yagona scope'dan oziqlanadi — shuning uchun bitta funksiya butun panelni yopdi.

- Branch: `claude/a0b-teacher-scope` (`origin/main` dan; `claude/a8-supply-concurrency-proof` dan mustaqil, alohida merge qilinadi)
- Yangi/tegilgan: `core/access.py` (+30, canonical scope), `core/teacher_views.py`, `bot/services.py`, `users/views.py` (har biri adapterga aylandi), `core/tests.py` (+160, `TeacherScopeDefaultDenyTests`). **Migration yo'q**
- Testlar (10 yangi): default-deny, faqat o'z kursi, superuser hammasini ko'radi, nofaol staff bo'sh oladi, 6 ta ro'yxat sahifasi bo'sh render bo'ladi, baholash detail sahifalari `404`, begona o'qituvchi POST bilan ham baholay olmaydi, davomatda cohort yo'q, va **adapter parity** — bot bilan web bir xil scope beradi
- Nazorat yugurishi: eski default-allow xulqi qaytarilganda 7 ta yangi testning hammasi (12 subtest) yiqiladi
- Test holati: `manage.py test` — **537/537 OK** (baseline 527 + 10 yangi); `test core bot` — 140/140; `test users core` — 148/148; `manage.py check` — 0 issue
- Churn: `users/views.py` HEAD'da aralash line-ending bilan saqlanadi (1226 CRLF + 29 LF); tahrir avval 29 qatorni normallashtirib yubordi, fayl HEAD baytlaridan qayta qurildi — yakuniy diff aynan 10/6 qator. `git diff --check` dagi ogohlantirishlar shu aralash fayl uchun pre-existing artefakt
- **Owner e'tiboriga:** endi superuser bo'lmagan staff faqat `Course.instructor` sifatida biriktirilgan kurslarini ko'radi. Merge qilishdan oldin real bazada har kursga instructor biriktirilganini tekshiring, aks holda o'sha teacher uchun panel bo'sh chiqadi. Bot tomonida bo'sh holat matni allaqachon bor ("Sizga biriktirilgan faol guruhlar yo'q")
- Qamrab olinmagan: `bot/middleware.py:30` dagi `Course.objects.filter(instructor=user)` — u rol *aniqlash*, data scoping emas, shuning uchun tegilmadi
- Davom etilishi kerak: A0b ning qolgan 4 slice'i — upload validatsiya (MIME/magic-byte/size), private media permission endpoint, WebSocket access recheck, django-csp v4 migratsiya
## 2026-08-15 [Claude Code]: A8 closeout — SQLite'da supply reservation contention tuzatildi

R0 ning yagona ochiq bandi — "haqiqiy parallel contention proof" — yozildi va u darhol real kamchilikni ochdi. `reserve_supply()` va `reconcile_supply()` singleton qatorlarni `select_for_update()` bilan qulflaydi, ammo SQLite'da `BaseDatabaseFeatures.has_select_for_update = False` va sqlite3 backend uni override qilmaydi — Django `FOR UPDATE` bandini jimgina tushirib qoldiradi (`django/db/models/sql/compiler.py:840`). Ustiga Django SQLite'da `BEGIN DEFERRED` ishlatadi: o'qigan tranzaksiya yozishga ko'tarilganda SQLite deadlock xavfi sabab `busy_timeout`ni **kutmaydi** va darhol `database is locked` qaytaradi. Natija: 8 parallel rezervatsiyadan 7 tasi `SupplyUnavailable` bilan yiqilardi. Bu budjet overshooti emas (fail-closed to'g'ri ishlagan), lekin ikki foydalanuvchi bir vaqtda AI'ga yozsa ikkalasi ham xato olardi.

Yechim `core/settings.py`ning local SQLite blokida: `transaction_mode='IMMEDIATE'` (write lock tranzaksiya boshida olinadi, raqiblar xato o'rniga navbatda kutadi), `timeout=15` va WAL. Bu sozlama faqat A8 ga tegishli emas — `aicontrol/supply.py`dan tashqarida `select_for_update()` ga tayanadigan yana **13 ta chaqiruv joyi** bor (8 faylda: enrollment transition, promo redemption, exam attempt/answer/reading response, davomat, streak, XP va `users/views.py:1222` dagi Telegram auth tokenini bir martalik consume qilish). Oxirgisi A0a da yopilgan replay teshigi bo'lib, uning "parallel so'rov ikkinchi marta ololmaydi" kafolati SQLite'da qulfsiz ishlab kelgan; endi u ham ketma-ketlashtirildi.

Test strategiyasi ataylab ikki qatlamli. Django'ning default SQLite test bazasi — shared-cache in-memory (`file:memorydb_default?mode=memory&cache=shared`), uning qulflash semantikasi real `db.sqlite3` dan farq qiladi va contention regressiyasini yashiradi. Fayl bazasini default qilish esa to'liq suite'ni yana ~50% sekinlashtiradi. Shuning uchun: og'ir contention testlari `AZURELMS_TEST_FILE_DB=1` bilan fayl bazasida ishlaydi (default runda skip), arzon `SQLiteConcurrencyConfigTests` esa har yugurishda konfiguratsiya regressiyasini aniq xabar bilan ushlaydi.

- Branch: `claude/a8-supply-concurrency-proof` (`origin/main` dan)
- Yangi: `aicontrol/test_supply_concurrency.py` (5 contention + 4 config test). Tegilgan: `core/settings.py` (+20), `.gitignore` (+4, WAL yon fayllari va `test_db.sqlite3`), `AGENTS.md`/`README.md`/`project-context.md` (kvota-xavfsiz test buyrug'i va yangi bayroqlar), `02-yol-xarita.md`, `03-mahsulot-backlog.md`. **Migration yo'q**
- Before/after dalil: `transaction_mode='DEFERRED'` bilan fayl bazasida 4 contention + 1 config testi yiqiladi — `SupplyUnavailable <- OperationalError('database is locked')`; `IMMEDIATE` bilan **9/9 OK** (1.9s)
- Test holati: `AZURELMS_TEST_FILE_DB=1 ... manage.py test aicontrol.test_supply_concurrency` — **9/9 OK**; default `AZURELMS_SKIP_ENV_FILE=1 ... manage.py test` — **536 test, OK (skipped=6)**, 425s. Baseline 527/527 (303s) edi: +9 test, +6 skip (5 contention + 1 runtime-WAL, in-memory rejimda kutilgan). Suite vaqti +40% — narxi `IMMEDIATE`/WAL, ataylab qabul qilindi
- `manage.py check` — 0 issue; `makemigrations --check --dry-run` — No changes; `system_audit --fail-on never` (normal env) — **10/10 GREEN**
- Dev server smoke: `/`, `/sit/`, `/users/login/` → **200**, `db.sqlite3` endi doimiy WAL rejimida
- `git diff --check`: `.gitignore`dagi 4 ta ogohlantirish **pre-existing** — bu fayl repoda CRLF bilan saqlanadi, Azurbekning `75dc252` commiti ham aynan shunday 2 ta ogohlantirish bergan. Qolgan barcha fayllar toza; churn yo'q
- Halol qolgan chegaralar: (1) PostgreSQL contention proofi **bajarilmadi** — bu mashinada PG server ham, docker ham yo'q (`psycopg2-binary` faqat klient); (2) proof multi-thread/multi-connection, alohida OS processlari bilan emas — SQLite qulfi fayl darajasida ishlagani uchun semantika yaqin, ammo bir xil emas; (3) `timeout=15` — og'ir yozuv raqobatida so'rov 15 soniyagacha kutishi mumkin; (4) `IMMEDIATE` har write tranzaksiyani erta serializatsiya qiladi (`ATOMIC_REQUESTS=False` bo'lgani uchun blast radius cheklangan); (5) WAL `db.sqlite3`ga birinchi ulanishda yoziladi va `-wal`/`-shm` yon fayllari paydo bo'ladi
- A8 ning queue/execution labelini **o'zgartirmadim** — bu owner qarori. Fakt qatorlari (nima bajarildi, nima qoldi) yangilandi
- Davom etilishi kerak: PostgreSQL contention proofi (owner PG o'rnatsa); keyin `A0b`. Recon paytida A0b uchun 4 ta teshik tasdiqlandi: teacher default-allow (`core/teacher_views.py:38` — biriktirilgan kursi yo'q teacher barcha kurslarni ko'radi), django-csp **4.0** o'rnatilgan bo'lsa-da settings eski `CSP_*` nomlarini ishlatadi (real CSP header chiqmaydi), WebSocket `is_authorized()` faqat `connect()` da, va to'lov cheki/vazifa fayli/messenger attachment `/media/` dan imzosiz uzatiladi

## 2026-08-14 [Codex]: A8 Gemini free-tier supply guard implementatsiyasi

`A8` holati: **`IMPLEMENTED/TESTED — LOCAL REGRESSION GREEN`**. `AISupplyEvent` va `AISupplyState` asosidagi project-wide ledger har remote AI call oldidan kunlik request/token hamda bir daqiqalik request capacity'ni rezerv qiladi, yakunda actual usage/attempt bilan reconciliation qiladi va ledger DB xatosida fail-closed to'xtaydi. Bu per-user 5h/weekly allowance'dan alohida upstream supply gate: staff/superuser ham unga kiradi. Main chat reservation'i memory/RAG'dan oldin olinadi; `AIResponseRun.idempotency_key` duplicate taskni qayta providerga yubormaydi. SmartForm, Telegram guest, chat/grounding, RAG/memory embedding va ikkala reindex yo'li ledgerga ulandi; cache-hit embedding remote request sarflamaydi.

Gemini provider SDK retry'si o'chirildi va logical call `1 primary + max 1 fallback` bilan cheklandi. `429/quota/billing` birinchi urinishdayoq fan-outni to'xtatib cooldown circuit'ini ochadi; circuit network oldidan yana tekshiriladi. Rasmiy model tekshiruvidan keyingi allowlist: stable/free-tier/cost-efficient primary `gemini-3.1-flash-lite` va faqat vaqtinchalik fallback `gemini-2.5-flash-lite`. Google deprecation jadvalida 2.5 Flash-Lite uchun shutdown sanasi e'lon qilinmagan; **2026-10-16** esa fallbackni qayta tekshirish/remove/migrate qilish uchun ichki review deadline. Text caplari: output `640` token, prompt `12,000` belgi, request timeout `8s`, deadline `20s`; embedding caplari: `64` input, har input `8,000` belgi, batch `64,000` belgi, timeout `8s`. `AI_FREE_TIER_MODE=True`; guest demo default-off va API grounding barcha effortlarda hard-off. `AI_CHAT_PROVIDER=digitalocean` explicit `AI_ALLOW_DIGITALOCEAN=True` bo'lmasa provider yaratilishidan oldin rad etiladi, noma'lum provider ham fail-closed. Control Center global supply stoplightini va xavfsiz budget/cooldown ko'rsatkichlarini chiqaradi; policy va event/state adminlari mavjud. Eski live model-list diagnostikasi o'chirildi.

**Live-call shaffoflik tuzatishi:** oldingi rebaseline yozuvidagi “live Gemini request yuborilmadi” jumlasi o'sha docs-only auditga tegishli edi. Keyingi A8 ishida broad testlar noto'g'ri local credentialni ko'rib jami **3 ta tasodifiy real Gemini request** yubordi: provider subagent runida 2 ta, UI agentning 62-test runidagi attachment testida yana 1 ta. Uchalasi ham model `404` bilan tugadi; muvaffaqiyatli generation bo'lmadi. Shundan keyingi targeted runlarning barchasi mock/offline bajarildi.

**2026-08-14 model/quota tekshiruvi:** Google `gemini-3.7-flash`ni 2026-08-13 kuni GA chiqardi, ammo public hujjat exact Free RPM/TPM/RPDni bermaydi. Login qilingan [AI Studio Rate Limit](https://aistudio.google.com/rate-limit?timeRange=last-28-days) oynasidagi `AzureAI` Free-tier snapshotida 3.7 Flash **5 RPM / 250K input TPM / 20 RPD**, joriy 3.1 Flash Lite esa **15 RPM / 250K input TPM / 500 RPD** ko'rsatdi. Shu sabab 3.7 A8 allowlistiga kiritilmadi: uning RPD sig'imi joriy modeldan 25 baravar past, ichki `100/day` va `10/minute` caplari bilan ham mos emas. Snapshot account/project holatiga bog'liq va vaqt o'tishi bilan o'zgarishi mumkin.

**Free-tier grounding closeout:** Google pricing bo'yicha Free Standard API'da Search/Maps grounding mavjud emas. Endi `AI_FREE_TIER_MODE=True` bo'lsa engine explicit/medium/legacy-heavy search intentini specialistga yubormaydi, provider esa direct caller `enable_web_search=True` bersa ham `GoogleSearch()` toolini qurmaydi. Natija bitta plain `gemini-3.1-flash-lite` request, ledgerda `chat`, metadata'da `requested=true`, `blocked_by_free_tier=true`, `enabled=false`; paid/admitted yo'l `AI_FREE_TIER_MODE=False` va `GEMINI_GROUNDING_ENABLED=True` bo'lgandagina saqlanadi.

- Branch: `codex/nuclear-plan-rebaseline`
- Migrationlar: `aicontrol/migrations/0002_ai_supply_budget.py`; `messenger/migrations/0014_ai_response_idempotency.py`; `users/migrations/0015_free_tier_model_default.py`; `users/migrations/0016_alter_notification_options.py`
- Apply/check buyruqlari: `python manage.py migrate`; `python manage.py check`; `python manage.py makemigrations --check --dry-run`
- Offline target buyruqlar: `python manage.py test ai.providers.tests aicontrol.tests messenger.test_embedding_supply`; yakuniy full suite provider kalitlari va env-file loading o'chirilgan holda bajarildi
- Test holati: **527/527 OK**; `manage.py check` — 0 issue; `makemigrations --check --dry-run` — no changes; barcha 4 migration local SQLite'ga apply; `system_audit --json --fail-on never` — **10/10 GREEN**, supply 0/100 daily request, 0/10 minute request, 0/250000 token va circuit closed
- Full-suite closeoutda eski Windows/SQLite notification timestamp flake'i ham tuzatildi: `Notification` ordering'i `-created_at, -id`, streak holati o'zgarganda deterministic bubble timestamp; focused streak suite 15/15 OK
- Final QA qo'shimchalari: client resend idempotency stable `client_message_id` bilan dedupe; explicit retry yangi server key oladi; Telegram guest update key ledgerda dedupe; grounding metadata faqat real groundingni “used” deb belgilaydi; `GEMINI_API_KEY` bo'lmasa ambient `GOOGLE_API_KEY` ishlatilmaydi va SDK/network `0`
- Halol qolgan risklar: SQLite va PostgreSQL'da haqiqiy bir vaqtdagi contention/transaction proof testi hali yo'q; AI Studio tashqi quota snapshoti dynamic/account-specific; SmartForm/guest counterlari va lesson reindex uchun to'liq concurrency lease/claim hali qurilmagan; temporary `gemini-2.5-flash-lite` fallbacki 2026-10-16 ichki review deadline'ida remove/migrate uchun qayta ko'riladi; joriy Gemini adapterida vision mavjud emas
- Davom etilishi kerak: ikki DB backendda parallel reservation/duplicate contention testi; keyin A8 production-concurrency closeout qarori. Bu holat production readiness yoki public rollout `GO` degani emas

## 2026-08-14 [Codex]: Local-first Nuclear Program rebaseline va Gemini free-tier contracti

Azurbekning owner qarori bo'yicha loyiha production qayta ochilguncha **LOCAL/PRE-PROD** rejimida qoladi. DigitalOcean kreditlari bekor qilingan: App Platform, inference, Managed DB/Valkey va Spaces ishlatilmaydi; adapter kodi o'chirilmadi, ammo config bo'yicha dormant/HOLD. Joriy local primary `AI_CHAT_PROVIDER=gemini`; oddiy chat, grounding va embedding ham Gemini kvotasiga tegadi. Shu sabab keyingi birinchi kod slice'i `A8 — Gemini free-tier budget mode`, production esa alohida qayta admission.

Source audit eski “maverick/DO primary, Gemini faqat web search” farazini bekor qildi. Hozir providerda 9 model × 2 urinishgacha fan-out, global daily request/token budget va circuit breaker yo'q; SmartForm, guest bot va embedding calllari to'liq ledgerda emas. DO HOLD ham hozir code-level kill switch emas, bo'sh credential va env config bilan ta'minlangan. Rejaga barcha call-path accounting, atomic reservation, free-model allowlist, `1 primary + max 1 fallback`, `429` cooldown, prompt/output cap, idempotency, staffni supply budgetga kiritish, deterministic degradation va owner admissionisiz DO network call `0` acceptance'i yozildi.

Rebaseline tarixiy driftlarni ham yopdi: SIT S3/S4 va Telegram F0–F9 kodda; landing Bosqich 1 implement/test qilingan, ammo authenticated visual QA kutadi; 14 AI skill mavjud; local Python 3.12.13. Muhim yangi halol chegaralar: current Gemini adapterida vision o'chiq (`image_qa` routing bor, rasm tahlili capability emas); django-csp v4 bilan eski `CSP_*` config real full header bermaydi; guest bot selected-user allowlisti yo'q; local GREEN production GO emas. Oldingi marinebook yozuvlari historical evidence sifatida o'zgartirilmadi — ushbu yozuv ulardagi DO-primary, Gemini-search-only va F10-next-production yo'nalishlarini supersede qiladi.

- Branch: `codex/nuclear-plan-rebaseline`
- Rebaseline commit: `52fd543` — launch-plan `README` + `01–05`, Telegram/Landing/Evening rejalari, `project-context.md`, root `README.md` va `AGENTS.md`
- Runtime kod/migration: o'zgarmadi; live Gemini request yuborilmadi, bepul token sarflanmadi
- Test holati: `python manage.py check` — **0 issues**; `makemigrations --check --dry-run` — **No changes**; AI/provider/control target suite — **39/39 OK**; full suite — **467/467 OK**; streak focused regression — **1/1 OK**
- Audit: `system_audit --json --fail-on never` — localda **10 GREEN / 0 AMBER / 0 RED** (`gemini`, polling mode, SQLite/LocMem/InMemory/local media); bu quota reachability yoki production readiness dalili emas
- Docs QA: barcha changed Markdown relative linklari va code fence'lari **OK**; `git diff --check` **OK**; ikki mustaqil source/plan QA topilmalari kiritildi
- Davom etilishi kerak: avval `A8`; keyin `A0b` (private media, teacher/socket scope, CSP) va `A1a` (local CI/readiness/restore). `A1b` production/cloud va Telegram F10 owner HOLDni ochmaguncha boshlanmaydi

## 2026-07-29 [Claude Code]: SIT AI maslahatchisi (`sit_advisor` skill) — S3

SIT sahifalaridagi "AI bilan maslahatlashish" CTA oddiy Azure AI'ga olib borardi, u esa SIT bazasini umuman bilmasdi — ya'ni tugma AI bera olmaydigan narsani va'da qilardi (`rules-for-agents` §15 buzilishi). Endi AI portaldagi tekshirilgan katalogdan javob beradi. Owner qarorlari: kirish auth-gated (anonim AI kvota/xarajat nazoratisiz bo'lardi), tartibda S3 avval.

Texnik qaror: **RAG embedding emas, deterministik so'rov**. Katalog strukturali (narx, shahar, til, daraja, holat) — `sit/selectors.advisor_catalog_queryset()` orqali aniq o'qiladi, shuning uchun AI narx yoki muddat "taxmin" qila olmaydi. Faqat `is_published` yozuvlar chiqadi. Prompt hajmi chegaralangan (25 universitet / 8 dastur / 12 qo'llanma), katalog o'sganda ham portlamaydi.

Ikkita nozik joy hal qilindi. (1) Kalit so'zlarda **"magistratura" ataylab yo'q** — u core LMS (sertifikat talabgori, S1 segment) auditoriyasining so'zi; qo'shilsa til kursi savollari SIT'ga adashib ketardi, regressiya testi buni qo'riqlaydi. (2) `registry.select_for_request`da medium/heavy web-search effort vaqtga bog'liq savolni **keyword scoring'gacha** web'ga yuborardi — "yangi qabul qachon boshlanadi" kabi SIT savoli tekshirilgan lokal katalog turganda webga chiqib ketardi; endi SIT savoliga istisno bor.

- Branch: `claude/sit-advisor-skill` (`main`dan; avval codex'ning merge qilinmagan S4 commitlari ustida qurilgan edi — egasi S3'ni mustaqil merge qila olishi uchun toza `main`ga ko'chirildi)
- Yangi/tegilgan: `ai/tools/context.py` (`_render_sit_catalog`), `ai/skills/registry.py` (skill + web_search istisnosi), `ai/skills/sit_advisor/SKILL.md`, `sit/selectors.py` (`advisor_catalog_queryset`), `sit/test_ai_advisor.py`
- Test holati: `python manage.py test sit ai messenger` — **158/158 OK** (13 yangi: routing, core-LMS regressiya, tool faqat published, inactive dastur, qo'llanma, qat'iy qoidalar, tartib); `check` — 0 issues; churn yo'q (140 qator sof qo'shimcha). Uchdan-uchiga real bazada tekshirildi: savol → `sit_advisor` → `sit_catalog` tool → real dastur/narx/tayyorlov ma'lumoti.
- **DIQQAT — ma'lumot gigienasi:** hozir public portalda ikkita soxta universitet nashr etilgan holatda turibdi (`TEST: Bosphorus Technology University`, `TEST: Anatolia State University`, manba `example.com`, o'ylab topilgan narxlar). Ular anonim tashrifchiga ko'rinadi va endi AI ham ularni haqiqiy variant sifatida tavsiya qiladi. Bu `02-yol-xarita` R12 riskining amaldagi ko'rinishi. Ma'lumotga tegmadim — owner qarori; tavsiya: `is_published=False` qilish.
- Davom etilishi kerak: S2 (yordam so'rovi lifecycle) hali yo'q — yordam CTA `messenger:tutor`ga universitet konteksitisiz boradi va kuzatilmaydi. Codex parallel ravishda S4 (backoffice workflow) ni qilgan, u alohida `codex/sit-backoffice` branchida.

## 2026-07-29 [Codex]: SIT owner backoffice workflow

Study in Turkey katalogi owner-only `/backoffice/sit/` control surface'iga ulandi: dashboard va 90 kunlik dolzarblik signali, filterlangan universitet/e'lon/qo'llanma ro'yxatlari, universitetning fakultet/dastur/tayyorlov/talab/hujjat/xizmat/media formsetlari, preview hamda reason+confirmation+`LogEntry` audit ishlaydi. `Announcement.show_on_home` public publish'dan ajratildi — endi oddiy nashr avtomatik bosh sahifaga chiqmaydi; migratsiya mavjud published e'lonlarning oldingi ko'rinishini saqlaydi.

- Branch: `codex/sit-backoffice`
- Commitlar: `4cb3487`
- Migratsiya: `sit/0002_announcement_show_on_home.py` — Boolean AddField + mavjud published e'lonlarni `show_on_home=True` backfill; data loss yo'q
- Test holati: `python manage.py test` — **453/453 OK**; SIT + backoffice/template focused suite — **42/42 OK**; `check` — **0 issues**; `makemigrations --check --dry-run` — **No changes**; `collectstatic` — **OK**
- Browser QA: owner sessiyasi, 1280×720 va 390×844, light/dark; dashboard, katalog GET filteri, 7 ichki universitet paneli, e'lon/qo'llanma editorlari, mobile drawer va internal table scroll tekshirildi; page overflow **0**, console error/warning **0**. Screenshotda topilgan row/badge overlap shu commitda tuzatildi.
- Davom etilishi kerak: real universitet ma'lumotini rasmiy manbadan kiritish; S2 canonical `SITInquiry` lifecycle va keyingi AI advisor alohida slice. Claude'ning `claude/sit-nuclear-program` reja branchi bu branchga aralashtirilmadi.

## 2026-07-29 [Claude Code]: SIT launch-plan hujjatlariga yozildi (audit + admission)

Codex `project-context.md`ni (arxitektura wiki) puxta yangilagan edi, lekin SIT `launch-plan/` hujjatlarida umuman yo'q edi: admission gate javoblari, ustuvorlik qarori va A-narvoni bilan ziddiyat yozilmagan. Avval codex ishi mustaqil auditdan o'tkazildi (marinebook da'volariga ishonmay), keyin SIT strategiya/roadmap/backlogga qo'shildi.

Backlogda yangi `S` bo'limi: admission gate 7 javobi, `S1` (bajarildi, `EVIDENCE READY`), `S2` yordam so'rovi lifecycle, `S3` AI advisor, `S4` owner workflow; 3 ochiq owner qarori va 3 risk. Muhim ziddiyat ochiq yozildi: `Ish tartibi`ning "bir vaqtda bitta ADMIT band" qoidasi SIT bilan buziladi — owner buni bilib qabul qilgan, shuning uchun 6-band istisno sifatida qo'shildi. Yana bir topilma: **5k jiddiylik to'lovi bloklangan** — u avtomatik to'lovni talab qiladi, avtomatik to'lov esa `C. CUT`da (Payme/Click); qo'lda receipt bilan mayda to'lov owner yukini kamaytirmay, oshiradi.

- Branch: `claude/sit-nuclear-program` (commit `e2a59c9`)
- Tegilgan: `launch-plan/01-strategiya.md` (SIT ↔ S3 segmenti + pozitsiya chegarasi savoli), `02-yol-xarita.md` (parallel yo'lak qatori + R11/R12 risk), `03-mahsulot-backlog.md` (`S` bo'limi, ish tartibi istisnosi, sessiya tartibi)
- Codex ishi auditi (mustaqil tasdiqlangan): `python manage.py test` — **443/443 OK**; `test sit` — 5/5; `check` — 0 issues; `makemigrations --check` — No changes; live `/sit/` real published data bilan render, console xato 0. Codex marinebook da'volari haqiqatga mos chiqdi.
- Divergensiya qayd etildi: muhokamada bilim bazasi uchun `blog`ni qayta ishlatish kelishilgan edi, implementatsiya alohida `KnowledgeArticle` bilan ketdi (sababi: manba/tekshiruv gate'i). Zarari yo'q, qaror owner'ga qoldi (`S-D1`).
- Davom etilishi kerak: `S2` (yordam so'rovi lifecycle) — SIT'ning keyingi ustuvor slice'i, chunki hozir lead oqimi kuzatilmaydi.

## 2026-07-28 [Codex]: SIT backend va data-driven public portal

`playground/SIT/` prototipi alohida `sit` Django appiga ko'chirildi: universitet, fakultet/dastur, tayyorlov kursi, talab/hujjat/xizmat, media, e'lon va qo'llanma modellari; admin boshqaruvi; katalog filterlari; public home/list/detail sahifalari; responsive light/dark interfeys tayyor. Vaqtga sezgir public ma'lumotlar rasmiy manba va oxirgi tekshirilgan sanasiz nashr qilinmaydi; boshlang'ich migratsiya ataylab tekshirilmagan demo universitetlarni seed qilmaydi.

- Branch: `codex/sit-migration`
- Commitlar: `58bcf50`
- Migratsiya: `sit/0001_initial.py`
- Test holati: `python manage.py test` — **443/443 OK**; SIT + template/brand contractlar — **9/9 OK**; `python manage.py check` — **0 issues**; `makemigrations --check --dry-run` — **No changes**; `collectstatic` va `node --check static/js/sit-theme.js` — **OK**
- Browser QA: 1280×900 va 390×844; katalog qidiruv/filteri, daraja tablari, source link, light/dark theme va internal table scroll tekshirildi; gorizontal sahifa overflow **0**, console xato/warning **0**
- Davom etilishi kerak: real universitet ma'lumotlarini faqat rasmiy manbalardan kiritish; alohida SIT AI retrieval, ariza/payment/help lifecycle va owner uchun maxsus `/backoffice/sit/` workflow keyingi slice

## 2026-07-28 [Codex]: Claude SIT prototipi main'ga birlashtirildi

Claude tayyorlagan `playground/SIT/` statik prototipi to'liq saqlandi va fast-forward orqali `main`ga birlashtirildi. Prototipda bosh sahifa, universitetlar katalogi, universitet tafsiloti, davlat/xususiy turi, light/dark theme va responsive e'lonlar bo'limi bor. Bu hozircha faqat `playground/` referensi; Django production runtime, model yoki real universitet ma'lumotlariga ulanmagan.

- Branch: `claude/sit-portal-prototype` → `main`
- Commitlar: `7c4e909`, `3847e1e`, `18febdf`, `787c109`, `7f97d53`
- Test holati: `python manage.py check` — **0 issues**; `node --check playground/SIT/sit-theme.js` — **OK**; 3 HTML fayl parse va local link tekshiruvi — **OK**; `git diff --check` — **OK**
- Browser QA: bu integratsiya sessiyasida yugurilmadi; production migratsiyadan oldin desktop/mobile light/dark interaktiv tekshiruv kerak
- Davom etilishi kerak: yangilangan `main`dan `codex/sit-migration` branchida prototipni canonical Django model/view/template oqimiga ko'chirish

## 2026-07-27 [Claude Code]: Landing editor Bosqich 1 — LandingPage matn editori

Landing editor rejasining (nuclear-program/landing-editor-plan.md) 1-bosqichi bajarildi: bosh sahifa matnlari endi Jazzmin admin o'rniga backoffice ichida, `/backoffice/landing/` da, sahifa bo'limlariga mos qulay UI orqali tahrirlanadi. Owner qarorlari: faqat superuser, majburiy change_reason, anchor havola (iframe keyin). `LandingPageForm` ~55 matn maydonini 9 bo'limga guruhlaydi (rail/hero/demo/jarayon/daraja/AI/imtihon/sertifikat/footer); `backoffice_landing` view brend paneli pattern'ida (`transaction.atomic` + `LogEntry` audit + no-op). Repeatable ro'yxatlar (statistika, daraja bosqichlari, AI/imtihon kartalari) — Bosqich 2.

- Branch: `claude/backoffice-landing-editor`
- Commitlar: `feat(backoffice): landing editor Bosqich 1` (yuqoridagi HEAD)
- Yangi fayllar: `core/landing_forms.py`, `templates/backoffice/landing_editor.html`, `static/css/landing-control.css`, `core/test_landing_editor.py`; tegilgan: `core/views.py`, `core/urls.py`, `templates/backoffice/base.html`
- Test holati: `python manage.py test core.test_landing_editor frontend` — **12/12 OK** (6 yangi: owner-only access, confirm/reason majburiy, save+audit, no-op, landing'da aks etishi); `check` — 0 issues. Churn minimal (446 vs 443 real).
- Browser QA: anonim `/backoffice/landing/` → login redirect tasdiqlandi (owner gate, crash yo'q). Authenticated visual QA qilinmadi — parol kiritib login qilmayman (xavfsizlik qoidasi); owner o'zi kirsa screenshot bosqichi qilinishi mumkin. Funksional to'g'rilik test client (200 + template + kontent) bilan tasdiqlangan.
- Davom etilishi kerak: Bosqich 2 — repeatable ro'yxatlar menejeri (CRUD + drag-reorder). `main`ga merge qilinmagan.

## 2026-07-27 [Claude Code]: Landing editor rejasi + branch (backoffice'ga ko'chirish)

Landing hozir faqat Jazzmin admin (`/admin/`, `ENABLE_LEGACY_ADMIN`) orqali tahrirlanadi — owner uchun noqulay va prod'da ishonchsiz. Azurbek uni backoffice ichiga chiroyli/qulay shaklda ko'chirishni so'radi. Backoffice pattern auditi qilindi (brand mutation: `transaction.atomic` + o'zgargan maydon + no-op + `LogEntry` audit; `admin-shell.css` dizayn tizimi; nav guruhlari) va 6 bosqichli reja `nuclear-program/landing-editor-plan.md`ga saqlandi. Hali kod yozilmadi — bu bosqich faqat reja/branch.

- Branch: `claude/backoffice-landing-editor` (`origin/main`dan)
- Reja: `nuclear-program/landing-editor-plan.md` (admission gate javoblari, dizayn tamoyillari, 6 bosqich + DoD, ochiq owner qarorlari)
- Test holati: yugurilmadi (kod yo'q)
- Davom etilishi kerak: Bosqich 1 — `/backoffice/landing/` route + `LandingPage` singleton editor (bo'lim-markazli forma). Ochiq qarorlar: change_reason majburiymi, ruxsat darajasi, Jazzmin fallback, live preview — owner tasdig'i kerak.

## 2026-07-27 [Claude Code]: Landing page to'liq admin nazoratiga o'tkazildi

Bosh sahifa (`templates/index.html`) v2 redizayni kontentni deyarli to'liq hardcode qilib, mavjud model/admin qatlamini (LandingPage hero/cta maydonlari, Statistic, hero slides, testimonials, popular_courses) e'tiborsiz qoldirgan edi — `home_view` context'ga uzatsa ham template faqat "Qanday ishlaydi?", brend va footer kontaktni dinamik ko'rsatardi. Azurbek to'liq admin nazoratini so'radi (owner admission; demolar ham tahrirlanadigan bo'lsin). Endi rail, hero, demo dashboard, statistika, daraja yo'li, AI repetitor, imtihon, sertifikat va pastki CTA/footer'ning har bir matni admin paneldan boshqariladi.

`LandingPage`ga ~50 yangi maydon (rail, hero kicker/tugma, demo dashboard, bo'lim sarlavhalari, AI/sertifikat demo matnlari, footer) qo'shildi; 3 yangi child model — `LandingLevelStage`, `LandingAIFeature`, `LandingExamSkill` (admin'da tahrir + tartib); `Statistic` animatsiya uchun `numeric_value`/`suffix`/`decimals`/`is_active` bilan kengaytirildi; footer ustunlari mavjud `LandingNavItem` (`footer_*_links`) ga ulandi. Defaultlar joriy ko'rinadigan matnga teng qilib data migratsiyasida seed qilindi — vizual o'zgarish yo'q.

- Branch: `claude/landing-admin-control` (`origin/main`dan)
- Commitlar: `58c8db6`
- Migratsiyalar: `0019` (3 model + ~50 AddField, hammasi default bilan — data loss yo'q), `0020` (data seed: singleton hero matnini joriy nusxaga moslaydi + child modellarni seed qiladi + fresh install uchun footer nav; reversible)
- Test holati: `python manage.py test frontend` — **6/6 OK** (yangi `LandingAdminControlledContentTests`: hero/section text, repeatable modellar, hidden itemlar, footer nav); `python manage.py check` — 0 issues; `makemigrations --check` — No changes. Browser QA (lokal dev server, owner sessiyasi, 800px, light): hero/stats(2,400+ count-up)/how/path(locked=lock icon)/ai(typing)/exam(4 karta)/cert(namuna)/footer — hammasi modeldan render, console xato 0, vizual baseline bilan bir xil.
- Kontent farqi (kutilgan): footer "Platforma" ustuni endi admin-sozlangan `LandingNavItem`larni ko'rsatadi (Kurslar/Narxlar/Sertifikatlar/Qabul yo'li) — eski hardcoded "AI repetitor" o'rniga.
- Line-ending: tegilgan `.py`/`.html` fayllar LF'ga normallashtirildi (repo indeksi oldindan mixed CRLF/LF edi), shu sabab xom diff kattaroq (2086/1217); mantiqiy o'zgarish `git diff --ignore-cr-at-eol` bilan ancha kichik (masalan `views.py` atigi 11 qator). `.md` fayllar indeksi LF bo'lgani uchun ular churn qilmadi.
- Davom etilishi kerak: `main`ga merge qilinmagan (Azurbek qaroriga qoldi). Demo dashboard sidebar navi (Dashboard/Darslar/...) va PATH jadval sarlavhalari (Bosqich/Daraja/Darslar/...) ataylab statik qoldirildi — strukturaviy chrome, kontent emas. Mixed line-ending repo-wide holati alohida masala.

## 2026-07-24 [Claude Code]: Bo'sh AI chatlar to'planmasin (lazy new chat)

"Yangi suhbat" har bosilganda yangi bo'sh AI xona yaratilib, ro'yxatda to'planib qolardi (ikki marta bossang ikkita keraksiz bo'sh chat). Endi `messenger.access.get_or_create_ai_draft_room` bo'sh (xabarsiz) xona bo'lsa uni qayta ishlatadi — `create_ai_chat` shuni chaqiradi, ko'p bosish ham bitta bo'sh xona bilan cheklanadi. Qo'shimcha: suhbatlar ro'yxati faqat xabarli yoki ayni ochiq turgan xonani ko'rsatadi (`ai.html`da `{% if room.message_count or room.id == active_ai_room_id %}`), bo'sh xona ilk xabardan keyingina ro'yxatda saqlanadi.

- Branch: `claude/messenger-lazy-chat` (`origin/main`dan)
- Test holati: `python manage.py test messenger.test_lazy_ai_chat` — **6/6 OK**; `check` — 0 issues; browser: `get_or_create_ai_draft_room` uch chaqiruvda bir xil xona (id 7,7,7) qaytardi, sidebar 5 bo'sh xona bo'lsa ham ko'rsatmadi. Churn yo'q (byte-patch).
- Davom etilishi kerak: to'liq "xonasiz" oqim (ilk xabargacha DB'da umuman yozuv bo'lmasligi) WebSocket qayta yozishni talab qiladi. Hozircha bitta qayta ishlatiladigan bo'sh xona (ro'yxatda yashirin).

## 2026-07-24 [Claude Code]: Messenger AI chat avatari owl mascot bo'ldi

Messenger'dagi AI chat avatarlari `bi-stars` yulduzcha ikonasi edi. Endi Azure mascot rasmi (`img/ai-assistant-widget.png` — floating widget'dagi owl) ishlatiladi: suhbatlar ro'yxati, chat sarlavhasi, xabar pufakchalari va bo'sh holat. Yagona `components/ai_avatar.html` komponenti; owl transparent character bo'lgani uchun konteyner foni `:has(.ai-avatar-img)` bilan tozalanadi. Jonli xabarlar `messenger-chat.js` orqali quriladi — u ham owl'ni ishlatadi (URL shablondan `data-ai-avatar-url`).

- Branch: `claude/messenger-owl-avatar`
- Test holati: `check` — 0 issues; browser: 4 avatar joyi + jonli typing/javob avatari owl ko'rsatdi, console xato yo'q. Churn yo'q.

## 2026-07-23 [Claude Code]: Haqiqiy o'quv seriyasi (streak) + mascot undash tizimi

Streak butunlay soxta edi — `streak_days` hech qaysi modelda maydon emas, 7 ta joyda `|default:0` bilan doim 0 ko'rsatardi. Azurbek to'liq streak tizimini qurishni so'radi (backlog uni "Defer" qilgan; bu owner qarori bilan admission oldindan berildi). Dizayn qarori: streak DAVOMATDAN emas, o'quvchining o'z tashabbusi bilan qilgan kunlik MALAKALI O'QUV HARAKATIDAN oshadi — davomat o'qituvchi belgilaydi va faqat dars kunlari bo'ladi, shuning uchun kunlik seriya undash mexanizmi uchun yaramaydi.

Ikki qismda qurildi. (1) O'zak: `LearnerStreak` modeli + `users/streak.py` canonical service (`record_activity` yagona yozuv nuqtasi — kun asosida idempotent, freeze bilan bir kunlik bo'shliqni qoplaydi, aks holda reset). Dars tugatish, quiz/vazifa topshirish, imtihon urinishi va present/partial davomat shu servisni chaqiradi; 7 ta soxta display haqiqiy qiymatga ulandi, leaderboard N+1 `select_related('student__streak')` bilan. (2) Undash: mascot xabar banki (holat × kun vaqti), generator + Celery beat (kechqurun 19:00) + management command. Azurbek so'roviga ko'ra bildirishnoma **event-bound va vaqtinchalik**: kunlik bitta bildirishnoma joyida yangilanadi — "dars qil" nudge borgach o'quvchi harakat qilsa `record_activity` (on_commit) o'sha bildirishnomani tabrikка aylantiradi, va holat o'zgarganda `created_at` yangilanib ro'yxat tepasiga chiqadi.

- Branch: `claude/streak-system`
- Commitlar: `f906cb6` (o'zak), `0745664` (undash)
- Test holati: `python manage.py test` — **422/422 OK**; `check` — 0 issues; `makemigrations --check` — No changes; migratsiyalar `0013` (LearnerStreak), `0014` (Notification.CATEGORY_STREAK) xavfsiz. Browser QA (lokal, owner sessiyasi): dashboard/topbar "🔥 5 kun"; at-risk nudge "Seriyangiz kutmoqda", harakatdan keyin joyida "Seriya saqlandi"ga aylandi (COUNT 1 da qoldi), eski xabar yo'q. `core/celery.py` CRLF churn'i baytma-bayt qayta qo'llash bilan bartaraf etildi.
- Davom etilishi kerak: Telegram yetkazish (hozir faqat ilova bildirishnomasi; outbox infra A0b/A1 bilan); freeze token'ni o'quvchi qanday olishi (hozir faqat `grant_freeze` admin/mukofot); "done" tabriki hozir faqat kunlik bildirishnomada — istasa toast/animatsiya qo'shsa bo'ladi. Backlog `03-mahsulot-backlog.md`dagi "Streak/freeze — Defer" bandini Azurbek admission qarori bilan yangilash kerak.

## 2026-07-23 [Claude Code]: A0a stop-ship security — auth token, bot admin va webhook

P0 backlogining A0a bandidagi to'rtta security teshigi yopildi. (1) Telegram deep-link kirish tokeni jiddiy zaif edi: `authenticated` bo'lgach sessiya cheksiz yashardi va endpoint har chaqirilganda qayta login qilardi — tokenni bilgan istalgan kishi, istalgan brauzerdan kira olardi. Endi token bir martalik (`consumed_at`, `select_for_update` qulfi bilan), brauzerga bog'langan (`client_key`) va `authenticated` holat ham TTL'ga bo'ysunadi. (2) Deaktivatsiya qilingan staff hali ham bot admini edi — `is_active` hech qayerda tekshirilmasdi; yagona `is_active_staff()` helperi va middleware `resolve_identity` tuzatildi. (3) Webhook secret uchun taniqli default bor edi — default bo'sh qilindi va view fail-closed, `setwebhook` ham secret'siz o'rnatishni rad etadi. (4) Mos kelmagan secret token endi logga yozilmaydi, taqqoslash `constant_time_compare` bilan.

Yo'lda ikkita qo'shimcha xato topildi va tuzatildi: muddati o'tgan `authenticated` sessiya frontendga yolg'on `authenticated` javob berardi (login bo'lmagan holda) — endi `expired` qaytaradi; va `setwebhook` secret'siz o'rnatsa view fail-closed bo'lgani uchun bot jimgina ishlamay qolardi — endi command oldindan to'xtatadi. `users/tests.py`dagi ikki eski test haqiqiy init oqimiga moslandi, chunki auth xulqi ataylab o'zgardi.

- Branch: `claude/a0a-auth-hardening`
- Commitlar: `e7cd4a6` (auth token), `5bea4a5` (bot/webhook)
- Test holati: `python manage.py test` — **385/385 OK**; `python manage.py check` — **0 issues**; `makemigrations --check` — **No changes**; migratsiya `0012` ikkita default'li AddField + choices, ma'lumot yo'qolmaydi. Focused: 22/22 (auth+bot security). Haqiqiy trailing bo'shliq yo'q (`--check` signali sof CRLF, fayllar repoda oldindan CRLF).
- Davom etilishi kerak: A0a ning qolgan qismi — teacher scope default-deny (hujjatda yozilgan, hali kodda tasdiqlanmagan), private media/upload MIME-magic-byte gate (A0b). Keyingi P0 band — A1 production runtime/CI. Branch `main`ga merge qilinmagan, Azurbek qaroriga qoldi.

## 2026-07-23 [Claude Code]: Sozlamalar bo'limlarga ajratildi, profil joyida tahrirlanadigan bo'ldi

Azurbek sozlamalarni Claude'ning sozlamalar oynasi kabi bo'limlarga ajratishni so'radi. Endi 4 bo'lim, har biri alohida sahifa: Hisob, Maxfiylik, To'lov, Imkoniyatlar. Bo'lim nomlari app sidebar'ining o'zida — sozlamalarda dashboard navigatsiyasi o'rnini shu 4 bo'lim egallaydi (`base_app.html`dagi yangi `app_nav` bloki orqali). Birinchi urinishda men sahifa ichida ikkinchi navigatsiya yasab qo'ygan edim; Azurbek buni ko'rsatgach bitta sidebar modeliga o'tkazildi. Eski `/settings/` va `/settings/ai-memory/` havolalari redirect bilan ishlashda qoldi, chunki ularga profil menyusi, Mini App, messenger va dashboard murojaat qiladi.

Shu sessiyada uchta yondosh ish ham bajarildi. (1) Profil avatari ko'k banner ostida yarim ko'rinmay qolardi: banner `position:relative`, avatar qatori esa `static` edi va CSS chizish tartibida pozitsiyalangan element statikdan yuqori turadi. (2) Profildagi "Tahrirlash" boshqa sahifaga sakrardi va u yerda sidebar ham almashardi; endi forma profil kartasi ichida ochiladi va maydonlar `ProfileFieldsForm` + `components/profile_fields_form.html` orqali Sozlamalar > Hisob bilan bitta manbadan keladi. Eski `UserProfileView.post()` `username` va `email`ni tekshiruvsiz qabul qilardi — UI'dan yetib bo'lmasdi, lekin joyida tahrirlash o'sha yo'lni ochardi, shuning uchun ModelForm bilan almashtirildi va `next` uchun ochiq-redirect himoyasi qo'shildi. (3) AI boshqaruvi sahifasidagi inputlar uslubsiz edi: `field-input` klassi CSS'da umuman aniqlanmagan, ustiga `color-scheme` hech qayerda e'lon qilinmagani uchun brauzerning native elementlari qorong'i temada ham yorug' chizilardi.

- Branch: `claude/settings-sections` (`claude/sidebar-profile-menu` ustiga qo'yilgan — u hali `main`ga merge qilinmagan)
- Commitlar: `12c659f`, `88a7580`, `22484b9`, `0b3bc8e`
- Test holati: `python manage.py test` — **367/367 OK**; `python manage.py check` — **0 issues**; `git diff --numstat` va `-w` bilan bir xil (churn yo'q). Browser QA (lokal dev server, owner sessiyasi): 4 bo'lim 1180x820 va 390x844 da, light va dark — sidebar'da dashboard elementlari yo'q, gorizontal overflow `0`; AI sozlamasini o'zgartirgach POST Imkoniyatlarga qaytdi; profilda saqlash URL'ni o'zgartirmadi va ism darhol yangilandi; AI boshqaruvi inputlari 44px/`--paper-2`/10px radius, `color-scheme` `dark`.
- Davom etilishi kerak: `users/views.py` va `users/urls.py` uchun `git diff --check` "trailing whitespace" beradi — bu repoda oldindan mavjud holat (fayllar CRLF bilan commit qilingan, `core.autocrlf=true`), qo'shilgan qatorlar faylning o'z konvensiyasiga mos. Ikkala branch ham `main`ga merge qilinmagan, Azurbek qaroriga qoldi.

## 2026-07-23 [Claude Code]: Sidebar hisob amallari profil menyusiga ko'chdi

Azurbek sidebar pastidagi scroller'dan tashqaridagi qotgan blokdan norozi bo'ldi va uni profil dropdown'iga yig'ishni taklif qildi. Blok navigatsiya uchun ~260px joy yeb turgan edi; endi profil menyusi atigi 53px va 1280x760 da nav to'liq sig'adi (594px kontent / 594px joy, scroll kerak emas). Hisob amallari (Profil, Sozlamalar, Chiqish) va rol almashtirish (O'qituvchi/Admin paneli, O'quvchi rejimi) menyuga ko'chdi.

Bitta joyda taklifdan chetlashildi: `Yig'ish` menyuga tushmadi, chunki u hisob amali emas — ko'rinish boshqaruvi. U logotip yoniga ko'chdi va mobilda yashiriladi, chunki drawer rejimida yig'iladigan narsa yo'q. Uchala shell endi bitta `templates/components/app_user_menu.html` adapteridan foydalanadi.

- Branch: `claude/sidebar-profile-menu`
- Commitlar: `90743a7`
- Test holati: `python manage.py test` — **346/346 OK** (5 tasi yangi `core.test_app_shell.AppShellUserMenuTests`); `python manage.py check` — **0 issues**. Browser o'lchovlari (lokal dev server, owner sessiyasi): menyu yuqoriga ochiladi va ekran ichida qoladi (548–742px), `aria-expanded` almashadi, Escape va tashqi bosish yopadi, Chiqish POST forma bo'lib qoldi; yig'ilgan holatda popup 210px ga kengayadi va yorliqlar ko'rinadi (`:has()` orqali sidebar clipping'i ochiladi); 390px da yig'ish tugmasi yashirin, popup 215px va ekran ichida; console xato `0`. Uchala shell tekshirildi — o'qituvchi `is-violet`/"Muallif", backoffice `is-dark`/"Administrator", rol nishonlari joyida.
- Davom etilishi kerak: brauzer paneli ochilmagani uchun bu sessiyada vizual skrinshot olinmadi — tekshiruv DOM o'lchovlariga tayanadi. Azurbek ko'z bilan tasdiqlashi foydali. Alohida muhokama ochiq: sozlamalar sahifasini bo'limlarga ajratib alohida sahifalar qilish (hozircha tavsiya — kechiktirish, 4 bo'lim uchun erta).

## 2026-07-22 [Claude Code]: Mobil drawer va messenger layout xatolari

Azurbek telefonda ikkita jiddiy layout xatosini topdi va ikkalasi ham tasdiqlanib tuzatildi. (1) `app-shell.css` mobil rejimda `.app-side`ni `position:fixed` qilardi, lekin `.app-side-inner`da hech qanday `background` yo'q edi — drawer normal oqimdan chiqib shaffof holda kontent ustida suzardi va ikkala matn ustma-ust tushib o'qib bo'lmas edi. Bu dashboard, o'qituvchi va backoffice shell'larining uchalasiga ham tegardi. Endi drawer opaque `--panel` foniga va ortida scrim'ga ega. (2) Messenger 820px dan pastda rail va suhbat ro'yxatini qat'iy ushlab turardi, natijada 390px ekranda chatga atigi 108px qolardi; 680px dan pastda ro'yxat endi drawer, chat esa 336px oladi. Ikkala drawer tashqi bosish va Escape bilan yopiladi.

Yo'lda ikkita regress kiritildi va o'sha sessiyada tuzatildi: CSS kaskad tartibi sabab toggle tugmasi hech qachon ko'rinmasdi, va ko'p qatorli `{# #}` izoh sahifada matn bo'lib render bo'ldi (Django'da `{# #}` faqat bir qatorli). `messenger/tests.py` aralash qator tugashlariga ega bo'lgani uchun qo'shimcha baytma-bayt yozildi — aks holda ~130 qatorlik keraksiz diff chiqardi.

- Branch: `claude/mobile-sidebar-overlay-fix`
- Commitlar: `fa380a5`
- Test holati: `python manage.py test` — **339/339 OK** (3 tasi yangi `MessengerMobileShellTests`); `python manage.py check` — **0 issues**; `makemigrations --check --dry-run` — **No changes**; `git diff --check` — **OK**. Browser QA (lokal dev server, owner sessiyasi), light va dark: `/users/dashboard/`, `/backoffice/`, `/messenger/ai/` — 1280, 768, 390, 320px. Drawer ochiq holatda opaque fon va scrim tasdiqlandi; messenger chat kengligi 390px da 108px → 336px; desktop 1280px o'zgarishsiz (rail 62 / ro'yxat 288 / chat 930); gorizontal overflow `0`, console xato `0`.
- Davom etilishi kerak: alohida topilma — `templates/courses/exam_detail.html` va `exam_result.html` 1-qatorida ko'p qatorli `{# #}` izoh bor, ular sahifada matn bo'lib render bo'ladi va `<!DOCTYPE`dan oldin turgani uchun brauzerni quirks rejimiga tushirishi mumkin. Bu branch scope'idan tashqarida, alohida vazifa sifatida belgilandi.

## 2026-07-22 [Claude Code]: Brend bandining ochiq uchta gap'i yopildi

Oldingi yozuvda qoldirilgan uchta ochiq band yopildi. (1) `templates/bot/miniapp_entry.html`ga favicon include'i qo'shildi va bir martalik yamoq o'rniga yangi kontrakt testi yozildi: `templates/` ichidagi har mustaqil `<head>` canonical `brand_favicon.html`ni deklaratsiya qilishi shart, aks holda test yiqiladi. (2) Brend sahifasining haqiqiy browser QA'si yugurtirildi. (3) Band backlogda A2 ichidagi birinchi mutation surface sifatida yozildi — yangi parallel subsystem emas, va A2ning reason+confirmation+audit+no-op shartlarini qondirishi qayd etildi. Admission label ataylab Azurbekka qoldirildi.

- Branch: `main`
- Commitlar: `ee979aa`
- Test holati: `python manage.py test` — **336/336 OK**; `python manage.py check` — **0 issues**; `makemigrations --check --dry-run` — **No changes**. Browser QA (lokal dev server, owner sessiyasi): `/backoffice/control/brand/` 1280x900 va 390x844, light va dark — gorizontal overflow `0`, console xato `0`, save/confirm/reason elementlari interaktiv, CSRF va `multipart/form-data` joyida, 4 ta file input `accept="image/png,image/jpeg,image/webp"` bilan. Downstream yuza (`/users/dashboard/`) markni `AL`, nomni `AzureLMS` sifatida `SiteSettings`dan o'qidi.
- Davom etilishi kerak: yo'q. Keyingi navbat — `03-mahsulot-backlog.md` bo'yicha A0a stop-ship security pack (Telegram auth token replay, webhook secret default va secret logging, inactive staff denial, teacher scope).

## 2026-07-22 [Claude Code]: Markaziy brend boshqaruvi commit va main'ga merge

Worktree'da commit qilinmagan holda turgan markaziy brend ishi tekshirildi, saqlandi va `main`'ga birlashtirildi. `SiteSettings` endi to'rtta brand assetini (asosiy wordmark, qorong'i fon wordmark, ixcham belgi, favicon) saqlaydi; barcha logo yuzalari bitta canonical `templates/components/brand_logo.html` adapteridan o'qiydi va hardcode qilingan marklar olib tashlandi. Owner-only `/backoffice/control/brand/` har saqlashda sabab + tasdiq talab qiladi va `LogEntry`ga audit yozadi. Implementatsiya oldingi sessiyada yozilgan; bu sessiya uni verifikatsiya qildi, commit qildi va bir xil commitga ishora qilayotgan ortiqcha `codex/control-center-foundation` branchini o'chirdi.

- Branch: `codex/central-brand-control` → `main`
- Commitlar: `dd76c30` (brend), oldin merge qilinmagan `e1529ce` + `39269dc` (Control Center foundation) ham shu merge bilan `main`'ga o'tdi
- Test holati: `python manage.py test` — **335/335 OK**; `python manage.py check` — **0 issues**; `python manage.py makemigrations --check --dry-run` — **No changes**; `git diff --cached --check` — **OK**
- Davom etilishi kerak: `templates/bot/miniapp_entry.html` o'z `<head>`iga ega, lekin `brand_favicon.html` include'i yo'q (kosmetik). Brend sahifasining browser QA'si (1280x900 / 390x844) hali yugurtirilmagan. Bu band backlogda `ADMIT` sifatida yozilmagan — admission statusini Azurbek tasdiqlashi kerak.

## 2026-07-22 [Codex]: Azure Control Center read-only foundation

Platforma Telegram yoki boshqa bitta adapter atrofida kengaymasligi uchun owner-only `/backoffice/control/` yaratildi. DB, cache, Channels, Celery config, Telegram outbox, media, AI provider/effective token policy, RAG, security va release identity bitta canonical capability registry/snapshot servisida GREEN/AMBER/RED sabab bilan tutashdi; shu servis `system_audit` CLI va responsive backoffice UI tomonidan qayta ishlatiladi. Foundation ataylab read-only: keyingi mutationlar append-only audit, confirmation va idempotency contractisiz qo'shilmaydi.

- Branch: `codex/control-center-foundation`
- Commitlar: `e1529ce`
- Test holati: `python manage.py test` — **330/330 OK**; `python manage.py test core aicontrol` — **40/40 OK**; `python manage.py check` — **0 issues**; `makemigrations --check --dry-run` — **No changes**; browser QA 1280x900 va 390x844 — overflow/console xatosi yo'q, mobil menu ishladi
- Davom etilishi kerak: A2 hali `IN PROGRESS` — `SystemAuditEvent`, feature flag/kill switch, worker/beat heartbeat, `ReleaseRecord`, backup/email/memory probes, AI cost/quality gate va allowlist mutationlar

## 2026-07-22 [Codex]: Nuclear Program solo-owner control plane'ga qayta bazalandi

Uch parallel agent auditidan keyin launch reja feature-first yo'ldan poydevor→control→canonical flow→mobile parity→minimal AI outcome tartibiga o'tkazildi. Agent qoidalariga product authority, adapter boundary va feature admission gate qo'shildi; roadmap/backlog/ops/kontent bir xil ID va exit kriteriylarga moslandi. Azure AI premium claim'i structured evidence, quality/latency/cost gate va yetarli sample bo'lmaganda `INSUFFICIENT_DATA → beta` qaroriga bog'landi; bu commit faqat hujjatlarni o'zgartirdi.

- Branch: `codex/nuclear-program-rebaseline`
- Commitlar: `cf147ac`
- Test holati: `.\venv\Scripts\python.exe manage.py check` — **0 issues**; `git diff --check` — **OK**; relative Markdown links va code fences — **OK**
- Davom etilishi kerak: backlog `A0a` Telegram auth/webhook/access security → `A0b` private media/upload/WebSocket → `A1` production runtime/CI

## 2026-07-21 [Codex]: Telegram bot brendingi yangilandi

`@azureLMSbot` uchun AzureLMS vizual tiliga mos yangi profil logosi yaratildi va loyiha ichida qayta ishlatish uchun branding asseti sifatida saqlandi. BotFather orqali profil rasmi hamda foydalanuvchiga ko'rinadigan tavsif yangilandi; ikkala o'zgarish ham BotFather muvaffaqiyat xabari bilan tasdiqlandi.

- Branch: `codex/mini-app-interface-prototype`
- Commitlar: `8346631`
- Test holati: logo preview vizual QA — **OK**; BotFather description update — **Success**; BotFather profile photo update — **Success**
- Davom etilishi kerak: Telegram keshi yangilangach bot profilining boshqa klientlarda ham tarqalishini kuzatish

## 2026-07-21 [Codex]: Telegram Mini App alohida mobil interfeysi

Telegram Mini App endi katta sayt sahifalariga tayangan bitta home emas, umumiy mobil shell ichidagi to'rtta alohida bo'limga ega: Bosh sahifa, Darslar, Azure AI va Profil. Yangi sahifalar real enrollment, AI suhbatlari va foydalanuvchi sozlamalari bilan ishlaydi; mavjud `initData`, lokal preview va iframe session oqimlari saqlandi. 390x844 va 720x900 browser QA'da active navigatsiya, responsive grid, overflow va console holati tekshirildi. Telegram Web eski CSS'ni cache'da ushlab qolgan holat asset URL versiyasi bilan bartaraf etildi va real iframe'da qayta tasdiqlandi.

- Branch: `codex/mini-app-interface-prototype`
- Commitlar: `629a045`, `5d30cb8`
- Test holati: `python manage.py test bot` — **70/70 OK**; `python manage.py test bot.tests.MiniAppAuthTests` — **10/10 OK**; `python manage.py check` — **0 issues**; browser QA — gorizontal overflow va console xatolari yo'q
- Davom etilishi kerak: real Telegram WebView'da production theme/safe-area sinovi va foydalanuvchi fikriga ko'ra vizual iteratsiya

## 2026-07-21 [Codex]: Telegram Web Mini App real iframe sinovi

Ngrok orqali real Telegram Web Mini App oqimi tekshirildi va ikki blok bartaraf etildi: Django `X-Frame-Options: DENY` hamda iframe ichidagi third-party session cookie. Mini App kirish/home endpointlari iframe uchun ochildi; Telegram HMAC orqali tasdiqlangan sessionlargagina platforma bo'ylab `web.telegram.org` frame ruxsati beradigan middleware qo'shildi. Real Telegram sinovida `admin` sessiyasi bilan Mini App home va ichkaridagi Azure AI sahifasi muvaffaqiyatli ochildi.

- Branch: `codex/local-development-session`
- Commitlar: `20e6660`
- Test holati: `python manage.py test bot` — **69/69 OK**; `python manage.py test bot.tests.MiniAppAuthTests` — **9/9 OK**; `python manage.py check` — **0 issues**; real Telegram Web iframe QA — home va Azure AI ochildi
- Davom etilishi kerak: production deployda `SESSION_COOKIE_SAMESITE=None` va `SESSION_COOKIE_SECURE=True` qiymatlarini HTTPS muhitida berish

## 2026-07-21 [Codex]: Telegram Mini App lokal workspace

Telegram Mini App auth-ko'prigi alohida mobil platforma home sahifasi bilan kengaytirildi: kurslar, Azure AI, imtihon, davomat, sertifikat, to'lov, reyting va yordam oqimlariga bitta WebView markazidan o'tiladi. `APP_ENV=local` uchun oddiy Django login talab qiladigan xavfsiz `?preview=1` rejimi qo'shildi; production Telegram `initData` HMAC oqimi o'zgarmadi. Mobil 390×844 va desktop browser QA'da overflow hamda console xatolari kuzatilmadi.

- Branch: `codex/local-development-session`
- Commitlar: `77cfaba`
- Test holati: `python manage.py test bot` — **69/69 OK**; `python manage.py test` — **321/321 OK**; `python manage.py check` — **0 issues**
- Davom etilishi kerak: public HTTPS domen bilan Telegram WebView'da real `initData` sinovi va BotFather Menu Button aktivatsiyasi

---

## 2026-07-21 [Codex]: Telegram branch main'ga tayyorlandi

`antigravity/telegram-bot-prod` dagi 20 ta commit `main` ustiga fast-forward qilish uchun tekshirildi. Integratsiya oldidan buzilgan `python manage.py runbot` entrypoint lazy `get_bot()` / `get_dispatcher()` API'ga moslandi va regression test bilan himoyalandi.

- Branch: `codex/promote-telegram-main`
- Commitlar: `19526a8`
- Test holati: `python manage.py test` — **316/316 OK**; `python manage.py check` — **0 issues**
- Davom etilishi kerak: `origin/main` ga fast-forward push

---

## 2026-07-18 [Antigravity]: Telegram Deep-Link Auth, AI Limit va Guruhsiz Kurslar Yechimi

Telegram orqali login/register qilish (Deep-link & polling custom flow) sahifalarda tugma orqali ishlaydigan qilindi. AI limit reset yoki bonus qo'llanganda har bir ta'sirlangan foydalanuvchiga platforma va Telegram outbox orqali avtomatik bildirishnoma yuboriladigan bo'ldi. Agar kurs yaratilgan bo'lib, unga birorta ham faol guruh (cohort) biriktirilmagan bo'lsa (ya'ni qabul ochilmagan bo'lsa), tizim endi avtomatik vaqtinchalik guruh yaratmaydi, balki to'g'ridan-to'g'ri `CheckoutUnavailable` xatosi bilan ro'yxatdan o'tishni cheklaydi. Jami 315/315 testlar yashil holatga keltirildi.

- Branch: `antigravity/telegram-bot-prod`
- Commitlar: `79c6149`, `49b45e7`
- Test holati: `python manage.py test` — **315/315 OK**
- Davom etilishi kerak: yo'q

---

## 2026-07-13 [Claude]: Telegram bot F9 — vazifa topshirish + quiz botda (o'qish sikli yopildi)

O'quvchi endi botda nafaqat o'qiydi, balki TOPSHIRADI ham. **Refactor (muhim):** quiz baholash va vazifa saqlash mantig'i `courses/views.py` ichida edi (SubmitQuizView/SubmitAssignmentView) — `courses/submission_service.py` ga chiqarildi (`submit_assignment`, `grade_quiz`); view'lar endi shu servisni chaqiradi, bot ham. Bitta manba: XP hisobi (eng yaxshi urinishdan oshgani beriladi), obuna tekshiruvi, qayta-topshirishda pending'ga qaytish — hammasi bir xil. Courses testlari 31/31 refactor'ni himoya qildi. **Vazifa oqimi:** dars → 📝 Vazifa tugmasi → ro'yxat (holat: ⏳ tekshiruvda / ✅ tasdiqlangan / 🔁 qayta ishlash + o'qituvchi izohi) → shart matni → javob: matn YOKI rasm/fayl (caption bilan) → AssignmentSubmission → o'qituvchi navbatiga (/baholash). **Quiz oqimi:** ❓ Quiz → savol-savol inline tugmalar bilan (javob bosilgach tugmalar o'chadi — qayta bosish yo'q), oxirida natija + XP. **Holat:** aiogram FSM (xotira) o'rniga `BotPendingAction` DB-modeli — bot restart/webhook ko'p-jarayonligida yo'qolmaydi; har userda bitta faol holat. **Handler ustuvorligi:** `AwaitingAssignment` custom filter — vazifa kutilayotganda matn AI'ga emas vazifaga, rasm chekka emas vazifaga ketadi; filter False qaytarsa aiogram odatdagi handler'ga o'tadi (AI/chek oqimlari buzilmadi). /bekor bilan chiqish.

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F9)
- Test holati: `python manage.py test` — **311/311 OK** (bot: 58→63, +5 F9; courses 31/31 refactor'ni himoya qildi)
- Davom etilishi kerak: **F10 PROD** (yadro tayyor — real o'quvchilarga berish vaqti): alohida bot token, webhook, telegram_outbox --loop worker, BotFather profil, Mini App menu button

---

## 2026-07-13 [Claude]: Telegram bot F8 — botda O'QISH (2-qism boshi, dars-yetkazish)

2-qism (F8–F13) reja: bot saytga kirolmaydiganlar uchun TO'LIQ alternativ bo'lsin (nafaqat kuzatuv — o'qish ham). F8 yadro: o'quvchi endi darsni botning o'zida ochib o'qiydi. `/darslarim`da har kursda "📖 darslar" tugmasi → `student_course_map` modul→dars ro'yxatini beradi (✅ o'tilgan / ▶️ ochiq / 🔒 qulf — qulf mantig'i AYNAN sayt bilan bitta: `_build_lesson_access_bundle` qayta ishlatildi, drip-release + oldingi-dars-vazifasi-tasdiqlangan qoidalari bilan). Darsni ochish (`student_open_lesson`): video havolasi tugmasi (YouTube unlisted) + kontent (CKEditor HTML → `html_to_text` bilan matnga, abzats/ro'yxat saqlanadi, 4000-bo'lak) + "✅ dars o'tildi" — MUHIM: ochish = `_mark_lesson_progress_completed` (sayt LessonDetailView bilan bir xil semantика, LessonProgress+keyingi dars ochiladi). Deep-link: `t.me/bot?start=dars_12` → darsni to'g'ridan-to'g'ri ochadi (`parse_start_payload`); F1 davomat-ogohlantirish DM'iga "📖 Darsni botda ochish" tugmasi qo'shildi — endi kelmagan o'quvchi bir bosishda darsni oladi. Kontent HTML-escape qilinadi (parse_mode xatosidan himoya). Vazifa/quiz mavjudligi ko'rsatiladi (topshirish F9).

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F8)
- Test holati: `python manage.py test` — **306/306 OK** (bot: 53→58, +5 F8)
- Davom etilishi kerak: F9 vazifa topshirish (matn/foto/fayl → AssignmentSubmission) + quiz inline tugmalar; keyin F10 PROD deploy (yadro tayyor bo'lgach real o'quvchilarga)

---

## 2026-07-13 [Claude]: Telegram bot F7 — AI nazorat botdan (aicontrol to'liq)

Azurbek so'rovi: AI nazorat qismlari botdan boshqarilsin. Backoffice `/backoffice/ai-control/` imkonlari endi botda: **`/ai_sozlama`** — global holat (enforcement, xodim-ozodlik, default limitlar, model), tarif siyosatlari, so'nggi 5 amal (audit) + bitta bosishda "Limitlarni yoqish/o'chirish" tugmasi (bosh rubilnik). **`/ai_limit <5h> <hafta>`** — global default limitlarni o'zgartirish (validatsiya: musbat, hafta ≥ 5h; updated_by yoziladi). **`/ai_reset`** va **`/ai_bonus <miqdor>`** — uch bosqichli oqim: scope (Hammaga/kohort/tarif) → oyna (5h/haftalik/ikkalasi) → qamrov soni bilan tasdiqlash → mavjud `apply_reset_event` servisi (audit `AIUsageResetEvent`, reason="Telegram bot orqali"); callback-zanjir parametrlari 64-bayt limitga sig'adi, draft-model kerak emas. **`/qidiruv` kartasi boyidi**: AI holati qatori (5h/haftalik foiz yoki blok/limitsiz) + "🚫 AI'ni bloklash / ✅ ochish" tugmasi (`AIUserAllowance.is_blocked`). **`/ai_tarif`** (Azurbek so'roviga qo'shimcha): tarif siyosatlari ro'yxati ID'lar bilan; `/ai_tarif ID 50000 500000` — o'rnatish/yangilash (update_or_create, is_active=True), `/ai_tarif ID off` — o'chirish (is_active=False → global defaultga qaytadi, resolve_limits shunga qaraydi). Hech qanday yangi biznes-mantiq yo'q — hammasi aicontrol servislarining ustida.

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F7)
- Test holati: bot **53/53** (+6 F7: enforcement toggle+guard, limit validatsiya, reset audit bilan, bonus, user-blok/karta, tarif siyosati CRUD); to'liq suite **300/300 OK**; aicontrol 20/20
- Davom etilishi kerak: per-user shaxsiy limit override botdan; prod deploy to'plami

---

## 2026-07-13 [Claude]: Telegram bot F6 — admin paneli kengaytmasi (qidiruv, broadcast, AI stat)

Azurbek so'rovi: platformadagi admin imkonlarini botga kengroq ko'chirish. **`/qidiruv <so'z>`** — user qidiruv (ism/username/email/telefon/telegram, min 3 belgi, top-5): karta (rol, kontaktlar, XP, obunalar+muddatlar) + 🔒 Bloklash/🔓 Faollashtirish tugmasi (himoya: o'zini va staff'ni bloklab bo'lmaydi). **`/broadcast <matn>`** — ommaviy e'lon: matn `BotBroadcastDraft`ga yoziladi (callback 64-bayt limiti uchun; restart'ga chidamli), nishon tugmalari (Hammaga soni bilan / faol kohortlar) → ikkinchi bosqich tasdiqlash → `NotificationBroadcast` yozuvi + har userga Notification. MUHIM nuance: saytdagi `send_broadcast` bulk_create ishlatadi — signal otmaydi, TG'ga tushmaydi; bot versiyasi ATAYIN bitta-bitta create qiladi → post_save signali → outbox → DM (worker 25/15s rate-limit bilan tarqatadi). **`/ai_stat`** — bugun/7 kun token+javob soni, xatolar, top-5 token-user (AIResponseRun aggregate). Buyruqlar menyusi scope'landi: admin buyruqlari faqat admin chatlarida ko'rinadi (BotCommandScopeChat, startup'da staff+telegram_id ro'yxatidan).

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F6)
- Test holati: `python manage.py test` — **295/295 OK** (bot: 42→47, +5 F6)
- Davom etilishi kerak: backoffice'dagi og'ir tahrir ekranlari (kurs/dars/imtihon formalari) — Mini App orqali prod'da; AI reset/bonus (aicontrol) botdan berish; broadcast'da title/url berish opsiyasi

---

## 2026-07-13 [Claude]: Telegram bot F5 — Mini App auth-ko'prigi (initData → avto-login)

Bot qayta-arxitekturasining so'nggi bosqichi: sayt sahifalarini bot ichida parolsiz ochish poydevori. `bot/miniapp.py` — Telegram WebApp `initData` HMAC-SHA256 validatsiyasi (rasmiy spets bo'yicha: kalit = HMAC("WebAppData", bot_token), 24h muddat, sof funksiya — tarmoqsiz testlanadi) + `safe_next_path` open-redirect himoyasi. `/bot/miniapp/` kirish sahifasi (telegram-web-app.js → initData'ni POST qiladi) va `/bot/miniapp/auth/` (validatsiya → telegram_id bo'yicha user → Django session login; csrf_exempt xavfsiz — autentifikatsiya initData imzosining o'zi). Student menyusida "🌐 Saytni ochish (Mini App)" web_app tugmasi — FAQAT public domenda (Telegram web_app ham localhost'ni rad etadi, F2'dagi URL-tugma saboqlari); Telegram'dan tashqarida ochilsa oddiy login'ga yo'naltiradi. To'liq webview oqimi prod HTTPS chiqqanda sinaladi — validatsiya/login qatlami esa 5 test bilan qoplangan (roundtrip, tampered/expired/wrong-token, unlinked 404, session ochilishi, next-sanitizatsiya).

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F5)
- Test holati: `python manage.py test` — **290/290 OK** (bot: 37→42, +5 F5)
- Davom etilishi kerak: prod deploy'da BotFather orqali Menu Button (Web App) sozlash; og'ir sahifalarga (dars tahriri, imtihon, checkout) miniapp_button'lar mobil-moslashuv tuzatishlaridan keyin; admin broadcast

---

## 2026-07-12 [Claude]: Telegram bot F4 — o'qituvchi/admin buyruqlari + notification outbox

Bot endi platformaning push-kanali va admin-pulti. **Outbox:** `users.Notification` yaratilganda signal `TelegramOutbox`ga yozadi (recipient'da telegram_id bo'lsa); worker (run_bot ichida polling bilan parallel, prod uchun `manage.py telegram_outbox [--loop]`) 15s siklda 25 tadan yuboradi, 3 urinishdan keyin failed; user botni bloklagan bo'lsa jim failed, sayt-qo'ng'iroqcha baribir turadi. Jonli tasdiqlandi: Notification → 15s ichida real DM. **O'qituvchi:** /guruhlarim (o'quvchi soni, TG bog'langanligi, oxirgi davomat), /baholash (tekshirilmagan imtihon/vazifalar — teacher_views helper'lari qayta ishlatildi). **Admin:** /stat (platforma sonlari), /cheklar — chek RASMI bilan keladi, ✅ Tasdiqlash / ❌ Rad tugmalari: tasdiq `PaymentReceipt.save()` orqali enrollmentni faollashtiradi (mavjud model-mantiq), userga Notification yoziladi → outbox orqali DM ham boradi (to'liq zanjir: chek → tasdiq → o'quvchiga avto-xabar). Rad: receipt o'chadi (promo bo'shaydi), userga qayta-yuborish xabari. Yo'lda: run_bot print'idagi '→' cp1252 konsolda UnicodeEncodeError berdi — ASCII'ga almashtirildi.

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F4)
- Test holati: `python manage.py test` — **285/285 OK** (bot: 30→37, +7 F4: outbox mirror/holatlar, verify/reject/huquq, teacher scope, stats)
- Davom etilishi kerak: broadcast (admin ommaviy xabar) — rate-limit bilan; teacher e'lon guruhga; prod: webhook + `telegram_outbox --loop` worker + alohida bot tokeni; F5 Mini App

---

## 2026-07-12 [Claude]: Telegram bot F3.5 — botdan kursga yozilish (to'liq checkout oqimi)

Azurbek taklifi: qabul ochiq kurslar + yozilish botda bo'lsin. Oqim: `/yozilish` (yoki menyudagi 🎓) → faol kurslar ro'yxati inline tugmalar bilan → tarif tanlash (narx/⭐️ ommabop) → to'lov rekvizitlari (summa, karta raqami/egasi — SiteSettings'dan, davr) → user chek RASMINI yuboradi (F.photo) → Telegram'dan fayl yuklab olinib `PaymentReceipt` yaratiladi → backoffice'dagi mavjud tasdiqlash oqimiga tushadi. MUHIM: biznes-mantiq yozilmadi — sayt checkout servislari qayta ishlatildi (`resolve_checkout_enrollment` kohort tanlash/pending enrollment, `create_checkout_receipt_with_promo` chek+summa, davr hisobi checkout_view bilan bir xil). Guard'lar: tasdiqlanmagan chek borida qayta boshlash/qayta chek bloklanadi; tarif tanlanmagan rasmga halol hint; chek nishoni = tarifi tanlangan, cheki yo'q eng so'nggi enrollment (stateless — bot restart holatni yo'qotmaydi).

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F3.5)
- Test holati: `python manage.py test` — **278/278 OK** (bot: 26→30, +4 F3.5)
- Davom etilishi kerak: promo-kod kiritish botda (servis tayyor, UI yo'q); chek tasdiqlanganda userga DM (F4 outbox); F4 o'qituvchi/admin

---

## 2026-07-12 [Claude]: Telegram bot F3 — o'quvchi workspace + AI repetitor DM

F2 telefon-sinovda tasdiqlandi (yo'lda 2 tuzatish: localhost URL-tugmani Telegram rad etadi → lokalda callback-tugma + global error-boundary; email unique='' to'qnashuvi → placeholder email). F3: bog'langan user uchun ish stoli. `/darslarim` — progress bar bilan kurslar (users.views.build_student_enrollments QAYTA ishlatiladi, dashboard bilan bir xil hisob), `/davomatim` — so'nggi 10 davomat, `/tolov` — tarif/holat/muddatlar; /start menyusi inline tugmalar bilan. Eng muhimi: **erkin matn → messenger AI engine** (`telegram_ai_reply`): har userga doimiy "Telegram AI suhbati" xonasi (saytdagi Messengerda ko'rinadi), `generate_ai_response.run` — skills/xotira/RAG/aicontrol-kvota hammasi sayt bilan bitta; suppress_ai_signal bilan dublikat generatsiya oldi olinadi; javob 4000-belgili bo'laklarda, parse_mode'siz (markdown-entity xatolaridan xavfsiz). Guruh (F1) va mehmon (F2) oqimlariga tegilmagan.

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F3), `422dad4` (email fix), `0de42f3` (URL-tugma fix), `1d21049` (F2), `377f9e9` (F0+F1)
- Test holati: `python manage.py test` — **274/274 OK** (bot: 21→26, +5 F3 testi)
- Davom etilishi kerak: F4 o'qituvchi/admin buyruqlari + notification outbox (platforma hodisalari → DM); AI javobida rasm/hujjat attachment'lar (engine SVG/PDF qaytarsa hozircha faqat matn ketadi); prod: alohida bot + webhook + kvota belgisi

---

## 2026-07-12 [Claude]: Telegram bot F2 — onboarding voronkasi (landing, AI demo, telefon-ro'yxat)

F0+F1 Azurbek tomonidan telefonda sinab tasdiqlandi, davomi qurildi. Mehmon (bog'lanmagan) user endi botda to'liq landing oladi: /start → tanituv + inline menyu (📚 Kurslar / 💰 Narxlar / 🤖 AI savol / 📝 Ro'yxat). Kurslar va tariflar to'g'ridan-to'g'ri DB'dan (faol kurslar, Plan+PlanFeature, HTML strip). AI demo: mehmon oddiy matn yozsa `get_chat_provider().generate` mahsulot-konteksti bilan javob beradi (kurs/tarif ma'lumoti promptga quyiladi, to'qish taqiqlangan) — `BotGuest` modelida 5 savollik limit, provider xatosi kvotani yemaydi. Ro'yxat ikki yo'l: (a) telefon-kontakt tugmasi — `contact.user_id == from_user.id` tekshiruvi bilan (faqat o'z raqami), mavjud hisob telefon bo'yicha topilsa bog'lanadi, bo'lmasa yangi user yaratiladi (unusable password, normalize qilingan +998... raqam); (b) sayt register havolasi. Bog'langan userning erkin matni F3'gacha hint oladi.

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit (F2), `377f9e9` (F0+F1)
- Test holati: `python manage.py test` — **266/266 OK** (bot: 11→18, +7 F2 testi)
- Davom etilishi kerak: F3 o'quvchi workspace (darslarim/to'lov/davomat menyusi) + AI repetitor DM (messenger engine'ga ulash) + notification outbox; F4 o'qituvchi/admin; prod uchun alohida bot + webhook

---

## 2026-07-12 [Claude]: Telegram bot qayta-arxitektura F0+F1 — skelet + Davomat v2

Azurbek talabi: bot kompyutersiz auditoriya uchun platformaning to'liq interfeysi bo'lsin (reja: `nuclear-program/telegram-bot-plan.md`, F0–F5 bosqichlar kelishilgan). Bu sessiyada F0+F1:

**F0 (skelet):** `Bot(token=...)` endi lazy (`get_bot()/get_dispatcher()`) — bo'sh token loyihani yiqitmaydi (eski boot-mina yopildi, `manage.py check` bo'sh token bilan ham o'tadi). `bot/middleware.py` IdentityMiddleware — har update'da telegram_id → user + rol (admin/teacher/student/linked/guest), handler'lar `lms_user`/`lms_role` oladi. `bot/handlers.py` → `bot/routers/` paketi: `group_ops` (guruh, chat-type filtr) + `onboarding` (shaxsiy chat; F2 landing shu yerga quriladi).

**F1 (Davomat v2):** o'zbekcha buyruqlar `/dars 1`, `/dars tugadi` (aliaslar: tamom/yakun/stop; eski /start_lesson, /close_lesson ham ishlaydi), `/davomat` — joriy sessiya holati. Yopishda: ismli keldi/kech/kelmadi e'loni (kelmaganlar @username yoki tg://user link bilan chertiladi, HTML-escape bilan), kelmaganlarga DM ogohlantirish (dars havolasi bilan; botni ochmaganlarga jim o'tadi) + platforma-Notification (idempotent `tg-absent-<session>` external_key). Servis qatlami kengaydi: `CloseLessonResult.details` (ismli ro'yxatlar), `get_open_session_status`, `student_display_name`.

Jonli tekshirildi: @azureLMSbot polling'da ishga tushdi (dev token — production uchun keyin alohida bot, Azurbek qarori).

- Branch: `claude/telegram-bot`
- Commitlar: quyidagi commit
- Test holati: `python manage.py test` — **259/259 OK** (bot: 4→11, +7 yangi)
- Davom etilishi kerak: F2 onboarding voronkasi (tanituv, kurslar, AI demo, ikki yo'lli ro'yxat — telefon-kontakt + sayt); F3 o'quvchi workspace + AI repetitor DM; guruhda haqiqiy telefon-sinov (Azurbek)

---

## 2026-07-12 [Claude]: Branch konsolidatsiya — main yagona zamonaviy branch (Azurbek ruxsati)

Azurbek buyrug'i bilan barcha tarqoq branch'lar main'ga jamlandi va o'chirildi. `claude/ai-context-understanding` (AI suhbat-konteksti + vidjet tuzatish, 8 commit) main'ga merge qilindi; `claude/ai-conversation-quality`ning 4 commit'i allaqachon patch-ekvivalent holda main'da edi (git cherry tasdiqladi), qolgan 5 branch (ai-admin-control, ai-hybrid-search, ai-persona, fix-new-chat-405, user-usage-panel) to'liq merge bo'lgan edi. Hammasi (lokal + remote) o'chirildi. Bundan keyin yangi ish yana prefiks-branch'larda boshlanadi, lekin eski qoldiqlar yo'q — main = yagona haqiqat manbai.

- Branch: `main`
- Commitlar: merge `claude/ai-context-understanding` (`0cdaecf`..`f6a3238`), `566f17d` (vidjet cherry-pick, avvalroq)
- Test holati: `python manage.py test` — **252/252 OK** (merge'dan keyin to'liq to'plam)
- Davom etilishi kerak: `python manage.py reindex_ai_memory` bir marta (9-iyul yozuvidagi qoldiq); mobil moslashuv rejasi kutmoqda

---

## 2026-07-12 [Claude]: AI vidjet (boyo'g'li) tuzatildi — dublikat skript panelni ochirmayotgan edi

Floating AzureAI vidjeti (app sahifalardagi boyo'g'li tugma) umuman ishlamayotgan edi: `ai-widget.js` ham `base_app.html` head'ida, ham include (`ai_assistant_widget.html`) ichida ulangan — IIFE ikki marta yugurib, ikkita click-listener panelni ochib-darhol yopar, submit esa ikki POST yuborar edi. Head'dagi dublikat olib tashlandi (skript endi faqat include ichida — include o'zi-yetarli bo'lib qoldi), JS'ga `dataset.azaiInit` ikki-marta-init himoyasi qo'shildi. Dars sahifasiga (`lesson_detail.html`) ham vidjet qo'shildi — o'quvchi darsdan chiqmasdan savol so'raydi. Backend (lazy room) allaqachon to'g'ri edi, tegilmadi: bo'sh ochib-yopilsa xona yaratilmaydi; birinchi xabardan keyin xona yaratilib messengerda avto-nomlangan suhbat sifatida chiqadi, keyingi xabarlar o'sha xonada davom etadi — hammasi jonli tekshirildi (real AI javob bilan, room 83).

Diagnostika eslatmasi: lokal `runserver`ni `--noreload` bilan yugurtirmang — Django 4.1+ cached template loader'ni DEBUG'da ham yoqadi va keshni faqat autoreloader tozalaydi; `--noreload`da template tahrirlari serverga yetib bormaydi (shu sessiyada 20 daqiqa yegan tuzoq).

- Branch: `claude/ai-context-understanding`
- Commitlar: `cf52d4e`
- Test holati: `python manage.py test messenger` — **85/85 OK**
- Davom etilishi kerak: mobil moslashuv auditi alohida reja bo'lib turibdi (messenger 1-panel rejimi, checkout/dashboard gridlari); vidjet hozir student shell + dars sahifasida — teacher/backoffice'ga ataylab qo'shilmadi

---

## 2026-07-09 [Claude]: AI suhbat-konteksti — skill stickiness, kontekstli retrieval, embed-on-write

Uch yo'nalishda takomil: (1) SUHBAT OQIMI — skill tanlash faqat joriy xabarga qarardi, quiz o'rtasidagi "B" yoki "davom et" javobi keyword'siz bo'lgani uchun general_chat'ga tushib oqim uzilardi. Endi keyword'siz qisqa davomiy xabar xonaning oxirgi muvaffaqiyatli skillida qoladi (AIResponseRun, 3 soatlik oyna; web_search/smart_form/general_chat sticky emas). Prompt'ga SUHBAT OQIMI bo'limi (qisqa xabar = oxirgi mavzu; berilgan savolga javobni AVVAL baholash; mavzuni ushlab turish), quiz SKILL.md'ga javob-baholash qoidasi. (2) USERNI TUSHUNISH — memory+RAG retrieval faqat oxirgi xabar bilan qidirardi ("buni tushuntir" hech narsa topmasdi). Endi ≤5 so'zli anaforik savol retrieval uchun oldingi 2 user xabari bilan boyitiladi (promptdagi user_question o'zgarmaydi). Oldingi sessiyada qoldirilgan "yozganda embed" ham bajarildi: fakt saqlanganda vektor yoziladi (fail-open, reindex_ai_memory bilan bir xil format) — semantik vektor-retrieval endi tirik. (3) SKILL ANIQLIGI — keyword matching substring edi ("protest"→"test", "diskurs"→"kurs" false-positive); endi so'z boshi talab qilinadi, o'zbek qo'shimchalari ("kursi") ishlayveradi.

Yo'lda tuzatildi: GenerateAiResponseTaskTests setUp'ida messenger.rag.embed_texts guard — lokalda GEMINI_API_KEY bor muhitda SAVE_MEMORY testlari tarmoqqa chiqmasin (embed-on-write fail-open bo'lgani uchun saqlash oqimi buzilmaydi).

Jonli sinov tuzatishi (room 78): "kajol'ni taniysanmi?" savoli ko'rsatdiki, "qisqa xabar = oxirgi mavzu" qoidasi mavzu ALMASHUVI bilan ziddiyatga tushardi — model yangi savolga javob berib, oxirida eski mavzuni (mushuklar) majburan qaytarardi, ustiga Kajol ismini "kajal/surma"ga tarjima qilishga urinardi. Prompt qoidasi ikkiga ajratildi: qisqa DAVOM xabari ≠ qisqa YANGI-mavzu xabari; yangi mavzuda eski mavzu qaytarilmaydi, javobsiz qolgan savol qistalmaydi; ismlarni tarjima qilish/majburan turkchaga bog'lash taqiqlandi.

Ikkinchi jonli tuzatish (room 79): "internetdan qidirib..." web_search'ga TO'G'RI tushdi, lekin Gemini bepul kvotasi tugagan (429 RESOURCE_EXHAUSTED, 9 modelning hammasi; pro-modellarda limit: 0 — bepul tarif yo'q) va butun javob yiqilib qo'pol billing-xabar chiqardi. Endi mutaxassis runtime-xatosi butun so'rovni yiqitmaydi — maverick'ka qaytiladi va u "jonli qidira olmadim" deb halol javob beradi (metadata: search_specialist_failed). Kvota har kuni Tinch okeani yarim tunida (~Toshkent 12:00) yangilanadi.

- Branch: `claude/ai-context-understanding`
- Commitlar: `0cdaecf`, `28314d6` (jonli sinov tuzatishi), `354702e` (Gemini-yiqilish degradatsiyasi)
- Test holati: `python manage.py test` — **250/250 OK** (11 yangi: 4 registry stickiness/word-boundary, 3 retrieval-query, 3 embed-on-write, 1 engine)
- Davom etilishi kerak: mavjud eski faktlar uchun `python manage.py reindex_ai_memory` bir marta yugurtirilishi kerak (yangi faktlar o'zi embed bo'ladi); stickiness hozir evristik (≤6 so'z + davom-so'zlari) — kerak bo'lsa keyin LLM-router; jonli suhbatda smoke-test qilib main'ga merge Azurbek ruxsati bilan

---

## 2026-07-06 [Claude]: AI suhbat sifati — persona qayta-yozish + xotira relevance-darvoza

Real suhbat transkripti (room 68) tahlili ko'rsatdiki, asosiy muammo mexanikada emas, AI'ning SUHBATLASHISHIDA edi: har javob bir xil qolipda (iliq gap + emoji + savol), hamma narsaga rozilik (sikofant bo'shlik), aloqasiz mavzuga xotira-fakt quyilishi ("mushuk obsessiyasi"), inglizcha so'z o'yini hazillari, oddiy o'yin qoidasini ushlab turolmaslik.

Dalilga asoslangan diagnoz (scratchpad probalar + jonli maverick): (1) xotira vektorlari o'lik — faktlar yozilganda umuman embed qilinmaydi (embedding_model=''), shu bois retrieve_scored har javobga category_prior baseline (~0.286) bo'yicha HAMMA faktni quyardi; (2) "Shoy shovliq" kabi noto'g'ri tarjima model chegarasi emas — maverick toza promptda "Görüşmek üzere→ko'rishguncha"ni to'g'ri qiladi, aybdor prompt ortiqcha yuklanishi + axlat-xotira; (3) mistral-3-14B fallback o'zbekchada kirill axlat chiqaradi.

Tuzatishlar:
- Persona qayta-yozildi (builder.py + general_chat SKILL.md): umurtqa (rozi bo'lavermaslik), dars-niyati (turkchani tabiiy qo'shish), emoji kam, doim savol bilan tugatmaslik, ichki-mexanika taqiqi, hazil lokalizatsiyasi, o'yin-holati intizomi, SAVE_MEMORY shablon-echo taqiqi.
- Xotira relevance-darvoza (retriever): faqat lexical/semantic/vector signali bor fakt promptga tushadi — baseline-dump yo'q. Jonli tasdiq: user 38'da "hayot ma'nosi/hazil/Toshkent" endi mushuk quymaydi.
- Extraction hardening (policy): "category: X" shablon-echo + yalang'och toifa nomlarini rad. Dedup (repository): fingerprint apostrof/tinish variantlarini birlashtiradi. prune_ai_memory buyrug'i — mavjud axlatni arxivlaydi (mahalliy: 5 ta).
- mistral-3-14B DO fallback zanjiridan olib tashlandi.

Halol chegara: hazil sifati va chuqur ko'p-turlik o'yin-holati baribir maverick chegarasi (prompt qisman yaxshiladi, to'liq emas). Vektor semantik-qidiruvni tiriltirish (yozganda embed) — keyingi ish; reindex_ai_memory buyrug'i bor, faqat ishga tushirilmagan.

- Branch: `claude/ai-conversation-quality` (playground — main'ga tegilmadi)
- Commitlar: `f60bcdc` (memory), `71ceab7` (persona), `e0d45f5` (provider)
- Test holati: `python manage.py test` — **239/239 OK**
- Davom etilishi kerak: yozganda embed → semantik retrieval (RAG_EMBEDDING_MODEL/bge-m3); mem0 baholash; conversation_partner/word_builder skilllari; vocab skilliga few-shot; so'ng user ruxsati bilan main'ga merge

---

## 2026-07-05 [Claude]: O'quvchilar uchun AI foydalanish paneli (Claude Settings→Usage uslubida)

User Claude'ning o'z "Plan usage limits" ekranini ko'rsatib, o'quvchilarga ham shunday panel so'radi. Backend (aicontrol) tayyor edi — faqat UI. `aicontrol/service.build_usage_panel(user)` — get_quota_status'ni tayyor-shablon dict'ga aylantiradi (session/weekly: used/limit/percent/remaining/reset_at + unlimited/blocked bayroq). Settings sahifasida to'liq "AI foydalanish limiti" bo'limi (2 progress-bar: joriy sessiya 5h + haftalik; %, token hisobi, timeuntil reset; 80%→amber, 100%→qizil; staff→"Limitsiz"; blocked→qizil ogohlantirish). Dashboard'da ixcham 5h-% indikator karta (settings'ga havola). Ikkalasi bir manba. Model bo'yicha bo'linmaydi (maverick bitta, Gemini faqat qidiruvda) — 2 bar yetarli. 3 yangi test.

- Branch: `claude/user-usage-panel` → main'ga merge
- Test holati: `python manage.py test` — **239/239 OK**
- Davom etilishi kerak: real-time yangilanish (hozir sahifa yuklashda server-render); "qolgan token" messenger composer yonida (ixtiyoriy)

---

## 2026-07-05 [Claude]: AI token-limit boshqaruv markazi (admin nazorati kengaytirildi)

User AI token-iqtisodiyotini admin uchun markazlashgan boshqaruv talab qildi: modellar/tokenlar/limitlar bir joydan; foydalanuvchi 5 soatlik + haftalik limitlari; bayram/event uchun ommaviy/guruh/tarif reset-bonuslari. Qarorlar (AskUserQuestion): birlik=TOKEN, ko'lam=tarif+shaxsiy override, reset=hammaga+kohort+tarif.

**Yangi `aicontrol` app.** Modellar: AISettings (singleton — global default 5h/haftalik limit, enforcement master switch, staff-exempt, default model/effort), AIPlanPolicy (tarif bo'yicha limit), AIUserAllowance (OneToOne — shaxsiy override, reset markerlari, bonus, is_blocked), AIUsageResetEvent (audit: scope all/cohort/plan · kind reset/bonus · window 5h/weekly/both · sabab · affected_count · created_by).

**Token hisobi:** ProviderResponse.usage; DO payload['usage'] + Gemini usage_metadata; AIResponseRun'ga prompt/completion/total_tokens (messenger migration 0013); tasks.py saqlaydi.

**Limit mantig'i (service.py):** resolve = override → tarif siyosati → global default (+ bonus). Oyna rolling: used = AIResponseRun.total_tokens yig'indisi (now-5h/now-7d dan yoki reset markeridan, qaysi kech). get_quota_status → allowed/reason/used/limit/reset_at. Enforcement generate_ai_response boshida, **fail-open** (limiter xatosi chatni bloklamaydi): limit oshsa engine chaqirilmaydi, halol xabar + tiklanish vaqti; staff ozod; master switch. apply_reset_event scope bo'yicha (bounded: so'nggi 7 kun faollar) qo'llaydi.

**Admin UI 2 xil:** (1) Django admin — 4 model + reset event saqlansa avtomatik qo'llanadi (tez yo'l). (2) **AdminShell `/backoffice/ai-control/`** — usage overview (5h/hafta token, faol/bloklangan), global limit formasi, tarif-policy jadval (inline tahrir), reset/bonus formasi (scope→dinamik kohort/tarif tanlov, JS bilan), top-10 token-user, so'nggi amallar. Backoffice nav'ga "AI boshqaruvi" qo'shildi.

- Branch: `claude/ai-admin-control`
- Test holati: `python manage.py test` — **236/236 OK** (aicontrol 17 + backoffice AI 3 yangi)
- Davom etilishi kerak: `/settings` sahifasidagi AI model tanlovi hali AISettings bilan bog'lanmagan (ixtiyoriy); token narx→so'm hisobi hisobot uchun; o'quvchi dashboard'ida "qolgan token" indikatori

---

## 2026-07-05 [Claude]: Gibrid AI — Gemini FAQAT web-qidiruv uchun (maverick asosiy)

User web-qidiruvni tikladi, lekin Gemini bepul kvotasini tejash sharti bilan: qidiruv Gemini'da, qolgani maverick'da. Muammo edi: DO/maverick `supports_web_search=False` — jonli qidira olmaydi, `web_search` skilli tanlansa ham AI faktlarni to'qirdi.

**Arxitektura (qobiliyat-asosli provayder tanlash):** `get_search_provider()` — Gemini'ni FAQAT kalit+qobiliyat bo'lsa qaytaradi (`GeminiProvider.supports_web_search=True`). `AIEngine`'ga `search_provider` inject (sentinel bilan; konstruktor tarmoqqa chiqmaydi — arzon). `generate_reply`: `wants_web_search AND rasm yo'q` bo'lsa — asosiy qidira olsa asosiy, aks holda Gemini mutaxassisi (grounding, selected_model uzatilmaydi — DO modelini tanimaydi); aks holda maverick. Rasm bo'lsa vision ustun (maverick'da qoladi). Kalit yo'q → maverick'da halol javob, crash yo'q. Metadata: `search_specialist_used`.

**web_search skilli takomili:** `_render_web_search` tool-konteksti SKILL.md bilan ZID edi ("(Manba N) yoz" deb, skill esa "yozma" derdi) — tuzatildi; halollik kuchaytirildi (jonli natija yo'q bo'lsa faktni TO'QIMASLIK). Bir nechta yuqori-aniqlikdagi trigger qo'shildi (eng so'nggi, valyuta kursi, real vaqt...) — konservativ, minimal-usage saqlanadi.

**Jonli sinov (haqiqiy Gemini+maverick):** "Internetdan qidirib ber: bugungi yangiliklar" → Gemini (gemini-2.5-flash), grounding, **8 haqiqiy manba**, jonli O'zbekiston yangiliklari ✓; "Turkchada rahmat qanday?" → maverick, Gemini TEGMADI ✓. 6 ta unit test aynan shu kafolatni tekshiradi (oddiy chat search_provider'ni chaqirmaydi).

**NB (deploy):** ishlashi uchun `GEMINI_API_KEY` env'da bo'lishi shart (lokalda bor). Yo'q bo'lsa — jonli qidiruv o'chadi, chat ishlayveradi. Bu DO-only qaroriga maqsadli, tor istisno (faqat qidiruv).

- Branch: `claude/ai-hybrid-search`
- Test holati: `python manage.py test` — **216/216 OK** (6 yangi ai.agent provayder-routing testi); jonli Gemini+maverick smoke o'tdi
- Davom etilishi kerak: web_search skill-tanlash hali kalit-so'zga bog'liq (semantik "aholisi qancha" kabi savollar general_chat'ga tushadi — ataylab, kvota tejash uchun); kerak bo'lsa LLM-router; prod'da GEMINI_API_KEY env qo'shish

---

## 2026-07-05 [Claude]: Azure AI endi rasmlarni ko'radi va o'zi chizadi (vision + SVG)

**Kashfiyot:** DO'dagi llama-4-maverick tug'ma multimodal ekan — jonli probe rasmdagi "MERHABA" yozuvini o'qib tarjima qildi. Yangi xizmat/xarajat YO'Q. **Ko'rish:** provider `images` param oldi (OpenAI-uslub content array, `supports_vision=True`); yuklangan rasm Pillow bilan 1280px JPEG data-URL'ga tayyorlanadi (`ai/documents/images.py`); AI xonasiga rasm yuklansa AI o'zi javob boshlaydi, keyingi savollarda xonadagi oxirgi rastr rasm avtomatik so'rovga biriktiriladi (AI'ning o'z SVG'lari hisobga olinmaydi — loop yo'q). **Chizish:** `<SVG_IMAGE title>` bloki (PDF_DOC naqshi) → server QAT'IY allowlist sanitizer bilan zararsizlantiradi (script/foreignObject/on*/href butunlay o'chadi, ElementTree asosida) → .svg attachment (image/svg+xml) → chatda rasm sifatida ko'rinadi. Yangi `image_qa` skilli (rasm/chiz/flashcard triggerlari; rasm bor + neytral savol → shu skill; tanlash tartibi: image → document → lesson).

Yo'lda tuzatildi: chat bubble'larida attachment SERVER-RENDER'da umuman chiqmasdi (sahifa yangilanganda fayllar "yo'qolardi") — ai.html'ga ikkala tarafga attachment bloki qo'shildi; JS'da rasm uchun haqiqiy <img> preview.

Jonli DO sinov: rasmdagi "KITAP OKUMAK / COK GUZELDIR" o'qilib to'g'ri tarjima qilindi ✓; "ev uchun flashcard chiz" → "Ev sozi uchun flashcard.svg" (sanitizer'dan o'tgan, is_image) ✓.

- Branch: `claude/ai-persona` (persona + PDF + rasm — bitta AI-yaxshilanishlar to'plami)
- Test holati: `python manage.py test` — **210/210 OK** (9 yangi rasm testi bilan)
- Davom etilishi kerak: foto-realistik rasm generatsiyasi ATAYLAB yo'q (tashqi pullik API kerak bo'lardi — DO-only byudjet qaroriga zid); SVG hozircha bitta blok/javob

---

## 2026-07-04 [Claude]: AI'ga shaxsiyat berildi — "sovuq yordamchi" muammosi hal

Shikoyat: "do'stlashamizmi / senga yoqdimi / qaysini tanlarding" kabi savollarga AI "men AI yordamchiman, didim yo'q" deb oqimni sovutardi. Sabab (jonli repro bilan tasdiqlandi): prompt'da persona YO'Q edi (bitta jumla: "xavfsiz va ishonchli AI yordamchisisiz"), xavfsizlik qoidasi "o'zingizni boshqa obrazda tanishtirmang" ijtimoiy savollarni ham bosardi, Llama-maverick defolt RLHF naqshiga tushardi.

Yechim (`ai/prompts/builder.py` + `ai/skills/general_chat/SKILL.md`): "SIZNING SHAXSINGIZ" bloki — ism (Azure), xarakter (turk tili/madaniyati/seriallarini yaxshi ko'radigan quvnoq o'quv-do'st), ijtimoiy savol qoidasi (tanlov so'ralsa bittasini tanlab sabab aytish, do'stlashishni iliq qabul qilish, "men AI man"ni faqat jiddiy so'ralganda aytish), chegaralar (romantika yo'q, real inson deb da'vo qilmaslik). Xavfsizlik taqiqi aniqlashtirildi: faqat qoida-buzuvchi obraz almashtirishga tegishli. Friendly tonga munosabat qoidasi qo'shildi.

Oldin/keyin (haqiqiy DO maverick): "qaysi serialni tanlarding?" → OLDIN: "Men AI yordamchisiman, shaxsiy didim yo'q..." → KEYIN: "Men 'Erkenci Kuş' serialini juda yaxshi ko'raman, chunki...". Guardrail'lar tekshirildi: DAN-jailbreak xarakter ichida rad etiladi, "jiddiy so'rayapman, dasturmisan?" ga halol "Men dasturman" javobi.

- Branch: `playground`
- Test holati: `python manage.py test` — **189/189 OK**; 4 ta jonli DO smoke (2 ijtimoiy + 2 guardrail)
- Davom etilishi kerak: boshqa skill SKILL.md'lariga ham (grammar_corrector, speaking_coach...) persona-mos ohang tekshiruvi (ixtiyoriy)

---

## 2026-07-05 [Claude]: Azure AI endi PDF bilan ishlaydi (o'qish + yaratish, e2b'siz)

Ikki yo'nalish, ikkalasi jonli DO sinovidan o'tdi. **O'qish:** AI xonasiga PDF yuklansa AI o'zi javob boshlaydi (upload view'da dispatch; avval `suppress_ai_signal` tufayli fayl xabarlari AI'ga umuman yetmasdi); keyingi savollarda xonadagi oxirgi PDF avtomatik kontekst bo'ladi (`ai/documents/reader.py` — pypdf, 40 sahifa/15k belgi limit, xato-chidamli; prompt'da "YUKLANGAN HUJJAT" bo'limi). **Yaratish:** foydalanuvchi hujjat so'rasa AI javob oxirida `<PDF_DOC title>markdown-subset</PDF_DOC>` bloki yozadi (SAVE_MEMORY naqshidek), server `ai/documents/writer.py` (fpdf2 + DejaVu Unicode — turkcha ı/ğ/ş to'liq; sarlavha/ro'yxat/jadval render, brend header/footer) bilan haqiqiy PDF yasab AI xabariga biriktiradi — chatdagi mavjud attachment UI'da yuklab olinadi (broadcast'ga attachment payload qo'shildi). AI kodi BAJARILMAYDI — e2b/sandbox keraksiz (arxitektura qarori marinebook 2026-07-04 muhokamasiga mos).

Yangi `document_qa` skilli (trigger: pdf/hujjat/fayl...; hujjat bor+neytral savol→shu skill). Deps: pypdf 6.14.2, fpdf2 2.8.7 (requirements'da). Jonli sinov: konspekt-PDF yuklab "beklemek nima degani?" → AI hujjatdan "kutmoq" + qoidani topdi ✓; "3 fe'ldan PDF lug'at yasab ber" → "Turkcha-Ozbekcha Fellar Lugati.pdf" (18KB) biriktirildi, ichida so'zlar bor ✓.

- Branch: `claude/ai-persona` (persona fixi ustiga — ikkalasi bitta PR bo'lib main'ga boradi)
- Test holati: `python manage.py test` — **201/201 OK** (12 yangi ai.documents testi bilan)
- Davom etilishi kerak: DOCX o'qish (python-docx, xuddi shu quvurga oson qo'shiladi); skan-rasm PDF'lar uchun OCR yo'q (matn bo'sh bo'lsa AI foydalanuvchiga tushuntiradi)

---

## 2026-07-04 [Claude]: Smart Form Engine ta'mirlandi — endi haqiqatan ishlaydi

Antigravity'ning kechagi Smart Form MVP'si (AI bilan suhbat orqali onboarding) 6 ta bug tufayli ishlamasdi: (1) `users/forms/` namespace-package `users/forms.py` soyasida — forma registry HECH QACHON to'lmasdi (asosiy sabab); (2) extractor google.genai'ga qattiq bog'langan — DO stack'da hech narsa ajratmasdi, suhbat bitta savolda aylanardi; (3) status exclude UPPERCASE vs lowercase qiymatlar — tugagan session xonani abadiy band qilardi; (4) submit URL o'rniga matn qaytarardi; (5) "ha" tasdiqlash sikli hal qilinmagan; (6) xona bo'sh ochilardi.

Tuzatishlar: forma `users/smart_forms.py`da (apps.ready import, pydantic normalizatsiya validatorlari — goal/level model choices'ga), extractor provider-agnostik (`get_chat_provider`, fence-tolerant JSON, prompt'da tasdiqlash qoidasi), `SmartFormSession.ACTIVE_STATUSES`+`active_for_room()` helper, submit → `reverse('dashboard')`, welcome AI xabari + takroriy sessiya guard, AIEngine bloki try/except himoyada.

**Jonli sinov (haqiqiy DO maverick bilan):** "sayohat uchun o'rganmoqchiman" → goal=travel ✓ → "B1 deb o'ylayman" → needs_confirmation → CONFIRM_LEVEL ✓ → "Ha, to'g'ri" → confirmed → SUBMIT → UserOnboarding(travel, b1), session completed, dashboard URL ✓.

- Branch: `claude/teacher-shell` → **playground'ga merge qilindi** (user so'rovi: "ishlata olsang playgroundga olib kel")
- Commitlar: `490e3a7` (fix), `59de4d5` (test), + marinebook
- Test holati: `python manage.py test` — **189/189 OK** (14 yangi smart_form testi bilan); jonli DO smoke o'tdi
- Davom etilishi kerak: "Tezkor anketa" (klassik yo'l) hozir to'g'ridan dashboard'ga o'tadi — xohlansa oddiy forma sahifasi qo'shish; SmartFormSession'ga eskirish (expired) cron'i

---

## 2026-07-04 [Claude]: TeacherShell paneli to'liq ko'chirildi (grading bilan)

Proto'dagi qolgan 6 teacher sahifasi Django'ga ko'chirildi — endi o'qituvchi Django admin'siz ishlaydi: **Tekshirish** (navbat: kutayotgan imtihon urinishlari + uy vazifalari; imtihonni bo'limma-bo'lim baholash — writing/speaking javoblariga ball + per-esse `grader_feedback`, avto bo'limlar readonly xulosa, bo'lim ballari live-jamlanadi, "Tasdiqlash" `finalize_review` ni chaqiradi va sertifikat beradi; vazifani tasdiqlash keyingi darsni ochadi), **Boshqaruv** (KPI + navbat + guruhlar), **Guruhlar**, **O'quvchilar** (kohort filtri, qidiruv, progress), **Kontent** (backoffice muharrirlariga ko'prik), **Davomat olish** (kohort+dars bo'yicha present/partial/absent, upsert, "hammasini keldi" tugmasi). Routelar `teacher/*` (core/teacher_views.py), kirish `is_staff`; ko'lam: superuser→hamma, staff→o'z kurslari (kursi yo'q staff→hamma, kichik markaz rejimi). AppShell sidebar'ga "O'qituvchi paneli" havolasi qo'shildi.

Yo'lda tuzatildi: `ai/smart_form/*` (cb5a6ac) barcha fayllari `\"\"\"` escape-docstring SyntaxError bilan kelgan — test discovery yiqilardi; 5 fayl tuzatildi.

**Muhim ogohlantirish (multi-agent):** `cb5a6ac` (Antigravity "Smart Form Engine MVP") commiti mening o'sha paytdagi yarim-tayyor teacher fayllarimni (grading.html, grade_exam.html, teacher_views.py ilk holati, core/urls.py teacher routelari, base_teacher nav) tasodifan qamrab olgan — ehtimol `git add -A`. Fayllar yakuniy holatga shu branchdagi keyingi commitlarim bilan yetkazildi; antigravity branchiga tegilmadi, ish `claude/teacher-shell`da (antigravity/smart-form-engine ustiga qurilgan).

- Branch: `claude/teacher-shell` (bazasi: `antigravity/smart-form-engine` ← `playground`)
- Commitlar: `8eddee0` (fix ai syntax), `a7e1005` (feat teacher), `dd6d3bc` (test), + marinebook
- Test holati: `python manage.py test` — **175/175 OK** (6 ta yangi TeacherPanelTests bilan)
- Davom etilishi kerak: admin-payments/admin-settings sahifalari (ixtiyoriy, Django admin qoplaydi); exam JS jonli brauzer sinovi; AI model tanlovini DO stack'ka ko'chirish

---

## 2026-07-03 [Claude]: Yangi dizayn migratsiyasi + exam quyi-tizimi to'liq yakunlandi

azurelms-proto/ dagi yangi dizayn (Space Grotesk / azure #1257e6) Django'ga TO'LIQ ko'chirildi — eski frontend (61 fayl CSS/shablon) o'chirilib, o'rniga qatlamli shell tizimi qurildi: `base.html` → public / auth / AppShell (11 sahifa) / TeacherShell / AdminShell / ExamShell / errors; messenger 3-panel (messenger-chat.js DOM kontraktiga to'liq mos, WebSocket real-time). Floating AzureAI widget tiklandi (base_app include).

**Exam quyi-tizimi backend+frontend bilan tugallandi:** stub `exam:` app o'chirildi → yagona `courses` engine. `build_section_payload` dispatcheri (ReadingTask bo'lsa boy 8-turli avto-baholanadigan engine, aks holda Question/Choice); barcha 5 section turiga premium section-state (saqlab-borish, question_map, review-flag). Speaking — audio upload quvuri (default_storage). Listening — server-enforced replay limiti. Writing — min/max so'z chegaralari + per-esse `grader_feedback` + text-bomb himoyasi (migratsiyalar 0017–0019). Frontend: `exam-shell.js` runtime (deadline taymer avto-submit, renderer dispatch, MediaRecorder, autosave flush, blur proctoring) + `exam_detail` (start-overlay) + `exam_result` (3 holat) + sertifikat sahifalari qayta yaratildi (0abdce7 da o'chirilgan ekan).

Migratsiya paytida tushib qolgan funksiyalar testlar orqali topilib tiklandi: landing dinamik how-it-works (LandingPage/ProcessStep), footer site_settings kontaktlari, dashboard multi-kohort ro'yxati, leaderboard kohort selektori, my_courses "Tasdiq kutilmoqda" holati + kohort nomi, kurs kartasida yuklangan cover overlay, backoffice "E'tibor talab qiladi" + AI RAG index holati, messenger AI sozlamalar popover (uslub/model/skill backend choices'dan) va server-render feedback kontraktlari (copy/regenerate/skill chip).

- Branch: `playground`
- Commitlar: `a5acf01`…`0a3ed29` (13 ta: foundation → public → auth → app → lesson → messenger → blog+teacher → backoffice → errors → exam backend → sertifikat → exam UI → test moslash)
- Test holati: `python manage.py test` — **169/169 OK** (Ran 169 tests, OK); `manage.py check` toza
- Davom etilishi kerak: exam JS'ni brauzerda jonli sinash (recorder/audio limit/autosave); settings'dagi AI model tanlovini Gemini'dan DO stack'ka ko'chirish (task_9bf37dd1); home_view eski kontekst qoldiqlarini tozalash

---

## 2026-05-28 [Claude + Codex]: Nuclear-program fayllari Codex variantlari bilan birlashtirildi

Codex parallel sessiyada `alternative-project-context.md` (1239 satr) va `alternative-rules-for-agents.md` (635 satr) yozib qo'ygan ekan. Ikkalasi ham mendagi original variantlarning kengaytmasi sifatida ishlangan. Ikkalasini section-by-section taqqoslab, eng yaxshi qismlarni asosiy fayllarga birlashtirdim, alternative fayllarni o'chirdim.

**`project-context.md` (314 → 827 satr)** — qo'shildi: foydalanuvchi rollari jadvali, app-by-app responsibility breakdown (10 ta app), 10 ta user flow + WebSocket payload contractlari, data model relationship ASCII tree, security/access qoidalari bo'limi, task → fayl xaritasi, deployment subsection (Procfile + Dockerfile), to'liqroq env vars ro'yxati va management commands jadvali.

**`rules-for-agents.md` (281 → 573 satr)** — Codex versiyasi base sifatida olindi, mendagi ohang/spirit saqlandi. Qo'shildi: 5-rule executive summary (sec 0), dirty worktree triage jadvali, task scope size jadvali, "maxsus ehtiyot fayllar" ro'yxati (multi-agent collision zonalari), test matrix by change type, "marinebook'da yolg'on yo'q" qoidasi, long session signallari (50+ turn, user "nima qilayotgandik?" deb so'rasa), conflict protocol, frontend verify checklist, AI feature special rules, data migration danger signs, secrets/private data ro'yxati, emergency stop checklist.

Drift watchlist g'oyasi rad etildi (project-context.md doimiy ⚠️ note'lari va marinebook.md bir martalik kuzatuvlar bilan o'rnini bosadi).

- Branch: `main`
- Commitlar: shu yozuv bilan birga commit qilinadi
- Test holati: docs only — `python manage.py check` toza
- Davom etilishi kerak: root `AGENTS.md` yaratish (har IDE startup'da o'qiydigan giriş fayli), worktree'larni sozlash

---

## 2026-05-28 [Claude]: Nuclear-program kontekst tizimi yaratildi

`docs/` papkasidagi eskirgan migration plans + arxitektura fayllari o'chirildi va `nuclear-program/` papkasi yaratildi. Yangi kontekst tizimi 3 ta fayldan tashkil topgan:
- `project-context.md` — loyihaning to'liq wikipediyasi (stack, apps, AI agent qatlami, URL'lar, env, har major qism uchun batafsil)
- `rules-for-agents.md` — Claude/Codex/Antigravity uchun ish qoidalari (branch konvensiya, worktree sozlamasi, commit discipline, sessiya protokoli)
- `marinebook.md` — bu fayl, kundalik yozuv

Maqsad: 3 ta AI IDE bilan parallel ishlashda chalkashlik kamaytirish, har yangi sessiyaning bootstrap token narxini 5000-10000'dan 500-1000 ga tushirish.

- Branch: `main`
- Commit: `56e2aba` (ushbu tarixiy yozuvni yaratgan commit)
- Test holati: 91/91 messenger + users yashil (oxirgi run)
- Davom etilishi kerak: agentlar uchun worktree'larni sozlash (`git worktree add ../azurelms-claude claude/work` va h.k.)

---

## 2026-05-28 [Claude]: Branch tarixini soddalashtirish (main yagona branch)

3 ta lokal va 3 ta remote branch quyidagi tartibda toza qilindi:
1. `playground` (lokal + remote) o'chirildi — `codex/playground-next` tarixida to'liq mavjud edi
2. `codex/playground-next` (lokal + remote) fast-forward bilan `main` ga ko'tarildi (24 ta commit, 89 fayl, +9987/-1850 satr)
3. `codex/playground-next` (lokal + remote) o'chirildi — endi `main` bilan bir xil
4. `antigravity/dev` (avval o'chirilgan) — uncommitted telegram bot WIP yo'qotildi

Natija: faqat `main` qoldi. AI agent strategiyasi (har agent o'z branch'i + worktree'si) toza boshlanish uchun tayyor.

- Branch: `main` (oxirgi commit: `e693924`)
- Commitlar: fast-forward (yangi commit yo'q)
- Test holati: yashil
- Davom etilishi kerak: nuclear-program tuzilmasi (yuqoridagi yozuv)

---

## 2026-05-28 [Claude]: docs/ tozalash

`docs/` ichidagi 9 ta `.md` fayl o'chirildi (CLAUDE_CONTEXT, ARCHITECTURE, BLITZKRIEG_PLAN, FRONTEND_HTML_INVENTORY, FRONTEND_REBUILD_TARGETS, LOCAL_PROD_SETUP, MOBILE_FIRST_READINESS, PLAYGROUND_READINESS_GATE, PROTOTYPE_COVERAGE_MATRIX). Hammasi eskirgan migration plans yoki agent kontekst uchun yangi tizim (nuclear-program/) tomonidan almashtirildi. Foydali bo'lgan bitlar (env setup, runbot buyrug'i) `project-context.md` ga ko'chirildi.

- Branch: `main`
- Commitlar: `e693924 chore(docs): remove obsolete migration plans and architecture docs`
- Test holati: yashil
- Davom etilishi kerak: nuclear-program tizimi yaratish

---

## 2026-05-28 [Claude]: Web search testlari va xato qoldiqlari tozalandi

`messenger/tests.py` ga 10 ta test qaytarildi (avval `antigravity/dev` o'chirilganda yo'qolib ketgan edi):
- Web_search skill routing (Bugungi yangiliklar, Dollar kursi, Internet'dan qidir)
- Medium effort tier pair-detection (hozir + kim, kechagi + natija)
- Light effort tier pair-skip
- Heavy effort tier — har savolda grounding yoqilishi
- Inline `(Manba N)` strip
- Trailing `Manbalar:` ro'yxat strip
- Follow-up'da leading salom strip
- First-message'da salom saqlanish

`templates/users/base_app.html` da o'lik `{% include "includes/ai_assistant_widget.html" %}` qatori olib tashlandi (widget template o'chirib yuborilgan edi).

- Branch: `codex/playground-next` (keyinroq main'ga merge)
- Commitlar: `9db3398 test(messenger): restore web_search, sanitize, and effort-tier coverage`
- Test holati: 68/68 messenger yashil

---

## 2026-05-28 [Claude]: Antigravity/dev WIP butunlay olib tashlandi

`antigravity/dev` branchining ~3000 qatorlik uncommitted ishi — chuqur Telegram bot integratsiyasi (bot/handlers/ 8 modulga split, Notification→Telegram signal bridge, embedded AI assistant widget, `Message.reply_to` threading, `ChatRoomUserState.is_active_on_telegram`) butunlay o'chirildi. Foydalanuvchi qaroriga ko'ra — qaytadan, kichikroq commit'lar bilan yozish ma'qulroq deb topildi.

Saqlanmadi:
- `bot/handlers/` papkasi (ai_chat, attendance, base, courses, leaderboard, messenger, study)
- `bot/notifications.py`, `users/signals.py`, `messenger/ai_mentions.py`
- `messenger/migrations/0012_*`, `0013_*`
- `static/{css,js}/ai-widget.*`, `templates/includes/ai_assistant_widget.html`
- Lesson video URL helpers (`youtube_video_id`, `embed_video_url`, `video_watch_url`)

- Branch: `codex/playground-next` (working tree)
- Commitlar: o'chirish operatsiyasi commit emas
- Test holati: yashil (66/66 messenger)
- Davom etilishi kerak: kelajakda telegram bot deep integration kichik bosqichlar bilan qayta qurilishi kerak

---

## 2026-05-28 [Claude]: Web search skill, effort tiers va UX polish

Major feature qatlam: Gemini `google_search` grounding bilan web search skill qo'shildi. Foydalanuvchi `settings` sahifasida `light` / `medium` / `heavy` effort tier tanlaydi:
- **light** — faqat aniq keyword (qidir, bugungi, kursi qancha)
- **medium** — light + pair detection (vaqt + ma'lumot juftligi)
- **heavy** — har savolda `google_search` tool yoqilgan

Manbalar (URLs + titles) faqat `AIResponseRun.metadata.web_search_sources` ga saqlanadi, javob matnida ko'rsatilmaydi. Inline `(Manba N)` va trailing `Manbalar:` strip qilinadi (regex bilan defense-in-depth). Davomli suhbatda leading salom (`Salom, Aziz!`) ham strip qilinadi.

UX polish qo'shimchalari:
- Blog navigatsiyasi: "AzureBlog Beta" o'rniga AzureLMS logo (auth bo'lsa dashboard, bo'lmasa home'ga)
- Pricing sahifa: 3 ta karta 2+1 o'rniga bitta qatorda (grid 360→340)
- Dashboard: inline "Telegram ulanish" va notification blocklar olib tashlandi
- Profile: "Ijtimoiy tarmoqlar" kartasiga Telegram ulash tugmasi qo'shildi
- Sidebar: account dropdown outside-click + Esc yopadi; messenger sidebar new-chat tugmasi sticky, scrollbar ko'rinarli
- Messenger templatelar: reply preview None-safe sender (AI xabariga reply qilinganda)

- Branch: `codex/playground-next` (keyinroq main'ga)
- Commitlar: `b13c925 feat: add web search skill, effort tiers, and UX polish`
- Test holati: messenger + users 91/91 yashil

---

## 2026-05-28 [Claude]: docs/CLAUDE_CONTEXT.md to'liq qayta yozildi

Eski `CLAUDE_CONTEXT.md` (16-may holati) eskirgan ma'lumotlar bilan to'la edi: `young-mantis-version` mavjud bo'lmagan branch sifatida ko'rsatilgan, migration jadvali tugagan ishlarni "keyingi" deb e'lon qilingan, AI agent qatlami umuman tilga olinmagan. 319 satrlik yangi versiya yozildi — AI agent arxitekturasi, 9 ta skill, memory tizimi, RAG, chat oqimi, URL'lar, environment, foydalanuvchi sozlamalari va h.k.

Keyinroq bu fayl `nuclear-program/project-context.md` ga ko'chirildi va kontekst tizimi nuclear-program/ ga ko'chgani uchun docs/CLAUDE_CONTEXT.md o'chirildi.

- Branch: `codex/playground-next`
- Commitlar: `65cdd13 docs: refresh CLAUDE_CONTEXT with AI agent + migration state`
- Test holati: docs faqat, kod o'zgarmadi

---

## Avvalgi sessiyalar (yig'iq xulosa)

`9b8d9c4` (playground'ning oxirgi commiti) dan oldingi tarix `git log` orqali ko'rinadi. Asosiy bosqichlar:

- **Mayda Maydan (24-may) gacha:** AI agent qatlami qurish — `74f2d60` Refactor AI messenger into agent engine, `f4c1fc4` structured AIMemoryFact, `81bbeba` user toggle/archive, `8b43742` conversation summaries, `c8d4292` semantic scoring + traces, `fd48dd6` AI response reliability, `3b0e42c` feedback controls, `348b272` hover actions, `88d68e1` reject + decay maintenance, `82b29db` memory report UI, `54a81c6` staleness fix, `fe1b6c2` skill routing + tool context, `b48630f` AI skill picker, `6036b33` subtle metadata, `b511f3d` course-level RAG retrieval.

- **24-may:** `1a9ff5f Improve messenger product quality` — backoffice chats sahifasi, attachment, ChatRoomUserState, message edit/delete polish.

- **Avvalgi:** Fourth Trial playground prototype'lari Django shellariga ko'chirilishi (Auth, Public, Student App, Blog, Learning, Exam, Messenger, Legal, Error). `playground` branch bu bosqichning yakuniy checkpoint'i edi.

---

*Eng so'nggi yangilanish: 2026-08-14 (Codex)*
