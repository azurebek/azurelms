"""Telegram outbox yuboruvchisi (F4).

Sinxron DB funksiyalari (testlanadi) + yupqa async worker (run_bot ichida
polling bilan yonma-yon yuguradi). Telegram rate-limit ikki qatlamda: har
siklda ko'pi bilan BATCH_SIZE ta xabar, sikllar orasi POLL_INTERVAL soniya,
va sikl **ichida** har yuborish orasida kichik oraliq.

Qayta urinish, backoff va dead-letter qarorlari bu yerda emas,
`bot/retry_policy.py` da (F10): xuddi shu siyosat Classbook guruh navbatida
ham ishlatiladi va ikki joyda takrorlanishi kerak emas.
"""

import asyncio
import html
import logging
import uuid
from datetime import timedelta
from functools import partial

from aiogram.types import InlineKeyboardMarkup
from asgiref.sync import sync_to_async
from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from bot import retry_policy
from bot.models import TelegramOutbox
from bot.runtime_settings import current_policy
# `MAX_ATTEMPTS` eski import yo'li orqali ham ochiq qoladi (mavjud testlar).
from bot.retry_policy import MAX_ATTEMPTS, plan_retry  # noqa: F401

logger = logging.getLogger(__name__)

# DIQQAT — quyidagi uch qiymat **kod defaulti**. Amaldagi qiymatlar owner
# sozlamasida (`bot.BotRuntimeSettings`, T0) va ular sikl boshida bir marta
# o'qilib pastga argument sifatida uzatiladi. Bu yerda qoldirilishining sababi:
# sozlama jadvali bo'lmagan holatda ham (yangi o'rnatish, `migrate` dan oldin)
# worker ishlashi kerak.
BATCH_SIZE = 25
POLL_INTERVAL = 15  # soniya
# `MAX_ATTEMPTS` va backoff siyosati `bot/retry_policy.py` da — DM navbati
# bilan Classbook guruh navbati bitta siyosatni ishlatishi uchun.
# Lease muddati: worker o'lib qolsa qator shuncha vaqtdan keyin qayta oqimga
# qaytadi. Bitta sikl (BATCH_SIZE ta xabar) bundan ancha tez tugaydi.
LEASE_SECONDS = 120


def reclaim_expired_outbox(lease_seconds=LEASE_SECONDS):
    """Muzlab qolgan `sending` qatorlarni qaytadan `pending` qiladi.

    Worker xabarni yuborayotganda o'lib qolsa qator `sending` holatida qolib
    ketardi va uni hech kim olmasdi. Lease muddati o'tgach qator yana oqimga
    qo'shiladi — narxi: o'sha xabar ikki marta ketishi mumkin (pastdagi
    at-least-once eslatmasiga qarang).
    """
    deadline = timezone.now() - timedelta(seconds=lease_seconds)
    return TelegramOutbox.objects.filter(
        status=TelegramOutbox.STATUS_SENDING,
        claimed_at__lt=deadline,
    ).update(status=TelegramOutbox.STATUS_PENDING, claimed_at=None, claim_token="")


#: Jim soatlarda kechiktiriladigan kategoriyalar (T2). Ro'yxat ataylab
#: **bitta** kategoriyadan iborat va u ikki marta toraytirilgan:
#:
#: * `subscription` olib tashlandi — bu kategoriyani hodisaga javob beruvchi
#:   xabarlar ham ishlatadi: chek tasdiqlandi/rad etildi
#:   (`cohorts/receipt_service.py`), obuna muzlatildi/faollashtirildi
#:   (`cohorts/signals.py`), guruh o'zgardi (`cohorts/membership_service.py`).
#:   Ularni ertalabgacha ushlab turish foydalanuvchini o'z amalining
#:   natijasidan bexabar qoldirardi. To'lov muddati eslatmasi endi
#:   `reminder` kategoriyasida, ya'ni u baribir qamrab olinadi.
#: * `streak` olib tashlandi — seriya undashi **vaqtga bog'langan**: u
#:   yarim tungacha ulgurish haqida. Ertalabgacha ushlansa, o'quvchi
#:   allaqachon uzilgan seriyani saqlash haqida xabar olardi, ya'ni
#:   kechikkan emas, **noto'g'ri** xabar bo'lardi. Kechikkan holda ham
#:   darhol yuborilgani foydaliroq (beat 19:00 da, jim soatlardan oldin).
#:
#: Classbook guruh navbati umuman boshqa jadvalda, ya'ni jonli darsga bu
#: qoida hech qachon tegmaydi.
QUIET_HOUR_CATEGORIES = ("reminder",)


def quiet_hours_active(now=None):
    """Hozir jim soatlar ichidamizmi (owner sozlamasi, T2)."""
    from users.reminder_settings import current_policy

    try:
        policy = current_policy()
    except Exception:  # noqa: BLE001 — sozlama jadvali hali yo'q bo'lishi mumkin
        return False
    return policy.is_quiet_at(timezone.localtime(now or timezone.now()))


def eligible_outbox_ids(*, limit=BATCH_SIZE, now=None):
    """Hozir olinishi mumkin bo'lgan qator id'lari.

    Alohida funksiya: claim ikki qadamdan iborat (tanlash + shartli `UPDATE`)
    va ikkinchi qadamning himoyasini test qilish uchun birinchisini almashtirib
    ko'rish kerak bo'ladi.

    Jim soatlarda eslatma turidagi qatorlar **umuman olinmaydi**. Ataylab
    shunday, `next_attempt_at` ni surish o'rniga: qator hech narsa yozilmasdan
    navbatda qoladi va jim soatlar tugashi bilan o'z-o'zidan oqimga qaytadi.
    Vaqtni yozib qo'yish esa owner sozlamani o'zgartirganda eskirgan
    rejalashtirishni qoldirardi.

    Kelib chiqishi aniq: obuna eslatmasi kunlik lifecycle ishi bilan birga
    **soat 03:05 da** yaratiladi va outbox uni o'sha zahoti yuborardi — ya'ni
    o'quvchi tunda DM olardi.
    """
    now = now or timezone.now()
    queryset = (
        TelegramOutbox.objects.filter(status=TelegramOutbox.STATUS_PENDING)
        .filter(Q(next_attempt_at__isnull=True) | Q(next_attempt_at__lte=now))
    )
    if quiet_hours_active(now):
        queryset = queryset.exclude(
            notification__category__in=QUIET_HOUR_CATEGORIES
        )
    return list(queryset.order_by("id").values_list("id", flat=True)[:limit])


def claim_pending_outbox(limit=BATCH_SIZE, lease_seconds=LEASE_SECONDS):
    """Bir necha pending qatorni atomik ravishda shu workerga biriktiradi.

    Ilgari worker shunchaki `status=pending` bo'yicha tanlardi. Ikki worker
    (masalan `runbot` ichidagi va alohida `telegram_outbox --loop`) bir vaqtda
    ishlaganda ikkalasi ham bir xil qatorlarni olib, bir xil DM'ni ikki marta
    yuborardi. Shu sabab hujjatlarda "aynan 1 replica xavfsizroq" deb turardi.

    Atomiklik shartli `UPDATE` ga tayanadi: `status=pending` filtri bilan
    yangilash faqat bitta workerda mos keladi, ikkinchisiniki `0` qator
    yangilaydi. `SELECT ... FOR UPDATE SKIP LOCKED` ishlatilmadi — SQLite uni
    qo'llab-quvvatlamaydi.
    """
    reclaim_expired_outbox(lease_seconds)

    token = uuid.uuid4().hex
    # `next_attempt_at` kelajakda bo'lsa qator olinmaydi — backoff aynan shu
    # bilan amalga oshadi. `Q(isnull=True)` shart: eski qatorlarda va birinchi
    # urinishda qiymat yo'q, va ularni chiqarib tashlash butun navbatni
    # to'xtatib qo'yardi.
    now = timezone.now()
    candidate_ids = eligible_outbox_ids(limit=limit, now=now)
    if not candidate_ids:
        return []

    # Backoff sharti shartli `UPDATE` da ham takrorlanadi. Faqat `SELECT` da
    # bo'lsa ikki replika orasida teshik qolardi: A qatorni tanlaydi va oladi,
    # tez `429` oladi, `next_attempt_at` ni kelajakka qo'yib `pending` ga
    # qaytaradi — B esa o'zining (endi eskirgan) nomzod ro'yxati bilan faqat
    # `status=pending` ni tekshirib uni darhol olib, Telegram so'ragan kutishni
    # chetlab o'tib yana `429` chaqirardi.
    TelegramOutbox.objects.filter(
        id__in=candidate_ids,
        status=TelegramOutbox.STATUS_PENDING,
    ).filter(
        Q(next_attempt_at__isnull=True) | Q(next_attempt_at__lte=now)
    ).update(
        status=TelegramOutbox.STATUS_SENDING,
        claimed_at=timezone.now(),
        claim_token=token,
    )
    return list(
        TelegramOutbox.objects.filter(claim_token=token)
        .select_related("notification__recipient")
        .order_by("id")
    )


def fetch_pending_outbox(limit=BATCH_SIZE):
    """Faqat kuzatish uchun: hech narsa band qilmaydi."""
    return list(
        TelegramOutbox.objects.filter(status=TelegramOutbox.STATUS_PENDING)
        .select_related("notification__recipient")
        .order_by("id")[:limit]
    )


def render_outbox_text(item):
    note = item.notification
    title = (note.title or "Bildirishnoma").strip()
    lines = [f"🔔 <b>{html.escape(title)}</b>"]
    if note.message:
        lines.append("")
        lines.append(html.escape(note.message))
    domain = getattr(settings, "APP_DOMAIN", "") or ""
    # Mini App tugmasi qo'yilganda oddiy havola matnga qo'shilmaydi: aks holda
    # bir xil manzil ikki marta ko'rinadi va o'quvchi aynan avto-login
    # bermaydigan nusxasini bosishi mumkin.
    if note.url and not render_outbox_markup(item) and "localhost" not in domain and not domain.startswith("127."):
        url = note.url if note.url.startswith("http") else f"https://{domain}{note.url}"
        lines.append("")
        lines.append(url)
    return "\n".join(lines)


def render_outbox_markup(item):
    """Bildirishnoma havolasini Mini App tugmasiga aylantiradi.

    Ilgari worker matnga oddiy `https://.../courses/...` havolasini qo'shardi.
    Telegram-only o'quvchi uni bosganda brauzerda **autentifikatsiyasiz**
    sahifa ochilardi: "yangi dars ochildi" yoki "vazifa tekshirildi" xabari
    kerakli joyga olib bormasdi. Mini App tugmasi esa `initData` bilan
    ochiladi va avto-login ishlaydi (`bot/keyboards.py::miniapp_button`).

    Lokalda (`localhost`) Telegram `web_app` tugmasini rad etadi — u yerda
    `None` qaytadi va matn eski oddiy havola bilan ketaveradi.
    """
    from bot.keyboards import miniapp_button

    note = item.notification
    if note.recipient.is_staff or note.recipient.is_superuser:
        return None
    path = (note.url or "").strip()
    # Tashqi (absolute) havola Mini App ichida ochilmaydi — u boshqa saytga
    # ketadi, `?next=` esa faqat o'z sahifalarimiz uchun.
    if not path.startswith("/"):
        return None

    button = miniapp_button("📱 Ilovada ochish", path)
    if button is None:
        return None
    return InlineKeyboardMarkup(inline_keyboard=[[button]])


def mark_outbox_sent(item):
    item.status = TelegramOutbox.STATUS_SENT
    item.sent_at = timezone.now()
    item.claim_token = ""
    # Oldingi nosozlik izi tozalanadi: aks holda muvaffaqiyatli yuborilgan
    # qator Control Center'da hamon "permanent xato" deb ko'rinardi.
    item.next_attempt_at = None
    item.failure_kind = ""
    item.save(
        update_fields=[
            "status", "sent_at", "claim_token", "next_attempt_at", "failure_kind",
        ]
    )


def mark_outbox_attempt_failed(item, error, policy=None):
    """Urinish muvaffaqiyatsiz: qaror `bot/retry_policy.py` dan olinadi.

    Uch yo'l bor va ular ataylab farq qiladi: `429` urinishni sarflamaydi va
    qatorni Telegram aytgan vaqtga suradi; foydalanuvchi botni bloklagan bo'lsa
    qator darhol terminal bo'ladi; qolgan nosozliklar exponential backoff bilan
    qayta urinadi. Sabab modul docstringida.
    """
    kind, attempts, give_up, next_attempt_at = plan_retry(
        error=error, attempts=item.attempts, policy=policy
    )
    item.attempts = attempts
    item.last_error = str(error)[:255]
    item.failure_kind = kind
    item.status = (
        TelegramOutbox.STATUS_FAILED if give_up else TelegramOutbox.STATUS_PENDING
    )
    item.next_attempt_at = next_attempt_at
    item.claimed_at = None
    item.claim_token = ""
    item.save(
        update_fields=[
            "attempts", "last_error", "status", "claimed_at", "claim_token",
            "next_attempt_at", "failure_kind",
        ]
    )


WORKER_NAME = "telegram-outbox"


def record_worker_heartbeat(*, sent=0, claimed=0, paused=False):
    """Workerni tirik deb belgilaydi (A2).

    Sikl boshida emas, oxirida yoziladi: "men uyg'onib, ishimni qildim"
    degani "men jarayon sifatida mavjudman" dan kuchliroq signal.

    `paused` — flag bilan to'xtatilgan sikl. Bu ham tirik zarba: worker
    ishlayapti, faqat ataylab yubormayapti. Farqi detailda ko'rinadi, aks
    holda pauza va nosozlik bir xil ko'rinardi.
    """
    from aicontrol.models import WorkerHeartbeat

    detail = {"sent": sent, "claimed": claimed}
    if paused:
        detail["paused"] = True
    return WorkerHeartbeat.record(WORKER_NAME, detail=detail)


async def _space_out_sends(policy=None):
    """Ketma-ket yuborishlar orasiga kichik oraliq qo'yadi.

    Telegram turli chatlarga ~30 xabar/sekundga ruxsat beradi. Ilgari sikl 25
    ta `send_message` ni orasiz otardi va 50 o'quvchilik Classbook darsidan
    keyin aynan shu `429 Flood control` ni keltirardi.

    Oraliq owner sozlamasidan keladi (`send_interval_ms`, T0) — PR #101 ning
    o'zida «jonli darsda hamon 429 ko'rinsa, oraliqni oshirish kerak» deb
    yozilgan edi. Siyosat **argument** sifatida uzatiladi: har xabar uchun
    DB'dan o'qish tezlikni boshqaradigan sozlamaning o'zini sekinlashtirish
    manbasiga aylantirardi.
    """
    if policy is not None:
        interval = policy.send_interval_seconds
    else:
        interval = retry_policy.SEND_INTERVAL_SECONDS
    if interval > 0:
        await asyncio.sleep(interval)


async def process_outbox_once(bot):
    """Bitta sikl: pending'larni olib yuborishga urinadi. Yuborilganlar sonini qaytaradi.

    Owner sozlamasi (`BotRuntimeSettings`, T0) sikl boshida **bir marta**
    o'qiladi va pastga argument sifatida uzatiladi. Har xabar uchun qayta
    o'qilsa, tezlikni boshqaradigan sozlamaning o'zi qo'shimcha DB yuki bo'lib
    qolardi. Sikl o'rtasida o'zgargan qiymat keyingi siklda kuchga kiradi.
    """
    from core.flags import flag_enabled

    # Pauza qilinganda xabarlar navbatda **saqlanib turadi**: ularni olmaymiz,
    # ya'ni lease ham ochilmaydi va hech narsa yo'qolmaydi. Heartbeat esa
    # baribir yoziladi — aks holda pauza Control Center'da worker o'lgandek
    # ko'rinardi va owner yo'q muammoni qidirardi.
    if not await sync_to_async(flag_enabled)("telegram_outbox_sending"):
        await sync_to_async(record_worker_heartbeat)(sent=0, claimed=0, paused=True)
        return 0

    # Classbook web yuzasidan boshlangan dars Telegram guruhiga bevosita
    # HTTP request ichida yozmaydi. Xabar ham shu worker orqali, lease va
    # retry bilan yetadi. Guruhdagi jonli buyruq eski DM navbatidan oldin
    # borishi kerak; aks holda o'qituvchi "Ochish"ni bosib, 25 ta DM
    # tugashini kutib qoladi. Lazy import app-registry siklini oldini oladi.
    from classbook.delivery import (
        claim_pending_group_deliveries,
        mark_group_delivery_failed,
        mark_group_delivery_sent,
        render_group_delivery_markup,
        render_group_delivery_text,
    )

    policy = await sync_to_async(current_policy)()

    group_items = await sync_to_async(
        partial(
            claim_pending_group_deliveries,
            limit=policy.group_batch_size,
            lease_seconds=policy.lease_seconds,
        )
    )()
    sent = 0
    for item in group_items:
        try:
            message = await bot.send_message(
                item.chat_id,
                render_group_delivery_text(item),
                parse_mode="HTML",
                reply_markup=render_group_delivery_markup(item),
            )
        except Exception as exc:
            await sync_to_async(partial(mark_group_delivery_failed, policy=policy))(
                item, exc
            )
            continue
        await sync_to_async(mark_group_delivery_sent)(
            item, getattr(message, "message_id", None)
        )
        sent += 1
        await _space_out_sends(policy)

    items = await sync_to_async(
        partial(
            claim_pending_outbox,
            limit=policy.dm_batch_size,
            lease_seconds=policy.lease_seconds,
        )
    )()
    for item in items:
        try:
            await bot.send_message(
                item.telegram_id,
                render_outbox_text(item),
                parse_mode="HTML",
                reply_markup=render_outbox_markup(item),
            )
        except Exception as exc:  # user botni bloklagan / ochmagan bo'lishi mumkin
            await sync_to_async(partial(mark_outbox_attempt_failed, policy=policy))(
                item, exc
            )
            continue
        await sync_to_async(mark_outbox_sent)(item)
        sent += 1
        await _space_out_sends(policy)

    # Navbat bo'sh bo'lsa ham belgilanadi — aynan shu holat ilgari ko'r nuqta
    # edi: ishlaydigan narsa yo'qligi worker tirikligini isbotlamasdi.
    await sync_to_async(record_worker_heartbeat)(sent=sent, claimed=len(items) + len(group_items))
    return sent


async def outbox_worker(bot):
    """Cheksiz worker — run_bot polling bilan parallel yuguradi.

    Kutish oralig'i **har siklda** qayta o'qiladi: owner sozlamani
    o'zgartirganda worker restartini kutmasligi kerak (T0).
    """
    logger.info("Telegram outbox worker ishga tushdi.")
    while True:
        try:
            await process_outbox_once(bot)
        except Exception:
            logger.exception("Outbox siklida kutilmagan xato")
        try:
            policy = await sync_to_async(current_policy)()
            delay = policy.poll_interval_seconds
        except Exception:
            # Sozlamani o'qib bo'lmasa ham worker to'xtamaydi.
            logger.exception("Outbox sozlamasini o'qib bo'lmadi, default ishlatiladi")
            delay = POLL_INTERVAL
        await asyncio.sleep(delay)
