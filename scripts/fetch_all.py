import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser
import requests
from bs4 import BeautifulSoup

LIVE_JSON_URL = "https://alirezasharifi998.github.io/dayfold/data/dayfold.json"
OUTPUT_PATH = Path("public/data/dayfold.json")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7",
}
TIMEOUT = 15


def clean_html(raw: str, max_len: int = 220) -> str:
    if not raw:
        return ""
    text = BeautifulSoup(raw, "html.parser").get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:max_len].rstrip() + ("…" if len(text) > max_len else "")


def load_previous_data() -> dict:
    try:
        r = requests.get(LIVE_JSON_URL, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        print(f"[info] No live fallback data found: {e}")
    return {}


def extract_rss_image(entry) -> str | None:
    if "media_content" in entry and entry.media_content:
        return entry.media_content[0].get("url")
    if "media_thumbnail" in entry and entry.media_thumbnail:
        return entry.media_thumbnail[0].get("url")
    for link in entry.get("links", []):
        if str(link.get("type", "")).startswith("image/"):
            return link.get("href")
    html = entry.get("summary", "") or ""
    match = re.search(r'<img[^>]+src="([^"]+)"', html)
    return match.group(1) if match else None


def fetch_rss(url: str, limit: int = 8) -> list[dict]:
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    feed = feedparser.parse(r.content)
    items = []
    for entry in feed.entries[:limit]:
        items.append(
            {
                "title": entry.get("title", "").strip(),
                "url": entry.get("link", ""),
                "summary": clean_html(entry.get("summary", "")),
                "image": extract_rss_image(entry),
                "published_at": entry.get("published", None),
            }
        )
    if not items:
        raise ValueError(f"Empty RSS feed: {url}")
    return items


def fetch_hacker_news(limit: int = 8) -> list[dict]:
    ids = requests.get(
        "https://hacker-news.firebaseio.com/v0/topstories.json", timeout=TIMEOUT
    ).json()[: limit * 2]
    items = []
    for story_id in ids:
        if len(items) >= limit:
            break
        s = requests.get(
            f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json",
            timeout=10,
        ).json()
        if not s or not s.get("title"):
            continue
        items.append(
            {
                "title": s["title"],
                "url": s.get("url")
                or f"https://news.ycombinator.com/item?id={story_id}",
                "summary": f"{s.get('score', 0)} points · {s.get('descendants', 0)} comments on Hacker News",
                "image": None,
                "published_at": datetime.fromtimestamp(
                    s.get("time", 0), tz=timezone.utc
                ).isoformat(),
            }
        )
    return items


def fetch_ai_tech() -> dict:
    try:
        return {
            "lang": "fa",
            "source": "Digiato",
            "stale": False,
            "items": fetch_rss("https://digiato.com/feed/", limit=8),
        }
    except Exception as e:
        print(f"[warn] Digiato failed ({e}), trying Zoomit...")
        try:
            return {
                "lang": "fa",
                "source": "Zoomit",
                "stale": False,
                "items": fetch_rss("https://www.zoomit.ir/feed/", limit=8),
            }
        except Exception as e2:
            print(f"[warn] Zoomit failed ({e2}), falling back to Hacker News...")
            return {
                "lang": "en",
                "source": "Hacker News",
                "stale": False,
                "items": fetch_hacker_news(limit=8),
            }


def fetch_open_source() -> dict:
    since = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%d")
    gh_headers = {**HEADERS, "Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        gh_headers["Authorization"] = f"Bearer {token}"

    r = requests.get(
        "https://api.github.com/search/repositories",
        params={
            "q": f"created:>{since} stars:>50",
            "sort": "stars",
            "order": "desc",
            "per_page": 8,
        },
        headers=gh_headers,
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    items = []
    for repo in r.json().get("items", []):
        items.append(
            {
                "title": repo["full_name"],
                "url": repo["html_url"],
                "summary": repo.get("description") or "No description provided.",
                "stars": repo.get("stargazers_count", 0),
                "language": repo.get("language") or "Unknown",
                "published_at": repo.get("created_at"),
            }
        )
    return {"lang": "en", "source": "GitHub", "stale": False, "items": items}


def fetch_new_models() -> dict:
    r = requests.get(
        "https://huggingface.co/api/models",
        params={"sort": "trendingScore", "direction": -1, "limit": 8},
        headers=HEADERS,
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    items = []
    for m in r.json():
        model_id = m.get("id", "")
        items.append(
            {
                "title": model_id,
                "url": f"https://huggingface.co/{model_id}",
                "summary": m.get("pipeline_tag") or "Machine Learning Model",
                "likes": m.get("likes", 0),
                "downloads": m.get("downloads", 0),
                "published_at": m.get("createdAt"),
            }
        )
    return {"lang": "en", "source": "Hugging Face", "stale": False, "items": items}


def fetch_discoveries() -> dict:
    try:
        return {
            "lang": "en",
            "source": "Product Hunt",
            "stale": False,
            "items": fetch_rss("https://www.producthunt.com/feed", limit=8),
        }
    except Exception as e:
        print(f"[warn] Product Hunt failed ({e}), falling back to Hacker News...")
        return {
            "lang": "en",
            "source": "Hacker News",
            "stale": False,
            "items": fetch_hacker_news(limit=8),
        }


def fetch_telegram_linuxor() -> dict:
    r = requests.get("https://t.me/s/Linuxor", headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    messages = soup.select(".tgme_widget_message_wrap")[-8:]
    items = []
    for msg in reversed(messages):
        text_el = msg.select_one(".tgme_widget_message_text")
        link_el = msg.select_one("a.tgme_widget_message_date")
        if not text_el:
            continue
        full_text = text_el.get_text(" ", strip=True)
        title = full_text[:85].rstrip() + ("…" if len(full_text) > 85 else "")
        items.append(
            {
                "title": title,
                "url": link_el["href"] if link_el else "https://t.me/Linuxor",
                "summary": clean_html(full_text, max_len=240),
                "published_at": (
                    link_el.select_one("time")["datetime"]
                    if link_el and link_el.select_one("time")
                    else None
                ),
            }
        )
    if not items:
        raise ValueError("No Telegram messages parsed")
    return {"lang": "fa", "source": "Linuxor", "stale": False, "items": items}


def fetch_iran_news() -> dict:
    return {
        "lang": "fa",
        "source": "ISNA",
        "stale": False,
        "items": fetch_rss("https://www.isna.ir/rss", limit=8),
    }


def fetch_hafez() -> dict:
    r = requests.get(
        "https://api.ganjoor.net/api/ganjoor/hafez/faal",
        headers=HEADERS,
        timeout=TIMEOUT,
    )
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
            "title": data.get("title", "غزل حافظ"),
            "verses": verses[:8],  # ۴ بیت اول برای نمایش تمیز روزنامه‌ای
            "url": f"https://ganjoor.net{data.get('fullUrl', '')}",
        },
    }


def fetch_quote(day_of_year: int) -> dict:
    try:
        r = requests.get(
            "https://fa.wikiquote.org/w/api.php",
            params={
                "action": "parse",
                "page": "ویکی‌گفتاورد:گفتاوردهای_برگزیده",
                "prop": "text",
                "format": "json",
            },
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        r.raise_for_status()
        html = r.json()["parse"]["text"]["*"]
        soup = BeautifulSoup(html, "html.parser")
        candidates = [
            li.get_text(" ", strip=True)
            for li in soup.select("li")
            if 35 < len(li.get_text(strip=True)) < 240
        ]
        if candidates:
            chosen = candidates[day_of_year % len(candidates)]
            return {
                "lang": "fa",
                "source": "ویکی‌گفتاورد",
                "stale": False,
                "item": {
                    "text": chosen,
                    "author": "گفتاورد برگزیده روز",
                    "url": "https://fa.wikiquote.org/",
                },
            }
    except Exception as e:
        print(f"[warn] Persian Wikiquote failed ({e}), falling back to ZenQuotes...")

    r = requests.get("https://zenquotes.io/api/today", headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    q = r.json()[0]
    return {
        "lang": "en",
        "source": "ZenQuotes",
        "stale": False,
        "item": {"text": q.get("q", ""), "author": q.get("a", ""), "url": None},
    }


def fetch_books(day_of_year: int) -> dict:
    page = (day_of_year % 10) + 1
    r = requests.get(
        "https://openlibrary.org/search.json",
        params={"language": "per", "limit": 6, "page": page},
        headers=HEADERS,
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    items = []
    for doc in r.json().get("docs", [])[:5]:
        cover_id = doc.get("cover_i")
        items.append(
            {
                "title": doc.get("title", "بدون عنوان"),
                "author": ", ".join(doc.get("author_name", ["نویسنده نامشخص"])[:2]),
                "year": doc.get("first_publish_year"),
                "url": f"https://openlibrary.org{doc.get('key', '')}",
                "image": (
                    f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
                    if cover_id
                    else None
                ),
            }
        )
    return {"lang": "fa", "source": "Open Library", "stale": False, "items": items}


def fetch_on_this_day(now: datetime) -> dict:
    mm = now.strftime("%m")
    dd = now.strftime("%d")
    r = requests.get(
        f"https://api.wikimedia.org/feed/v1/wikipedia/fa/onthisday/selected/{mm}/{dd}",
        headers={
            **HEADERS,
            "Api-User-Agent": "DAYFOLD/1.0 (github.com/alirezasharifi998/dayfold)",
        },
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    events = r.json().get("selected", [])[:5]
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
    return {"lang": "fa", "source": "Wikipedia", "stale": False, "items": items}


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
        "open_source": safe_run("open_source", fetch_open_source, prev_cats),
        "new_models": safe_run("new_models", fetch_new_models, prev_cats),
        "discoveries": safe_run("discoveries", fetch_discoveries, prev_cats),
        "telegram": safe_run("telegram", fetch_telegram_linuxor, prev_cats),
        "iran_news": safe_run("iran_news", fetch_iran_news, prev_cats),
        "hafez": safe_run(
            "hafez", fetch_hafez, prev_cats, daily_only=True, same_day=same_day
        ),
        "quote": safe_run(
            "quote",
            lambda: fetch_quote(day_of_year),
            prev_cats,
            daily_only=True,
            same_day=same_day,
        ),
        "books": safe_run(
            "books",
            lambda: fetch_books(day_of_year),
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
