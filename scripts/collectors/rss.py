import re

import config
import feedparser
import http_client
from text_utils import (
    clean_html,
    dedupe_by_url,
    extract_article_text,
    normalize_persian,
)


def _extract_og_image(url: str) -> str | None:
    try:
        r = http_client.get(url, timeout=config.OG_IMAGE_TIMEOUT)
        if r.status_code != 200:
            return None
        match = re.search(
            r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
            r.text,
        )
        return match.group(1) if match else None
    except Exception:
        return None


def _extract_rss_image(entry) -> str | None:
    if "media_content" in entry and entry.media_content:
        return entry.media_content[0].get("url")
    if "media_thumbnail" in entry and entry.media_thumbnail:
        return entry.media_thumbnail[0].get("url")
    for link in entry.get("links", []):
        if str(link.get("type", "")).startswith("image/"):
            return link.get("href")
    html = ""
    if "content" in entry and entry.content:
        html += entry.content[0].get("value", "")
    html += entry.get("summary", "") or ""
    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', html)
    return match.group(1) if match else None


def _normalize_fa(items: list[dict]) -> list[dict]:
    for it in items:
        it["title"] = normalize_persian(it["title"])
        it["summary"] = normalize_persian(it["summary"])
    return items


def _fetch_rss(url: str, limit: int = 15, with_full_text: bool = False) -> list[dict]:
    r = http_client.get(url)
    r.raise_for_status()
    feed = feedparser.parse(r.content)
    items = []
    for idx, entry in enumerate(feed.entries[:limit]):
        img = _extract_rss_image(entry)
        if not img and idx < config.OG_IMAGE_FETCH_LIMIT and entry.get("link"):
            img = _extract_og_image(entry.get("link"))
        item = {
            "title": entry.get("title", "").strip(),
            "url": entry.get("link", ""),
            "summary": clean_html(
                entry.get("summary", ""), max_len=config.SUMMARY_MAX_LEN
            ),
            "image": img,
            "published_at": entry.get("published", None),
        }
        # Feeds that ship the whole post (content:encoded) give the in-app
        # reader full text straight from the publisher — no page scraping.
        if with_full_text:
            content = entry.get("content") or []
            full = extract_article_text(
                content[0].get("value", "") if content else "",
                max_len=config.READER_MAX_LEN,
            )
            if full:
                item["full_text"] = full
        items.append(item)
    items = dedupe_by_url(items)
    if not items:
        raise ValueError(f"Empty RSS feed: {url}")
    return items


def fetch_digiato() -> dict:
    items = _fetch_rss(config.DIGIATO_FEED_URL, limit=config.LIMITS["ai_tech"])
    return {
        "lang": "fa",
        "source": "Digiato",
        "stale": False,
        "items": _normalize_fa(items),
    }


def fetch_zoomit() -> dict:
    items = _fetch_rss(config.ZOOMIT_FEED_URL, limit=config.LIMITS["ai_tech"])
    return {
        "lang": "fa",
        "source": "Zoomit",
        "stale": False,
        "items": _normalize_fa(items),
    }


def fetch_isna() -> dict:
    items = _fetch_rss(config.ISNA_FEED_URL, limit=config.LIMITS["iran_news"])
    return {
        "lang": "fa",
        "source": "ISNA",
        "stale": False,
        "items": _normalize_fa(items),
    }


def fetch_product_hunt() -> dict:
    return {
        "lang": "en",
        "source": "Product Hunt",
        "stale": False,
        "items": _fetch_rss(
            config.PRODUCT_HUNT_FEED_URL, limit=config.LIMITS["discoveries"]
        ),
    }


def fetch_long_read() -> dict:
    items = _fetch_rss(
        config.LONG_READ_FEED_URL,
        limit=config.LIMITS["long_read"],
        with_full_text=True,
    )

    # Short feed payloads are paywalled-post teasers — keep those summary-only
    # so the reader never presents a preview as the full article.
    for item in items:
        full = item.get("full_text", "")
        if full and len(full) < config.FULL_TEXT_MIN_LEN:
            del item["full_text"]

    return {
        "lang": "en",
        "source": "The Pragmatic Engineer",
        "stale": False,
        "items": items,
    }
