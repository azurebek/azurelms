"""Read-only operational snapshot shared by web and CLI adapters."""

from __future__ import annotations

import os
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Mapping

from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.db.models import Max, Min
from django.utils import timezone

from core.operational_settings import current_thresholds

from .guidance import GUIDANCE, STATUS_GUIDANCE
from .registry import CAPABILITY_REGISTRY, CapabilityDefinition


STATUS_ORDER = {"green": 0, "amber": 1, "red": 2}


@dataclass(frozen=True)
class CapabilityResult:
    definition: CapabilityDefinition
    status: str
    summary: str
    details: tuple[tuple[str, str], ...] = ()

    @property
    def guidance(self):
        return GUIDANCE[self.definition.slug]

    @property
    def status_guidance(self):
        return STATUS_GUIDANCE[self.status]

    def as_dict(self) -> dict:
        return {
            "slug": self.definition.slug,
            "label": self.definition.label,
            "category": self.definition.category,
            "criticality": self.definition.criticality,
            "owner": self.definition.owner,
            "description": self.definition.description,
            "dependencies": list(self.definition.dependencies),
            "runbook": self.definition.runbook,
            "status": self.status,
            "summary": self.summary,
            "details": dict(self.details),
        }


@dataclass(frozen=True)
class ControlCenterSnapshot:
    generated_at: datetime
    environment: str
    release_sha: str
    overall_status: str
    results: tuple[CapabilityResult, ...]
    effective_config: tuple[tuple[str, str], ...] = field(default_factory=tuple)

    @property
    def counts(self) -> dict[str, int]:
        counts = {"green": 0, "amber": 0, "red": 0}
        for result in self.results:
            counts[result.status] += 1
        counts["total"] = len(self.results)
        return counts

    @property
    def attention_results(self) -> tuple[CapabilityResult, ...]:
        return tuple(result for result in self.results if result.status != "green")

    def as_dict(self) -> dict:
        return {
            "generated_at": self.generated_at.isoformat(),
            "environment": self.environment,
            "release_sha": self.release_sha,
            "overall_status": self.overall_status,
            "counts": self.counts,
            "effective_config": dict(self.effective_config),
            "capabilities": [result.as_dict() for result in self.results],
        }


def _result(
    definition: CapabilityDefinition,
    status: str,
    summary: str,
    **details,
) -> CapabilityResult:
    normalized = tuple((str(key), str(value)) for key, value in details.items())
    return CapabilityResult(definition=definition, status=status, summary=summary, details=normalized)


def _backend_name(config: dict) -> str:
    return str(config.get("BACKEND", "unknown")).rsplit(".", 1)[-1]


def _release_sha() -> str:
    for name in ("SOURCE_VERSION", "COMMIT_SHA", "GITHUB_SHA"):
        value = os.getenv(name, "").strip()
        if value:
            return value[:12]
    return "unknown"


def _database_probe(definition: CapabilityDefinition) -> CapabilityResult:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    from messenger.runtime import ready
    if not ready():
        return _result(definition, "red", "Messenger bazasi va dastur versiyasi mos emas.")
    return _result(
        definition,
        "green",
        "Database query muvaffaqiyatli.",
        engine=connection.vendor,
        alias=connection.alias,
    )


def _cache_probe(definition: CapabilityDefinition) -> CapabilityResult:
    config = settings.CACHES.get("default", {})
    backend = _backend_name(config)
    cache.get("azurelms:control-center:read-only-probe")
    local_only = "LocMem" in backend
    if local_only and not settings.IS_LOCAL:
        return _result(definition, "red", "Production shared cache ishlatmayapti.", backend=backend)
    return _result(
        definition,
        "green",
        "Local cache faol." if local_only else "Shared cache probe muvaffaqiyatli.",
        backend=backend,
    )


def _realtime_probe(definition: CapabilityDefinition) -> CapabilityResult:
    config = settings.CHANNEL_LAYERS.get("default", {})
    backend = _backend_name(config)
    in_memory = "InMemory" in backend
    if in_memory and not settings.IS_LOCAL:
        return _result(definition, "red", "Production realtime state processlar orasida bo'lishilmaydi.", backend=backend)
    return _result(
        definition,
        "green" if in_memory else "amber",
        "Local in-memory Channels faol." if in_memory else "Shared backend sozlangan; live heartbeat hali yo'q.",
        backend=backend,
    )


def _jobs_probe(definition: CapabilityDefinition) -> CapabilityResult:
    from core.celery import app as celery_app

    broker = str(celery_app.conf.broker_url or "")
    broker_kind = broker.split(":", 1)[0] or "unset"
    eager = bool(celery_app.conf.task_always_eager)
    memory_broker = broker.startswith("memory://")
    if memory_broker and not settings.IS_LOCAL:
        return _result(
            definition,
            "red",
            "Production job broker xotirada; joblar process restartda yo'qoladi.",
            broker=broker_kind,
            eager=eager,
        )
    if settings.IS_LOCAL and memory_broker and eager:
        return _result(definition, "green", "Local eager job rejimi faol.", broker=broker_kind, eager=eager)
    return _result(
        definition,
        "amber",
        "Broker sozlangan; worker/beat heartbeat hali o'lchanmaydi.",
        broker=broker_kind,
        eager=eager,
    )


#: Control Center kutadigan workerlar. Bugun bitta — Telegram outbox.
#:
#: Bot dispatcher'i (`telegram-dispatcher`) ataylab bu ro'yxatda **yo'q**,
#: garchi u ham `WorkerHeartbeat` yozsa. Sabab: u o'z chirog'iga ega
#: (`telegram_dispatcher`), chunki tiriklikdan tashqari javob vaqti va xato
#: foizini ham ko'taradi. Ikki joyda hisoblash bitta uzilishni ikkita qizil
#: chiroq qilib ko'rsatardi va owner ikki alohida nosozlik qidirardi.
EXPECTED_WORKERS = ("telegram-outbox",)


def _workers_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Worker tirikligini navbatdan emas, o'z belgisidan o'qiydi.

    Outbox probe'i sog'liqni navbat yoshidan chiqaradi, ya'ni navbat bo'sh
    bo'lsa o'lik worker ham yashil ko'rinadi. Bu yerda esa jarayonning o'zi
    yozib qoldirgan `WorkerHeartbeat` o'qiladi.
    """
    from aicontrol.models import WorkerHeartbeat

    beats = {beat.name: beat for beat in WorkerHeartbeat.objects.all()}
    missing, stale, alive = [], [], []
    for name in EXPECTED_WORKERS:
        beat = beats.get(name)
        if beat is None:
            missing.append(name)
        elif beat.is_dead():
            stale.append(name)
        elif not beat.is_alive():
            stale.append(name)
        else:
            alive.append(name)

    if stale:
        status = "red"
        summary = f"Worker javob bermayapti: {', '.join(stale)}."
    elif missing:
        # Lokalda bot odatda ishlamaydi — bu nosozlik emas, sozlanmagan holat.
        status = "amber" if settings.IS_LOCAL else "red"
        summary = f"Worker hech qachon belgi qoldirmagan: {', '.join(missing)}."
    else:
        status = "green"
        summary = "Barcha kutilgan workerlar tirik."

    return _result(
        definition,
        status,
        summary,
        expected=len(EXPECTED_WORKERS),
        alive=len(alive),
        stale=len(stale),
        never_seen=len(missing),
    )


def _detail_number(detail: dict, key, default=None, cast=int):
    """`WorkerHeartbeat.detail` — erkin JSON, ya'ni ishonchsiz kirish.

    Yozuvni **boshqa jarayon** va ehtimol **boshqa release** qoldirgan:
    deploy paytida eski bot hali yozayotgan, yangi probe esa allaqachon
    o'qiyotgan bo'lishi mumkin. Bunday nomuvofiqlik chiroqni «probe xatoga
    tushdi» degan qizilga aylantirmasligi kerak — u owner uchun noto'g'ri
    signal bo'lardi.
    """
    value = detail.get(key)
    if value is None:
        return default
    try:
        return cast(value)
    except (TypeError, ValueError):
        return default


def _dispatcher_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Kiruvchi update yo'li: tirikmi va tezmi (T4).

    **Probe hech narsa yubormaydi.** Bot tirikligini Telegram API'dan so'rash
    ham, test xabari yozish ham mumkin emas: sog'liq sahifasi tekshirayotgan
    narsasini o'zgartirmasligi kerak, va har sahifa ochilishida `getMe`
    chaqirish `/readyz` ni tashqi xizmatga bog'lab qo'yardi. Shuning uchun
    faqat jarayonning o'zi yozgan `WorkerHeartbeat` o'qiladi.

    **Trafiksizlik nosozlik emas.** `last_update_at` (oxirgi update) sog'liq
    signali sifatida ishlatilmaydi — tunda hech kim yozmasa sog'lom bot ham
    qizil bo'lib qolardi. Tiriklik `last_seen_at` dan o'qiladi, uni esa
    update'lardan mustaqil ishlaydigan flush sikli yozadi.

    **Ikki rejimda yosh ikki xil narsani bildiradi** — bu PR #108 review
    topilmasi va u haqiqiy nuqsonni ko'rsatdi:

    * **polling** — bot alohida jarayon va unda flush sikli bor, ya'ni yosh
      to'g'ridan-to'g'ri **tiriklik**: sikl yozmayotgan bo'lsa jarayon yo'q.
    * **webhook** — alohida bot jarayoni **yo'q**; update'lar web tier'ga
      (Daphne) keladi va har so'rov `async_to_sync` bilan o'z event loop'ini
      ochib yopadi, ya'ni fon sikli tirik qolmaydi. Shuning uchun yozuvni
      faqat update'ning o'zi olib keladi va yosh **o'lchovning yangiligini**
      bildiradi, jarayon tirikligini emas. Bu rejimda yosh bo'yicha RED
      berish yangi deploy'ni (hali hech kim yozmagan) va jim tunni nosozlik
      deb ko'rsatardi — ya'ni aynan shu docstring rad etgan xatoni webhook
      tarmog'ida takrorlardi. Web tier tirikligi boshqa chiroqlarning va
      `/readyz` ning ishi.

    **Oynadan eski raqam rang bermaydi.** `samples`/`p95` heartbeat yozilgan
    paytdagi oynani tasvirlaydi. Yozuvning o'zi o'sha oynadan eski bo'lsa,
    raqamlar muddati o'tgan: uch soat oldin o'lchangan sekinlik hozirgi
    sekinlik emas. Shu holatda rang berilmaydi, ammo raqam owner uchun
    ko'rinib turadi.
    """
    from aicontrol.models import WorkerHeartbeat
    from bot.metrics import MIN_ERROR_SAMPLES, WORKER_NAME as DISPATCHER_WORKER

    thresholds = current_thresholds()
    beat = WorkerHeartbeat.objects.filter(name=DISPATCHER_WORKER).first()
    if beat is None:
        settings_mode = str(getattr(settings, "TELEGRAM_MODE", "unknown"))
        # Webhook rejimida yozuvni faqat update olib keladi, ya'ni yangi
        # deploy'dan keyin birinchi xabargacha yozuv bo'lmasligi **normal**.
        # Lokalda esa bot odatda umuman ishlamaydi.
        expected_quiet = settings.IS_LOCAL or settings_mode == "webhook"
        return _result(
            definition,
            "amber" if expected_quiet else "red",
            (
                "Webhook rejimi: hali birorta update kelmagan, o'lchov yo'q. "
                "Webhook ro'yxatdan o'tganini tekshiring."
                if settings_mode == "webhook" and not settings.IS_LOCAL
                else "Bot hech qachon ishga tushmagan — o'lchov yo'q."
            ),
            mode=settings_mode,
        )

    detail = dict(beat.detail or {})
    age_seconds = max(0, int(beat.age().total_seconds()))
    # Rejimni jarayonning o'zi yozgan qiymatdan o'qiymiz: sozlama keyin
    # o'zgartirilgan bo'lishi mumkin, bu yozuv esa eski rejimda qilingan.
    mode = str(detail.get("mode") or getattr(settings, "TELEGRAM_MODE", "unknown"))
    polling = mode != "webhook"

    # Rejali to'xtatish yoshdan OLDIN tekshiriladi: to'xtatish yozuvining
    # `last_seen_at` i yangi, ya'ni yosh bo'yicha u "tirik" bo'lib ko'rinardi.
    if detail.get("stopped_at"):
        return _result(
            definition,
            "amber" if settings.IS_LOCAL else "red",
            "Bot ataylab to'xtatilgan (halokat emas).",
            stopped_at=str(detail["stopped_at"]),
            mode=mode,
            age_seconds=age_seconds,
        )

    # Eskirish chegarasi sozlanuvchi, ammo jarayonning yozuv oralig'idan
    # ikki baravar past bo'lib qolmaydi. Aks holda owner `metrics_flush_seconds`
    # ni oshirganda chiroq abadiy sariq bo'lib turardi — sozlama o'zini
    # nosozlikka aylantirardi. Oraliq heartbeat'dan o'qiladi, sozlamadan emas:
    # jarayon **o'zi ishlatayotgan** qiymat muhim.
    flush_seconds = max(0, _detail_number(detail, "flush_seconds", 0))
    stale_after = max(thresholds.dispatcher_stale_after_seconds, flush_seconds * 2)
    dead_after = max(thresholds.dispatcher_dead_after_seconds, stale_after + 1)

    samples = max(0, _detail_number(detail, "samples", 0))
    errors = max(0, _detail_number(detail, "errors", 0))
    p95_ms = _detail_number(detail, "p95_ms", cast=float)
    avg_ms = _detail_number(detail, "avg_ms", cast=float)
    error_percent = round(100.0 * errors / samples, 1) if samples else 0.0
    window_seconds = max(0, _detail_number(detail, "window_seconds", 0))
    updates_total = max(0, _detail_number(detail, "updates_total", 0))

    statuses, issues = ["green"], []

    if polling:
        if age_seconds > dead_after:
            statuses.append("red")
            issues.append(f"Bot {age_seconds} soniyadan beri belgi qoldirmadi.")
        elif age_seconds > stale_after:
            statuses.append("amber")
            issues.append(f"Bot belgisi {age_seconds} soniya oldin — kechikyapti.")
    elif age_seconds > dead_after:
        # Webhook: yosh tiriklik emas, o'lchov yangiligi. RED berilmaydi.
        statuses.append("amber")
        issues.append(
            f"O'lchov {age_seconds} soniya oldingi — webhook rejimida u faqat "
            "update kelganda yangilanadi, ya'ni bu jarayon tirikligini "
            "bildirmaydi."
        )
    if not polling and not updates_total:
        statuses.append("amber")
        issues.append("Webhook rejimida hali birorta update kelmagan.")

    # Oynadan eski raqam rang bermaydi: u o'zi tasvirlayotgan oyna
    # tugagandan keyin shunchaki tarix. Yozuv oralig'i qadar bo'shashma
    # qo'shiladi, aks holda normal sikl ham "eskirgan" bo'lib ko'rinardi.
    data_fresh = window_seconds <= 0 or age_seconds <= window_seconds + flush_seconds
    if not data_fresh and samples:
        issues.append("O'lchov oynasi muddati o'tgan — raqamlar tarix.")

    if p95_ms is not None and data_fresh:
        if p95_ms >= thresholds.handler_latency_red_ms:
            statuses.append("red")
            issues.append(f"Javob vaqti p95 = {p95_ms} ms.")
        elif p95_ms >= thresholds.handler_latency_amber_ms:
            statuses.append("amber")
            issues.append(f"Javob vaqti p95 = {p95_ms} ms — sekinlashgan.")

    # Xato foizi kamida `MIN_ERROR_SAMPLES` namunadan keyin rang beradi:
    # bittadan bitta xato 100% bo'lib, bot ishga tushgan zahoti qizil
    # chiroq berardi.
    if samples >= MIN_ERROR_SAMPLES and data_fresh:
        if error_percent >= thresholds.handler_error_red_percent:
            statuses.append("red")
            issues.append(f"Update'larning {error_percent}% i xato bilan tugadi.")
        elif error_percent >= thresholds.handler_error_amber_percent:
            statuses.append("amber")
            issues.append(f"Xato ulushi {error_percent}%.")

    status = max(statuses, key=STATUS_ORDER.get)
    alive = "Bot tirik" if polling else "Webhook yo'li ishlayapti"
    if issues:
        summary = " ".join(issues)
    elif samples:
        summary = f"{alive}; oynada {samples} update, p95 {p95_ms} ms."
    else:
        summary = f"{alive}; o'lchov oynasida update bo'lmagan."

    return _result(
        definition,
        status,
        summary,
        mode=mode,
        age_seconds=age_seconds,
        stale_after_seconds=stale_after,
        dead_after_seconds=dead_after,
        liveness=(
            "heartbeat (flush sikli)" if polling
            else "web tier — yosh faqat o'lchov yangiligi"
        ),
        window_seconds=window_seconds or "unknown",
        data_fresh="ha" if data_fresh else "yo'q",
        samples=samples,
        updates_total=updates_total,
        errors=errors,
        errors_total=detail.get("errors_total", 0),
        error_percent=error_percent,
        unhandled=detail.get("unhandled", 0),
        avg_ms=avg_ms if avg_ms is not None else "namuna yo'q",
        p95_ms=p95_ms if p95_ms is not None else "namuna yo'q",
        max_ms=detail.get("max_ms", "namuna yo'q"),
        last_update_at=detail.get("last_update_at") or "never",
    )


def _telegram_probe(definition: CapabilityDefinition) -> CapabilityResult:
    from bot.models import TelegramOutbox
    from classbook.models import TelegramGroupDelivery

    # Navbat = hali olinmagan (`pending`) + workerga berilgan (`sending`).
    # `sending` ni hisobdan chiqarish ko'r nuqta yaratardi: worker o'lib qolsa
    # qator lease tugagunicha ko'rinmay, navbat sog'lom bo'lib turardi (A1a).
    dm_queued = TelegramOutbox.objects.filter(
        status__in=(TelegramOutbox.STATUS_PENDING, TelegramOutbox.STATUS_SENDING)
    )
    group_queued = TelegramGroupDelivery.objects.filter(
        status__in=(TelegramGroupDelivery.STATUS_PENDING, TelegramGroupDelivery.STATUS_SENDING)
    )
    dm_failed = TelegramOutbox.objects.filter(status=TelegramOutbox.STATUS_FAILED).count()
    group_failed = TelegramGroupDelivery.objects.filter(status=TelegramGroupDelivery.STATUS_FAILED).count()
    dm_in_flight = TelegramOutbox.objects.filter(status=TelegramOutbox.STATUS_SENDING).count()
    group_in_flight = TelegramGroupDelivery.objects.filter(status=TelegramGroupDelivery.STATUS_SENDING).count()
    dm_pending = dm_queued.count()
    group_pending = group_queued.count()
    failed_count = dm_failed + group_failed
    in_flight_count = dm_in_flight + group_in_flight
    pending_count = dm_pending + group_pending
    oldest_candidates = [
        value
        for value in (
            dm_queued.aggregate(oldest=Min("created_at"))["oldest"],
            group_queued.aggregate(oldest=Min("created_at"))["oldest"],
        )
        if value
    ]
    oldest_pending = min(oldest_candidates) if oldest_candidates else None
    last_candidates = [
        value
        for value in (
            TelegramOutbox.objects.filter(status=TelegramOutbox.STATUS_SENT).aggregate(last=Max("sent_at"))["last"],
            TelegramGroupDelivery.objects.filter(status=TelegramGroupDelivery.STATUS_SENT).aggregate(last=Max("sent_at"))["last"],
        )
        if value
    ]
    last_sent = max(last_candidates) if last_candidates else None
    # Dead-letter sababi (F10): "foydalanuvchi botni bloklagan" bilan "tarmoq
    # uzildi" bir xil son ostida ko'rinmasligi kerak. Birinchisi hech qachon
    # tuzalmaydi va owner qatorni qo'lda yopadi; ikkinchisi o'zi tuzaladi va
    # faqat kuzatiladi.
    dead_permanent = (
        TelegramOutbox.objects.filter(
            status=TelegramOutbox.STATUS_FAILED, failure_kind="permanent"
        ).count()
        + TelegramGroupDelivery.objects.filter(
            status=TelegramGroupDelivery.STATUS_FAILED, failure_kind="permanent"
        ).count()
    )
    # Backoff kutayotgan qatorlar navbatda, ammo hozir olinmaydi. Ularni
    # "muzlab qolgan" deb o'qimaslik uchun alohida ko'rsatiladi.
    waiting_backoff = (
        TelegramOutbox.objects.filter(
            status=TelegramOutbox.STATUS_PENDING, next_attempt_at__gt=timezone.now()
        ).count()
        + TelegramGroupDelivery.objects.filter(
            status=TelegramGroupDelivery.STATUS_PENDING, next_attempt_at__gt=timezone.now()
        ).count()
    )
    token = str(getattr(settings, "TELEGRAM_BOT_TOKEN", "") or "")
    configured = bool(token and token != "YOUR_BOT_TOKEN_HERE")
    oldest_minutes = 0
    if oldest_pending:
        oldest_minutes = max(0, int((timezone.now() - oldest_pending).total_seconds() // 60))

    # Chegaralar owner sozlamasida (T0): "navbat qancha kutganda qizil bo'ladi"
    # operatsion qaror. Ilgari `60` va `15` kodda turardi.
    thresholds = current_thresholds()
    status = "green"
    summary = "Outbox navbati sog'lom."
    if not configured:
        status = "amber" if settings.IS_LOCAL else "red"
        summary = "Telegram token sozlanmagan."
    elif pending_count and oldest_minutes >= thresholds.queue_age_red_minutes:
        status = "red"
        summary = (
            f"Outbox navbatidagi xabar {thresholds.queue_age_red_minutes} "
            "daqiqadan oshgan."
        )
    elif failed_count or (
        pending_count and oldest_minutes >= thresholds.queue_age_amber_minutes
    ):
        status = "amber"
        summary = "Outbox operator e'tiborini talab qiladi."

    return _result(
        definition,
        status,
        summary,
        mode=getattr(settings, "TELEGRAM_MODE", "unknown"),
        pending=pending_count,
        dm_pending=dm_pending,
        group_pending=group_pending,
        in_flight=in_flight_count,
        oldest_pending_minutes=oldest_minutes,
        failed=failed_count,
        dm_failed=dm_failed,
        group_failed=group_failed,
        dead_permanent=dead_permanent,
        waiting_backoff=waiting_backoff,
        last_sent=timezone.localtime(last_sent).isoformat(timespec="minutes") if last_sent else "never",
    )


def _media_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Media saqlanadimi — **o'lchov bilan**, `USE_S3` taxminidan emas.

    Ilgari bu probe `USE_S3=False` va non-local profilni ko'rib darhol RED
    berardi: "production media ephemeral local filesystemda". O'sha taxmin
    `deploy/docker-compose.prod.yml` yozilgunga qadar to'g'ri edi — compose
    esa media'ni **nomli volume** ga mount qiladi va fayllar saqlanadi.

    Oqibati og'ir edi: birinchi deploy rejasi aynan `USE_S3=False` +
    persistent volume, `media_storage` esa `critical`, ya'ni `/readyz`
    **doim `503`** qaytarardi va tashqi uptime tekshiruvi instance'ni
    yaroqsiz deb hisoblardi (2026-09-13 deploy oldi auditi).

    Endi savol to'g'ri qo'yiladi: fayl konteyner o'chganda yo'qoladimi?
    Bunga `core/storage_persistence.py` javob beradi va u taxmin qilmaydi —
    konteynerdamizmi va papka mount nuqtasimi, shuni ko'radi.
    """
    from core.storage_persistence import EPHEMERAL, describe_media_root

    use_s3 = bool(getattr(settings, "USE_S3", False))
    if use_s3 and getattr(settings, "AWS_DEFAULT_ACL", None) == "public-read":
        return _result(
            definition,
            "red",
            "Remote media public-read; private learner fayllari uchun xavfli.",
            backend="S3/Spaces",
            access="public-read",
        )

    backend = "S3/Spaces" if use_s3 else "FileSystemStorage"
    if settings.IS_LOCAL:
        return _result(
            definition,
            "green",
            "Local filesystem development rejimida." if not use_s3
            else "Remote private storage sozlangan.",
            backend=backend,
        )

    # **Ikki ildiz, ikki alohida tekshiruv** (PR #111 review). `USE_S3=True`
    # faqat **public** media'ni uzoqqa ko'chiradi; to'lov cheki, vazifa
    # fayli, chat biriktirmasi va speaking audiosi ataylab `MEDIA_ROOT` dan
    # tashqarida, `PRIVATE_MEDIA_ROOT` da qoladi va ular har doim lokal
    # diskda. Faqat bittasini tekshirish ko'r nuqta edi: public volume
    # ulanib, `private-media` mount unutilsa, probe yashil turib eng
    # nozik fayllar konteyner bilan birga yo'qolardi.
    roots = []
    if not use_s3:
        roots.append(("public", getattr(settings, "MEDIA_ROOT", "")))
    roots.append(("private", getattr(settings, "PRIVATE_MEDIA_ROOT", "")))

    details = {"backend": backend}
    ephemeral = []
    for name, root in roots:
        verdict, note = describe_media_root(root)
        details[f"{name}_root"] = str(root)
        details[f"{name}_persistence"] = verdict
        if verdict == EPHEMERAL:
            ephemeral.append(name)

    if ephemeral:
        which = " va ".join(ephemeral)
        return _result(
            definition,
            "red",
            f"Media ({which}) konteyner ichida, volume ulanmagan — konteyner "
            "qayta qurilganda o'quvchi yuklagan fayllar yo'qoladi.",
            **details,
        )
    return _result(
        definition,
        "green",
        "Media saqlanadigan diskda"
        + (" (public S3'da, private volume'da)." if use_s3 else "."),
        **details,
    )


def _ai_probe(definition: CapabilityDefinition) -> CapabilityResult:
    from aicontrol.models import AISettings
    from aicontrol.supply import supply_snapshot

    provider = str(getattr(settings, "AI_CHAT_PROVIDER", "gemini") or "gemini").lower()
    free_tier_mode = bool(getattr(settings, "AI_FREE_TIER_MODE", False))
    grounding_enabled = (
        not free_tier_mode
        and bool(getattr(settings, "GEMINI_GROUNDING_ENABLED", False))
    )
    digitalocean_allowed = bool(getattr(settings, "AI_ALLOW_DIGITALOCEAN", False))
    supply = supply_snapshot()
    key_name = {
        "gemini": "GEMINI_API_KEY",
        "digitalocean": "DIGITALOCEAN_INFERENCE_API_KEY",
    }.get(provider)
    configured = bool(key_name and getattr(settings, key_name, None))
    policy = AISettings.current()
    candidate_statuses = []
    issues = []

    if not key_name:
        candidate_statuses.append("red")
        issues.append("Noma'lum AI provider tanlangan.")
    elif provider == "digitalocean" and not digitalocean_allowed:
        candidate_statuses.append("red")
        issues.append("DigitalOcean provider owner HOLD holatida.")

    if configured:
        candidate_statuses.append("green")
    else:
        credential_status = "amber" if settings.IS_LOCAL else "red"
        candidate_statuses.append(credential_status)
        issues.append("AI provider credential mavjud emas.")

    # Kill switch — ataylab qilingan operator harakati, nosozlik emas.
    # 05-launch-ops ta'rifi bo'yicha bu AMBER: oltin kurs oqimi ishlaydi,
    # degradatsiya esa aniq va boshqariladigan (A2).
    kill_switch_on = not policy.ai_remote_calls_enabled
    if kill_switch_on:
        candidate_statuses.append("amber")
        issues.append("AI owner tomonidan to'xtatilgan (kill switch).")

    supply_available = bool(supply.get("available", False))
    supply_status = str(supply.get("status", "red"))
    if supply_status not in STATUS_ORDER:
        supply_status = "red"
    candidate_statuses.append(supply_status)
    if not supply_available:
        issues.append("Global AI supply snapshot mavjud emas.")
    elif bool(supply.get("circuit_open")):
        issues.append("Global AI provider circuit cooldown holatida.")
    elif supply_status == "red":
        issues.append("Global AI supply request yoki token capiga yetgan.")
    elif not bool(supply.get("enforcement", True)):
        issues.append("Global AI supply enforcement o'chirilgan.")
    elif supply_status == "amber":
        issues.append("Global AI supply sarfi 80% chegaraga yetgan.")

    status = max(candidate_statuses, key=STATUS_ORDER.get, default="green")
    summary = (
        " ".join(issues)
        if issues
        else "AI credential va global supply budjeti sog'lom."
    )

    def supply_value(name, default="unavailable"):
        return supply.get(name, default) if supply_available else default

    return _result(
        definition,
        status,
        summary,
        provider=provider,
        credential="configured" if configured else "missing",
        digitalocean_admission="allowed" if digitalocean_allowed else "hold",
        free_tier_mode="on" if free_tier_mode else "off",
        api_grounding="enabled" if grounding_enabled else "disabled",
        user_enforcement="on" if policy.enforcement_enabled else "off",
        supply_enforcement=(
            "on" if supply_available and supply.get("enforcement") else "off"
            if supply_available
            else "unavailable"
        ),
        supply_bucket=supply_value("bucket_date"),
        remote_calls_enabled=policy.ai_remote_calls_enabled,
        requests_used=supply_value("requests_used"),
        requests_limit=supply_value("requests_limit"),
        requests_remaining=supply_value("requests_remaining"),
        minute_requests_used=supply_value("minute_requests_used"),
        minute_requests_limit=supply_value("minute_requests_limit"),
        minute_requests_remaining=supply_value("minute_requests_remaining"),
        tokens_used=supply_value("tokens_used"),
        tokens_limit=supply_value("tokens_limit"),
        tokens_remaining=supply_value("tokens_remaining"),
        actual_attempts=supply_value("actual_attempts"),
        reserved=supply_value("reserved"),
        failed=supply_value("failed"),
        rejected=supply_value("rejected"),
        circuit=(
            "open" if supply_available and supply.get("circuit_open") else "closed"
            if supply_available
            else "unavailable"
        ),
        cooldown_until=supply_value("circuit_open_until", "inactive") or "inactive",
        default_5h_tokens=policy.default_5h_token_limit,
        default_weekly_tokens=policy.default_weekly_token_limit,
    )


def _rag_probe(definition: CapabilityDefinition) -> CapabilityResult:
    from messenger.rag import get_rag_index_status

    index = get_rag_index_status()
    eligible = index["eligible_lessons"]
    ready_percent = index["ready_percent"]
    if eligible == 0:
        status = "green"
        summary = "Index talab qiladigan dars kontenti yo'q."
    elif ready_percent == 100:
        status = "green"
        summary = "Barcha eligible darslar indekslangan."
    else:
        status = "amber"
        summary = "RAG index to'liq yoki fresh emas."
    return _result(
        definition,
        status,
        summary,
        ready=f"{index['ready_lessons']}/{eligible}",
        ready_percent=f"{ready_percent}%",
        missing=index["missing_lessons"],
        stale=index["stale_lessons"],
        chunks=index["total_chunks"],
        pgvector="ready" if index["pgvector_ready"] else "fallback",
    )


def _security_probe(definition: CapabilityDefinition) -> CapabilityResult:
    strict = bool(getattr(settings, "SECURITY_STRICT", False))
    debug = bool(settings.DEBUG)
    if not settings.IS_LOCAL and (debug or not strict):
        return _result(
            definition,
            "red",
            "Production security baseline bajarilmagan.",
            security_strict=strict,
            debug=debug,
        )
    return _result(
        definition,
        "green",
        "Local development security profili." if settings.IS_LOCAL else "Strict production security profili faol.",
        security_strict=strict,
        debug=debug,
    )


def _release_probe(definition: CapabilityDefinition) -> CapabilityResult:
    from aicontrol.models import ReleaseRecord
    from core.release_service import migration_state

    sha = _release_sha()
    applied, unapplied = migration_state()
    # O'qish: eng so'nggi yozilgan release va owner qarori. Probe yozmaydi.
    latest = ReleaseRecord.objects.order_by("-last_seen_at").first()
    decision = latest.get_decision_display() if latest else "yozilmagan"

    # Eng jiddiy holat: kod yangi, baza eski. Bu shu loyihada bir marta
    # sodir bo'ldi va sahifa `OperationalError` bilan yiqildi, ammo Control
    # Center hamma narsani yashil deb turdi.
    if unapplied:
        return _result(
            definition,
            "red",
            f"{len(unapplied)} ta migratsiya qo'llanmagan — kod va baza mos emas.",
            source_sha=sha,
            applied=applied,
            pending=", ".join(unapplied[:3]) + ("..." if len(unapplied) > 3 else ""),
        )

    if sha == "unknown" and not settings.IS_LOCAL:
        return _result(
            definition,
            "amber",
            "Running release SHA aniqlanmadi.",
            source_sha=sha,
            applied=applied,
        )

    return _result(
        definition,
        "green",
        "Local source tree." if sha == "unknown" else "Running release identity mavjud.",
        source_sha=sha,
        applied=applied,
    )


#: Zaxira shu muddatdan eski bo'lsa AMBER. Tanlov: bir hafta ichida bo'lgan
#: yo'qotish qabul qilinadigan darajada, undan eskisi esa tiklashda sezilarli
#: ma'lumot yo'qotishni anglatadi.
#: Kod defaulti. Amaldagi chegara owner sozlamasida
#: (`core.OperationalSettings.backup_stale_after_days`, T0) — "zaxira qachon
#: eskirgan" operatsion qaror bo'lib, uni o'zgartirish uchun deploy kerak
#: bo'lmasligi kerak.
BACKUP_STALE_AFTER_DAYS = 7

#: Embedding'siz faktlar ulushi shundan oshsa AMBER. Bunday fakt bazada bor,
#: ammo semantik qidiruvda **ko'rinmaydi** — jim degradatsiya.
MEMORY_UNEMBEDDED_AMBER_SHARE = 0.25


def _backup_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """So'nggi zaxiraning yoshi. Zaxira **olmaydi** — faqat qaraydi."""
    root = Path(settings.BASE_DIR) / "backups"
    # Ikkala kengaytma ham: server PostgreSQL'da ishlaydi va uning zaxirasi
    # `.dump`. Faqat `*.sqlite3` qidirilganda productionda zaxira olinib
    # turgan bo'lsa ham probe "zaxira topilmadi" deb qizil turardi.
    candidates = []
    if root.exists():
        for pattern in ("*.sqlite3", "*.dump"):
            candidates.extend(root.glob(pattern))
    files = sorted(candidates, key=lambda item: item.stat().st_mtime, reverse=True)

    if not files:
        # Local'da ham yashil emas: "zaxira yo'q" holati aynan e'tibordan
        # chetda qoladigan va kerak bo'lganda kech bilinadigan narsa.
        return _result(
            definition,
            "red" if not settings.IS_LOCAL else "amber",
            "Zaxira topilmadi.",
            directory=str(root),
        )

    newest = files[0]
    age_days = (timezone.now().timestamp() - newest.stat().st_mtime) / 86400
    size_mb = newest.stat().st_size / (1024 * 1024)
    if age_days > current_thresholds().backup_stale_after_days:
        return _result(
            definition,
            "amber",
            f"So'nggi zaxira {age_days:.0f} kunlik.",
            newest=newest.name,
            age_days=f"{age_days:.1f}",
            size_mb=f"{size_mb:.1f}",
        )
    return _result(
        definition,
        "green",
        f"So'nggi zaxira {age_days:.1f} kunlik.",
        newest=newest.name,
        age_days=f"{age_days:.1f}",
        size_mb=f"{size_mb:.1f}",
        count=len(files),
    )


def _media_backup_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """So'nggi media arxivining yoshi. Arxiv **olmaydi** — faqat qaraydi.

    Alohida capability, `backup` ichida emas: ikkisi alohida buziladi va
    alohida tiklanadi. Bitta yashil chiroq ostida berilsa, baza zaxirasi
    olinib turgan holatda media zaxirasi umuman yo'qligi ko'rinmay ketardi —
    va aynan o'sha holat tiklash kunida "baza qaytdi, cheklar qaytmadi" ga
    aylanadi.
    """
    root = Path(settings.BASE_DIR) / "backups"
    files = sorted(
        root.glob("media-*.tar.gz"),
        key=lambda item: item.stat().st_mtime,
        reverse=True,
    ) if root.exists() else []

    if not files:
        return _result(
            definition,
            "red" if not settings.IS_LOCAL else "amber",
            "Media zaxirasi topilmadi.",
            directory=str(root),
        )

    newest = files[0]
    age_days = (timezone.now().timestamp() - newest.stat().st_mtime) / 86400
    size_mb = newest.stat().st_size / (1024 * 1024)
    stale_after = current_thresholds().backup_stale_after_days
    status = "amber" if age_days > stale_after else "green"
    summary = (
        f"So'nggi media zaxirasi {age_days:.0f} kunlik."
        if status == "amber"
        else f"So'nggi media zaxirasi {age_days:.1f} kunlik."
    )
    return _result(
        definition,
        status,
        summary,
        newest=newest.name,
        age_days=f"{age_days:.1f}",
        size_mb=f"{size_mb:.1f}",
        count=len(files),
    )


def _email_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Backend sozlanganmi va parol tiklash xatlari yetib boryaptimi.

    Xat **yubormaydi** — probe yon ta'sir qoldirmaydi. Qaror
    `core/email_delivery.py` bilan bir xil: release check va tiklash sahifasi
    ham shu modulga qaraydi (PUB1.0f).
    """
    from django.db import DatabaseError

    from core.email_delivery import backend_kind, is_silent_backend, recent_reset_delivery_failures

    backend = backend_kind()
    if is_silent_backend():
        if settings.IS_LOCAL:
            return _result(definition, "green", "Local: xatlar konsolga yoziladi.", backend=backend)
        # Production'da bu jim yo'qotish: parol tiklash va bildirishnoma
        # yuborilgandek ko'rinardi. Endi tiklash sahifasi o'zi yopiq turadi.
        return _result(
            definition, "red",
            "Xatlar hech kimga yuborilmayapti — parolni email orqali tiklash yopiq.",
            backend=backend,
        )

    host = str(getattr(settings, "EMAIL_HOST", "") or "")
    if not host or host == "localhost":
        return _result(definition, "amber", "SMTP host sozlanmagan.", backend=backend, host=host or "-")
    try:
        failures = recent_reset_delivery_failures()
    except DatabaseError:
        failures = None
    details = dict(backend=backend, host=host, tls=str(getattr(settings, "EMAIL_USE_TLS", False)),
                   reset_failures_24h="-" if failures is None else failures)
    if failures:
        return _result(
            definition, "amber",
            f"So'nggi 24 soatda {failures} ta parol tiklash xati yuborilmadi (audit: auth.password_reset.delivery_failed).",
            **details,
        )
    return _result(definition, "green", "SMTP backend sozlangan.", **details)


def _memory_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Faol xotira faktlari va ularning embedding qamrovi."""
    from messenger.models import AIMemoryFact

    active = AIMemoryFact.objects.filter(status=AIMemoryFact.STATUS_ACTIVE)
    total = active.count()
    if not total:
        return _result(definition, "green", "Faol xotira fakti yo'q.", active="0")

    # `embedding` — `JSONField(default=list)`, ya'ni NOT NULL: "yo'q" holati
    # bo'sh ro'yxat. JSON bo'shligini so'rash backendga bog'liq, `embedding_dim`
    # esa integer va SQLite/PostgreSQL da bir xil ishlaydi.
    unembedded = active.filter(embedding_dim=0).count()
    share = unembedded / total
    if share >= MEMORY_UNEMBEDDED_AMBER_SHARE:
        return _result(
            definition,
            "amber",
            f"{unembedded}/{total} fakt embedding'siz.",
            active=str(total),
            unembedded=str(unembedded),
        )
    return _result(
        definition, "green", f"{total} faol fakt, embedding qamrovi to'liq.",
        active=str(total), unembedded=str(unembedded),
    )


def _auth_throttle_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Auth cheklovi ishlayaptimi va jadval chegarada turibdimi (PUB1.0c).

    `critical` emas: jadval kattalashishi `/readyz`ni qizil qilib instance'ni
    trafikdan chiqarmasligi kerak — bu owner e'tibori, avariya emas.
    """
    from django.db import DatabaseError

    from core.flags import flag_enabled
    from users.models import AuthThrottleBucket

    now = timezone.now()
    try:
        rows = AuthThrottleBucket.objects.count()
        expired = AuthThrottleBucket.objects.filter(expires_at__lt=now).count()
        active_blocks = AuthThrottleBucket.objects.filter(blocked_until__gt=now).count()
    except DatabaseError:
        return _result(definition, "red", "Cheklov hisoblagichlari jadvalini o'qib bo'lmadi.")
    enforced = flag_enabled("auth_throttle_enforcement")
    hops = int(getattr(settings, "TRUSTED_PROXY_HOPS", 0) or 0)
    details = dict(
        rows=rows, expired=expired, active_blocks=active_blocks,
        enforcement="on" if enforced else "off", trusted_proxy_hops=hops,
    )
    if not enforced:
        return _result(definition, "amber", "Cheklov o'chirilgan: urinishlar sanaladi, lekin rad etilmaydi.", **details)
    if not settings.IS_LOCAL and hops == 0:
        return _result(
            definition, "amber",
            "TRUSTED_PROXY_HOPS=0: proxy ortida barcha foydalanuvchilar bitta IP bo'lib ko'rinadi.",
            **details,
        )
    if rows > current_thresholds().auth_throttle_rows_amber:
        return _result(definition, "amber", f"Hisoblagich jadvali katta: {rows} qator.", **details)
    return _result(definition, "green", "Kirish urinishlari cheklovi faol.", **details)


def _public_content_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Owner yozishi shart bo'lgan public kontent bormi (PUB1.0e).

    `critical` emas: yo'q huquqiy sahifa instance'ni trafikdan chiqarmasligi
    kerak — sahifa halol 503 beradi, bu owner e'tibori.
    """
    from django.db import DatabaseError

    from core.public_readiness import public_readiness

    try:
        readiness = public_readiness()
    except DatabaseError:
        return _result(definition, "red", "Public kontent jadvallarini o'qib bo'lmadi.")
    details = dict(
        legal_missing=", ".join(readiness.missing_legal) or "-",
        legal_generated=", ".join(readiness.generated_legal) or "-",
        settings_missing=", ".join(readiness.missing_singletons) or "-",
        blog_legacy_tracking=readiness.legacy_blog_tracking,
        claims_verified=readiness.claim_count("verified"),
        claims_without_evidence=readiness.claim_count("missing"),
        claims_stale_or_expired=readiness.claim_count("stale") + readiness.claim_count("expired"),
        testimonials_public=readiness.testimonials_public,
        testimonials_without_consent=readiness.testimonials_hidden,
        public_contact=", ".join(readiness.public_contact) or "-",
        certificate_legacy_views_30d=readiness.certificate_legacy_views,
    )
    if readiness.missing_legal:
        return _result(
            definition, "red",
            f"E'lon qilinmagan huquqiy sahifa: {', '.join(readiness.missing_legal)} (503 qaytaradi).",
            **details,
        )
    if readiness.generated_legal:
        return _result(
            definition, "amber",
            f"Huquqiy sahifada eski umumiy namuna matn turibdi: {', '.join(readiness.generated_legal)}.",
            **details,
        )
    if readiness.missing_singletons:
        return _result(
            definition, "amber",
            "Sozlama qatori yo'q, sahifa kod default'lari bilan chiqmoqda.",
            **details,
        )
    stale = readiness.claim_count("stale") + readiness.claim_count("expired")
    if stale:
        # Ilgari tasdiqlangan, endi yashiringan da'vo — owner bilishi kerak.
        # Hech qachon tasdiqlanmagani (missing) xavfsiz holat, ogohlantirmaydi.
        return _result(
            definition, "amber",
            f"{stale} ta tasdiqlangan da'vo matni o'zgargani yoki muddati o'tgani uchun saytdan yashirildi.",
            **details,
        )
    if readiness.legacy_blog_tracking:
        return _result(
            definition, "amber",
            f"Eski anonim blog kuzatuvi qolgan: {readiness.legacy_blog_tracking} qator "
            "(`manage.py purge_blog_read_tracking --apply`).",
            **details,
        )
    return _result(definition, "green", "Huquqiy sahifalar va public sozlamalar owner tomonidan yozilgan.", **details)


def _public_release_probe(definition: CapabilityDefinition) -> CapabilityResult:
    """Reliz tayyorligi darvozasi (PUB1.8b) — ayni selector owner sahifasi va CLI bilan."""
    from frontend.release_readiness import release_readiness

    readiness = release_readiness()
    details = {item.key: f"{item.status}{' (majburiy)' if item.required else ''}" for item in readiness.items}
    details["digest"] = readiness.digest()
    if readiness.ready_for_pilot:
        summary = "Majburiy bandlar yashil — pilotga tayyor (owner tasdig'i kerak)."
    else:
        summary = "Pilotga tayyor emas: " + ", ".join(item.label for item in readiness.blockers) + "."
    return _result(definition, readiness.status, summary, **details)


PROBE_FUNCTIONS: dict[str, Callable[[CapabilityDefinition], CapabilityResult]] = {
    "database": _database_probe,
    "cache": _cache_probe,
    "realtime": _realtime_probe,
    "jobs": _jobs_probe,
    "telegram_outbox": _telegram_probe,
    "telegram_dispatcher": _dispatcher_probe,
    "workers": _workers_probe,
    "media_storage": _media_probe,
    "ai_provider": _ai_probe,
    "rag": _rag_probe,
    "security": _security_probe,
    "auth_throttle": _auth_throttle_probe,
    "public_content": _public_content_probe,
    "public_release": _public_release_probe,
    "backup": _backup_probe,
    "media_backup": _media_backup_probe,
    "email": _email_probe,
    "memory": _memory_probe,
    "release": _release_probe,
}


def _effective_config(release_sha: str) -> tuple[tuple[str, str], ...]:
    cache_backend = _backend_name(settings.CACHES.get("default", {}))
    channel_backend = _backend_name(settings.CHANNEL_LAYERS.get("default", {}))
    return (
        ("Environment", str(settings.APP_ENV)),
        ("Release", release_sha),
        ("AI provider", str(getattr(settings, "AI_CHAT_PROVIDER", "gemini"))),
        ("Telegram mode", str(getattr(settings, "TELEGRAM_MODE", "unknown"))),
        ("Cache", cache_backend),
        ("Channels", channel_backend),
        ("Media", "S3/Spaces" if getattr(settings, "USE_S3", False) else "Local filesystem"),
        ("Security strict", "on" if getattr(settings, "SECURITY_STRICT", False) else "off"),
    )


def build_control_center_snapshot(
    *,
    probe_functions: Mapping[str, Callable[[CapabilityDefinition], CapabilityResult]] | None = None,
) -> ControlCenterSnapshot:
    """Build one safe snapshot; a broken probe never hides other capabilities."""

    probes = dict(PROBE_FUNCTIONS)
    if probe_functions:
        probes.update(probe_functions)

    results = []
    for definition in CAPABILITY_REGISTRY:
        try:
            result = probes[definition.slug](definition)
            if result.status not in STATUS_ORDER:
                raise ValueError(f"Invalid status: {result.status}")
        except Exception as exc:  # A health page must survive partial infrastructure failure.
            result = _result(
                definition,
                "red",
                "Probe xavfsiz tarzda xatoga tushdi.",
                error_type=type(exc).__name__,
            )
        results.append(result)

    overall = max((item.status for item in results), key=STATUS_ORDER.get, default="green")
    release_sha = _release_sha()
    return ControlCenterSnapshot(
        generated_at=timezone.now(),
        environment=str(settings.APP_ENV),
        release_sha=release_sha,
        overall_status=overall,
        results=tuple(results),
        effective_config=_effective_config(release_sha),
    )
