import json
from datetime import UTC, datetime

import config
import http_client
from collectors import culture, knowledge, rss, tech, telegram, telegram_ads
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
    sources = (
        ("Digiato", rss.fetch_digiato),
        ("Zoomit", rss.fetch_zoomit),
        ("Hacker News", lambda: tech.fetch_hacker_news(limit=LIMITS["ai_tech"])),
    )

    last_error: Exception | None = None
    for name, fetcher in sources:
        try:
            return fetcher()
        except Exception as e:
            print(f"[warn] {name} failed ({e}), trying next...")
            last_error = e

    raise RuntimeError("All AI/tech sources failed") from last_error


def fetch_discoveries() -> dict:
    sources = (
        ("Product Hunt", rss.fetch_product_hunt),
        ("Hacker News", lambda: tech.fetch_hacker_news(limit=LIMITS["discoveries"])),
    )

    last_error: Exception | None = None
    for name, fetcher in sources:
        try:
            return fetcher()
        except Exception as e:
            print(f"[warn] {name} failed ({e}), trying next...")
            last_error = e

    raise RuntimeError("All discovery sources failed") from last_error


def fetch_on_this_day(now) -> dict:
    sources = (
        ("Wikimedia OnThisDay", lambda: culture.fetch_wikipedia_on_this_day(now)),
        ("MuffinLabs", lambda: culture.fetch_history_api_on_this_day(now)),
    )

    last_error: Exception | None = None
    for name, fetcher in sources:
        try:
            return fetcher()
        except Exception as e:
            print(f"[warn] {name} failed ({e}), trying next...")
            last_error = e

    raise RuntimeError("All OnThisDay sources failed") from last_error


def _index_prev_channels(prev_categories: dict) -> dict[str, dict]:
    prev = prev_categories.get("telegram")
    channels = (prev.get("channels") if isinstance(prev, dict) else None) or []
    return {
        ch["username"]: ch
        for ch in channels
        if isinstance(ch, dict) and ch.get("username")
    }


def fetch_telegram(prev_categories: dict) -> dict:
    channels = []
    missing = 0

    # Index previous Telegram channels by username
    cached_channels = _index_prev_channels(prev_categories)

    for username in config.TELEGRAM_CHANNELS:
        try:
            channels.append(telegram.fetch_channel(username))

        except Exception as e:
            print(f"[warn] Telegram @{username} failed ({e}), reusing previous entry")

            if prev := cached_channels.get(username):
                channels.append(
                    {
                        **prev,
                        "items": telegram_ads.filter_cached_items(
                            prev.get("items", [])
                        ),
                        "stale": True,
                    }
                )
            else:
                missing += 1

    if not channels:
        raise ValueError("No Telegram channel could be fetched")

    return {
        "lang": "fa",
        "source": "Telegram",
        "stale": missing > 0 or any(ch["stale"] for ch in channels),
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

    now = datetime.now(UTC)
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
        "telegram": safe_run(
            "telegram",
            lambda: fetch_telegram(prev_cats),
            prev_cats,
        ),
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
        "long_read": safe_run(
            "long_read",
            rss.fetch_long_read,
            prev_cats,
        ),
        "research_radar": safe_run(
            "research_radar",
            knowledge.fetch_research_radar,
            prev_cats,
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
