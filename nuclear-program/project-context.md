# AzureLMS — Loyiha konteksti

Bu hujjat loyiha arxitekturasi va canonical xizmatlar wiki'si. Ishni
[yagona hujjat xaritasidan](README.md) boshlang; faol navbat va qabul holati
o‘sha kirishdan tegishli rejaga bog‘langan. Bu wiki parallel ish navbati emas.

Source of truth har doim **kod** (model/view/task/URL/test). Bu fayl kodga moslab yangilab turiladi.

> **Holat qoidasi:** “Joriy holat” faqat kodda hozir mavjud va tekshirilgan narsani bildiradi. “Maqsad arxitektura” alohida belgilangan reja bo'lib, implementatsiya va test tugamaguncha mavjud capability sifatida talqin qilinmaydi.

---

## 1. Mahsulot xulosasi

**AzureLMS** — o'zbek tilida turk tili o'rgatishga qaratilgan Learning Management System. Klassik kurs/dars oqimini real-time messenger, AI tutor, RAG, memory, exam, subscription, Telegram integratsiyasi, Study in Turkey (SIT) portali va yashirin backoffice boshqaruvi bilan birlashtiradi.

**Yagona lokal checkout:** `C:\Users\azizb\Desktop\project\azurelms` (Windows; amaldagi yo‘l va branch har sessiyada Git orqali tekshiriladi)
**Asosiy branch:** `main` (yagona integratsiya trunk'i)
**GitHub:** https://github.com/azurebek/azurelms.git

### Foydalanuvchi rollari

| Rol | Platformadagi vazifasi |
|---|---|
| Anonymous visitor | landing, kurslar, pricing, blog, legal sahifalarni ko'radi |
| Student | kursga yoziladi, dars o'qiydi, AI bilan chat qiladi, assignment/quiz/exam ishlaydi |
| Teacher / staff | attendance, student monitoring, assignment/exam review, tutor chatlarda qatnashish |
| Admin / superuser | backoffice, Jazzmin admin, course/cohort/payment/user/chat/exam boshqaruvi |
| Azure AI | talaba savollariga javob beradi, lesson/RAG/memory/tool contextdan foydalanadi |
| Telegram bot | account linking, attendance, o'qish/topshirish, checkout/admin notification va Mini App oqimlarini platformaga bog'laydi |

### Asosiy oqim (8 qadam)

1. Talaba ro'yxatdan o'tadi.
2. Kurs yoki tarif tanlaydi.
3. Checkout orqali ariza/to'lov receipt yuboradi.
4. Admin tasdiqlaydi.
5. Talaba cohort/guruhga ulanadi (signal orqali).
6. Dashboard, darslar, quiz/assignment/exam, messenger va AI yordamchidan foydalanadi.
7. O'qituvchi/admin backoffice orqali kontent, foydalanuvchi, exam va chatlarni boshqaradi.
8. Telegram bot account linking, attendance, o'qish/topshirish, checkout/admin xabarlari va Mini App oqimlarini platformaga bog'laydi.

---

## Frontend V1 — bosqichma-bosqich renderer (2026-09-25)

**So‘nggi qayd qilingan AWS relizi — 2026-09-26:** `8bb6b95`, o‘sha tekshiruvda barcha 19 `frontend_v1_*`
renderer override ON (kod defaultlari OFF). 161 migration, backup/restore,
327 HTTPS assertion, WSS va 42 responsive readback; [R2 release](frontend-v1/R2-READY-V1-AWS.md).
Ready I1–I9 port chiqarildi, Q14+ hali legacy/prototype navbatida. SMTP
console backend bo‘lib qolgan: email reset delivery tayyor emas; native
device/provider/real-content sign-off bu texnik reliz bilan yopilmaydi.
Bu tarixiy release dalili; 2026-10-13 hujjat sinxronida serverga ulanilmadi.
Keyingi lokal B2.6 natijasi AWSga chiqarilgan yoki server hozir shu holatda
ishlayapti degan da’vo qilinmaydi.

I8c frontend_v1_exam_review default OFF: teacher_grade_exam canonical
writeriga frozen review adapteri, native draft va saved-only publication.
courses0024 review_revision legacy draft/V1/admin finalize POSTlarini
ajratadi; teacher-bound HMAC va attempt row lock stale409/no-write beradi.
Private draft DOMda, consent har xatodan keyin yangilanadi. GET yozmaydi.
Direct child ORM writerlar uchun global revision emas. [Dalil](frontend-v1/I8C-REVIEW.md).

Certificate documents frontend_v1_certificates default OFF: existing public
exact-ID detail/appendix frozen V1 layoutda, Certificate + learner_result
projection o‘zgarmagan. Explicit print, ?download auto-print yo‘q; yangi
issuance/formula/provider/migration yo‘q. [Dalil](frontend-v1/I5-CERTIFICATE-DOCUMENTS.md).

I8 attempt API security (2026-09-26): `check_exam_access_policy` start va
har runtime so‘rov uchun active enrollmentning yagona qoidasi.
`get_accessible_exam_attempt` course/exam juftligi va own-current attemptni
tanlaydi, `courses.exam_api` HTTP adapteri uni yetti runtime viewga ulaydi.
Learner question/reading JSON projectionlarida grade/is_graded/feedback
yo‘q; canonical DB grading va published result saqlanadi. Raw audio_key
JSON save orqali olinmaydi; existing validated private upload qoladi.
Xavfsizlik renderer flagidan mustaqil, migration yo‘q.
[Qamrov va concurrency chegarasi](frontend-v1/I8-API-SECURITY.md).

Exam V1 recovery receipts (2026-09-26): OperationalSettings.exam_receipt_limit
(core0006, default1000,1–10000) owner-only audited runtime panelda. Canonical
exam_receipts.trim_receipts user lock/action transaction ichida newest capni
saqlaydi va evictiondan oldin epochni aylantiradi. Exact old payload fail-closed;
retained retry deduplicated, missing old-epoch receipt unconfirmed_closed.
Draft saqlanadi; answers/grades o‘chirilmaydi. [Chegara](frontend-v1/EXAM-RECEIPT-BOUND.md).

LibraryResource metadata save (2026-09-26) row lock ostida persisted
`edit_revision`ni oshiradi; bu file `version`dan alohida (additive library0002).
V1 HMAC shu counterga ham bog‘liq: bir timestampdagi A→B→A eski formani
yangi deb ko‘rsatmaydi. Partial/admin/legacy model.save ham qatnashadi;
empty update_fields no-op. Bulk/SQL yoki resource.save’siz tag-only yozuvlar
global counter kafolatiga kirmaydi. [Qamrov](frontend-v1/LIBRARY-ABA.md).

I6b `frontend_v1_editors` default OFF: existing course list/create/edit,
explicit lesson index/edit va per-link settings/reorder/detach. Adapter
`core/frontend_v1_editors.py`; canonical forms/teacher scope/services
saqlanadi. Course14/lesson6 maydon, native CSRF/PRG, atomic write locks,
user/action/object saved-value HMAC stale409, bound draft va shared library
dirty controller. Course/Lesson snapshot global monotonic/ABA kafolati emas;
model/migration yo‘q. OFF original first-lesson indexni qaytaradi, V1 index
aniq tanlov; darsi yo‘q scoped ustozning mavjud first-lesson create yo‘li qoladi.
[Qamrov va release chegarasi](frontend-v1/I6B-COURSE-LESSON-EDITORS.md).

I5b.1: `frontend_v1_account` default OFF — profil va Hisob rendererlarini
tanlaydi. `users/frontend_v1_account.py` existing `ProfileFieldsForm`ni
ishlatadi; ikkala V1 profil POSTida user-scoped HMAC snapshot + row lock
eskirgan ma’lumotni 409/no-write bilan qaytaradi. Guard legacy yoki admin
writerlar uchun global revision emas; XP/preference fingerprintga kirmaydi.
Avatar/password canonical endpointlari o‘zgarmagan. Teacher flag ON bo‘lsa
account/profile ham teacher navigatsiyasini saqlaydi. Native form, dirty
warning/duplicate guard/known-offline block; shaxsiy draft storagega yozilmaydi,
parol page lifecycle’da tozalanadi. PR131 `af4ed76` main’da;
[qamrov va dalil](frontend-v1/I5B-ACCOUNT-PROFILE.md); AWS yoqilmagan.

I5c.1: `frontend_v1_settings` mustaqil default OFF — Maxfiylik/To‘lov/Imkoniyatlar.
`users/frontend_v1_settings.py` presentation mixin va opt-in V1 POST guard;
user/action-bound snapshot, user/fact row locks, stale409, archive/reject/clear
uchun explicit confirmation. `users/preferences.py` V1/legacy/JSON endpoint
save uchun user lock + monotonic `ai_preferences_version` (users0022),
A→B→A ham stale; no-op increment0. MemoryRepository confirmed clear faqat
tekshirilgan fact/legacy IDlarini o‘zgartiradi, keyingi insertlar saqlanadi.
Memory maintenance/trace va `build_usage_panel` yagona haqiqat; direct
admin/ORM/AI yozuvlari uchun global revision deb da’vo qilinmaydi.
Native forms/CSRF/PRG, bound preference dirty guard; private draft storage yo‘q.
Shared tabs flag holatiga ko‘ra legacy chegarasini bildiradi; teacher shell
saqlanadi. [Scope va dalil](frontend-v1/I5C-SETTINGS.md); AWS yoqilmagan.
I5b.2 `frontend_v1_auth` default OFF: register/closed, onboarding va reset
to‘rt bosqichi; canonical Django CSRF/session/token/form saqlandi. PR133
`75bba33` main’da; [scope](frontend-v1/I5B2-AUTH.md), AWS hali legacy.

I5d `frontend_v1_records` default OFF: certificates-list, learner attendance,
subscriptions, leaderboard, notifications va help. `users/frontend_v1_records.py`
canonical queryset/contextga presentation qo‘shadi; explicit GET filter,
stable paginated inbox, sanitized LegalPage, active_plan/receipt snapshot.
NotificationOpenView mavjud GETiga recipient-scoped CSRF POST qo‘shilgan:
read→same list/page/anchor PRG; V1 target-link alohida GET, read qilmaydi.
Legacy GET safe same-site redirect bilan qoladi. Read-all current recipient
unreadlarining barchasi, paginationdan qat’i nazar; UI scope’ni bildiradi.
Certificate detail/appendix legacy, billing writer va XP/access qoidasi
o‘zgarmadi. [Dalil va release chegarasi](frontend-v1/I5D-RECORDS-SUPPORT.md).

I4b AI port: `frontend_v1_ai_messenger` alohida default-OFF renderer.
`AIMessengerV1Mixin` existing AI viewga ulanadi; shared `messenger.mjs`
transporti va `messenger-ai.mjs` model/skill, feedback, context va explicit
retry presentationini boshqaradi. AI transcriptda ism/matn; amallar
long-press/right-click/Shift+F10/`⋯` orqali native dialogda.
History API `ai_runs` — faqat ruxsatli roomdagi o‘z userining joriy sahifa
promptlari uchun eng so‘nggi canonical run/status IDlari, raw error yo‘q.
Draft user/session/room/lesson bo‘yicha, retry receipt room bo‘yicha ajralgan.
Provider/quota/memory/task policy va human chat ko‘rinishi o‘zgarmagan.
[Lokal dalil, cheklov va release gate](frontend-v1/I4B-AI-MESSENGER.md).

I5a public adapteri `frontend/public_v1.py`: `frontend_v1_public` default OFF
home/about/catalog/detail/pricing/legal/blog/SIT uchun template tanlaydi.
Canonical query/access/publication/pricing va blog mutation endpointlari
o‘zgarmaydi; private/no-store, sanitized rich content va family-scoped
return links. `public-header.js` native compact menu keyboard/exit nazorati,
`public.js` explicit CSRF reactions (unknown no-retry) va unsent comment
warning; persistent comment draft emas. [Dalil](frontend-v1/I5A-PUBLIC.md).
2026-09-25 AWS `363ff95`da public/learning/lesson/teacher/human messenger
V1 override ON. Owner tasdiqlagan synthetic HTTPS/WSS oqim, 320/1280
browser va renderer rollback tekshirildi; sinov hisoblari faolsizlantirildi.
Real-device/owner kontenti qabuli ochiq. Hisob/settings, AI va ko‘chirilmagan
yuzalar legacy. [Public dalili](frontend-v1/R1-PUBLIC-RELEASE.md),
[ichki rollout](frontend-v1/R1-INTERNAL-RELEASE.md).

I1 kodi: `core/frontend_v1.py`dagi presentation-only mixin va LoginView
adapteri, `users.views`dagi existing dashboard/my-courses contexti.
`frontend_v1_learning` — `core/flags.py` registrida **default OFF**;
existing audited flag boshqaruvi orqali yoqiladi. OFF holatda legacy
template/assets qoladi; ON holatda faqat login/dashboard/my-courses
`templates/frontend_v1/` va `static/frontend_v1/`dan render bo‘ladi.

Auth/CSRF/safe-next, enrollment/access va progressning canonical manbasi
almashtirilmagan. Course CTA course/cohortni mavjud `course_study`ga beradi;
boshqa ko‘chmagan sahifalar legacy qoladi. Yangi DB model/migration,
prototype fixture/API yoki frontenddagi mustaqil biznes hisobi yo‘q.
Lokal kod borligi AWS deploy yoki release qabuli degani emas.
[Port rejasi](frontend-v1/README.md), [joriy dalil](frontend-v1/I1-LEARNING-SHELL.md),
[qabul jurnali](frontend-v1/PORT-LEDGER.md).

I2a: `frontend_v1_lesson` matn/video/materialli darsni, `frontend_v1_teacher`
ustoz dashboard/release’ni tanlaydi; ikkalasi default OFF. I2b lesson flagini
assignment/quizli darsga ham kengaytiradi; native CSRF POST/PRG va bound
errorlar, private attachment havolasi, review status va oxirgi quiz natijasi
`courses/frontend_v1_practice.py` + V1 partiallardan keladi. `practice.js`
faqat session/user/lesson/cohort/recordga scoped qoralama va submit guard;
fayl/CSRF/score browser storagega yozilmaydi, noaniq javob avtomatik yuborilmaydi.
`submission_service` explicit faol enrollmentni qayta tekshiradi; quiz IDlari
write oldidan validatsiya qilinadi. Quiz/assignment/review per-user lock va
transactionda; best-XP farqi ikki marta berilmaydi. Resubmit avvalgi bahoni
tozalaganda tegishli XPni ham qaytaradi; pending bir xil matn no-op.
I2b PR #122 main’da (`c8c3864`, final uch required CI PASS).
[I2b dalili](frontend-v1/I2B-PRACTICE.md).
I3a: teacher flag navbat va assignment reviewni ham tanlaydi. Presentation/form
`core/frontend_v1_review.py`da; haqiqiy qaror canonical servicega explicit
tasdiq va `expected_revision` bilan boradi. Student user-lock ostida revision
o‘zgargan bo‘lsa 409/no-write, bound izoh saqlanadi. Queue scope/pagination,
native PRG va scoped qoralama bor; durable operation receipt emas.
I3a PR #123 main’da (`4e48416`, final uch required CI PASS).
Exam detail I8b default-OFF `frontend_v1_exam_attempt` bilan V1ga tanlanadi;
ustoz exam review UI I8cgacha legacy.
[I3a dalili](frontend-v1/I3A-TEACHER-REVIEW.md).
I3b: teacher flag courses/cohorts/students/attendance rendererlarini ham
tanlaydi; ro‘yxatlar real scoped queryset, SQL pagination va count bilan.
`core/frontend_v1_attendance.py` native forma/PRG, `attendance_sheet_state`
roster/record HMAC revision, `save_attendance_sheet` atomic canonical row
writer adapteri. Cohort lock + tartibli user writes; eski varaq 409/no-write.
Bo‘sh belgi eski davomatni o‘chirmaydi, tarixdagi eng oxirgi sana saqlanadi.
V1da darsni ochish alohida release yo‘li; OFF legacy optional release saqlanadi.
Admin save sheet lockda qatnashadi, lekin uning avvalgi XP semantikasi
bu portda o‘zgartirilmagan. Native flash durable operation receipt emas.
[I3b dalili](frontend-v1/I3B-TEACHER-DIRECTORY.md).
Teacher release explicit POST cohort talab qiladi; query/body mismatch yoki
noma’lum guruh boshqa guruhga fallback qilmaydi, hatto flag OFF bo‘lsa ham.
V1da GET faqat confirmation tayyorlaydi, CSRF POST canonical release servisiga
boradi; majburiy target/first-drip tasdiqlari serverda ham tekshiriladi.
Completion optional allowlisted `tab`ni redirectda saqlaydi. Material havolasi
existing permission-checked endpoint; raw private storage URL ishlatilmaydi.

---

## 2. Tech stack

### Backend

| Qism | Texnologiya |
|---|---|
| Web framework | Django 6.0.8 |
| Local Python | venv Python 3.12.10 |
| Docker Python | `python:3.12-slim` (major/minor mos) |
| ASGI | Daphne 4.2.3 |
| WebSocket | Django Channels 4.3.2 |
| Tasks | Celery 5.6.2 |
| Local task mode | `memory://` broker + eager tasks |
| Shared cache / channel | Redis/Valkey via `REDIS_URL`, `VALKEY_URL` yoki component vars; non-local startup gate majburiy |
| DB local | SQLite `db.sqlite3` |
| Non-local DB | PostgreSQL; individual `DB_*` konfiguratsiyasi SSL talab qiladi, `DATABASE_URL` esa o‘z ulanish parametrlarini ishlatadi; compose PostgreSQL 16 + pgvector |
| Vector search | pgvector in prod, JSON/cosine fallback in code |
| Rich text | django-ckeditor-5 |
| Admin | Jazzmin + optional legacy `/admin/` (faqat `ENABLE_LEGACY_ADMIN=True` bo'lsa) |
| Storage | joriy local filesystem; S3-compatible adapter mavjud, pre-production'da o'chiq |
| Static | Whitenoise compressed static |

### AI

| Qism | Texnologiya |
|---|---|
| Joriy chat provider | `AI_CHAT_PROVIDER=gemini`; oddiy chat Gemini'ga boradi, Free tier API grounding hard-off |
| Qo'llab-quvvatlanadigan adapter | DigitalOcean Serverless Inference adapteri kodda bor, ammo `AI_ALLOW_DIGITALOCEAN=False` defaulti bilan owner admissionigacha provider factoryda fail-closed HOLD |
| Chat models | Primary `gemini-3.1-flash-lite`; temporary fallback `gemini-3.5-flash-lite`; free allowlist shu 2 ta, logical request maksimum 2 physical attempt. `gemini-2.5-flash-lite` retired va runtime'da rad etiladi |
| Embedding | `gemini-embedding-001`, 768 dimensions |
| Web search | Free tier'da Gemini `google_search` qat'iy o'chiq: explicit/medium so'rov ham bitta plain 3.1 Lite chat request bo'ladi va “live tekshira olmayman” qoidasi ishlaydi. Grounding faqat `AI_FREE_TIER_MODE=False` + explicit admission bilan qaytadi |
| Global supply | `AISupplyEvent` reservation/reconciliation + `AISupplyState` 429 cooldown; daily/minute request va daily token internal hard budget |
| Memory | structured `AIMemoryFact`, traces, summaries, semantic scoring |
| RAG | `LessonRAGChunk`, course/lesson scoped retrieval |

### Deployment

**Profil va qayd qilingan release:** 2026-08-14 DigitalOcean hosting, Spaces va
Serverless Inference bo‘yicha HOLD qarori saqlanadi; AWS tanlovi va keyingi
deploy dalili bundan alohida. AWS EC2 compose topologiyasi `deploy/`da;
so‘nggi qayd qilingan reliz yuqoridagi 2026-09-26 R2 dalilida. Hozirgi server
holati bu wiki orqali tasdiqlanmaydi. Lokal profil SQLite + filesystem +
LocMem/InMemory + eager tasks, Telegram `polling`; bot alohida
`python manage.py runbot` process’i. Kod/topologiya mavjudligi production
GO, owner qabuli yoki yangi deploy ruxsati emas.

**Procfile:**

```procfile
release: python manage.py migrate --noinput
web: daphne -b 0.0.0.0 -p $PORT --websocket-max-message-size 65536 --websocket-max-frame-size 65536 core.asgi:application
worker: celery -A core worker -l info
beat: celery -A core beat -l info
outbox: python manage.py telegram_outbox --loop
```

`Procfile` va `deploy/docker-compose.prod.yml`da doimiy outbox process’i bor.
Uning haqiqiy ishga tushgani va heartbeat’i har release tekshiruvida alohida
tasdiqlanadi; buyruqning mavjudligi xabar yetkazilganini isbotlamaydi.

**Dockerfile:**
- Base image: `python:3.12-slim`
- `ffmpeg` va PostgreSQL 16 klient vositalarini o‘rnatadi; `gcc`/`libpq-dev` image’ga qo‘shilmaydi
- Runs `collectstatic` with in-memory SQLite URL
- Starts Daphne on port 8080
- Root bo‘lmagan `azurelms` foydalanuvchisi (uid 10001) bilan ishlaydi

---

## 3. Django apps va mas'uliyat

### `users`

**Mas'uliyat:** Auth, profile, settings, dashboard, notifications, attendance views, exam shell URL'lari (`users/exam_urls.py`), certificates.

**Asosiy modellar:**
- `CustomUser` — email + telegram_id + total_xp + AI sozlamalari
- `UserOnboarding` — registration wizard javoblari
- `Notification`, `NotificationBroadcast`

**`CustomUser` AI sozlamalari:**

| Field | Choices |
|---|---|
| `ai_tone` | `friendly` (default), `formal`, `brief`, `detailed` |
| `ai_model` | Gemini model sluglari |
| `ai_memory_enabled` | memory retrieve/extract to'liq on/off |
| `ai_web_search_effort` | `light` (default), `medium`, `heavy` |

### `courses`

**Mas'uliyat:** Course catalog, lesson detail, assignment/quiz/exam lifecycle, certificate generation va gradient covers.

**Asosiy modellar:**
- `Course`, `Module`, `Lesson`
- `Assignment`, `AssignmentSubmission`
- `CohortLessonRelease`, `LessonProgress`
- `Quiz`, `Question`, `Choice`, `QuizAttempt`, `QuizAnswer`
- `Exam`, `ExamSection`, `ExamAttempt`, `ExamSectionAttemptState`, `ExamSectionReview`
- Reading engine: `ReadingPassage`, `ReadingTask`, `ReadingItem`, `ReadingOption`, `ReadingAcceptedAnswer`, `ReadingResponse`
- `StudentAnswer`, `Certificate`

**Muhim qoidalar:**
- `LessonProgress` enrollment'ga bog'lanadi
- Dashboard va ustoz ro‘yxatidagi progress `courses/progress_service.py`
  orqali a’zolikning joriy kursidagi `LessonProgress.is_completed` yozuvlarini
  sanaydi. Bot va Mini App web bilan bitta a’zolik ko‘rsatkichidan foydalanadi.
  Dashboard yig‘indisi faol a’zoliklardan olinadi. Davomat kurs progressiga
  qo‘shilmaydi. Darslar soni 0 bo‘lsa foiz aniqlanmagan.
- `CohortLessonRelease` cohort bo'yicha dars ochilgan/yopilganini boshqaradi
- `Course` certificate requirements (assignment approvals, lesson completion %, attendance %)
- `courses/policy_service.py` imtihonga kirish va sertifikat uchun bir xil davomat
  qoidasini ishlatadi. Kurs bo‘yicha davomat yozuvi yo‘q holatda foiz aniqlanmagan.
  Minimal talab 0% bo‘lsa, davomat shart emas. Musbat talab uchun yozuv va yetarli
  foiz shart. Bir kursning avvalgi guruhlaridagi yozuvlar ham hisoblanadi,
  to‘liq va qisman qatnashish avvalgidek qatnashilgan deb olinadi. Sertifikat
  va kurs natijasi tekshiruv amali qayta bajarilganda davomat yana tekshiriladi.
- `Lesson.video_url` YouTube embed URL'ga aylantiriladi (⚠️ owner embed bloklasa platforma majburlab ocholmaydi)
- Darsni ko'rish **va yozish** gate'i `courses/access_service.py::check_lesson_access`da canonical; web, bot va Mini App adapterlari yopiq darsni chetlab o'tmaydi
- Assignment review/progress notification qoidasi `courses/submission_service.py`da; XP yozuvi `users/xp.py::award_xp()` orqali bazada atomik bajariladi

### `classbook`

2026-12-14. Yangi Classbook sessiyasi mashqlar tartibi, yakun sozlamalari va o‘quvchilar
ro‘yxatini start tranzaksiyasida mahkamlaydi. Faol ruxsat qo‘shilish va javob vaqtida
qayta tekshiriladi. Qatnashgan o‘quvchining dalili qoladi. Kutilgan ro‘yxatdagi va
yakunda faol bo‘lgan o‘quvchiga qatnashmaganlik belgisi qo‘yiladi. CSV boshlang‘ich
ro‘yxat, check-in va yakuniy belgini ko‘rsatadi. Eski sessiyalarning boshlang‘ich
ro‘yxati mavjud bo‘lmasa, ekranda shu holat ko‘rsatiladi.
Yakunlangan darslarning hisoboti Classbook bosh sahifasidan ochiladi.

Frontend V1 preparation (2026-09-26): default-OFF `frontend_v1_classbook_preparation`
teacher home, mashq banki/create/edit va playbook rendererlarini tanlaydi.
V1 GET playbook yaratmaydi; native POST/CSRF/HMAC snapshot va explicit consent.
Additive classbook0003: Exercise/LessonPlaybook edit_revision; Exercise nullable
unique creation_key bitta formadan duplicate yaratishni to'sadi. Cohort→playbook
lock tartibi session_startga mos; view step amallari parent revisionni oshiradi.
Normal model save (admin/legacy ham) revisionni oshiradi; arbitrary bulk/direct
child writer uchun global CAS kafolati yo'q. Canonical ExerciseForm parser va
start_class_session qayta ishlatiladi, existing live snapshot o'zgarmaydi.
[Preparation scope/tests](frontend-v1/I9A-PREPARATION.md).

Frontend V1 live (2026-09-26): default-OFF `frontend_v1_classbook_live`
6 live/result rendererni tanlaydi; yangi migration yo'q. Explicit teacher
POST va locked lifecycle fingerprint, learner JSON submit/GET reconcile.
Canonical bir javob constraint/grader/davomat/release saqlanadi. Jonli writerlar
cohort→session→activity tartibida lock oladi. Matching/order/categorization
IDlari V1 transportda HMAC alias va secret permutation; snapshot o'zgarmaydi.
Frontend avtomatik navigatsiya/POST retry qilmaydi; qoralama faqat DOMda,
crash/reload recovery va durable exact-operation receipt emas.
[Scope/tests/release chegarasi](frontend-v1/I9B-LIVE.md), acceptance PR143da.

**Mas'uliyat:** jonli darsni bitta teacher control plane'dan boshqarish: playbook, Telegram davomat/material, turli mashqlar, avtomatik baholash, realtime leaderboard, yakuniy davomat/access/homework va natija eksporti.

**Asosiy modellar:**
- `Exercise` — 10 turdagi versionlangan mashq ta'rifi; media private storage'da
- `LessonPlaybook`, `PlaybookExercise` — cohort+dars uchun tayyor timeline
- `ActivityRun` — dars boshlangandagi immutable mashq snapshoti va reveal holati
- `StudentResponse` — bitta learner/activity javobi, server-side grading va tezlik bonusi
- `TelegramGroupDelivery` — guruh xabarlari uchun claim/lease/retry outbox

**Muhim qoidalar:**
- Classbook parallel davomat yoki release haqiqatini yaratmaydi: mavjud `bot.TelegramLessonSession`/`TelegramLessonCheckIn`, `cohorts.attendance_service`, `courses.release_service` va `Notification`→`TelegramOutbox`ni chaqiradi.
- Answer key faqat server snapshotida; public payload va submit javobida reveal oldidan score/key chiqmaydi.
- Teacher scope `core.access.teacher_cohort_queryset()` orqali default-deny; student faqat effective-active enrollment bilan kiradi; Channels socket har message'da accessni qayta tekshiradi.
- Realtime Channels asosiy tezkor adapter, HTTP polling uning mobil/network fallback'i.
- `/dars` va `/dars tugadi` tayyor Classbook playbook bo'lsa aynan shu orchestratorni chaqiradi; davomat posti adapter tomonidan bevosita yuborilganda duplicate group delivery yaratilmaydi.

### `cohorts`

Chekni tasdiqlashda delivery qoidasi guruhga yangi qabul ochiqligini, a’zolik
muzlatilganini, tarif mosligini va bo‘sh joyni amaldagi locklar ichida tekshiradi.
Qaror rad etilsa chek ko‘rib chiqish uchun saqlanadi. Kursga kirish va bildirishnoma
faqat muvaffaqiyatli qaror tranzaksiyasida paydo bo‘ladi.
Chek tasdig‘ini `cohorts/receipt_service.py` bitta bildirishnoma bilan yakunlaydi.
Ayni tasdiq sababli a’zolik faollashsa, status signali qo‘shimcha xabar
yaratmaydi. Telegram ulangan bo‘lsa, tasdiq xabari bitta yetkazish yozuviga ega.

**Mas'uliyat:** Cohort va guruhlar, enrollment status va payment lifecycle, checkout, attendance.

**Asosiy modellar:**
- `Cohort`, `Enrollment`, `EnrollmentTransition`
- `PaymentReceipt`, `Attendance`

**Enrollment status:**

| Status | Ma'no |
|---|---|
| `pending` | to'lov/ariza kutilmoqda |
| `active` | faol access |
| `expired` | to'lov muddati o'tgan |
| `frozen` | vaqtincha muzlatilgan |

**Access grace:** `ENROLLMENT_ACCESS_GRACE_DAYS = 2` — active enrollment'ning next payment deadline'i grace'dan oldin bo'lsa effective status `expired`'ga tushadi.

**Paid plan vs intent (2026-09-04):** `Enrollment.plan` — materialized tarif;
jonli haqiqat `active_plan()`da: tasdiqlangan chekning davri boshlanmaguncha
oldindan to'langan yangi tarif kuchga kirmaydi (#68). Tasdiqlashni kirishi
yopiq kutgan o'quvchi to'lagan kunlarini yo'qotmaydi (`granted_deadline`, #69).
`pending_plan` va `checkout_started_at` — to'lov niyati, entitlement/AI quota
manbai emas. `PaymentReceipt.plan` + code/name/price/discount/period
snapshotlari invoice tarixini saqlaydi. Oddiy save billing ustunlarini
qayta yoza olmaydi, tasdiqlangan chekni unverify/delete qilib bo'lmaydi.
Legacy tasdiqlangan cheklarda tarif qayd etilmagan bo'lishi mumkin;
hozirgi enrollment nomi bilan tarix taxmin qilinmaydi.

**Catalog + delivery (2026-09-04, `b5c2068`):** `Plan.is_available_for_purchase`
yangi sotuvlarni yopadi, mavjud active/expired a'zolarning o'z tarifini
yangilashini yoki huquq/quota/tarixini bekor qilmaydi. Uch yangi paket
economic/standard/intensive draft bo'lib seed qilinadi, AIPlanPolicy limitlari
mos ravishda 50k/300k, 100k/800k, 200k/1.5m. AI multi-course tanlovi o'zgarmadi:
eng oxirgi faol enrollmentning `active_plan()`i, yig'indi yoki maximum emas.

`Cohort.plan/capacity` format va sig'imni saqlaydi (60/8/3 maksimum,
konkret cohort kichikroq bo'lishi mumkin). Legacy guruhlar null/null,
ularga yangi delivery paketi sotilmaydi. `cohorts.delivery_service` tier
mosligi va active/expired occupancy guardlarini barcha write adapterlarga
beradi. Pending/chek upload joy olmaydi; approvalda course → cohort →
enrollment → plan/receipt locklari ostida qayta tekshiriladi. Full bo'lsa
chek pending qoladi va operatorga xato qaytadi; transfer ham shu guardni oladi.
To'lanmagan pending checkoutning guruhi to'lsa/yopilsa, GET mos bo'sh guruhni
faqat preview qiladi. POST/bot `transition_service.relocate_pending_checkout`
orqali eski yozuv/intentni muzlatadi/tozalaydi, yangi pending va auditli
transition yaratadi. Qarori kutilayotgan chek ko'chirilmaydi — avval owner
qarori kerak. Paid membership, invoice yoki boshqa tarif avtomatik ko'chmaydi.

Owner control surface `/backoffice/catalog/`, plan edit
`/backoffice/catalog/plans/<id>/`, cohort create/edit
`/backoffice/catalog/cohorts/new/` va `/backoffice/catalog/cohorts/<id>/`.
`subscriptions.catalog_service` form validation + audit + atomic write uchun
yagona nuqta; mavjud AI boshqaruv sahifasi quota editori bo'lib qoladi.
Yangi paketning premium xizmatlari/sotuv rollout'i hali gate'dan o'tmagan;
[implementation ledger](pricing-packages-plan.md) acceptance va chegaralarni saqlaydi.

### `messenger`

**Mas'uliyat:** Chat rooms (AI/group/tutor), WebSocket real-time messaging, room list, pin/unread state, attachments, edit/delete, AI feedback, AI response run telemetry, memory DB models, RAG chunks.

**Asosiy modellar:**
- `ChatRoom`, `Message`, `ChatRoomUserState`
- `AILongTermMemory` (legacy), `AIMemoryFact`, `AIMemoryTrace`, `AIConversationSummary`
- `AIResponseRun`, `LessonRAGChunk`, `AIFeedback`

**Room types:**

| Type | Behavior |
|---|---|
| `ai` | 1 user + Azure AI, AI har user xabariga javob beradi |
| `group` | cohort chat, `@azure` mention bo'lsa AI ham javob beradi |
| `private` | tutor/student 1:1 chat |

### `ai/` (package, Django app emas)

AI stack'ning asosiy package'i. To'liq batafsil 5-bo'limda.

```text
ai/
├── agent/    engine.py, types.py
├── memory/   evaluation, extractor, policy, repository, retriever, semantic, service, summarizer, types
├── prompts/  builder.py
├── providers/ gemini.py, digitalocean.py, provider factory
├── rag/      context.py
├── skills/   registry.py + 14 ta SKILL.md
└── tools/    context.py
```

### `aicontrol`

**Joriy mas'uliyat:** per-user AI token allowance va project-wide remote supply siyosati/admin amallari. `AISettings` per-user defaultlar bilan birga global supply enforcement, daily/minute request, daily token, cooldown, guest/heavy switchlarini saqlaydi. `AIPlanPolicy`, `AIUserAllowance`, `AIUsageResetEvent` product allowance/auditini; `AISupplyEvent` har logical remote call reservation/reconciliation'sini; `AISupplyState` global provider circuit'ini saqlaydi.

**Joriy UI:** `/backoffice/ai-control/` token usage, global/plan limit va reset/bonusni boshqaradi; blocked userlar sonini ko'rsatadi, lekin shu sahifada per-user block mutation'i yo'q. Per-user blok amali bot yoki admin orqali. `default_model` va `default_effort` modelda saqlanadi, ammo runtime provider ularni o'qimaydi va template ularni edit input sifatida render qilmaydi.

**Joriy Control Center foundation (2026-08-14):** owner-only `/backoffice/control/` `core/control_center/`dagi bitta read-only capability registry va snapshot servisidan foydalanadi. DB, cache, Channels, Celery config, Telegram outbox, media, AI provider/effective token policy, RAG, security va release identity GREEN/AMBER/RED sabab bilan ko'rinadi. AI probe free-tier/DO admission, supply enforcement, daily request/token va minute request used/limit/remaining, attempt/event holati va cooldownni ham ko'rsatadi. Shu snapshot terminalda `python manage.py system_audit [--json] [--fail-on red|amber|never]` orqali ishlaydi; web va CLI alohida health mantiq yozmaydi.

**Audit kontrakti:** audited owner mutationlari append-only `aicontrol.SystemAuditEvent` ledgeriga yoziladi (`core/audit.py` yagona yozish nuqtasi; maxfiy kalitlar maskalanadi; model darajasida o'zgartirib/o'chirib bo'lmaydi). Kill switch, brend/landing, flag, runtime sozlamalari va design yozuvchilari shu yo‘lni ishlatadi. Bu barcha eski mutation yuzalari retrofit qilingan degani emas.

**Koddagi chegarasi (2026-10-13):** Control Center kill switch, AI circuit cooldown reseti, brend/landing, umumiy feature flag override'lari va AI narx snapshotlarini sabab + tasdiq + append-only audit bilan boshqaradi. `SystemAuditEvent`, `WorkerHeartbeat`, `ReleaseRecord`, backup/media-backup/email/memory probe'lari, `core/flags.py` va `core/ai_cost.py` mavjud. `core/release_service.py::record_current_release` va `manage.py record_release` aniq SHA/migration/gate natijasini yozadi; avtomatik production GO bermaydi. **Ochiq chegaralar:** A9 AI quality/cost release gate hamda eski `backoffice_ai_control` settings/policy writerlari va `AISettingsAdmin` uchun A2 sabab/tasdiq/audit retrofit’i. Owner-only bo‘lish bu audit qarzini yopmaydi. `/backoffice/ai-control/` alohida compatibility sahifa bo‘lib qoladi.

**2026-08-14 A8 historical baseline:** **`IMPLEMENTED/TESTED — LOCAL REGRESSION GREEN`**. O'sha sanadagi supply/provider/caller target testlari va provider credential/env-file loading o'chirilgan full suite 527/527 o'tgan; local `system_audit` 10/10 GREEN. Keyin SQLite contention testi va GitHub Actions'dagi haqiqiy PostgreSQL `FOR UPDATE` integration ishi qo'shilib, ikki backend proofi yopildi. K11ning keyingi tuzatishlari va qolgan OS-process dalili pastdagi release chegaralarida ajratilgan. 2026-08-14 `AzureAI` Free-tier AI Studio snapshoti: 3.1 Flash Lite `15 RPM / 250K input TPM / 500 RPD`; 3.7 Flash `5 RPM / 250K input TPM / 20 RPD`. Tashqi quota account/project holatiga bog'liq va dynamic.

**B3.1 (2026-12-11):** `/backoffice/ai-control/` zalvorli o‘zgarishlarni sabab,
oldindan ko‘rish va tasdiq bilan qabul qiladi. `aicontrol/control_service.py`
tasdiqning egasi, amali va reviziyasini tekshiradi. `AISettings` qatori qulfi
ostida yozadi va `SystemAuditEvent.idempotency_key` orqali takrorni to‘xtatadi.
Reset/bonus `aicontrol.service.apply_reset_event` orqali ishlaydi. Qamrovga
avvalgi qoida bo‘yicha so‘nggi haftada AI ishlatgan yoki AI kvota yozuvi bor
foydalanuvchilar tushadi. Admin AI yozuvlari ko‘rish uchun, bot o‘zgarishlarni
vebga yo‘naltiradi. Control Center AI holatini yozuvsiz o‘qiydi.

### `subscriptions`

**Mas'uliyat:** Pricing plans, plan features, promo campaigns, promo codes, redemptions.

**Asosiy modellar:** `Plan`, `PlanFeature`, `PromoCampaign`, `PromoCode`, `PromoRedemption`

**Promo qo'llab-quvvatlaydi:**
- percent/fixed/set-price discounts
- campaign status, max redemption limits
- assigned user-specific codes
- first purchase / renewal behavior
- plan/course/cohort scoping

### `frontend`

**Mas'uliyat:** Landing/about page content, site settings, navigation items, legal pages, auth page settings.

**Singleton pattern:** `LandingPage`, `AboutPage`, `SiteSettings`, `AuthPageSettings`, `LegalPage`.

**Landing to'liq admin nazorati (2026-07-27):** `templates/index.html` (bosh sahifa) endi kontentini to'liq admin modellaridan oladi — ilgari v2 redizayn deyarli hammasini hardcode qilgan edi. Manbalar: `LandingPage` singleton (rail, hero, demo dashboard, daraja yo'li/AI/imtihon/sertifikat sarlavha va demo matnlari, pastki CTA/footer — ~50 maydon), child modellar `LandingLevelStage` (daraja bosqichlari), `LandingAIFeature` (AI xususiyatlari), `LandingExamSkill` (imtihon kartalari), `Statistic` (animatsiyali `numeric_value`/`suffix`/`decimals`), footer ustunlari `LandingNavItem` (`footer_*_links`), brend `SiteSettings`. Migratsiya `0020` joriy nusxani seed qiladi. Faqat demo dashboard sidebar navi va PATH jadval sarlavhalari ataylab statik (strukturaviy chrome).

**Bosh sahifa va to‘lov sozlamalari (2026-12-13).** `LandingPage` va
`LandingProcessStep` jonli bosh sahifa manbasi. `LandingRevision` qaytarish
uchun tasdiqlangan qiymatlarni saqlaydi. Owner `/backoffice/landing/` va
`/backoffice/landing/media/` orqali tahrirlaydi. Matn namunasi ayni public
rendererda, fayl namunasi brauzerda ishlaydi. Eski saqlangan fayllar
qaytarish uchun saqlanadi. `/backoffice/site-settings/` aloqa va to‘lovni
`SiteSettings`ga yozadi. Legacy checkout, V1 checkout, Telegram va reliz
tekshiruvi `frontend/payment_details.py`dan bir xil rekvizit oladi.

**Lojuvard ochiq sahifalar (2026-12-29).** `public_lojuvard_v1` (default OFF) V1 ustida turadi va
editorial/CALM’dan ustun. Shablonlar `templates/frontend_v1/lojuvard/`, uslub `lojuvard.css`
(`home-blocks.css` ustida). Kirish sahifalari uchun `frontend_v1_auth` ham kerak. Ularning
shablonlari `lojuvard/auth/`da (`AuthV1Mixin.get_template_names` tanlaydi), uslubi `lojuvard-auth.css`da. Bosh sahifaga ta’sir
qilmaydi: `classic_home_renderer` uni bu flagsiz hisoblaydi. Menyu va footer bosh sahifa bilan umumiy.

**Bosh sahifa bloklari (2026-12-29).** `public_home_blocks_v1` va
`frontend_v1_public` yoqilganda bosh sahifa bloklardan chiziladi. Blok turlari,
maydonlari va tekshiruvi `frontend/home_blocks.py`da. Yagona yozuv yo‘li
`frontend/home_service.py`: `HomePageState` qoralamani va `revision`ni,
`HomePageVersion` o‘zgarmas nashrlarni, `HomePageImage` rasmlarni saqlaydi.
Nashr sabab, tasdiq va `home_page.publish` auditini talab qiladi. Tarixdagi
nashr avval qoralamaga tushadi. Sayt ham, namuna ham `frontend/home_page.py`
orqali bir xil shablondan chiziladi. Kurs, narx, guruh sanasi, ustoz,
qo‘llanma, raqam va fikrlar blokka yozilmaydi, o‘z domenidan o‘qiladi.
Ma’lumoti yo‘q blok saytda chiqmaydi. `LandingPage` va
`/backoffice/landing/` oldingi rendererlarga xizmat qiladi.

**Arizalar (2026-12-29).** `HomeLead` bosh sahifa formasidan kelgan ism, telefon
va kursni saqlaydi. Yagona yozuv yo‘li `frontend/lead_service.py`, ochiq manzil
`/ariza/`, boshqaruv `core/backoffice_leads.py`. Forma faqat nashrda ariza bloki
ko‘rinib turganda qabul qiladi, JavaScript’siz ham ishlaydi. Bir telefon va kurs
uchun bitta yangi ariza turadi, buni baza cheklovi ushlaydi. IP chegarasi
ro‘yxatdan o‘tish urinishlari sozlamasidan olinadi. Ism, telefon va eslatma
audit, bildirishnoma va Telegram matniga yozilmaydi. Ko‘rish va holatni
o‘zgartirish `learner_pii_view` ruxsatini, o‘chirish superuserni talab qiladi.
`joined` holati belgi xolos, hisob yoki enrollment yaratmaydi.
SIT so‘rovlari (`sit`) alohida: ular hisob va universitetga bog‘langan.

**Forma elementlari (2026-12-13).** Web sahifalari, imtihon va Telegram
Mini App shablonlari `static/css/form-controls.css`dagi umumiy uslubdan
foydalanadi. Sahifaning maxsus klasslari ustun turadi. Yangi backoffice
formalarida yorliq, yordam matni va xatolar uchun
`templates/backoffice/editor_field.html` ishlatiladi. Tugmalar uchun
amaldagi sahifa komponentlaridan foydalaniladi.

**Brend assetlari (2026-07-22):** `SiteSettings` to'rtta rasm maydonini saqlaydi — `logo_image` (yorug' fon wordmark), `logo_dark_image` (qorong'i fon wordmark), `logo_mark_image` (ixcham kvadrat belgi), `favicon_image`. Rasm bo'lmasa `logo_mark_text` + `brand_name` matnli fallback ishlaydi. Barcha logo yuzalari `templates/components/brand_logo.html` canonical adapteri orqali o'qiydi (`use_wordmark`, `dark`, `mark_only`, `mark_class`, `name_class`, `image_class` parametrlari); favicon uchun `templates/components/brand_favicon.html`. Qiymatlar global `frontend.context_processors.site_settings_context` orqali `site_settings` nomida yetkaziladi. `core.test_brand_control.BrandSurfaceContractTests` yangi shell canonical komponentni chetlab o'tsa testni yiqitadi.

### `blog`

`blog.editorial_service` post egasi yoki superuserning tahririni post qulfida
saqlaydi va reviziyani tekshiradi. Ishchi qoralama public sahifadan alohida.
Nashr harakati, qoralama va tiklash `BlogPostVersion` jadvaliga yoziladi.
Eski maqolaning mavjud matni birinchi tahrirda tarixga olinadi.

**Mas'uliyat:** Public blog list/detail, staff-only blog studio, tags, views/read tracking, claps, comments va likes.

**Asosiy modellar:** `BlogHomeSettings`, `BlogTag`, `BlogPost`, `BlogPostRead`, `BlogPostClap`, `BlogComment`, `BlogCommentLike`

### `sit`

`sit.inquiry_service` nashrdagi universitet va ixtiyoriy faol dastur bo‘yicha
murojaat oladi. 24 soat ichidagi bir xil ochiq murojaat qaytariladi. Alohida yuborish
kaliti, holat hodisalari va bildirishnomalar bir tranzaksiyada yoziladi.
So‘rovchi o‘z murojaati va javoblarini ko‘radi hamda ochiq murojaatini bekor
qilishi mumkin. Egasi boshqaruv panelida holatni o‘zgartiradi va javob yozadi.
Universitet va dastur nomlari murojaat paytidagi shaklda saqlanadi.

**Mas'uliyat:** Study in Turkey public portali — Turkiya universitetlari katalogi, fakultet/dastur/kontrakt ma'lumotlari, qabul holati, hujjatlar, e'lonlar va bilim bazasi.

**Asosiy modellar:**
- `University` — universitet identity, shahar/tur, qabul holati, kontrakt minimumi, nashr va source verification
- `UniversityFaculty` → `UniversityProgram` — fakultet, daraja, ta'lim tili, davomiylik va kontrakt
- `UniversityPreparationCourse`, `UniversityRequirement`, `UniversityDocument`, `UniversityServiceItem`, `UniversityMedia`
- `Announcement`, `KnowledgeArticle`

**Public contract:** faqat `is_published=True` universitet va qo'llanmalar ko'rinadi. Nashr qilish uchun rasmiy `source_url` va `last_verified_on` majburiy; bu vaqtga sezgir qabul/narx ma'lumotini manbasiz chiqarishni bloklaydi. Katalog `q`, universitet turi, shahar, til, daraja, narx va qabul holati bo'yicha server-side filter qiladi. Runtime `templates/sit/`, `static/css/sit.css`, `static/js/sit-theme.js`; eski lokal prototiplar source of truth emas va repository'da saqlanmaydi.

### `bot`

**Mas'uliyat:** Telegram webhook/polling, account linking, student workspace, attendance, lesson/assignment/quiz oqimlari, payment receipt, notification outbox, AI va Mini App adapterlari.

**Asosiy modellar:** `TelegramLessonSession`, `TelegramLessonCheckIn`, `TelegramOutbox`, `BotPendingAction`, `BotGuest`, broadcast/payment yordamchi holatlari.

**Commands:**
- `python manage.py runbot` (polling)
- `python manage.py setwebhook` (production)
- `python manage.py telegram_outbox --loop` (notification DM va Classbook outbox worker; `Procfile` va production compose'da alohida process)

### `gamification`

**Mas'uliyat:** Levels, badges, earned badges, certificate-like gamification records.

**Asosiy modellar:** `Level`, `Badge`, `EarnedBadge`, `Certificate`

**O'quv seriyasi (streak) — 2026-07-23:** `users.LearnerStreak` (OneToOne) o'quvchining kunlik faollik seriyasini saqlaydi. Seriya DAVOMATDAN emas, o'quvchining o'z tashabbusi bilan qilgan **kunlik malakali o'quv harakatidan** oshadi (dars tugatish, quiz/vazifa topshirish, imtihon urinishi, present/partial davomat). Yagona canonical yozuv nuqtasi — `users.streak.record_activity`; adapterlar faqat shuni chaqiradi. Kun asosida idempotent; freeze bir kunlik bo'shliqni qoplaydi. `CustomUser.streak_days` property jonli qiymat beradi (buzilgan bo'lsa 0). Undash: `users.streak_nudge` mascot bildirishnomalari (holat × kun vaqti xabar banki `users.streak_messages`), Celery beat `users.tasks.run_streak_nudges` (kechqurun, `ENABLE_STREAK_NUDGE_BEAT`). Kunlik bitta streak bildirishnomasi event-bound: harakatdan keyin joyida tabrikка aylanadi va ro'yxat tepasiga chiqadi. `Notification.CATEGORY_STREAK` shu turdagi bildirishnomalar uchun.

### `core/` (project settings + backoffice)

**Mas'uliyat:** Django project settings, URLs, ASGI/WSGI, Celery config, **yashirin backoffice views**.

**Asosiy fayllar:** `settings.py`, `urls.py`, `asgi.py`, `wsgi.py`, `celery.py`, `views.py` (backoffice), `custom_storage.py`, `access.py`, `entitlements.py`, `audit.py`, `flags.py`, `ai_cost.py`, `content_seed.py`.

**Canonical contractlar:** `core/access.py` teacher course/cohort scope'ini, `core/entitlements.py` enrollment + plan capabilitylarini, `core/audit.py` owner mutation ledgerini boshqaradi. `core/content_seed.py` namuna kontentni yaratadi; egalik `core.SeededRecord` bilan isbotlanadi, shuning uchun `seed_content --wipe` nomi mos tushgan begona ma'lumotni o'chirmaydi.

---

## 4. Foydalanuvchi oqimlari

### 4.1 Visitor → Student

1. Visitor landing/course/pricing/blog sahifalarni ko'radi.
2. `users/register/` orqali ro'yxatdan o'tadi. Telegram deep-link va bot telefon-kontakti ham hisob ochadi; uchala kanal `users/registration_policy.py::can_create_account` yagona qaroridan o'tadi (`public_registration` OFF — hech qaysi kanal yangi akkaunt yaratmaydi, Mini App hech qachon yaratmaydi). Mavjud identity faqat faol bo'lsa kiradi yoki Telegramni ulaydi (`existing_identity_may_continue`).
3. `UserOnboarding` javoblari saqlanishi mumkin.
4. Login bo'lgach `dashboard`'ga yo'naltiriladi.

### 4.2 Checkout / Enrollment

1. User pricing yoki course detail'dan checkout'ga o'tadi.
2. `cohorts.checkout_view` course uchun default yoki tanlangan cohortni topadi.
3. Plan/promo tanlanadi; bu faol tarifni o'zgartirmaydi. Davr hisobi `cohorts.checkout_service.checkout_period`da.
4. `subscriptions.promo_service.create_checkout_receipt_with_promo` pending niyat, immutable invoice snapshot va promo reservationni atomik yozadi.
5. Operator web backoffice yoki bot orqali `cohorts.receipt_service`da tasdiqlaydi/rad etadi; enrollment → receipt lock tartibi qaror, audit va notificationni bir marta bajaradi.
6. Tasdiqda `Enrollment` active bo'ladi va aynan receipt tarifi aktivlashadi; pending niyat tozalanadi. Rad etish faol tarifga tegmaydi va promo bandini bo'shatadi.
7. `messenger.signals.setup_student_chats` orqali student chat access sync qilinadi.
8. Student group/tutor/AI room'larda ko'rina boshlaydi.

### 4.3 Learning

1. Student course detail'dan `course_study`'ga kiradi.
2. Birinchi accessible lesson topiladi.
3. `LessonDetailView.dispatch` active enrollment'ni tekshiradi.
4. Lesson release map orqali locked/unlocked state chiqadi.
5. Lesson'ga kirish `LessonProgress`'ni completed qilishi mumkin.
6. Student: video, lesson content, assignment, quiz, AI savol.

### 4.4 Assignment

1. Student lesson ichida assignment answer/attachment yuboradi.
2. `AssignmentSubmission` unique `(assignment, student)`.
3. Teacher/admin review qiladi.
4. Status: `pending`, `approved`, `needs_revision`.
5. `awarded_xp` orqali XP berilishi mumkin.

### 4.5 Quiz

1. Lesson quizlari `Quiz`, `Question`, `Choice` orqali tuziladi.
2. Student javoblarni submit qiladi.
3. `QuizAttempt` va `QuizAnswer` saqlanadi.
4. Score/XP hisoblanadi.

### 4.6 Exam (IELTS-like)

Bo'limlar: listening, reading, writing, speaking.

1. Student exam detail'ga kiradi.
2. `StartExamView` attempt yaratadi yoki davom ettiradi.
3. Section state endpoint'lari timer/section progress'ni beradi.
4. Javoblar `SaveExamAnswerView` orqali saqlanadi.
5. Review flag toggle bo'lishi mumkin.
6. Blur warning loglanadi.
7. Submit exam yakunlaydi.
8. Result/review/certificate views ishlaydi.

**I8a publication — 2026-09-26:** owner qarori bilan o‘quvchi faqat
tasdiqlangan ball/izohni ko‘radi. `ExamAttempt.finalize_review` canonical
formulani o‘zgartirmay, shu transactionda `ExamResultPublication`ga oxirgi
tasdiqlangan projectionni yozadi (courses0021, additive, backfill yo‘q).
Teacher draft save bu projectionni o‘zgartirmaydi; republish yangilaydi.
`courses.exam_publication.learner_result` V1/legacy result, markaz va public
appendixning yagona read policy’si. Eski approved aggregate qoladi, nusxasi
yo‘q mutable tafsilotlar yashiriladi. Default-OFF `frontend_v1_exams` faqat
markaz/result rendereri; privacy flagdan mustaqil. Teacher review UI legacy.
`?retake=1` eligible failed attemptning shartlarini GET orqali yozuvsiz
ochadi; start POST canonical entry policy/limitni qayta tekshiradi.

**I8b attempt — 2026-09-26:** mustaqil default-OFF `frontend_v1_exam_attempt`,
`courses.exam_attempt_v1` state/action adapteri `/courses/<course>/exam/<exam>/api/v1/`.
Explicit savol Save; mavjud Question/Reading/private-audio/listen/submit writerlar.
Additive courses0022: attempt input_revision/answer_versions + ExamActionReceipt
identity/hash ledger. User/attempt row lock, stale409, duplicate UUID no-repeat;
GET receipt missing hali unknown. Additive courses0023 `ExamActionGate`
unique(student,exam) server-issued UUID epoch: flag-ON authorized GET bitta
slot ajratadi, POST ajratmaydi. Explicit reconcile applied receiptni o‘qiydi
yoki epochni almashtirib barcha eski-epoch kechikkan yozuvlarni to‘sadi;
cancelled receipt INSERT yo‘q. OFFda faqat existing slot reconcile qilinadi.
Legacy answer/flag/upload writerlari ham revisionni
oshiradi; baholash formulasi va publication alohida. HMAC-scoped session text
draft, credentials/file bytes yo‘q, logout cleanup; dirty/stale/unknown finishni
bloklaydi. Server remaining snapshot, client clock submit qilmaydi.
Flag OFF mutationlarni yopadi, receipt/state va identity reconciliation qoladi;
schema migration OFFda ham kerak. Native mic/AWS release alohida.
V1 listening same-origin HTTP(S), preload ready bo‘lmaguncha limit POST yo‘q;
POST source URLni qayta solishtiradi. Tashqi originlar/proxy yo‘q. V1 attempt
HTML `media-src 'self' blob:` (local speaking preview), global/legacy CSP self
bo‘lib qoladi. Mini App frame override boshqa per-response direktivani saqlaydi.
Canonical reading save configured multi-select maximumni va disabled
review-flagni enforce qiladi; V1 ham shu task settinglarini ko‘rsatadi.

### 4.7 Messenger

Uch asosiy tajriba: AI suhbat, group chat, tutor/private chat.

**HTTP endpoints:** room list, messages fetch, pin/unpin, upload attachment, edit/delete, feedback.

**WebSocket endpoint:** `ws/chat/<room_id>/`

**Frontend V1 human port (2026-09-25):** default-OFF
`frontend_v1_messenger` group/tutor uchun approved Messenger B rendererini
tanlaydi (`templates/frontend_v1/messenger.html`). `?room=ID` faqat shu
turdagi canonical ruxsatli xonani tanlaydi; AI legacy qoladi. History API
latest100 contractiga optional `before=ID` pagination va room-scoped
`message=ID` lookup qo‘shilgan. Edit/delete optional signed `revision`
preconditionni atomic row lock ostida tekshiradi (stale409); legacy
clients uchun parametr majburiy emas. Consumer endi read-only ochiq
socketga broadcast berishdan oldin ham fresh accessni tekshiradi (4403).
Staff membership student enrollment sync bilan o‘chirilmaydi. UI rollback
flag orqali, xabar/fayl o‘chirilmaydi; [qabul dalili](frontend-v1/I4A-HUMAN-MESSENGER.md).

**Client send payload:**

```json
{
  "action": "message",
  "message": "Savol matni",
  "context_lesson_id": 123,
  "ai_skill": "lesson_explainer",
  "client_message_id": "client-generated-id"
}
```

**AI retry payload:**

```json
{
  "action": "retry_ai_response",
  "user_message_id": 456
}
```

**Server event types:**

| Event | Maqsad |
|---|---|
| `message` | yangi chat message |
| `message_update` | edit/delete/update |
| `ai_status` | AI running/succeeded/failed state |

### 4.8 AI Chat

```text
WebSocket receive
  → Message create
  → room group echo
  → if room_type == ai or text contains @azure
  → generate_ai_response Celery task
  → AIResponseRun idempotency check/create
  → main provider supply pre-reservation
  → AIEngine.generate_reply
      → memory/RAG auxiliary calls (supply-gated, fail-soft)
      → reserved provider call + reconciliation
  → Message create is_ai_response=True
  → AIResponseRun succeeded/fallback/failed
  → broadcast AI message + status
```

AI room nomi birinchi prompt'dan avtomatik o'zgarishi mumkin (`maybe_name_ai_room_from_first_prompt`).

### 4.9 Telegram bot integratsiyasi

- F0–F9 va Mini App foundation kod/testlarda mavjud: account linking, role-aware menyu, attendance, course/lesson/assignment/quiz oqimlari, checkout/admin bildirishnomalari, broadcast va AI boshqaruvlari.
- Local’da polling default. Non-local webhook/secret va doimiy outbox process’i uchun kod va deploy konfiguratsiyasi mavjud; real bot/delivery readiness’i tegishli release smoke’ida tekshiriladi. Lokal test real Telegram sign-off o‘rnini bosmaydi.
- Teacher webdan `Darsni boshlash` yoki botdan `/dars N` qiladi → `TelegramLessonSession` yaratiladi; tayyor Classbook playbook activity snapshotlarini va material outboxini yaratadi; talabalar check-in yoki mashq orqali `TelegramLessonCheckIn` oladi. `/dars tugadi` ham Classbook finish servisidan o'tib, natijani LMS `Attendance`, lesson release va homeworkga bog'laydi.
- Individual `Notification` DM'lari va Classbook `TelegramGroupDelivery` guruh xabarlari bitta `telegram-outbox` worker/heartbeat va Control Center probe'i orqali kuzatiladi.
- Multi-step assignment/quiz holati DB'dagi `BotPendingAction` orqali restart-safe saqlanadi.
- Guest AI demo `AISettings.guest_demo_enabled=False` bilan default-off va 5 savol counteriga ega. Owner yoqsa `bot/services.py` slotni provider chaqiruvidan **oldin** limitli shartli `UPDATE` bilan band qiladi; yiqilgan chaqiruvda slot qaytariladi. Remote call `AISupplyEvent.CALL_BOT_GUEST` orqali global pre-reservation/reconciliation’dan o‘tadi; injected provider faqat test seam’i. Bu provider javobidan keyin hisoblagich oshirishning eski poygasi emas; alohida OS-process concurrency dalili K11da ochiq.

### 4.10 Backoffice

**BACKOFFICE-02 birgalikdagi tekshiruv (B2.6, 2026-10-13):** o‘nta lokal
ssenariy PASS. Qidiruvdan kontekstli imtihon tabiga o‘tish va undan qaytishda
signed return saqlanadi; mobile native invalid o‘z panelini ochadi; practice
CKEditor toolbar kattalashtirilgan matnda o‘raladi. Writer/model/migration
o‘zgarmadi. Primary 23 GET smoke’da 149 jadval/1316 qator va 3 media fayli
hashlari teng. Owner/native/AT va production qabuli alohida ochiq.
[B2.6 dalili](frontend-v1/BACKOFFICE-02-STAGE-6.md).

**Eski formalar dizayni (B2.5, 2026-10-13):** mavjud design runtime
exam/library/plan/cohort/blog/SIT `.bo-editor` ildizlarida typography,
button/field/card geometry va density qiymatlarini o‘qiydi. Yangi schema
yoki writer yo‘q. Oddiy ustaxonada Maydonlar shakli va inert Boshqaruv
formasi namunasi bor; preview ham shared runtime CSSni ishlatadi.
Default fallback ikki qobiqda saqlanadi; print/vendor controls scope tashqarisida.
[B2.5 shartnoma va tekshiruv holati](frontend-v1/BACKOFFICE-02-STAGE-5.md).

**O‘quvchi natijalari va bildirishnomalar (B2.4, 2026-10-13):** mavjud
support kartasida `topic=access|results|delivery`. `student_support_results.py`
fresh staff/student/course/lesson scope bilan assignment, quiz va exam tarixini
6 tadan o‘qiydi; exam bali canonical `exam_publication.learner_result`dan,
draft feedback chiqarilmaydi. `student_support_delivery.py` fresh owner-only,
Notification’da course FK yo‘qligi sabab hisob bo‘yicha 10 tadan; all/failed
filtri, alohida sayt/o‘qilgan/Telegram holati, current pause/quiet-hours va
o‘zgargan yuborish manzili izohi. Body/error/Telegram ID supportga chiqmaydi.
`student_support_return.py` actor/session/obyektga bog‘langan token bilan
review/replaydan ayni mavzu/filtr/sahifaga qaytaradi; upstream search token
URLda, recent’da faqat ID/enumlar. Dead-letter `student` + `notification`
filtri GET va forma tanlovini aniq DM bilan chegaralaydi; mavjud replay,
tasdiq va audit saqlanadi. Support GET baho/progress/attempt/read/yuborish
yozmaydi; qarorlar mavjud writerlarda. Mavjud support flagi va exam review
renderer gate’i qo‘llanadi, yangi migration/flag/provider yo‘q.
[B2.4 shartnoma va tekshiruv holati](frontend-v1/BACKOFFICE-02-STAGE-4.md).

**Topish va davom ettirish (2026-10-13):** mavjud `backoffice_unified_navigation`
gate’i ortida `/backoffice/workspace/search/` kurs/dars/o‘quvchi va ruxsatli
bo‘limlar uchun GET qidiruv. `core/backoffice_search.py` fresh actor va
canonical scope bilan bounded COUNT/slice; nom va ota nomi, contact/body yo‘q.
`backoffice_return.py` actor/session-bound signed list tokenini faqat
allowlisted mahalliy sahifalar orqali o‘tkazadi. `backoffice_recent.py`
successful GET’da session-only oxirgi uch ID/selectionni qayd etadi; home
ruxsat va jonli nomlarni qayta o‘qiydi. Qidiruv matni recent’da saqlanmaydi.
Search/list qaytish, selected lesson, course settings, practice va support
selector konteksti URLda saqlanadi. Yangi migration/provider/business writer
yo‘q. [B2.3 shartnoma va dalil](frontend-v1/BACKOFFICE-02-STAGE-3.md).

**Dars topshirig‘i va oddiy test (2026-10-13):** `backoffice_practice_authoring`
default OFF, lokal ON. `/backoffice/workspace/courses/<course>/lessons/<lesson>/`
ostida `assignments/new/`, `assignments/<id>/`, `quizzes/new/`, `quizzes/<id>/`.
`core/backoffice_practice.py` + `practice_forms.py` HTTP adapteri;
`courses/authoring_service.py` assignment/quiz/tree writer va pure preview
validatsiyasini boshqaradi. Actor/scope/signed snapshot, atomik audit va
any-submission/attempt read-only; `submission_service` ota yozuvni learner
write’dan oldin qulflaydi va yangidan o‘qiydi. SessionStorage qoralama va
inert preview haqiqiy draft/publish lifecycle emas. Exam/aralash eski quiz
avtomatik aylantirilmaydi. Migration/provider yo‘q. [B2.2 dalili](frontend-v1/BACKOFFICE-02-STAGE-2.md).

**Kurs ish maydoni (2026-10-10):** `backoffice_course_workspace` default-OFF flag
ortida `/backoffice/workspace/`, `/courses/`, `/courses/new/`,
`/courses/<id>/` va `/courses/<id>/settings/` (barchasi workspace prefiksida).
`core/backoffice_workspace.py` + `workspace_forms.py` alohida Boshqaruv shellini
beradi; `courses/authoring_service.py` kurs/modul/dars yaratish/tahrirlash,
modul tartibi, scope, transaction, HMAC stale snapshot va auditni boshqaradi.
Materiallar existing library services; release existing teacher confirmationga
aniq cohort+lesson havolasi. GET dashboard/kurs ro‘yxati flag ON payti shu yerga
yo‘naltiriladi; eski POST/deep linklar saqlangan. Lesson private draft yo‘q;
sessionStorage matn tiklash doimiy server qoralamasi emas. Course.is_active=False
faqat katalogda yashiradi, mavjud learner accessini bekor qilmaydi.
Migration, yangi provider va production rollout yo‘q. Tafsilot:
[bosqich 2](frontend-v1/BACKOFFICE-REFORM-STAGE-2.md).

**O‘quvchiga yordam (2026-10-10):** `backoffice_student_support` default-OFF
flagi `/backoffice/workspace/students/` va `/students/<id>/`ni boshqaradi.
`core/student_support_service.py` actor scope, canonical Enrollment access va
lesson bundle asosida yozmasdan sababni qaytaradi; `student_support_views.py`
qidiruv/karta va mavjud qaror yuzalariga aniq havolalarni beradi. Staff faqat
o‘z kursidagi learnerlarni ko‘radi; owner hali yozilmaganlarni ham topadi.
Diagnostika default course accessdagi eng so‘nggi active guruhga tegishli;
cohort-specific havola, impersonation va yangi access override yo‘q.
Receipt `?enrollment=E&receipt=R`, membership `?enrollment=E` bilan doiralanadi;
POST parent-ID tekshiruvi va existing writer saqlangan. Qarordan keyin ayni
kurs/dars qayta o‘qiladi. Flaglar mustaqil; eski umumiy route/POSTlar qolgan.
Migration/provider/deploy yo‘q. [Bosqich 3](frontend-v1/BACKOFFICE-REFORM-STAGE-3.md).

**Kodsiz dizayn (2026-10-10):** `backoffice_design_workspace` default-OFF
flagi `/backoffice/control/design/` owner ustaxonasini va published CSS’ni
boshqaradi. `core/design_service.py` yagona writer: owner-private draft/preset,
immutable version, singleton current pointer va durable operation receipt.
`core0007` additive schema; strict typed catalog/kontrast, CAS, reason/confirmation
va atomic audit. `/design/theme.css` public nashrni screen-only qo‘llaydi;
V1/workspace komponentlari va legacy umumiy palitrasi ulanadi. Print/vendor/
mustaqil host yuzalari alohida. SiteSettings brand/logo writeri saqlangan.
GET design state yaratmaydi; javob yo‘qolsa explicit readback, avtomatik POST
retry yo‘q. [Bosqich 4](frontend-v1/BACKOFFICE-REFORM-STAGE-4.md).

**Yagona backoffice navigatsiyasi (2026-10-10):**
`backoffice_unified_navigation` default OFF. `core/backoffice_navigation.py`
aniq route registri va request-scope flag qiymatlari orqali ruxsatga mos
menyu/ichki kirishlarni beradi; permission authority baribir view/service.
`core/backoffice_sections.py` faqat GET payments/site/settings/groups/plans
markazlari; guruhlar canonical teacher scope, 12 qatorli pagination.
Legacy base o‘z faylida saqlangan, `backoffice/base.html` flag ON’da workspace
bridge oladi; blog own-author policy bilan shu qobiqqa ulanadi. Tarif/guruh
saqlash mavjud catalog writeridan so‘ng tegishli yangi ro‘yxatga qaytadi.
V1 library/editor va teacher chuqur yuzalarining o‘z qobig‘i, revision va
confirmationlari qoladi; boshqaruvga qaytish havolasi qo‘shilgan.
Migratsiya, yangi biznes writeri yoki production deploy yo‘q.
[Bosqich 5](frontend-v1/BACKOFFICE-REFORM-STAGE-5.md).

Custom yashirin admin URL'lari:

```
/backoffice/
/backoffice/control/                 # faqat active superuser
/backoffice/control/ai-kill-switch/  # faqat owner; AI remote chaqiruvlarini to'xtatish
/backoffice/control/ai-circuit-reset/ # faqat owner; A8 circuit cooldown'ini tozalash
/backoffice/control/brand/           # faqat active superuser; markaziy brend/logo
/backoffice/landing/                 # faqat owner; landing phase-1 editor
/backoffice/landing/blocks/          # faqat owner; bosh sahifa bloklari, namuna, nashr va tarix
/backoffice/users/
/backoffice/chats/
/backoffice/courses/new/
/backoffice/courses/<id>/
/backoffice/lessons/
/backoffice/lessons/<id>/
/backoffice/exams/
/backoffice/exams/<id>/
/backoffice/sit/
/backoffice/sit/universities/
/backoffice/sit/universities/<id>/
/backoffice/sit/announcements/
/backoffice/sit/guides/
```

Access helper: `core.views._is_backoffice_user`. Legacy `/admin/` faqat `ENABLE_LEGACY_ADMIN=True`.

**Permission chegarasi:** `_is_backoffice_user` helper'i `is_staff` yoki `is_superuser`ni tekshiradi; uning o'zida `is_active` sharti yo'q. AI global control `/backoffice/ai-control/` va `/backoffice/control/` esa `_is_control_center_owner` orqali faqat active superuserga ochiladi. Control snapshot read-only; uning kill switch, circuit reset, brend va landing mutationlari sabab + tasdiq + audit talab qiladi. Eski AI settings writerlarining audit qarzi yuqorida alohida qayd etilgan. Teacher scope default-deny: `core.access.teacher_course_queryset()` / `teacher_cohort_queryset()` yagona manba — active superuser hammasini, qolgan active foydalanuvchi faqat `Course.instructor` sifatida biriktirilgan kurslarini ko‘radi; anonim yoki nofaol foydalanuvchi hech nima ko‘rmaydi. Web teacher, Telegram bot (`/guruhlarim`, `/baholash`) va `AttendanceManageView` shu scope’ni iste’mol qiladi.

### 4.11 Study in Turkey (SIT)

1. Visitor `/sit/`da real published universitetlar, e'lonlar va qo'llanmalarni ko'radi.
2. `/sit/universities/` katalogi GET filterlari bilan universitetlarni server-side saralaydi; default qabul holati `open`.
3. `/sit/universities/<slug>/` universitet, fakultet/dastur, tayyorlov kursi, talab/hujjat/xizmat va media bloklarini bitta detailda beradi.
4. Har public universitet va qo'llanmada rasmiy manba hamda oxirgi tekshirilgan sana ko'rinadi.
5. Hujjat topshirish bo'yicha blok (PUB1.6b) sozlangan aloqani (`SiteSettings.public_contact_*`) yoki halol "Onlayn ariza hozircha qabul qilinmaydi"ni ko'rsatadi; to'lov summasi, ustoz xonasi va umumiy AI suhbatiga ochiq SIT sahifalaridan havola yo'q (SIT-01 so'rov oqimi S2 gacha). `sit_advisor` skill'i messenger ichida mavjud.
8. Umumiy ochiq qatlam (katalog, bosh sahifa, sitemap) SIT kontentini faqat `sit/public.py` effective selectorlaridan oladi; qoralama ko'rish huquqi `sit/policy.py::can_preview`. Katalog havolalari `sit.public.catalog_url()`dan. `sit/test_public_adapter.py` qulflaydi.
6. Owner-only `/backoffice/sit/` universitetlar va ularning fakultet/dastur/talab/hujjat/xizmat/media qismlari, e'lonlar va qo'llanmalarni audit sabab bilan boshqaradi. 90 kundan eski public universitet ma'lumoti dashboardda tekshiruv signali oladi.
7. SIT bosh sahifasidagi e'lonlar faqat `is_published=True` va `show_on_home=True` bo'lsa chiqadi; oddiy publish yozuvni avtomatik featured qilmaydi.

### 4.12 Control plane — koddagi poydevor va ochiq chegaralar

Owner-only Azure Control Center'ning read-only registry/snapshot qatlami ustiga **mutation, audit va release qatlamlari qo'shildi**: kill switch, AI circuit cooldown tozalash, brend va landing yuzalari (har biri sabab + tasdiq + append-only audit), `SystemAuditEvent` ledgeri, `WorkerHeartbeat` va `ReleaseRecord`. Canonical lesson release (`courses/release_service.py`), submission review (`courses/submission_service.py`), checkout read/write ajratmasi (`cohorts/checkout_service.py`) va private media ham kodda; CI required checks `main` branch protection'ida majburiy.

Umumiy feature flag registri (`core/flags.py`), backup/media-backup/email/memory
probe’lari (`core/control_center/`), money cost ledgeri (`core/ai_cost.py`) va
typed entitlement (`core/entitlements.py`) **kodda mavjud**. Ularni kelajak
reja sifatida sanash noto‘g‘ri. AI quality/cost release gate va eski AI
settings mutationlarining audit retrofit’i ochiq; owner/native/production
qabulini texnik poydevor mavjudligi bilan tenglashtirmang. Ularning faol
navbati [hujjat xaritasi](README.md) orqali tegishli reja va dalilda yuritiladi.

---

## 5. AI agent arxitekturasi

### 5.1 `AIEngine.generate_reply` oqimi (`ai/agent/engine.py`)

1. **Skill tanlash:** `SkillRegistry.select_for_request` — keyword + priority + lesson boost + medium/heavy effort'da pair detection
2. **Tool context build:** `ToolContextService.build` — backend snapshot
3. **User question sanitize:** `<SAVE_MEMORY>` injection'dan tozalash
4. **Conversation context:** recent dialogue (last 8) + rolling summary
5. **Relevant memory:** top-7 fakt (lexical/semantic/vector scoring)
6. **RAG context:** pgvector → fallback dot-product
7. **Prompt build:** system + tone + skill instr + memory + summary + lesson + RAG + tool + user question. `is_first_message` flag salomlashish qoidasi uchun
8. **Provider call:** task yaratgan main supply reservation routingdan keyin `chat` yoki `web_search`ga aniqlashtiriladi, so'ng `execute_reserved_provider_call(...)` providerga chiqadi va usage/attempt bilan reconcile qiladi. Direct engine test/custom caller bo'lsa `execute_provider_call(...)` o'zi reserve qiladi. Joriy `AI_CHAT_PROVIDER=gemini` sabab oddiy chat ham Gemini'ni ishlatadi; “Gemini faqat web search” farazi joriy runtime uchun to'g'ri emas.
9. **Memory extraction:** AI reply ichidagi `<SAVE_MEMORY>` taglar
10. **Memory save:** `AIMemoryFact` dedupe + trace
11. **Reply sanitize:** markdown/source/greeting cleanup (`_sanitize_reply` — `(Manba N)` strip, trailing `Manbalar:` strip, follow-up'da leading salom strip)
12. **`AIResponse` return:** text, model, skill slug, metadata

### 5.2 Skills (14 ta)

| Slug | Trigger keywords | Tools | Priority |
|---|---|---|---|
| `smart_form` | structured conversational form | — | 100 |
| `general_chat` | (default) | student_progress, course_navigator | 0 |
| `sit_advisor` | universitet, qabul, kontrakt narxi/to'lovi, viza | sit_catalog | 95 |
| `lesson_explainer` | tushuntir, dars, mavzu, izohlab ber | lesson_context, course_navigator | 20 |
| `quiz_generator` | quiz, test, savol tuz, mashq tuz | lesson_context, quiz_context | 80 |
| `homework_checker` | homework, vazifa, tekshir, baholab ber | lesson_context, homework_context, student_progress | 70 |
| `grammar_corrector` | grammar, grammatika, xato, tuzat, zamon | lesson_context | 65 |
| `speaking_coach` | speaking, gapirish, talaffuz, og'zaki | lesson_context, student_progress | 60 |
| `writing_feedback` | writing, essay, insho, paragraph | lesson_context, homework_context | 60 |
| `course_navigator` | qaysi dars, keyingi dars, roadmap | course_navigator, student_progress | 50 |
| `student_progress_coach` | progress, natija, kuchsiz joy, reja tuz | student_progress, course_navigator | 55 |
| `image_qa` | rasm, surat, skrinshot, chiz | lesson_context | 76 |
| `document_qa` | PDF, hujjat, fayl, xulosa | lesson_context | 75 |
| `web_search` | qidir, bugungi, kursi qancha, ob-havo, yangiliklar | web_search | 90 |

`image_qa` tanlanishi vision mavjud degani emas. Joriy `GeminiProvider.supports_vision=False`, shuning uchun upload qilingan rasm payloadi providerga uzatilmaydi; rasmni ko'rish dormant vision provider yoki yangi adapter admissionigacha `HOLD`. Matndan SVG chizish so'rovi alohida document-safety oqimi.

**Tanlash mantig'i:**
- Explicit `requested_skill_slug` bo'lsa shu olinadi
- Aks holda keyword scoring + priority
- Medium/heavy web search effort time-sensitive query'ni `web_search`'ga yo'naltiradi
- Lesson context bor bo'lsa `lesson_explainer`'ga +2 boost

### 5.3 Memory subsystem

| Fayl | Vazifa |
|---|---|
| `ai/memory/policy.py` | skip rules, sensitive filter, category infer |
| `ai/memory/extractor.py` | `<SAVE_MEMORY>` parser |
| `ai/memory/repository.py` | DB I/O, dedupe fingerprint, decay/archive maintenance |
| `ai/memory/semantic.py` | lexical + alias + vector score |
| `ai/memory/retriever.py` | relevant facts render + traces |
| `ai/memory/summarizer.py` | rolling conversation summary |
| `ai/memory/evaluation.py` | quality/eval report |
| `ai/memory/service.py` | facade |

**DB:** `AIMemoryFact`, `AIMemoryTrace`, `AIConversationSummary`

**User controls (`/users/settings/ai-memory/`):**
- Toggle enabled/disabled
- Archive fact
- Reject fact (negative signal)
- Clear all

### 5.4 RAG (`messenger/rag.py`)

**DB:** `LessonRAGChunk`

**Index:**
- Chunk size: ~180 words
- Overlap: 40 words
- Embedding: `gemini-embedding-001`, 768d
- pgvector mavjud: SQL `<=>` (cosine) + ivfflat indeks
- Aks holda: JSON embedding + Python cosine fallback

**Scope:**
- User active enrollment course ID'lari bilan cheklanadi
- Staff/superuser kengroq access
- `context_lesson` bo'lsa: 0.08–0.12 boost

**Commands:**

```powershell
python manage.py setup_rag_pgvector
python manage.py reindex_rag --force
python manage.py reindex_rag --course-id <id> --force
python manage.py reindex_ai_memory --force
```

Embedding cache: 7 kun.

Cache miss bo'lsa `embed_texts` bitta remote batchdan oldin supply reservation qiladi, SDK retry'siz chaqiradi va usage metadata bo'lmasa konservativ token reservationni charge qiladi. RAG query `rag_embedding`, memory query/write `memory_embedding`, lesson/manual reindex esa `reindex` call type'ida. Cache hit remote request va supply yozuvi sarflamaydi. Supply denial/provider xatosida query cache/lexical/no-vector yo'liga yumshoq degradatsiya qiladi; memory write fakti vektorsiz saqlanadi. Lesson reindex eski chunklarni yangi embedding tayyor bo'lmaguncha o'chirmaydi. Lesson ID, model, input hash va kun asosidagi supply kaliti ayni batchning takror remote chaqiruvini to'xtatadi; `SupplyDuplicate` `skipped_duplicate` sifatida qayd etiladi. Bu resumable worker lease yoki turli inputlar uchun umumiy lesson lock degani emas.

### 5.5 Web search effort tiers

Foydalanuvchi `/users/settings/` da tanlaydi (`CustomUser.ai_web_search_effort`):

| Tier | Behavior |
|---|---|
| `light` (default) | Faqat aniq keyword (qidir, bugungi, kursi qancha, ob-havo) |
| `medium` | Light + **pair detection**: vaqt belgisi (`hozir`/`bugun`/`kechagi`) + ma'lumot belgisi (`narx`/`kim`/`natija`) birga uchrasa majburiy web_search |
| `heavy` | Free-tier mode'da UI va mutation endpointdan chiqarilgan, runtime policy ham default-off; faqat owner `heavy_search_enabled`ni va non-free policy'ni ataylab admission qilsa ishlaydi |

Manbalar javob matnida ko'rsatilmaydi. Telemetry'da saqlanadi:
- `web_search_enabled`
- `web_search_queries`
- `web_search_sources` (URL + title)

### 5.6 Tone, model, telemetry

- **Tone:** `friendly` / `formal` / `brief` / `detailed` — prompt builder ohangni o'zgartiradi
- **Provider:** joriy local profil `AI_CHAT_PROVIDER=gemini`. DigitalOcean adapteri kodda saqlanadi, ammo pre-production'da kalitsiz/HOLD; `AI_ALLOW_DIGITALOCEAN=False` bo'lsa factory provider yaratmasdan rad etadi. Noma'lum provider ham fail-closed
- **Model (2026-08-19):** free allowlist `gemini-3.1-flash-lite` primary + temporary `gemini-3.5-flash-lite` fallback. Userdagi eski/Pro/preview tanlov runtime va settings UI'da allowlistga clamp qilinadi. **`gemini-2.5-flash-lite` o'lik** — Google `404 ... no longer available to new users` qaytaradi; model `ai/providers/gemini.py` dagi `RETIRED_MODELS` da, ya'ni sozlamada qolib ketsa ham ishlatilmaydi. `models.list` uni hamon ro'yxatlaydi — bu ro'yxat hisobning nimani chaqira olishini bildirmaydi
- **Provider bound (2026-08-19):** SDK retry off; 429/quota/billing `1` attemptda fail-fast+circuit; boshqa xatoda jami `≤2`; output `640`, prompt `12,000` belgi, request timeout `15s`, end-to-end deadline `35s`. **8s/20s dan ko'tarildi:** Google 10s dan past deadline'ni `400 INVALID_ARGUMENT` bilan rad etadi va so'rov umuman bajarilmaydi. `MIN_PROVIDER_DEADLINE_MS` sozlamani shu polga ko'taradi, provider esa qolgan vaqt 10s dan kam bo'lsa so'rov **yubormaydi**
- **Telemetry:** `AIResponseRun` main messenger javobining status/model/skill/duration/token/context va idempotency'sini saqlaydi. Alohida `AISupplyEvent` chat/search/SmartForm/guest/RAG-memory embedding/reindexning reserved/actual request-token, failure va user/call-type accountingini saqlaydi; `AISupplyState` cooldown circuit holati. Control Center aggregate snapshot beradi

---

## 6. Data model relationship map

```text
CustomUser
  ├─ Enrollment → Cohort → Course → Module → Lesson
  ├─ AssignmentSubmission → Assignment → Lesson
  ├─ LessonProgress → Enrollment + Lesson
  ├─ ChatRoom participants
  ├─ AIMemoryFact / AIMemoryTrace / AIResponseRun
  └─ Notification

Course
  ├─ Module → Lesson
  ├─ Cohort
  ├─ Exam
  ├─ LessonRAGChunk
  └─ PromoCampaign scope

Cohort
  ├─ Enrollment
  ├─ ChatRoom (room_type=group)
  ├─ PaymentReceipt
  ├─ Attendance
  └─ Telegram group fields

ChatRoom
  ├─ Message
  ├─ ChatRoomUserState
  ├─ AIConversationSummary
  └─ AIResponseRun

Message
  ├─ context_lesson
  ├─ AIFeedback
  └─ AIResponseRun (as user_message / ai_message)
```

---

## 7. Frontend / Design system

### CSS printsipi (Bootstrap YO'Q)

- `tokens.css` (design tokenlar) + `base.css` (reset, primitivlar va global mobil qoidalar) + `brand.css`
- Har flow uchun shell CSS
- Sahifa-specific CSS

**Eslatma (2026-08-19):** bu ro'yxat ilgari `playground/Fourth Trial/assets/css/` prototipini tasvirlagan edi — `public.css`, `auth.css`, `messenger-shell.css`, `backoffice-shell.css`, `foundation.css`, `components.css` kabi fayllar **jonli ilovada mavjud emas**. Quyidagi jadval `static/css/` dagi haqiqiy fayllar va ularni yuklaydigan shablonlardan olingan.

### Shell / Page CSS inventory (`static/css/`)

| CSS | Kim yuklaydi |
|---|---|
| `tokens.css` | `base.html`, `bot/miniapp_base.html`, sertifikat, `courses/exam_detail.html`, error shell |
| `base.css` | `base.html`, sertifikat, `courses/exam_detail.html`, error shell — reset + `max-width:820px` da 16px input qoidasi (iOS zoom) |
| `brand.css` | `base.html`, Mini App, sertifikat, imtihon, error shell |
| `public-shell.css` | `base_public.html` — landing/pricing/about/courses |
| `app-shell.css` | `users/base_app.html`, `base_teacher.html`, `backoffice/base.html` |
| `teacher-shell.css` | `base_teacher.html` |
| `admin-shell.css` | `backoffice/base.html` |
| `control-center.css` | `backoffice/control_center.html` |
| `brand-control.css` | owner mutation yuzalari: `brand_control.html`, `ai_kill_switch.html`, `ai_circuit_reset.html` |
| `landing-control.css` | `backoffice/landing_editor.html` |
| `messenger.css` | `messenger/ai.html` — 680px da rail drawer bilan qo'shiladi, `100dvh` |
| `exam-shell.css` | `courses/exam_detail.html` |
| `miniapp.css` | `bot/miniapp_base.html` |
| `settings.css` | `users/profile.html`, `users/settings/_base.html` |
| `ai-widget.css` | `courses/lesson_detail.html`, `users/base_app.html` |
| `sit.css` / `sit-backoffice.css` | SIT public / SIT backoffice |
| `jazzmin-custom.css` | Django admin (jazzmin) |

### JS inventory (`static/js/`)

| JS | Flow |
|---|---|
| `messenger-chat.js`, `messenger-shell.js` | WebSocket messenger klienti, AI holati, feedback, edit/delete/upload va shell |
| `app-shell.js`, `app.js` | student app shell |
| `ai-widget.js` | dars sahifasidagi AI drawer |
| `exam-shell.js` | imtihon |
| `miniapp.js` | Telegram Mini App |
| `billing.js` | checkout |
| `landing-editor.js` | landing muharriri |
| `blog-runtime.js` | blog runtime |
| `public-home.js`, `public-pages.js`, `public.js` | landing va public sahifalar |
| `sit-theme.js` | SIT tema |
| `prototype-ui.js` | ko'chirilgan prototip UI interaksiyalari |

### Template katalogi

`templates/` ildizida: `base.html`, `base_public.html`, `base_teacher.html`, `index.html`, `about.html`, `legal_page.html`.

Kataloglar: `backoffice/`, `blog/`, `bot/` (Mini App), `cohorts/`, `components/` (canonical brend/favicon), `courses/` (dars, imtihon, sertifikat), `errors/`, `includes/`, `messenger/`, `registration/`, `sit/`, `subscriptions/`, `teacher/`, `users/`. **`auth/` va `exam/` kataloglari yo'q** — auth `registration/` da, imtihon `courses/` da.

`playground/` Git tomonidan kuzatilmaydigan lokal tajriba maydoni. U yerdagi fayllar production runtime yoki arxitektura uchun source of truth emas; current implementation Django templates va `static/` ichidagi CSS/JS.

---

## 8. URL map

### Public / Core

| URL | Name |
|---|---|
| `/` | `home` |
| `/about/` | `about` |
| `/privacy-policy/` | `privacy_policy` |
| `/terms-of-service/` | `terms_of_service` |
| `/faq/` | `faq_page` |
| `/healthz` | `healthz` (liveness — DB'ga tegmaydi; begonaga faqat `status`, PUB1.7a) |
| `/readyz` | `readyz` (readiness — critical capability'lar, `503` bera oladi; tafsilot faqat Control Center egasiga) |
| `/maintenance/` | `maintenance` |
| `/offline/` | `offline` |

### Auth / User

| URL | Name |
|---|---|
| `/users/register/` | `register` |
| `/users/login/` | `login` |
| `/users/logout/` | `logout` |
| `/users/dashboard/` | `dashboard` |
| `/users/profile/` | `profile` |
| `/users/settings/` | `settings` |
| `/users/settings/ai-tone/` | `update_ai_tone` |
| `/users/settings/ai-model/` | `update_ai_model` |
| `/users/settings/ai-web-search/` | `update_ai_web_search_effort` |
| `/users/settings/ai-memory/` | `ai_memory` |
| `/users/leaderboard/` | `leaderboard` |
| `/users/notifications/` | `notifications` |
| `/users/attendance/` | `attendance_calendar` |
| `/users/attendance/manage/` | `attendance_manage` |
| `/users/subscriptions/` | `subscriptions` |
| `/users/certificates/` | `certificates` |
| `/users/help/` | `help_center` |

### Courses

| URL | Name |
|---|---|
| `/courses/` | `courses` |
| `/courses/<pk>/` | `course_detail` |
| `/courses/<course_id>/study/` | `course_study` |
| `/courses/<course_id>/lesson/<lesson_id>/` | `lesson_detail` |
| `/courses/<course_id>/exam/<exam_id>/` | `exam_detail` |
| `/courses/<course_id>/exam/<exam_id>/result/` | `exam_result` |
| `/courses/certificate/<certificate_id>/` | `certificate_detail` |

### Checkout / Pricing

| URL | Name |
|---|---|
| `/pricing/` | `subscriptions:pricing` |
| `/checkout/course/<course_id>/` | `cohorts:checkout` |
| `/checkout/receipt/<receipt_id>/pending/` | `cohorts:checkout_pending` |
| `/checkout/receipt/<receipt_id>/success/` | `cohorts:checkout_success` |

### Messenger

| URL | Name |
|---|---|
| `/messenger/` | `messenger:index` |
| `/messenger/ai/` | `messenger:ai` |
| `/messenger/ai/new/` | `messenger:new_ai_chat` |
| `/messenger/ai/<room_id>/` | `messenger:ai_room` |
| `/messenger/group/` | `messenger:group` |
| `/messenger/tutor/` | `messenger:tutor` |
| `/messenger/api/rooms/` | `messenger:get_user_rooms` |
| `/messenger/api/messages/<room_id>/` | `messenger:get_room_messages` |

### Telegram Mini App

DASH1.0b–d. `core.private_response.PrivateResponseMiddleware` login, dashboard,
xodim paneli va boshqa private yo‘nalishlarda `private, no-store` hamda
`Vary: Cookie` qo‘llaydi. Dashboard va obuna paneli AI kvotasi hamda singleton
sozlamalarini yozuvsiz o‘qiydi. Bildirishnomani o‘qilgan deb belgilash POST orqali
bajariladi. Mini App pre-auth va sessiya muddatini yangilashda sessiya yozuvi bor.

Telegram launch HMAC, vaqt, CSRF va brauzer challenge’i bilan tekshiriladi.
`bot.MiniAppLaunch` imzo va challenge xeshlarining takroran qabul qilinishini
cheklaydi. Sessiya bog‘langan faol o‘quvchiga beriladi. Rol, bog‘langan Telegram
hisobi va vaqt chegarasi har so‘rovda qayta tekshiriladi. Kirish tasdig‘i va
sessiya chegaralari Operatsion sozlamalarda joriy parol, sabab va tasdiq bilan
saqlanadi. `telegram_miniapp_launch` flagi yangi va amaldagi sessiyalarni to‘xtatadi.

Faqat Mini App kirishi va uning aniq ichki sahifalari Telegram ramkasiga
ruxsat beradi. Dars va to‘lov kabi veb amallari brauzerda ochiladi.
`manage.py prune_miniapp_launches --batch-size 500` muddati o‘tgan tasdiqlarni
cheklangan hajmda tozalaydi. Batafsil mezonlar DASH1.0b–d rejasida.

| URL | Name |
|---|---|
| `/bot/miniapp/` | `bot:miniapp_entry` |
| `/bot/miniapp/auth/` | `bot:miniapp_auth` |
| `/bot/miniapp/home/` | `bot:miniapp_home` |
| `/bot/miniapp/courses/` | `bot:miniapp_courses` |
| `/bot/miniapp/ai/` | `bot:miniapp_ai` |
| `/bot/miniapp/profile/` | `bot:miniapp_profile` |

Mini App sahifalari `templates/bot/miniapp_base.html` mobil shellini ulashadi. Telegram `initData` orqali ochilgan sessiya va lokal `?preview=1` oqimi shu alohida shellga kiradi; katta platforma sahifalari faqat chuqur amallar uchun havola sifatida qoladi.

### Blog

| URL | Name |
|---|---|
| `/blog/` | `blog:list` |
| `/blog/studio/` | `blog:studio` |
| `/blog/studio/new/` | `blog:studio_create` |
| `/blog/studio/<slug>/edit/` | `blog:studio_edit` |
| `/blog/<slug>/` | `blog:detail` |

### Study in Turkey

| URL | Name |
|---|---|
| `/sit/` | `sit:home` |
| `/sit/universities/` | `sit:university_list` |
| `/sit/universities/<slug>/` | `sit:university_detail` |
| `/sit/guides/<slug>/` | `sit:knowledge_detail` |

### Study in Turkey backoffice

| URL | Name |
|---|---|
| `/backoffice/sit/` | `sit_backoffice:dashboard` |
| `/backoffice/sit/universities/` | `sit_backoffice:universities` |
| `/backoffice/sit/universities/new/` | `sit_backoffice:university_create` |
| `/backoffice/sit/universities/<id>/` | `sit_backoffice:university_edit` |
| `/backoffice/sit/announcements/` | `sit_backoffice:announcements` |
| `/backoffice/sit/announcements/new/` | `sit_backoffice:announcement_create` |
| `/backoffice/sit/announcements/<id>/` | `sit_backoffice:announcement_edit` |
| `/backoffice/sit/guides/` | `sit_backoffice:guides` |
| `/backoffice/sit/guides/new/` | `sit_backoffice:guide_create` |
| `/backoffice/sit/guides/<id>/` | `sit_backoffice:guide_edit` |

### Backoffice + Exam shell

| URL | Name |
|---|---|
| `/backoffice/` va child URL'lar | `backoffice_dashboard`, `_users`, `_chats`, `_course_create/edit`, `_lessons`, `_lesson_edit`, `_exams`, `_exam_edit` |
| `/backoffice/control/` + `ai-kill-switch/`, `ai-circuit-reset/`, `brand/` | `backoffice_control`, `backoffice_ai_kill_switch`, `backoffice_ai_circuit_reset`, `backoffice_brand` |
| `/teacher/release/` | `teacher_release` — owner darsni ochadi/yopadi |
| `/exam/center/, /history/, /listening/, /writing/, /speaking/, /review/` | `exam:center`, `:history`, `:listening`, `:writing`, `:speaking`, `:review` |

---

## 9. Background jobs va commands

### Celery tasks

| Task | Vazifa |
|---|---|
| `messenger.tasks.generate_ai_response` | AI reply generation |
| `messenger.tasks.reindex_lesson_rag` | lesson RAG reindex |
| `messenger.tasks.reindex_course_rag` | course RAG reindex |
| `messenger.tasks.send_telegram_notification` | chat notification to Telegram |
| `cohorts.tasks.run_subscription_lifecycle` | subscription expiration/lifecycle |

### Celery beat

- `subscription-lifecycle-daily` — prod-like default
- Local'da odatda off/eager
- Production compose'da schedule fayli `/app/beat/celerybeat-schedule`:
  image papkasi uid 10001 ga tegishli, `beatdata:/app/beat` named volume
  konteyner recreate'idan keyin schedule holatini saqlaydi (PR #114).

### Management commands

| Command | App | Maqsad |
|---|---|---|
| `runbot` | bot | Telegram polling botni ishga tushirish |
| `setwebhook` | bot | Telegram webhook sozlash |
| `telegram_outbox --loop` | bot | notification outbox'ni 25 tadan 15 soniyalik siklda yuborish; 3 urinishdan keyin failed |
| `expire_overdue_enrollments` | cohorts | overdue active enrollments → expired |
| `reindex_rag` | messenger | lesson/course RAG chunk + embeddings |
| `setup_rag_pgvector` | messenger | pgvector extension/index setup |
| `reindex_ai_memory` | messenger | memory facts embeddings reindex |
| `generate_subscription_notifications` | users | subscription notification generation |
| `seed_content [--wipe]` | core | owner tasdiqlagan superuser bilan idempotent sample kurs/maqola yaratish; `SeededRecord` egaligisiz begona yozuvni qabul qilmaydi/o'chirmaydi |
| `backup_db` / `restore_db --input <backup> --into <target>` | core | SQLite zaxira va ajratilgan targetga restore drill |
| `system_audit [--json] [--fail-on ...]` | core | Control Center capability snapshotini CLI'da tekshirish |
| `scan_secrets` | core | kuzatuvdagi fayllarda sir (API kalit, token, parolli DSN) qidiradi; CI `supply-chain` ishida majburiy |
| `audit_dependencies` | core | `pip-audit` hisobotini `security/dependency-audit-baseline.json` reyestri bilan solishtiradi |
| `record_release` | core | ishlab turgan commit SHA va migratsiya holatini `ReleaseRecord` ga yozadi |
| `release_decision` | core | release bo'yicha owner qarorini yozadi (`go` / `hold` / `rolled_back`) |
| `seed_demo` | core | mobil QA va demo uchun kurs/guruh/o'quvchi yaratadi (faqat lokal) |
| `prune_ai_memory [--user-id] [--dry-run]` | messenger | `AIMemoryFact` dagi shablon-axlat va near-dubllarni arxivlaydi |
| `send_streak_nudges` | users | xavf ostidagi/uzilgan seriyalar uchun mascot undash bildirishnomalarini yuboradi |
| `prune_auth_throttle` | users | muddati o'tgan auth cheklov hisoblagichlarini o'chiradi (servis har yozuvdan keyin ham kichik bo'lak tozalaydi) |
| `audit_public_content [--format=json]` | frontend | public rich text va admin URL'larini `PUBLIC_EDITORIAL_V1` bo'yicha read-only tekshiradi; faqat qator ID va topilma turi, kontent chiqmaydi |

---

## 10. Environment va settings

### Loading chain

1. `.env` yuklanadi
2. `APP_ENV` aniqlanadi (`local` default)
3. `.env.<APP_ENV>` mavjud bo'lsa override qiladi
4. `LOCAL_USE_REMOTE_SERVICES=True` bo'lsa local'dan remote DB/Redis/S3 ishlatish mumkin

### Muhim env vars

| Env | Vazifasi |
|---|---|
| `APP_ENV` | `local` (default) yoki production-like nom |
| `AZURELMS_SKIP_ENV_FILE` | `.env.<APP_ENV>` yuklanmaydi. Test yugurtirishda **majburiy**: aks holda `.env.local`dagi haqiqiy `GEMINI_API_KEY` yuklanib, testlar bepul kvotani sarflashi mumkin |
| `TRUSTED_PROXY_HOPS` | Auth cheklovi uchun mijoz IP'si nechanchi proxy sakrashidan olinadi; lokal default 0 (`REMOTE_ADDR`), non-local default 1 (Caddy qo'ygan eng o'ngdagi `X-Forwarded-For`) |
| `PRIVATE_MEDIA_ROOT` | Private fayllar ildizi; default `BASE_DIR/private-media`. `MEDIA_ROOT` dan tashqarida bo'lishi shart |
| `AZURELMS_TEST_FILE_DB` | Test bazasini diskdagi SQLite fayliga o'tkazadi. Concurrency proof testlari uchun kerak; default in-memory (tezroq), ammo uning qulflash semantikasi real bazadan farq qiladi |
| `DEBUG` | Django debug |
| `SECRET_KEY` | prod uchun majburiy |
| `APP_DOMAIN` | prod domain, CSP va trusted origins |
| `ALLOWED_HOSTS` | host allowlist |
| `WEBSOCKET_ALLOWED_ORIGINS` | Messenger va Classbook uchun aniq HTTP(S) originlar. Local localhost va 127.0.0.1 port 8000, serverda https://APP_DOMAIN. Daphne frame va message chegarasi 65536 bayt. |
| `CSRF_TRUSTED_ORIGINS` | CSRF trusted origins |
| `SECURITY_STRICT` | HTTPS, secure cookies, CSP, HSTS |
| `DATABASE_URL` / `DB_*` | PostgreSQL config |
| `LOCAL_USE_REMOTE_SERVICES` | local'dan remote services'ga ulanish |
| `VALKEY_URL` / `REDIS_URL` | cache, channels, celery broker |
| `CELERY_BROKER_URL` | explicit broker override |
| `CELERY_TASK_ALWAYS_EAGER` | local eager task override |
| `GEMINI_API_KEY` | Joriy chat va embeddings; grounding faqat paid/admitted rejimda, secret qiymat git'ga kirmaydi |
| `AI_CHAT_PROVIDER` | Joriy local qiymat `gemini`; `digitalocean` adapteri supported, ammo HOLD |
| `AI_FREE_TIER_MODE` | Default `True`; admitted model va qimmat search UI/runtime siyosatini toraytiradi |
| `GEMINI_GROUNDING_ENABLED` | Free tier'da majburan `False`; env `True` ham hard-offni chetlab o'tmaydi. Faqat non-free admitted rejimda ishlaydi |
| `GEMINI_FREE_MODEL_ALLOWLIST` | `gemini-3.1-flash-lite,gemini-3.5-flash-lite`; boshqa user model tanlovi clamp qilinadi |
| `GEMINI_PRIMARY_MODEL` | Default `gemini-3.1-flash-lite` |
| `GEMINI_FALLBACK_MODEL` | Temporary `gemini-3.5-flash-lite`; `gemini-2.5-flash-lite` retired va provider tomonidan rad etiladi |
| `GEMINI_MAX_OUTPUT_TOKENS` / `GEMINI_MAX_PROMPT_CHARS` | Default `640` / `12000` |
| `GEMINI_REQUEST_TIMEOUT_MS` / `GEMINI_DEADLINE_MS` | Default `15000` / `35000`; provider qolgan deadline 10 soniyadan kam bo'lsa request yubormaydi |
| `GEMINI_EMBEDDING_TIMEOUT_MS` | Default `8000`; embedding SDK retry off |
| `GEMINI_EMBEDDING_MAX_INPUTS` / `GEMINI_EMBEDDING_MAX_INPUT_CHARS` / `GEMINI_EMBEDDING_MAX_BATCH_CHARS` | Default `64` / `8000` / `64000` |
| `AI_ALLOW_DIGITALOCEAN` | Default `False`; explicit owner production admissionisiz factory DO provider bermaydi |
| `DIGITALOCEAN_INFERENCE_API_KEY` | Dormant adapter credential'i; DigitalOcean provider admissioni alohida qayta ochilmaguncha ishlatilmaydi |
| `DIGITALOCEAN_INFERENCE_MODEL` | Dormant DigitalOcean chat modeli, default `router:general` |
| `DIGITALOCEAN_INFERENCE_MODEL_FALLBACKS` | Dormant DigitalOcean chat model fallbacklari |
| `TELEGRAM_BOT_TOKEN` | Telegram bot |
| `BOT_USERNAME` | Telegram bot username |
| `TELEGRAM_MODE` | `polling` (local default), `webhook` (prod) |
| `USE_S3` | Joriy `False`; future S3-compatible media storage adapterini yoqadi |
| `PROMETHEUS_ENABLED` | optional prometheus (package yo'q bo'lsa soft-disabled) |
| `RAG_USE_PGVECTOR`, `RAG_EMBEDDING_MODEL`, `RAG_TOP_K`, `RAG_MIN_SIMILARITY` | RAG sozlamalari |
| `AI_MEMORY_USE_VECTOR_RETRIEVAL` | semantic memory uchun |

### `SECURITY_STRICT=True` joriy ta'siri va cheklovi

- HTTPS redirect
- Secure session/CSRF cookies
- HSTS
- Default sahifalarda `X_FRAME_OPTIONS = DENY`; Mini App kirish sahifasi va tasdiqlangan Mini App’ning aniq ichki yo‘nalishlariga middleware `frame-ancestors` istisnosini beradi
- `django-csp` v4 formatiga ko'chirildi (2026-08-15, A0b/5): siyosat `core/csp_policy.build_csp_policy()` da quriladi va `CONTENT_SECURITY_POLICY` orqali beriladi; header real javobda tekshirilgan
- `script-src` ga Mini App yuklaydigan `https://telegram.org` qo'shildi; Mini App sessiyasi `frame-ancestors` ni per-response `_csp_replace` bilan kengaytiradi, ya'ni to'liq siyosat saqlanadi

### Runtime kafolatlari va ochiq release chegaralari

- Non-local profilda `core/settings.py` → `core/runtime_gate.py::enforce_remote_services()` cache/channel manzili bo'lmasa yoki broker bo'sh/`memory://` bo'lsa startupni `ImproperlyConfigured` bilan to'xtatadi. In-memory cache/channel va eager broker faqat local profil uchun. Bu konfiguratsiya gate'i; haqiqiy ulanish va worker heartbeat'i alohida runtime dalilini talab qiladi.
- ~~Default S3 media storage `public-read` va unsigned URL ishlatadi; protected upload klasslari hozir alohida private storage'ga ajratilmagan.~~ **Yopildi 2026-08-15 (A0b/3):** to'lov cheki, vazifa fayli, chat biriktirmasi va speaking yozuvi `PRIVATE_MEDIA_ROOT` ichida — `MEDIA_ROOT` dan tashqarida — saqlanadi va faqat ruxsat tekshiradigan view orqali beriladi. Private storage public URL bermaydi. Future S3 uchun bu view signed URL'ga redirect qiladigan qilib kengaytiriladi.
- `.github/workflows/ci.yml` uchta required jobni belgilaydi; PostgreSQL+pgvector va Valkey integration ishi ham shu yerda. `/healthz` (liveness) tashqi xizmat probe'larini chaqirmaydi. `/readyz` (readiness) Control Center registry'sidagi faqat `critical` capability probe'larini yugurtiradi va birortasi `red` bo'lsa `503` qaytaradi.
- Holat sahifalari (403/404/500, `/maintenance/`, `/offline/`, CSRF) faqat `core/system_states.py::render_state` orqali: kontekst protsessorlarisiz, 500 bazaga tegmaydi, `no-store` + `noindex`, lokal `css/system-states.css`. Yangi holat sahifasiga tashqi shrift/CDN, skript yoki `{% url %}`/`request` qo'shmang; "xabardor qilindi" kabi da'vo faqat haqiqiy alert kanali bo'lganda. Texnik ishlar `Retry-After` — `OperationalSettings.maintenance_retry_after_minutes` (0 = aytilmaydi). `core/test_system_states.py` qulflaydi.
- Shrift va ikonkalar faqat `static/vendor/` (PUB1.7b): yangi shablonda Google Fonts/jsDelivr/boshqa CDN yozmang — `components/vendor_fonts.html` va `components/vendor_icons.html`. CSP’da tashqi shrift/uslub hosti yo‘q. V1 ochiq sahifa `app_bundle` blokini bo‘sh qiladi. Ochiq sahifa asset hajmi `frontend/public_budgets.py::BUDGETS`da — oshirsangiz sababini yozing. Ochiq media maydoni qo‘shsangiz `frontend/public_media.py::PUBLIC_MEDIA`ga ham.
- Qulaylik (PUB1.7c): har ochiq/kirish/holat sahifasi `frontend/a11y_probe.py` qoidalaridan o‘tadi va JavaScriptsiz ishlaydi (`frontend/test_public_a11y.py`). Legacy xira matn rangi `--ink-3/--ink-4` AA (`#626b79`/`#868e9d`) — ochroq qilmang. Legacy setkada `minmax(Npx,1fr)` emas, `minmax(min(Npx,100%),1fr)`. Qo‘lda/qurilma dalili `nuclear-program/frontend-v1/PUBLIC-A11Y-EVIDENCE.md`da; bajarilmagani OPEN qoladi.
- Voronka o'lchovi (PUB1.8a): hodisa faqat `frontend/public_telemetry.record()` orqali, nomi `EVENTS`dan, o'lchami `DIMENSIONS`dan — erkin matn, foydalanuvchi, IP, qidiruv, token yozilmaydi. Yangi ochiq sahifa voronkaga kirsa registrdagi `telemetry` maydoniga hodisa nomini yozing. Flag `public_telemetry_v1` default OFF. `frontend/test_public_telemetry.py` qulflaydi.
- Reliz darvozasi (PUB1.8b): pilotga tayyorlik faqat `frontend/release_readiness.py::release_readiness()` — owner sahifasi (`/backoffice/release/`), Control Center `public_release` va `manage.py public_release_gate` ikkinchi hisob yuritmaydi. Ochiq sayt yangi majburiy ma'lumotga tayansa `CHECKS`ga band qo'shing: kalit, sabab, tuzatish yo'li, sahifasi bo'lsa `link`. Owner tasdig'i faqat `sign_off()` orqali (audit `public.release.signoff`, holat izi bilan). `frontend/test_release_readiness.py` qulflaydi.
- `TelegramOutbox` doimiy worker'i `Procfile` va production compose'da bor. DM va Classbook outbox atomik claim/lease, runtime retry policy, exponential backoff va owner dead-letter replay oqimini ishlatadi (`bot/outbox.py`, `bot/retry_policy.py`, `bot/dead_letter.py`). Kafolat at-least-once: yuborish muvaffaqiyatli bo'lib DB yangilanishidan oldin process o'lsa xabar takrorlanishi mumkin; exactly-once kafolati yo'q.
- `AIResponseRun` status, model, skill, token, duration, metadata, error va idempotency keyni saqlaydi. Pul bahosi `AIModelPrice` snapshotlari + `core/ai_cost.py` orqali alohida hisoblanadi; AI quality/cost release gate A9 sifatida ochiq.
- Capability registry/snapshot AI supply budget/cooldown bilan birga append-only `SystemAuditEvent`, `WorkerHeartbeat`, `ReleaseRecord`, backup/email/memory probe'lari, feature flags va AI cost holatini ko'rsatadi.
- Gemini provider allowlistdagi 1 primary + max 1 fallback bilan bounded; SDK retry off, `429` bir attemptda fail-fast/circuit. Prompt/output/timeout/deadline caplari implement/test qilingan. **Tarixiy suite dalili:** 2026-09-10 da `main` (`da07d0c`) ustida 1411/1411 (skipped=30) **OK** deb qayd etilgan. Bu o'sha sanadagi local regression dalili; so'nggi test natijasi yoki production `GO` sifatida talqin qilinmaydi. Keyingi dalillar [marinebook](marinebook.md)da.
- Free tier'da API grounding defense-in-depth o'chiq: engine specialist/search call yaratmaydi, provider direct caller `enable_web_search=True` bersa ham `GoogleSearch()` va config tools `0`; intent `requested/blocked/actual` telemetryda ajraladi.
- Per-user allowance upstream supply emas. Alohida `AISupplyEvent` global daily+minute request va daily token hard budgetini pre-reserve qiladi, staff va auxiliary calllarni ham qamraydi; ledger DB xatosida remote call fail-closed.
- SQLite parallel reservation contention proofi 2026-08-15 da yozildi va kamchilikni ochdi: `select_for_update()` SQLite'da no-op (`has_select_for_update=False`), `BEGIN DEFERRED` esa write-upgrade paytida busy_timeout'ni kutmaydi. Local SQLite endi `transaction_mode=IMMEDIATE`, `timeout=15` va WAL bilan ishlaydi; contention testlari `AZURELMS_TEST_FILE_DB=1` bilan fayl bazasida bajariladi. PostgreSQL `FOR UPDATE` proofi GitHub Actions integration ishida yopildi. Guest limiti providerdan oldingi shartli atomik slot reservation bilan tekshiriladi, muvaffaqiyatsiz javobda slot qaytariladi. SmartForm request fingerprint'i va lesson reindex batch fingerprint'i global supply ledger orqali takror remote callni to'xtatadi. **Ochiq K11 dalili:** alohida OS processlari bilan contention takrori. Ushbu idempotency himoyalari umumiy crash-recovery lease yoki barcha turdagi parallel lesson write kafolati emas.
- Ichki minute request cap tashqi quota o'rnini bosmaydi. 2026-08-14 AI Studio snapshotida 3.1 Flash Lite `15 RPM / 250K TPM / 500 RPD`, 3.7 Flash `5 RPM / 250K TPM / 20 RPD`; shu sabab 3.7 allowlistga admit qilinmagan. Joriy fallback `gemini-3.5-flash-lite`; `gemini-2.5-flash-lite` retired. Joriy Gemini adapterida vision unavailable.
- CSP config django-csp v4 formatiga 2026-08-15 da ko'chirildi. Normal sahifa, Mini App entry va authenticated Mini App full response-header testlari bor; Telegram frame allowlist to‘liq CSP siyosatini saqlagan holda faqat aniq Mini App javoblariga qo‘llanadi. Real Telegram WebView qurilma sign-off'i A5 owner gate'ida qoladi.

### `.env.local` namunasi (git'ga kirmaydi)

```dotenv
APP_ENV=local
DEBUG=True
SECURITY_STRICT=False
LOCAL_USE_REMOTE_SERVICES=False
USE_S3=False
AI_CHAT_PROVIDER=gemini
AI_FREE_TIER_MODE=True
GEMINI_GROUNDING_ENABLED=False
GEMINI_FREE_MODEL_ALLOWLIST=gemini-3.1-flash-lite,gemini-3.5-flash-lite
GEMINI_PRIMARY_MODEL=gemini-3.1-flash-lite
GEMINI_FALLBACK_MODEL=gemini-3.5-flash-lite
GEMINI_MAX_OUTPUT_TOKENS=640
GEMINI_MAX_PROMPT_CHARS=12000
GEMINI_REQUEST_TIMEOUT_MS=15000
GEMINI_DEADLINE_MS=35000
GEMINI_API_KEY=
AI_ALLOW_DIGITALOCEAN=False
DIGITALOCEAN_INFERENCE_API_KEY=
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

---

## 11. Security va access qoidalari

### Course / lesson access

- Lesson detail active enrollment talab qiladi
- Enrollment active access grace deadline bilan tekshiriladi
- Cohort lesson release map dars locked/unlocked holatini beradi
- `user_can_use_lesson_context` AI lesson context abuse oldini oladi

### Messenger access

- WebSocket `connect` authentication va room authorization tekshiradi
- `sender_id` client'dan olinmaydi, `scope.user`'dan olinadi
- AI context lesson ID client'dan kelsa ham permission'dan o'tadi
- Chat rooms `sync_student_chat_access` bilan enrollment state'ga moslanadi

### AI safety

- User savolidagi `<SAVE_MEMORY>` taglar sanitize qilinadi
- Memory policy sensitive yoki noto'g'ri faktlarni skip qiladi
- AI reply'dagi memory taglar user'ga ko'rsatilmay, extractor orqali ajratiladi
- Web search sources telemetry'da saqlanadi, javob matnida ko'rsatilmaydi
- Inline `(Manba N)` va trailing `Manbalar:` `_sanitize_reply` orqali strip qilinadi

### Public rich content va URL (PUB1.0a, 2026-10-16)

- DB'dagi public HTML (landing/About/jamoa, legal/FAQ, kurs, tarif, Blog, SIT qo'llanmasi) legacy va V1'da faqat `public_rich` filteri orqali chiqadi: `core/rich_content_policy.py` → nomlangan `PUBLIC_EDITORIAL_V1` profili. Raw `|safe` va keng `bleach_tags.sanitize` public shablonlarda ishlatilmaydi; flag OFF legacy'ga qaytish xavfsizlikni chetlab o'tmaydi.
- Profil: script/style/svg/math/object kabi konteynerlar matni bilan olib tashlanadi; global `class/style/id` yo'q (faqat CKEditor `figure` classlari); havola `safe_url`dan o'tadi (`javascript:`/`data:`/`//host`/`/\host`/control/`user@host` rad, rad etilgan havola matn bo'ladi); rasm faqat `MEDIA_URL`/static'dan; iframe havolaga aylanadi yoki yo'qoladi. Qisqa matn/meta uchun `public_plain_text` (`BlogPost.plain_text` ham).
- Admin URL: `frontend/public_url_policy.py` — navigatsiya (navbar/footer/ijtimoiy) faqat lokal/https/mailto/tel, nav elementlari context processor'da bir marta filtrlanadi; kontent/manba havolasi (SIT) http'ni ham qabul qiladi. V1 `public_url` filteri shu siyosatga delegatsiya qiladi.
- Private dars/imtihon/amaliyot kontenti ataylab global `bleach_tags.sanitize`da qoladi. Save/publish paytidagi snapshot tekshiruvi hali yo'q (writer slicelari).

### Auth urinishlari cheklovi (PUB1.0c, 2026-10-16)

- `users/auth_abuse.py` yagona qaror: login (hisob + IP, blok `authenticate`dan oldin), ro'yxat (IP), parol tiklash (email + IP) va Telegram init (IP). Limitdan keyin generik `429` + `Retry-After`; hisoblagich hisob mavjudligidan qat'i nazar yuradi.
- `users.AuthThrottleBucket` faqat HMAC digest saqlaydi; fixed window, doimiy blok yo'q; saqlash xatosida fail-open. Limit/oynalar `OperationalSettings` (owner `Vaqt va limitlar` paneli, audit bilan), yoqish/o'chirish `auth_throttle_enforcement` flagida.
- Control Center `auth_throttle` probe'i: enforcement OFF, production'da `TRUSTED_PROXY_HOPS=0` yoki jadval chegaradan katta bo'lsa AMBER.
- Enumeration (PUB1.4c): login backend noma'lum identifikator uchun ham parolni xeshlaydi; parol tiklash xati `users.frontend_v1_auth.AfterResponseRedirect` bilan javobdan keyin yuboriladi; ro'yxatda xato urinish ham sanaladi (`auth_register_attempt_ip_limit`) va limit sahifasi formani tekshirmaydi. Yangi auth eshigi (admin, parol o'zgartirish kabi) `auth_abuse` yordamchisini chaqiradi — o'z hisoblagichini yozmaydi. `users/test_auth_enumeration.py` qulflaydi.

### Telegram orqali kirish (PUB1.0d, 2026-10-16)

- `users/telegram_auth_service.py` yagona holat mashinasi; view'lar (`users/views.py`) faqat adapter. `POST /users/telegram-auth/init/` (CSRF, PUB1.0c cheklovi, bir brauzerda bitta faol oqim, xavfsiz `next` sessiyada) → bot `/start auth_<token>` qatorni lock qilib `pending → authenticated` → `GET .../status/<token>/` (hech narsa yozmaydi) → `POST .../consume/<token>/` (CSRF, brauzer kaliti, row lock, bir martalik `used`, keyin `login()`). `POST .../cancel/` faqat shu brauzer oqimini yopadi.
- Begona brauzer, kalitsiz so'rov va mavjud bo'lmagan token bir xil `not_found` javob oladi. Eski qatorlar init'da bounded va `manage.py prune_telegram_auth` bilan tozalanadi.
- Klient: ikkala renderer `components/telegram_auth_panel.html` + `static/frontend_v1/js/login.js` (PUB1.4e; eski `static/js/telegram-login.js` o'chirildi). Polling oralig'i va umri init javobidan (`poll_ms`, `expires_in`, `code`, `qr` — `segno` SVG data URI, telefonda yashirin).
- Bot tasdig'i ikki qadam (PUB1.4e): `describe_telegram_auth_request` xabar + kod + «Kirishni tasdiqlash» / «Bu men emas» (`tgauth:ok:`/`tgauth:no:` callback); faqat tugma `handle_telegram_auth_token`ni chaqiradi. Rad etish `declined` holat — brauzer darhol ko'radi. Havolani ochishning o'zi hech kimni kiritmasligini `users/test_telegram_auth_ux.py` qulflaydi.

### Sertifikat ochiq tekshiruvi (PUB1.5c, 2026-10-20)

- Ochiq tekshiruv faqat `courses/certificate_verifier.py` orqali: `lookup(token)` minimal proyeksiya (bog'liq jadvalga so'rov yo'q), holat o'zgarishi `set_public_status` (sabab + `verification_revision` CAS + audit). Kodni (`public_token`) logga, auditga, xabarga yoki qidiruvga chiqarmang; yangi sertifikat `ensure_public_token` bilan kod oladi.
- `/certificates/verify/<token>/` flag `certificate_public_verifier` (default OFF) ostida; o'chiq, yo'q, yashirin va noto'g'ri kod bir xil 404. `courses/test_certificate_verifier.py` qulflaydi.
- To'liq sertifikat hujjati va ballar ilovasi faqat `can_view_document` (egasi yoki faol xodim) bilan; eski `AZ-…` havola boshqalarga minimal ko'rinish (flag `certificate_legacy_public_view`). Sertifikatga yangi ochiq maydon qo'shsangiz — minimal proyeksiyaga emas, egasining hujjatiga. `courses/test_certificate_legacy.py` qulflaydi.

### Brauzer xotirasi va tashqi manbalar (PUB1.5b, 2026-10-19)

- Cookie, localStorage yoki sessionStorage'ga tegadigan har yangi kod `frontend/privacy_inventory.py` `ITEMS`ga yoziladi, keyin `manage.py privacy_inventory --write` — aks holda `frontend/test_privacy_inventory.py` yiqiladi. Yangi tashqi manba (script/link/img/iframe) `THIRD_PARTY`ga; kuzatuv domenlari (`TRACKER_HOSTS`) na sahifada, na CSP'da bo'lmaydi.
- Ma'lumot yig'adigan yangi forma `frontend/activity_notices.py`ga eslatma qo'shadi va `{% load activity_notice %}{% activity_notice "kalit" "klass" %}` bilan chizadi. Matn kodga mos bo'lishi shart; saqlash muddati maxfiylik siyosatida (PUB1.5a), eslatmada emas.

### Public GET yozmaydi (PUB1.0e, 2026-10-17)

- Singleton sozlamalar (`SiteSettings`, `AuthPageSettings`, `LandingPage`, `AboutPage`, `BlogHomeSettings`): o'qish uchun `Model.current()` — qator yoki saqlanmagan default nusxa, hech qachon yaratmaydi. `Model.load()` faqat tahrir (backoffice/admin) yo'llari uchun: qatorni yaratadi.
- Huquqiy sahifa: maxfiylik/shartlar — `frontend.legal_revisions.effective_revision(kind)` (PUB1.5a: o'zgarmas versiyalar, owner `/backoffice/legal/`da yozadi/tasdiqlaydi/nashr qiladi); FAQ — `LegalPage.published("faq")`. Yo'q bo'lsa legacy/V1 "hali e'lon qilinmagan", `503` + `noindex`. Holat o'zgarishi faqat servis orqali (CAS + audit); testda `frontend/testing_legal.publish_legal`.
- `core/public_readiness.py` + Control Center `public_content`: yo'q huquqiy sahifa qizil, eski avtomatik namuna matn sariq, sozlama qatori yo'q sariq.
- Yagona ruxsat etilgan public GET yozuvi — blog maqola o'qish hisoblagichi (PUB1.0g'da qayta ko'riladi). `frontend/test_public_get_write_free.py` buni qulflaydi.

### Parol tiklash xati (PUB1.0f, 2026-10-17)

- `core/email_delivery.py` — email yetkazish qarori: non-local profilda console/dummy/locmem/filebased "jim" backend. Shu qarorni Control Center email chirog'i, `manage.py check --deploy` (`users/checks.py`, `azurelms.E101`) va parol tiklash sahifasi ishlatadi.
- Jim backendda tiklash fail-closed: forma o'rniga halol xabar, POST `503`, xat yuborilmaydi. Lokal console ruxsat (xat terminalga chiqadi).
- `users/forms.py::UzbekPasswordResetForm` — o'zbekcha `registration/password_reset_subject.txt`, `..._email.txt`, `..._email.html`; SMTP xatosi foydalanuvchiga ko'rinmaydi, `auth.password_reset.delivery_failed` audit yozuvi (id + xato turi) va email chirog'i sariq.
- Tasdiq havolasi sahifasi `Referrer-Policy: no-referrer`. Production'da `EMAIL_HOST`/`EMAIL_HOST_USER`/`EMAIL_HOST_PASSWORD`/`DEFAULT_FROM_EMAIL` majburiy (`deploy/env.example`).

### Blog o'qish va olqish kuzatuvi (PUB1.0g, 2026-10-17)

- `blog/utils.py::reader_key` — faqat kirgan foydalanuvchi (`user:<id>`); anonim uchun `None`. Anonim maqola o'qish hech narsa yozmaydi va cookie qo'ymaydi; eski bir yillik `blog_visitor` cookie ko'rilsa o'chiriladi.
- Kirgan o'quvchi: `BlogPostRead(post, user)` bir marta, IP xeshi/user-agent yozilmaydi. Olqish (`blog:clap`) login talab qiladi.
- Eski yig'ilgan data: `manage.py purge_blog_read_tracking` (hisobot) / `--apply` (anonim qatorlar o'chadi, IP/UA bo'shatiladi, jami sonlar saqlanadi). Control Center `public_content` qolgan qatorlarni sariq ko'rsatadi.
- Ixtiyoriy anonim analytics faqat PUB-D6 owner qarori bilan (PUB1.5b/PUB1.8a).
- Ro'yxat so'rovi `blog/listing.py` (PUB1.6a): kirish chegarasi `frontend/public_query.py`dan (katalog bilan umumiy), havolalar faqat `BlogListQuery.url()`dan. Ochiq sahifada odam nomi faqat `public_person` / `frontend/public_people.py` orqali — `get_full_name|default:username` yozmang. `blog/test_public_contract.py` qulflaydi.

### Public route registri (PUB1.1a, 2026-10-17)

- `frontend/public_policy.py`: har nomli route `PUBLIC_SURFACES` (siyosat bilan), `OPS_ROUTES` yoki `PRIVATE_ROUTES`/`PRIVATE_NAMESPACES`da. **Yangi route qo'shganda shu faylda tasniflang** — aks holda `manage.py check` `azurelms.E201` beradi va test runner ishga tushmaydi.
- `frontend/public_route_snapshot.json` — har route uchun anonim/kirgan/faolsiz GET va anonim HEAD/POST natijasi. Xulq ataylab o'zgarsa: `UPDATE_PUBLIC_ROUTE_SNAPSHOT=1 python manage.py test frontend.test_public_route_registry`.
- `manage.py audit_public_routes` — statik hisobot (so'rov yubormaydi). Registry deklarativ: view'lar undan qaror olmaydi.

### Public metadata (PUB1.1b, 2026-10-17)

- Har `<head>` egasi `{% load public_meta %}{% public_meta_tags %}` ni chaqiradi (xato sahifasi `force_noindex=True`). Description/robots/canonical/OG/Twitter/JSON-LD **shablonlarga qo'lda yozilmaydi** — `frontend/public_meta.py` adapterlari kontekstdagi obyektdan (course, post, university, article, legal_page, page) quradi.
- Absolute URL faqat `settings.PUBLIC_CANONICAL_ORIGIN` (`frontend.public_meta.absolute_url`); `request.build_absolute_uri` public sahifada ishlatilmaydi.
- **Formasi bor sahifaga `Referrer-Policy: no-referrer` (sarlavha yoki `<meta>`) qo'ymang**: brauzer formani `Origin: null` bilan yuboradi va Django CSRF 403 beradi; maxfiylik uchun `same-origin` yetarli. `frontend/test_form_origin.py` brauzer qoidasini tekshiradi (Django test client `Origin` yubormaydi).
- Public route sarlavhalari (Cache-Control, Pragma, X-Robots-Tag, Referrer-Policy, Permissions-Policy) va method'i `frontend/public_response.py` middleware'ida registrdan (PUB1.1d) — **view'da `patch_cache_control` bilan alohida yozilmaydi**. Theme CSS `?v=<kontent xeshi>` bilan immutable.
- `/robots.txt` va `/sitemap.xml` (`frontend/crawler_views.py`, PUB1.1c).

### Public da'volar dalili (PUB1.2a, 2026-10-18)

- Statistika (talaba soni, foiz, reyting) va o'quvchi fikri public sahifaga faqat `frontend/public_claims.py` selektorlari orqali (`verified_landing_statistics`, `verified_about_statistics`, `public_testimonials`). **To'g'ridan-to'g'ri `Statistic.objects`/`Testimonial.objects` public shablon/view'da ishlatilmaydi.**
- Bosh sahifa va "Biz haqimizda" konteksti `frontend/public_content.py` proyeksiyasidan (PUB1.2b): renderer'ga xos, to'liq tartibli, learner PII'siz; `frontend/test_public_content.py` so'rov budjetini qulflaydi.
- Public menyu (PUB1.2d): legacy va V1 sarlavha/footer faqat `LandingNavItem` (`landing_nav_items`, `footer_groups`) — **shablonga havola qotirilmaydi** (legacy: `components/public_nav_items.html`). SIT — `sit` kaliti. Ro'yxat yopiq bo'lsa (`public_registration_open`) ro'yxatga olib boruvchi CTA/menyu qatori chiqmaydi, o'rniga kurslar katalogi. Aloqa faqat `SiteSettings.public_contact_phone/email` orqali (model namunasi = sozlanmagan); ijtimoiy tarmoq `components/public_social_links.html`. `frontend/test_public_shell.py` qulflaydi.
- Kurs katalogi (PUB1.3a): qidiruv faqat `Course.search_text` (`courses/catalog.py`) orqali — **tavsif HTML'ida `icontains` yozilmaydi**. Kirish `CatalogQuery.from_params`dan; katalog havolalari `catalog.url(...)`dan (xom `request.GET` yoki `{% querystring %}` emas). Normallashtirish o'zgarsa `manage.py rebuild_course_search --apply`. `courses/test_public_catalog.py` qulflaydi.
- Kurs taklifi (PUB1.3b): public sahifadagi qabul/tarif/narx/CTA faqat `courses/public_offer.py` (`build_offer`, `build_offers`, `offer_cta`) orqali. Guruh tanlash qoidasi bitta: `cohorts.checkout_service.choose_checkout_cohort` — **checkout va proyeksiya ikkalasi shuni chaqiradi; qoidani faqat shu yerda o'zgartiring**. Narx `Plan.price`dan, `Course.price` emas. `courses/test_public_offer.py` checkout bilan tengligini qulflaydi.
- Kurs sahifasi faktlari (PUB1.3c): `courses.public_offer.build_course_facts` — shablon 0/bo'sh faktni ko'rsatmaydi; sertifikat faqat `facts.certificate` (oraliq + yakuniy imtihon) bo'lsa. Narx ko'rinishi `{{ price|public_som }}` (`frontend/templatetags/public_content.py`). Marketing bandini shablonga qotirmang — `courses/test_public_course_page.py`.
- Xarid niyati (PUB1.3d): kurs sahifasidan auth'ga raw `next=/checkout/...` emas, `frontend.public_intent.continue_url(...)` beriladi (imzoli, muddati `OperationalSettings.public_intent_minutes`). Qaytish `courses.public_offer.resolve_purchase_intent` orqali — niyat hech qachon narx yoki huquq manbai emas. `courses/test_public_intent.py` qulflaydi.
- Auth formalari (PUB1.4b): yangi forma `data-auth-validate` oladi va `frontend_v1/js/auth-validation.js` yuklaydi; xato joyi `<id>_error` (legacy: `includes/field_errors.html` `error_id=` bilan), xulosa `[data-form-errors]` + `field_error_count`. Flash xabar bilan forma xatosini takrorlamang. `users/test_auth_clarity.py` qulflaydi.
- Public moslashuvchanlik chegaralari: V1 mobil menyu `< 1200px`, footer yig'ilishi `< 640px` (`static/frontend_v1/css/public.css` + `js/public-header.js`); legacy mobil menyu `≤ 1180px`, footer `≤ 760px` (`static/css/public-shell.css` + `js/public.js`). **CSS va JS chegarasini birga o'zgartiring** — `frontend/test_public_responsive.py` ularning mosligini tekshiradi.
- Dalil: `PublicClaimEvidence` (matn xeshi, muddat, sabab, revizion); owner `backoffice/claims/` sahifasida tasdiqlaydi/qaytaradi; `manage.py audit_public_readiness` — o'qish hisoboti. Testlarda statistikani ko'rsatish uchun `frontend.test_public_claims.approve_for_test`.
 Sitemap manbalari `frontend/public_sitemap.py::SOURCES`da — yangi public obyekt turi (masalan SIT1.7a) ikkinchi sitemap emas, shu yerga manba qo'shadi va sahifa view'ining ayni tanlovini ishlatadi.

### Production safety

- Local mode remote DB/Redis/S3'ga tasodifan ulanmaydi (`LOCAL_USE_REMOTE_SERVICES=True` bo'lmasa)
- `SECRET_KEY` prod uchun majburiy
- `SECURITY_STRICT` prod'ga yaqin muhitlarda yoqilishi kerak

### 2026-07-22 auditida ochiq qolgan access gaplari

- ~~`TelegramAuthSession` authenticated tokeni status endpointda bir martalik consume/expiry qilinmaydi; replay login xavfi bor.~~ **Yopildi 2026-07-23** (`e7cd4a6`): token bir martalik (`consumed_at`), brauzerga bog'langan (`client_key`), `authenticated` holat TTL'ga bo'ysunadi.
- ~~Telegram webhook secret uchun taniqli default mavjud; mismatch request yuborgan `received` token logga yoziladi.~~ **Yopildi 2026-07-23** (`5bea4a5`): default bo'sh + fail-closed webhook; mos kelmagan token logga yozilmaydi; `constant_time_compare`.
- O'chirilgan (deaktivatsiya qilingan) staff bot admini hisoblanardi. **Yopildi 2026-07-23** (`5bea4a5`): `is_active_staff()` va `resolve_identity` orqali `is_active` tekshiriladi.
- ~~WebSocket room authorization connect vaqtida tekshiriladi; ochiq socket uchun enrollment/access o'zgarishini qayta tekshirish yo'q.~~ **Yopildi 2026-08-15 (A0b/4):** ruxsat har `receive()` da qayta hisoblanadi (foydalanuvchi holati ham DB'dan qayta o'qiladi); yo'qolgan bo'lsa socket `4403` bilan yopiladi.
- ~~Model validatorlari oddiy `save/create`da avtomatik ishlamagani sabab uploadlar real MIME/magic-byte gate'dan to'liq o'tmaydi.~~ **Yopildi 2026-08-15 (A0b/2):** `core/upload_validation.py` faylning boshidagi baytlaridan turini aniqlaydi (`image`/`document`/`audio` profillari, hajm capi va kengaytma izchilligi). Gate view/servis darajasida — chat biriktirmasi, to'lov cheki, vazifa fayli, imtihon audiosi va avatar. Klient yuboradigan `content_type` va fayl nomiga ishonilmaydi.
- ~~Private uploadlar joriy default S3 storage sabab public-read bo'lishi mumkin.~~ **Yopildi 2026-08-15 (A0b/3)** — yuqoriga qarang. Avatar ataylab public qoldi: uni boshqa foydalanuvchilar chat va reytingda ko'radi, `05-launch-ops.md` bo'yicha bu alohida owner qarori.

Ochiq bandlar joriy capability emas, backlog `A0b` release gate'i. Yopilgan har band kod/test evidence bilan shu ro'yxatdan olib tashlanadi.

---

## 12. Task → fayl xaritasi

| Task | Boshlash nuqtasi |
|---|---|
| AI javob sifati | `ai/agent/engine.py`, `ai/prompts/builder.py`, `ai/providers/` |
| Skill qo'shish | `ai/skills/registry.py`, `ai/skills/<slug>/SKILL.md`, `messenger/tests.py` |
| Memory | `ai/memory/service.py`, `repository.py`, `retriever.py`, `messenger/models.py` |
| RAG | `ai/rag/context.py`, `messenger/rag.py`, `LessonRAGChunk`, `reindex_rag` |
| Messenger UI | `templates/messenger/*.html`, `static/css/messenger-shell.css`, `static/js/messenger-chat.js` |
| WebSocket bug | `messenger/consumers.py`, `messenger/routing.py`, browser console |
| AI async/task bug | `messenger/tasks.py`, `AIResponseRun`, Celery settings |
| Course/lesson | `courses/models.py`, `courses/views.py`, `templates/courses/`, `app-course-detail.css` |
| Checkout | `cohorts/views.py`, `cohorts/models.py`, `subscriptions/models.py` |
| Dashboard | `users/views.py`, `templates/users/dashboard.html`, `app.css`/`app-shell.css` |
| Backoffice | `core/views.py`, `templates/backoffice/`, `backoffice-*.css` |
| Blog | `blog/models.py`, `blog/views.py`, `templates/blog/`, blog CSS |
| Study in Turkey | `sit/models.py`, `sit/selectors.py`, `sit/views.py`, `templates/sit/`, `static/css/sit.css` |
| Telegram | `bot/`, `messenger/tasks.send_telegram_notification`, `cohorts.Attendance` |
| Deployment | `core/settings.py`, `core/celery.py`, `Dockerfile`, `Procfile` |

---

## 13. Foydali buyruqlar

```powershell
# Venv
cd C:\Users\AZUREBEK\Documents\Codex\2026-08-13\new-chat\azurelms
.\venv\Scripts\activate

# Server
python manage.py runserver

# Telegram bot polling (alohida terminal)
python manage.py runbot

# Tekshiruvlar
python manage.py migrate
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py system_audit --json --fail-on never
python manage.py backup_db                    # izchil zaxira (WAL-safe)
python manage.py restore_db --input <fayl> --yes

# RAG/memory indeks — Gemini credential va supply budget ataylab ochiq bo'lsa
python manage.py reindex_rag --force
python manage.py reindex_rag --course-id 5 --force
python manage.py reindex_ai_memory --force

# Test — DIQQAT: kvota xavfsizligi uchun har doim `.env.local`siz yugurtiring,
# aks holda haqiqiy GEMINI_API_KEY yuklanadi va testlar bepul kvotani sarflaydi.
$env:AZURELMS_SKIP_ENV_FILE='1'; $env:GEMINI_API_KEY=''; $env:TELEGRAM_BOT_TOKEN=''
python manage.py test
python manage.py test ai.providers.tests aicontrol.tests messenger.test_embedding_supply
python manage.py test messenger
python manage.py test users.tests.DashboardProgressTests

# A8 concurrency proof — fayl bazasini talab qiladi (default in-memory'da skip bo'ladi)
$env:AZURELMS_TEST_FILE_DB='1'; python manage.py test aicontrol.test_supply_concurrency
```

---

## 14. Muhim eslatmalar

1. **Yagona checkout:** `C:\Users\azizb\Desktop\project\azurelms`; versiyalar uchun §2. Yo'l va branch volatile: har sessiyada `git status --short --branch` va `git branch -a` source of truth (2026-09-10 dan worktree ishlatilmaydi — bitta checkout); eski OneDrive/`C:\Projects` yo'llari faqat historical yozuvlarda uchrashi mumkin.
2. **Bootstrap YO'Q:** barcha shell'da `tokens.css` + custom CSS. Yangi sahifa qo'shganda shu printsipga rioya qilish.
3. **`<SAVE_MEMORY>` tag:** AI javobida `<SAVE_MEMORY>category: fakt</SAVE_MEMORY>` ko'rinishida chiqsa, extractor ajratib `AIMemoryFact`'ga yozadi. Category: `preference`, `learning_goal`, `weak_topic`, `schedule`, `profile`, `do_not_remember`, `other`.
4. **`@azure` mention:** AI bo'lmagan xonada xabarda `@azure` so'zi bo'lsa, AI ham javob beradi.
5. **AI memory toggling:** Foydalanuvchi `ai_memory_enabled=False` qilsa, `MemoryService` to'liq disable (extract ham, retrieve ham).
6. **YouTube embed:** owner embed bloklasa platforma majburlab ocholmaydi — fallback UX kelajakda kerak bo'lishi mumkin.
7. **SIT data gate:** qabul, narx va viza kabi vaqtga sezgir public ma'lumot `source_url` va `last_verified_on`siz nashr qilinmaydi. `playground/SIT/` runtime emas.
8. **`.gitignore`:** `.claude/`, `.tools/`, `.codex/`, `__pycache__/`, `*.pyc`, `db.sqlite3`, `media/`, `venv/`, `.env` va `.env.local`.
9. **Resurs/A8 chegarasi:** DigitalOcean admissioni HOLD; AWS deploy'ining so'nggi qayd qilingan dalili 2026-09-26ga tegishli. A8 supply guard va SQLite/CI PostgreSQL prooflari bor; alohida OS-process takrori ochiq. Batafsil kafolatlar va tarixiy test dalili yuqoridagi runtime bo'limida. Lokal regression, deploy yozuvi va ownerning production `GO` qarori alohida.
10. **Joriy vision chegarasi:** `image_qa` skill mavjud, lekin Gemini adapteri vision'ni qo'llamaydi; rasm tahlili current capability emas.
11. **Schema tarixi:** `aicontrol/0002_ai_supply_budget`, `messenger/0014_ai_response_idempotency`, `users/0015_free_tier_model_default` va `users/0016_alter_notification_options` uchun local SQLite'ga apply qilingani oldingi kontekstda qayd etilgan. Bu to'liq joriy migration ro'yxati emas; keyingi rollout dalillari tegishli bosqich hujjatlarida. Muayyan runtime schema holati o'sha muhitda tekshiriladi.
12. **Model lifecycle:** primary `gemini-3.1-flash-lite`, temporary fallback `gemini-3.5-flash-lite`. `gemini-2.5-flash-lite` yangi chaqiruvlarda `404` bergani uchun retired va runtime'da rad etiladi. 3.7 Flash joriy project snapshotidagi 20 RPD sabab hozir admit qilinmagan.

---

*Bu hujjat har major feature qo'shilganda yangilanib turishi kerak. Yangilash protokoli `rules-for-agents.md` da.*
