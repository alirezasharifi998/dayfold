from pathlib import Path

# Paths & Live Fallback
LIVE_JSON_URL = "https://alirezasharifi998.github.io/dayfold/data/dayfold.json"
OUTPUT_PATH = Path("public/data/dayfold.json")

# Network & Parsing
REQUEST_TIMEOUT = 15
OG_IMAGE_TIMEOUT = 8
FALLBACK_TIMEOUT = 10
OG_IMAGE_FETCH_LIMIT = 3
SUMMARY_MAX_LEN = 240
TELEGRAM_TITLE_MAX_LEN = 85

# In-app article reader (full_text in long_read / research_radar items).
READER_MAX_LEN = 20000
# RSS teasers below this length are paywalled-post previews, not full
# articles — they stay summary-only instead of being shown as full text.
FULL_TEXT_MIN_LEN = 800

# GitHub Trending Window
GITHUB_LOOKBACK_DAYS = 14
GITHUB_MIN_STARS = 50

# HTTP Headers
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7",
}

WIKIMEDIA_HEADERS = {
    "User-Agent": "DAYFOLD/1.0 (https://github.com/alirezasharifi998/dayfold; contact@dayfold.local) requests/2.31",
    "Accept": "application/json",
}

# Source URLs
LONG_READ_FEED_URL = "https://newsletter.pragmaticengineer.com/feed"
HUGGING_FACE_DAILY_PAPERS_URL = "https://huggingface.co/api/daily_papers"
DIGIATO_FEED_URL = "https://digiato.com/feed/"
ZOOMIT_FEED_URL = "https://www.zoomit.ir/feed/"
PRODUCT_HUNT_FEED_URL = "https://www.producthunt.com/feed"
ISNA_FEED_URL = "https://www.isna.ir/rss"
HACKER_NEWS_TOP_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HACKER_NEWS_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"
HUGGING_FACE_MODELS_URL = "https://huggingface.co/api/models"
# Telegram channels, in display order; LIMITS["telegram"] applies per channel.
TELEGRAM_CHANNELS = ["Linuxor", "devtwitter", "RepoFA", "drtel"]
GANJOOR_FAAL_URL = "https://api.ganjoor.net/api/ganjoor/hafez/faal"
ZENQUOTES_TODAY_URL = "https://zenquotes.io/api/today"
OPEN_LIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"
OPEN_LIBRARY_COVER_URL = "https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
WIKIMEDIA_ON_THIS_DAY_URL = (
    "https://api.wikimedia.org/feed/v1/wikipedia/en/onthisday/selected/{mm}/{dd}"
)
MUFFINLABS_DATE_URL = "https://history.muffinlabs.com/date/{mm}/{dd}"

# HTTP Retry
RETRY_TOTAL = 2
RETRY_BACKOFF_FACTOR = 1
RETRY_STATUS_FORCELIST = (429, 500, 502, 503, 504)
RETRY_ALLOWED_METHODS = {"GET"}

# Category Item Limits
LIMITS = {
    "ai_tech": 14,
    "iran_news": 14,
    "discoveries": 14,
    "open_source": 14,
    "new_models": 14,
    "telegram": 12,
    "books": 5,
    "books_pool": 30,
    "on_this_day": 8,
    "hafez_verses": 8,
    "long_read": 8,
    "research_radar": 8,
}
