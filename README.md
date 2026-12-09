# DAYFOLD

**All in one. Just enough.**

DAYFOLD is a fast, calm, modern digital newspaper that gathers daily technology, AI, open-source projects, discoveries, Persian literature (Hafez), books, and news in one place—without information overload, tracking, or backend infrastructure.

Live site: [alirezasharifi998.github.io/dayfold](https://alirezasharifi998.github.io/dayfold/)

---

## Philosophy & Design

- **Editorial First:** Inspired by contemporary digital newspapers (*Financial Times*, *Monocle*)—warm newsprint background (`#F9F7F2`), sharp `1px` rules, asymmetric multi-column grids, and zero SaaS clutter.
- **Bilingual by Design:** English (`LTR`) editorial shell with strict `RTL` / `LTR` direction and typography isolation (`Newsreader`, `Inter`, `JetBrains Mono`, and `Vazirmatn`) per content card.
- **Zero Backend, Zero API Keys:** Powered entirely by free public endpoints, static JSON generation via GitHub Actions, and GitHub Pages.

---

## Content Categories (11 Sources)

| Category | Source | Method | Update Cycle |
| :--- | :--- | :--- | :--- |
| **Weather** | Open-Meteo | Client-side REST API (30m cache) | Live |
| **AI & Tech** | Digiato *(Fallback: Zoomit, Hacker News)* | RSS / REST | Every 4 hours |
| **Open Source** | GitHub Search API *(Trending last 14 days)* | REST API | Every 4 hours |
| **New Models** | Hugging Face *(Trending score)* | REST API | Every 4 hours |
| **Discoveries** | Product Hunt *(Fallback: Hacker News)* | RSS / REST | Every 4 hours |
| **Telegram** | Public channels via `TELEGRAM_CHANNELS` in `scripts/config.py` | HTML Scrape | Every 4 hours |
| **Iran News** | ISNA | RSS | Every 4 hours |
| **Hafez** | Ganjoor API | REST API | Daily |
| **Quotes** | Persian Wikiquote *(Fallback: ZenQuotes)* | MediaWiki / REST | Daily |
| **Books** | Open Library *(Persian)* | REST API | Daily |
| **On This Day** | Wikimedia REST API *(Persian)* | REST API | Daily |

---

## Architecture & Data Pipeline

DAYFOLD avoids git history bloat by **never committing generated JSON files** to the repository:

1. **GitHub Actions** runs every 4 hours (`deploy.yml`).
2. `scripts/fetch_all.py` fetches the currently live `dayfold.json` as a fallback baseline, updates active feeds, refreshes daily categories once per day, and builds `public/data/dayfold.json`.
3. **Vite** builds the React + Tailwind CSS frontend with the fresh data bundle.
4. `actions/deploy-pages` publishes `./dist` directly to **GitHub Pages**.

---

## Project Structure

```text
dayfold/
├── .github/workflows/deploy.yml   # Automated 4-hour fetch, build & deploy
├── scripts/
│   ├── requirements.txt           # Python dependencies
│   ├── requirements-dev.txt       # Test dependencies (pytest)
│   ├── config.py                  # Shared constants: headers, source URLs, timeouts, limits
│   ├── http_client.py             # Shared requests session + retrying get()
│   ├── text_utils.py              # clean_html, truncate, normalize_persian, dedupe_by_url
│   ├── collectors/
│   │   ├── rss.py                 # RSS feeds: Digiato, Zoomit, ISNA, Product Hunt
│   │   ├── tech.py                # GitHub, Hugging Face, Hacker News
│   │   ├── telegram.py            # public Telegram channel scrape
│   │   └── culture.py             # Hafez, quote, books, on-this-day
│   ├── tests/                     # Offline pytest suite
│   └── fetch_all.py               # Orchestration: safe_run, fallback chains, main
├── pytest.ini                     # Test config (testpaths, pythonpath)
├── public/data/dayfold.json       # Generated at build time (gitignored)
├── src/                           # React + Tailwind CSS frontend
├── AGENT.md                       # AI & engineering design contract
└── README.md
