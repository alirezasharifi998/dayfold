import os
from datetime import datetime, timedelta, timezone

import config
import http_client


def fetch_github() -> dict:
    since = (
        datetime.now(timezone.utc) - timedelta(days=config.GITHUB_LOOKBACK_DAYS)
    ).strftime("%Y-%m-%d")
    gh_headers = {**config.HEADERS, "Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        gh_headers["Authorization"] = f"Bearer {token}"

    r = http_client.get(
        config.GITHUB_SEARCH_URL,
        params={
            "q": f"created:>{since} stars:>{config.GITHUB_MIN_STARS}",
            "sort": "stars",
            "order": "desc",
            "per_page": config.LIMITS["open_source"],
        },
        headers=gh_headers,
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


def fetch_hugging_face() -> dict:
    r = http_client.get(
        config.HUGGING_FACE_MODELS_URL,
        params={
            "sort": "trendingScore",
            "direction": -1,
            "limit": config.LIMITS["new_models"],
        },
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


def fetch_hacker_news(limit: int = 8) -> dict:
    ids = http_client.get(config.HACKER_NEWS_TOP_URL).json()[: limit * 2]
    items = []
    for story_id in ids:
        if len(items) >= limit:
            break
        s = http_client.get(
            config.HACKER_NEWS_ITEM_URL.format(story_id=story_id),
            timeout=config.FALLBACK_TIMEOUT,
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
    return {"lang": "en", "source": "Hacker News", "stale": False, "items": items}
