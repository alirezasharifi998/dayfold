from datetime import datetime

import config
import http_client
from text_utils import normalize_persian


def fetch_hafez() -> dict:
    r = http_client.get(config.GANJOOR_FAAL_URL)
    r.raise_for_status()
    data = r.json()
    verses = [
        v.get("text", "").strip() for v in data.get("verses", []) if v.get("text")
    ]
    return {
        "lang": "fa",
        "source": "Ganjoor",
        "stale": False,
        "item": {
            "title": normalize_persian(data.get("title", "غزل حافظ")),
            "verses": [
                normalize_persian(v)
                for v in verses[: config.LIMITS["hafez_verses"]]
            ],
            "url": f"https://ganjoor.net{data.get('fullUrl', '')}",
        },
    }


def fetch_quote() -> dict:
    r = http_client.get(config.ZENQUOTES_TODAY_URL)
    r.raise_for_status()
    q = r.json()[0]
    return {
        "lang": "en",
        "source": "ZenQuotes",
        "stale": False,
        "item": {"text": q.get("q", ""), "author": q.get("a", ""), "url": None},
    }


def fetch_books(day_of_year: int) -> dict:
    r = http_client.get(
        config.OPEN_LIBRARY_SEARCH_URL,
        params={
            "q": "language:per",
            "limit": config.LIMITS["books_pool"],
        },
    )
    r.raise_for_status()
    docs = r.json().get("docs", [])
    if not docs:
        raise ValueError("No Persian books returned from Open Library")

    count = config.LIMITS["books"]
    start = (day_of_year * count) % max(len(docs) - count + 1, 1)

    items = []
    for doc in docs[start : start + count]:
        cover_id = doc.get("cover_i")
        items.append(
            {
                "title": normalize_persian(doc.get("title", "بدون عنوان")),
                "author": normalize_persian(
                    ", ".join(doc.get("author_name", ["نویسنده نامشخص"])[:2])
                ),
                "year": doc.get("first_publish_year"),
                "url": f"https://openlibrary.org{doc.get('key', '')}",
                "image": (
                    config.OPEN_LIBRARY_COVER_URL.format(cover_id=cover_id)
                    if cover_id
                    else None
                ),
            }
        )
    return {"lang": "fa", "source": "Open Library", "stale": False, "items": items}


def fetch_wikipedia_on_this_day(now: datetime) -> dict:
    mm = now.strftime("%m")
    dd = now.strftime("%d")
    r = http_client.get(
        config.WIKIMEDIA_ON_THIS_DAY_URL.format(mm=mm, dd=dd),
        headers=config.WIKIMEDIA_HEADERS,
    )
    r.raise_for_status()
    events = r.json().get("selected", [])[: config.LIMITS["on_this_day"]]
    items = []
    for ev in events:
        pages = ev.get("pages", [])
        url = (
            pages[0].get("content_urls", {}).get("desktop", {}).get("page")
            if pages
            else None
        )
        items.append(
            {
                "year": ev.get("year"),
                "text": ev.get("text", ""),
                "url": url,
            }
        )
    return {"lang": "en", "source": "Wikipedia", "stale": False, "items": items}


def fetch_history_api_on_this_day(now: datetime) -> dict:
    mm = now.strftime("%m")
    dd = now.strftime("%d")
    r = http_client.get(
        config.MUFFINLABS_DATE_URL.format(mm=int(mm), dd=int(dd)),
    )
    r.raise_for_status()
    events = r.json().get("data", {}).get("Events", [])[: config.LIMITS["on_this_day"]]
    items = [
        {
            "year": ev.get("year"),
            "text": ev.get("text", ""),
            "url": ev.get("links", [{}])[0].get("link")
            if ev.get("links")
            else None,
        }
        for ev in events
    ]
    return {"lang": "en", "source": "History API", "stale": False, "items": items}
