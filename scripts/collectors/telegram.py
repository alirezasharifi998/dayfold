import re

from bs4 import BeautifulSoup

import config
import http_client
from text_utils import clean_html, normalize_persian, truncate


def fetch_channel(username: str) -> dict:
    r = http_client.get(f"https://t.me/s/{username}")
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    title_el = soup.select_one(".tgme_channel_info_header_title")
    title = normalize_persian(title_el.get_text(" ", strip=True)) if title_el else username
    messages = soup.select(".tgme_widget_message_wrap")[-config.LIMITS["telegram"] :]
    items = []
    for msg in reversed(messages):
        photo_el = msg.select_one(".tgme_widget_message_photo_wrap")
        text_el = msg.select_one(".tgme_widget_message_text")
        link_el = msg.select_one("a.tgme_widget_message_date")
        if not text_el:
            continue
        img = None
        style = photo_el.get("style") if photo_el else None
        if isinstance(style, str):
            m = re.search(r"url\(['\"]?(.*?)['\"]?\)", style)
            if m:
                img = m.group(1)
        full_text = text_el.get_text(" ", strip=True)
        items.append(
            {
                "title": truncate(full_text, config.TELEGRAM_TITLE_MAX_LEN),
                "image": img,
                "url": link_el["href"] if link_el else f"https://t.me/{username}",
                "summary": clean_html(full_text, max_len=config.SUMMARY_MAX_LEN),
                "published_at": (
                    link_el.select_one("time")["datetime"]
                    if link_el and link_el.select_one("time")
                    else None
                ),
            }
        )
    if not items:
        raise ValueError(f"No Telegram messages parsed for @{username}")
    for it in items:
        it["title"] = normalize_persian(it["title"])
        it["summary"] = normalize_persian(it["summary"])
    return {
        "username": username,
        "title": title,
        "url": f"https://t.me/{username}",
        "stale": False,
        "items": items,
    }
