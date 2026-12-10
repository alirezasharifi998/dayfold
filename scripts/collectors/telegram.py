import re

import config
import http_client
from bs4 import BeautifulSoup
from collectors.telegram_ads import is_advertisement
from text_utils import clean_html, message_text, normalize_persian, truncate


def _forwarded_source(message) -> str | None:
    source_el = message.select_one(".tgme_widget_message_forwarded_from_name")
    if source_el is None:
        return None
    source = source_el.get_text(" ", strip=True)
    return normalize_persian(source) or None


def _message_image(message) -> str | None:
    photo_el = message.select_one(".tgme_widget_message_photo_wrap")
    style = photo_el.get("style") if photo_el else None
    if not isinstance(style, str):
        return None
    m = re.search(r"url\(['\"]?(.*?)['\"]?\)", style)
    return m.group(1) if m else None


def fetch_channel(username: str) -> dict:
    r = http_client.get(f"https://t.me/s/{username}")
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    title_el = soup.select_one(".tgme_channel_info_header_title")
    title = (
        normalize_persian(title_el.get_text(" ", strip=True)) if title_el else username
    )

    # Fetch enough posts to fill the configured limit after filtering ads.
    messages = soup.select(".tgme_widget_message_wrap")
    items = []
    parsed_count = 0

    for msg in reversed(messages):
        text_el = msg.select_one(".tgme_widget_message_text")
        link_el = msg.select_one("a.tgme_widget_message_date")
        time_el = link_el.select_one("time") if link_el is not None else None
        if not text_el:
            continue

        parsed_count += 1
        # Flattened text feeds title/summary and the ad classifier; message_text
        # below mutates the subtree (br tags), so it must run afterwards.
        flat_text = text_el.get_text(" ", strip=True)
        source = _forwarded_source(msg)
        has_external_link = bool(text_el.select("a[href]"))
        if is_advertisement(
            flat_text, forwarded_source=source, has_external_link=has_external_link
        ):
            continue

        item = {
            "title": normalize_persian(
                truncate(flat_text, config.TELEGRAM_TITLE_MAX_LEN)
            ),
            "image": _message_image(msg),
            "url": link_el["href"] if link_el else f"https://t.me/{username}",
            "summary": normalize_persian(
                clean_html(flat_text, max_len=config.SUMMARY_MAX_LEN)
            ),
            "full_text": normalize_persian(message_text(text_el)),
            "published_at": (time_el["datetime"] if time_el is not None else None),
        }
        if source:
            item["forwarded_from"] = source
        items.append(item)

        if len(items) >= config.LIMITS["telegram"]:
            break

    # An empty result is valid when all parsed posts were filtered as ads.
    if parsed_count == 0:
        raise ValueError(f"No Telegram messages parsed for @{username}")

    return {
        "username": username,
        "title": title,
        "url": f"https://t.me/{username}",
        "stale": False,
        "items": items,
    }
