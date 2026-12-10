"""Advertisement classification for Telegram posts.

Text-only heuristics kept out of the scraper: telegram.py fetches and parses
pages, this module decides whether a parsed post is promotional.
"""
import re

from text_utils import normalize_persian

# Only treat a forwarded post as an ad when its source clearly identifies itself
# as an advertising feed. Ordinary forwarded posts are still eligible.
_AD_SOURCE_RE = re.compile(
    r"\bads?\b|advertis|sponsor(?:ed)?|تبلیغ(?:ات|اتی)?|آگهی", re.IGNORECASE
)
_DISCOUNT_RE = re.compile(
    r"تخفیف|کد\s*تخفیف|حراج|قیمت\s*ویژه|نصف\s*قیمت|\boff\b", re.IGNORECASE
)
_PURCHASE_RE = re.compile(
    r"خرید|بخرید|بخر(?:ید)?|سفارش|تهیه|فروش|\bbuy\b|\bpurchase\b|\border\b",
    re.IGNORECASE,
)
_PRICE_RE = re.compile(
    r"(?:\d[\d\s,٬.]*\s*(?:تومان|ریال|دلار|یورو|usd|eur|\$)"
    r"|(?:قیمت|هزینه)\s*(?:ویژه|:))",
    re.IGNORECASE,
)
_CTA_RE = re.compile(
    r"(?:برای|جهت)\s*(?:خرید|سفارش|ثبت\s*نام)"
    r"|ثبت\s*نام\s*(?:کنید|بکنید)"
    r"|(?:پیام|تماس)\s*(?:دهید|بگیرید)"
    r"|(?:مشاهده|خرید)\s*(?:پلن|اشتراک|اکانت)"
    r"|سفارش\s*(?:دهید|ثبت)",
    re.IGNORECASE,
)
_REGISTRATION_RE = re.compile(
    r"ثبت\s*نام|نام\s*نویسی|رزرو\s*(?:کنید|بکنید)|\bregister\b", re.IGNORECASE
)
_EVENT_RE = re.compile(
    r"وبینار|سمینار|کارگاه|بوت\s*کمپ|دوره|همایش|کنفرانس"
    r"|\bwebinar\b|\bworkshop\b|\bbootcamp\b|\bcourse\b",
    re.IGNORECASE,
)
_ACCOUNT_RE = re.compile(
    r"اکانت|اشتراک|ویزا\s*کارت|گیفت\s*کارت|\baccount\b|\bsubscription\b",
    re.IGNORECASE,
)
_LINK_RE = re.compile(
    r"https?://|www\.|t\.me/|\b[a-z0-9][a-z0-9.-]*\.(?:com|ir|net|org|ai|io)\b",
    re.IGNORECASE,
)
_JOIN_RE = re.compile(
    r"جهت\s*عضویت|برای\s*عضویت|عضو\s*(?:شوید|بشید)|روی\s*لینک\s*زیر",
    re.IGNORECASE,
)
_CHANNEL_RE = re.compile(r"کانال|گروه", re.IGNORECASE)
_DIGIT_TRANSLATION = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def _normalize_for_matching(value: str) -> str:
    value = normalize_persian(value or "").translate(_DIGIT_TRANSLATION)
    value = value.replace("\u200c", " ")
    return re.sub(r"\s+", " ", value).strip().casefold()


def is_advertisement(
    text: str,
    forwarded_source: str | None = None,
    has_external_link: bool = False,
) -> bool:
    """Return True for high-confidence ads; avoid filtering ordinary tech posts."""
    normalized_text = _normalize_for_matching(text)
    normalized_source = _normalize_for_matching(forwarded_source or "")

    if normalized_source and _AD_SOURCE_RE.search(normalized_source):
        return True

    has_purchase = bool(_PURCHASE_RE.search(normalized_text))
    has_discount = bool(_DISCOUNT_RE.search(normalized_text))
    has_price = bool(_PRICE_RE.search(normalized_text))
    has_cta = bool(_CTA_RE.search(normalized_text))
    has_link = has_external_link or bool(_LINK_RE.search(normalized_text))
    has_event = bool(_EVENT_RE.search(normalized_text))
    has_registration = bool(_REGISTRATION_RE.search(normalized_text))
    has_account = bool(_ACCOUNT_RE.search(normalized_text))

    # Commercial copy: account/subscription prices are strong ad signals on their own.
    if has_account and (
        has_price or (has_discount and has_purchase) or (has_purchase and has_link)
    ):
        return True
    if has_discount and has_purchase:
        return True
    if has_price and (has_purchase or has_cta):
        return True

    # Course/webinar promotions often advertise free events rather than a price.
    if has_event and has_registration and has_link:
        return True

    # Forwarded channel/group invitations are usually promotional cross-posts.
    return bool(
        forwarded_source
        and has_link
        and _CHANNEL_RE.search(normalized_text)
        and _JOIN_RE.search(normalized_text)
    )


def filter_cached_items(items: list[dict]) -> list[dict]:
    """Apply text-only rules to cached items (their original forward header is gone)."""
    filtered = []
    for item in items:
        if not isinstance(item, dict):
            continue
        text = f"{item.get('title', '')} {item.get('summary', '')}"
        if not is_advertisement(text, forwarded_source=item.get("forwarded_from")):
            filtered.append(item)
    return filtered
