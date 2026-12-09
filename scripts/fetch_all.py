import json
from datetime import datetime, timezone

import config
import http_client
from collectors import culture, rss, tech, telegram
from config import (
    FALLBACK_TIMEOUT,
    LIMITS,
    LIVE_JSON_URL,
    OUTPUT_PATH,
)


def load_previous_data() -> dict:
    try:
        r = http_client.get(LIVE_JSON_URL, timeout=FALLBACK_TIMEOUT)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        print(f"[info] No live fallback data found: {e}")
    return {}


def fetch_ai_tech() -> dict:
    try:
        return rss.fetch_digiato()
    except Exception as e:
        print(f"[warn] Digiato failed ({e}), trying Zoomit...")
        try:
            return rss.fetch_zoomit()
        except Exception as e2:
            print(f"[warn] Zoomit failed ({e2}), falling back to Hacker News...")
            return tech.fetch_hacker_news(limit=LIMITS["ai_tech"])


def fetch_discoveries() -> dict:
    try:
        return rss.fetch_product_hunt()
    except Exception as e:
        print(f"[warn] Product Hunt failed ({e}), falling back to Hacker News...")
        return tech.fetch_hacker_news(limit=LIMITS["discoveries"])


def fetch_on_this_day(now) -> dict:
    try:
        return culture.fetch_wikipedia_on_this_day(now)
    except Exception as e:
        print(f"[warn] Wikimedia OnThisDay failed ({e}), falling back to MuffinLabs...")
        return culture.fetch_history_api_on_this_day(now)


def fetch_telegram(prev_categories: dict) -> dict:
    prev_cat = prev_categories.get("telegram")
    prev_channels = {
        ch["username"]: ch
        for ch in (prev_cat.get("channels") if isinstance(prev_cat, dict) else None) or []
        if isinstance(ch, dict) and ch.get("username")
    }

    channels = []
    left_out = 0
    for username in config.TELEGRAM_CHANNELS:
        try:
            channels.append(telegram.fetch_channel(username))
        except Exception as e:
            print(f"[warn] Telegram @{username} failed ({e}), reusing previous entry")
            prev = prev_channels.get(username)
            if prev:
                channels.append({**prev, "stale": True})
            else:
                left_out += 1

    if not channels:
        raise ValueError("No Telegram channel could be fetched")
    return {
        "lang": "fa",
        "source": "Telegram",
        "stale": left_out > 0 or any(ch["stale"] for ch in channels),
        "channels": channels,
    }


def safe_run(
    key: str,
    fn,
    prev_categories: dict,
    daily_only: bool = False,
    same_day: bool = False,
):
    if daily_only and same_day and key in prev_categories:
        print(f"[skip] {key} (already updated today)")
        return prev_categories[key]
    try:
        result = fn()
        print(f"[ok]   {key}")
        return result
    except Exception as e:
        print(f"[err]  {key}: {e}")
        if key in prev_categories:
            fallback = dict(prev_categories[key])
            fallback["stale"] = True
            return fallback
        return {"lang": "en", "source": "Unavailable", "stale": True, "items": []}


def build_featured(categories: dict) -> list[dict]:
    featured = []
    picks = [
        ("ai_tech", "AI & Tech"),
        ("discoveries", "Discoveries"),
        ("open_source", "Open Source"),
    ]
    for key, label in picks:
        cat = categories.get(key, {})
        items = cat.get("items", [])
        if items:
            top = items[0]
            featured.append(
                {
                    "title": top.get("title", ""),
                    "url": top.get("url", ""),
                    "summary": top.get("summary", ""),
                    "image": top.get("image"),
                    "source": cat.get("source", ""),
                    "category": label,
                    "lang": cat.get("lang", "en"),
                    "published_at": top.get("published_at"),
                }
            )
    return featured


def main():
    now = datetime.now(timezone.utc)
    today_key = now.strftime("%Y-%m-%d")
    day_of_year = now.timetuple().tm_yday

    prev = load_previous_data()
    prev_cats = prev.get("categories", {})
    same_day = prev.get("meta", {}).get("date_key") == today_key

    categories = {
        "ai_tech": safe_run("ai_tech", fetch_ai_tech, prev_cats),
        "open_source": safe_run("open_source", tech.fetch_github, prev_cats),
        "new_models": safe_run("new_models", tech.fetch_hugging_face, prev_cats),
        "discoveries": safe_run("discoveries", fetch_discoveries, prev_cats),
        "telegram": safe_run("telegram", lambda: fetch_telegram(prev_cats), prev_cats),
        "iran_news": safe_run("iran_news", rss.fetch_isna, prev_cats),
        "hafez": safe_run(
            "hafez", culture.fetch_hafez, prev_cats, daily_only=True, same_day=same_day
        ),
        "quote": safe_run(
            "quote",
            culture.fetch_quote,
            prev_cats,
            daily_only=True,
            same_day=same_day,
        ),
        "books": safe_run(
            "books",
            lambda: culture.fetch_books(day_of_year),
            prev_cats,
            daily_only=True,
            same_day=same_day,
        ),
        "on_this_day": safe_run(
            "on_this_day",
            lambda: fetch_on_this_day(now),
            prev_cats,
            daily_only=True,
            same_day=same_day,
        ),
    }

    payload = {
        "meta": {
            "generated_at": now.isoformat(),
            "date_key": today_key,
        },
        "featured": build_featured(categories),
        "categories": categories,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nSaved {OUTPUT_PATH} successfully.")


if __name__ == "__main__":
    main()
