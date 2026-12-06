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

# GitHub Trending Window
GITHUB_LOOKBACK_DAYS = 14
GITHUB_MIN_STARS = 50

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
    "hafez_verses": 8,  # ۴ بیت اول
}
