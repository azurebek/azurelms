"""Configured transfer details shared by checkout, Telegram and readiness."""
import re
from dataclasses import dataclass

from .models import SiteSettings

LEGACY_SAMPLE = "8600123456789012"
UNAVAILABLE_MESSAGE = "To‘lov rekvizitlari sozlanmagan. Pul o‘tkazishdan oldin yordam bo‘limiga murojaat qiling."


def normalized_card(value):
    text = re.sub(r"[\s-]", "", value or "")
    if not re.fullmatch(r"[0-9]{16}", text) or text == LEGACY_SAMPLE:
        return ""
    return " ".join(text[i:i + 4] for i in range(0, 16, 4))


@dataclass(frozen=True)
class PaymentDetails:
    number: str
    holder: str
    provider: str
    instruction: str


def configured_payment(site=None):
    site = SiteSettings.current() if site is None else site
    number = normalized_card(site.payment_card_number)
    holder = (site.payment_card_holder or "").strip()
    if not number or not holder:
        return None
    return PaymentDetails(number, holder, site.payment_provider_label.strip(), site.payment_instruction.strip())
