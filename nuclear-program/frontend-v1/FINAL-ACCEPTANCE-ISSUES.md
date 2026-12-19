# Yakuniy qabul — ochiq nuqsonlar

**Dashboard scope qaydi — 2026-10-15:**
[DASHBOARD-01](DASHBOARD-REFORM-PLAN.md) authenticated learner/teacher/Mini App
va existing Backoffice entry uchun alohida audit/roadmap berdi. Bu hujjatdagi
UX/DATA/RULE bandlari yopilmadi. Dashboard rejasidagi P0lar ham runtime’da
tuzatilgan deb belgilanmaydi. Birinchi kesim DASH1.0a — global users/chats
PII/message context, canonical receipt decision writer, foreign receipt file va Bot `/stat`/`/cheklar` staff scope’idagi
existing A0b regression; affected release uchun stop-ship, I1/I2 rendererini
qayta ochish emas.

**Joriy qabul chegarasi — 2026-10-15:** [loyihaning holat markazi](../README.md).
[B2.6](BACKOFFICE-02-STAGE-6.md) bilan backoffice’ning olti bosqichi lokal
texnik tekshiruvdan o‘tdi va `main`ga birlashdi. Bu quyidagi UX/DATA/RULE
bandlarini yoki owner, haqiqiy qurilma/zoom/AT va production qabulini yopmaydi.
DC6 owner qabuli hamon PENDING.

Real dizayn portida quyidagi qismlar qurilgan:
[kodsiz ustaxona](BACKOFFICE-REFORM-STAGE-4.md) canonical qoralama/nashr/tarix/
rollback xizmatini qurdi; [B2.5](BACKOFFICE-02-STAGE-5.md) sakkizta eski
boshqaruv formasini mavjud sozlamalarga uladi. Bu chegaralangan runtime
dalili barcha prototip yuzalari, mustaqil SIT/Mini App qobig‘i, vendor/print
yoki native/owner qabuliga teng emas.

## Qabul tarixi va ochiq bandlar

Quyidagi sanali qaydlar o‘sha paytdagi dalillarni saqlaydi; ularning eski
port/navbat ta’rifi yuqoridagi joriy holatni almashtirmaydi. Jadvaldagi
OPEN/PARTIAL bandlar alohida yopish dalili bo‘lmaguncha ochiq qoladi.

**2026-10-10 DC6:** [yakuniy ko‘rib chiqish va tiklash paketi](DESIGN-01-DC6-ACCEPTANCE.md)
tayyorlandi. Ustaxonada 8 qadamli yo‘riqnoma; lokal walkthrough va alohida
papkadan tiklash sinovi o‘tdi. Owner qabuli PENDING; native/print/AT/Telegram,
DC4/DC5 real port va oldingi qabul bandlari OPEN. Quyidagi yozuvlar tarixiy.

2026-09-28. Owner qarori: hozir prototip navbati davom etadi, quyidagi
nuqsonlar yakuniy tuzatishda tekshiriladi. Bu defer — FIXED/PASS emas.
Yangi redesign yoki production mutation vakolati emas.

| ID | Holat / ustuvorlik | Dalil va yopish mezoni |
|---|---|---|
| UX-01 | OPEN · major | Owner iPhone **Chrome**da Azure AI inputiga bosganda klaviatura ochilib, chat ko‘rinmay qolishini screenshot bilan ko‘rsatdi; yana scroll kerak. Local `static/frontend_v1/js/messenger.mjs:74` faqat visualViewport.height/resize oladi; offset/scroll boshqaruvi yetishmasligi **gumon**, native reproduksiya emas. Input focus→typing→keyboard close/reopen/rotate, history position va composer ko‘rinishi real iPhone Chrome’da sinalmaguncha yopilmaydi. AI yuborish/provider talab qilinmaydi. |
| UX-02 | PARTIAL · copy/UX | [Packet83](UX02-LEARNER-COPY-PROTOTYPE.md):8 lokal o‘quvchi sahifasi va2shell footeridagi ortiqcha/eskirgan matnlar soddalashdi; zarur safety/draft/xato saqlandi. Qolgan yuzalar va dinamik matn/til/apostrof auditi ochiq. Real V1/migratsiya/eski-ko‘rinish yozuvlari runtime portda alohida tuzatiladi; AWS o‘zgarmadi. |
| UX-03 | PARTIAL · checkout | [Packet84](UX03-CHECKOUT-CLARITY-PROTOTYPE.md): lokal renewal hisob-kitobi file/submitdan oldinda, tarifda auto quote GET, promo Enter/retry va stale/unknown himoyasi tekshirildi. Prototip pullari avvaldan formatted; bitta stepper. Real source money format/card copy/rekvizit va bank-app recovery ochiq. 30 daqiqa real admin sozlamasi, himoya olib tashlanmaydi; synthetic quote timed expiryga ega emas. Yangi enrollment entry-only, to‘liq checkout qabuli emas. |
| DATA-01 | OPEN · real release verification | Source default karta raqami va seed 2400+/94%/4.9 bor. AWSning amaldagi qiymati bu auditda tekshirilmagan. Rekvizit va marketing dalillari owner bilan tekshiriladi; taxminiy statistika nashr qilinmaydi. |
| RULE-01 | OPEN · owner decision | Dars access faqat immediate predecessor assignmentsga qaraydi. Qat’iy transitive ketma-ketlik kerakmi — owner qarori; qarorsiz business-rule o‘zgarmaydi. |
| UX-04 | PARTIAL · auth | [Packet85](UX04-AUTH-CLARITY-PROTOTYPE.md):4 lokal auth formada bitta inline xato+son, native email/required+mismatch birga, first-invalid fokus va44px havolalar;881 Django/246 Node,56responsive+24state. Real V1 duplicate/errorlist/strength, footer/legal va AI onboarding CTA hali ochiq. Native keyboard/AT/owner qabul bajarilmagan. AWS unchanged. |
| UX-05 | FIXED · lokal test | 2026-12-19. Birinchi chek tasdig‘i bitta to‘lov bildirishnomasini yaratadi. Bog‘langan Telegram hisobi uchun bitta yetkazish yozuvi ochiladi. Takroriy tasdiqda qo‘shimcha xabar chiqmaydi. Uzaytirish uchun alohida to‘lov xabari tekshirildi. |
| UX-06 | OPEN · public continuity | Logged-in headerda O‘quv maydoni bor, mobilda menyu ichida. Katalog filter/first-fold, detail price/CTA/0 exam, landing CTA, pricing bullet/feature, rich description spacing, favicon fallback tekshiriladi. |

2026-10-15dagi [PUBLIC-01](PUBLIC-REFORM-PLAN.md) ushbu jadvalni yopmaydi;
implementatsiya tartibini aniqlashtiradi. `DATA-01` PUBLIC-01dagi claim evidence
va readiness (`PUB1.2a`, `PUB1.8b`), `UX-04` accessible auth (`PUB1.4b–e`),
`UX-06` esa shell/landing/catalog/offer/intent (`PUB1.2d`, `PUB1.3`, `PUB1.4a`)
kesimlariga map qilindi. Har band faqat o‘z runtime va qabul dalili bilan
PARTIAL/OPEN holatidan chiqadi.

Claude kuzatuvlari to‘liq native regression yoki server attestatsiyasi emas.
AI javobi, imtihon, Classbook, Telegram login va real telefonning qolgan
yo‘llari NOT TESTED; mavjud gate hujjatlari bilan birga qabulda tekshiriladi.
Tarixiy navbat qabul/tuzatish → DESIGN-01 qurilishi edi.
2026-10-10 owner topshirig‘i bilan [DC1 inventari](DESIGN-01-DC1-MAP.md)dan
keyin [DC2 forma/qoralama/preview](DESIGN-01-DC2-PREVIEW.md) va
[DC3 lokal kontrast/typography guard](DESIGN-01-DC3-VALIDATION.md) ham oldinga olindi.
Keyin [DC4 lokal nashr/tarix/rollback](DESIGN-01-DC4-RELEASE.md) qurildi.
[DC5 lokal consumer regressiyasi](DESIGN-01-DC5-REGRESSION.md) ham bajarildi.
DC6 ko‘rib chiqish paketi ham tayyor; uning owner qabuli va jadvaldagi ochiq
bandlar yopilmadi. Real portning keyingi chegaralangan natijasi yuqorida;
native zoom/AT va production relizi alohida dalil talab qiladi.

## Packet77 paritet auditi — finalda yo‘qolmasin

[Q08 audit jadvali](Q08-DATED-ATTENDANCE-PROTOTYPE.md) to‘liq dalil va
chegarani beradi. Quyidagilar yangi URL yoki yangi redesign emas:

- [x] ~~PAR-01 lokal kurs formasidagi4/14 maydon farqi~~:
  [Packet80](PAR01-COURSE-FIELDS-PROTOTYPE.md),2026-10-03. Create/edit14field,
  exact receipt, stale-reload baseline va saved active list parity tekshirildi.
  Plain-text cap/current-teacher scope/native va real adapter chegarasi ochiq.
- [x] ~~PAR-02 lokal AI compact action menyusi~~:
  [Packet79](PAR02-AI-COMPACT-PROTOTYPE.md),2026-10-01. Ism/matn va44px
  `⋯`; copy/feedback native dialogda, keyboard/focus/unknown/reload
  va48 responsive check. Native long-press/AT va UX-01 alohida OPEN.
- [x] ~~PAR-03 admitted lokal blog interaction/SIT handoff~~:
  [Packet81](PAR03-PUBLIC-INTERACTIONS-PROTOTYPE.md),2026-10-04. Comment/
  one-level reply/like/clap, native fallback/draft/stale/unknown receipt;
  SIT existing AI/tutor link (ariza backend emas).858 Django/223 Node,
  final73/48 DOM responsive. Screenshot unavailable: pixel/native/owner
  acceptance hamda real canonical idempotency adapteri alohida OPEN.
- [x] ~~PAR-04 lokal re-review / first-review farqi~~:
  [Packet78](PAR04-EXAM-REREVIEW-PROTOTYPE.md),832 Django/203 Node/48
  responsive; yangi private draft eski published natijani almashtirmaydi,
  explicit publish talab qilinadi. Native/real port qabuli alohida ochiq.
- [x] ~~PAR-05 admitted lokal funksional paritet~~:
  [Packet82](PAR05-JOURNEY-PARITY-PROTOTYPE.md),2026-10-04. Deleted receipt404/
  history removal, unknown reconcile,2aliases va picker filtered return.
  869 Django/227 Node, desktop browser/screenshot dalili. Compact viewport
  vositasi effective enni o‘zgartirmadi: responsive/native/owner qabul OPEN,
  G3 yoki real port emas. PAR-01..05 local implementation tugadi.

Dars topshirig‘i va bir javobli test authoring’i keyinchalik
[B2.2](BACKOFFICE-02-STAGE-2.md)da qurildi; ishlatilgan kontent himoyasi saqlanadi.
Bu keng Q14, U17/A2-D01 yoki boshqa capability qarorlarini avtomatik yopmaydi;
ushbu qabul ro‘yxati yangi imkoniyatni boshlash uchun ruxsat emas.
Native/AT/provider go-no-go ham alohida qoladi.
