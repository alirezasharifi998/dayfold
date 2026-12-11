# DAYFOLD — Agent & Engineering Guidelines

## 1. Project Identity

- **Name:** DAYFOLD
- **Tagline:** All in one. Just enough.
- **Concept:** A fast, calm, modern digital newspaper aggregating daily tech, AI, open-source, discoveries, Persian literature (Hafez), books, and news.
- **Deployment:** Static React + Vite + Tailwind CSS app hosted on GitHub Pages (`/dayfold/`).

---

## 2. Strict File & Scope Boundaries

- **ALLOWED:** You may create and edit files inside `src/`, `public/` (except `public/data/`), `index.html`, `package.json`, `vite.config.js`, and `tailwind.config.js`.
- **FORBIDDEN:** Do NOT modify `scripts/`, `.github/`, or `public/data/dayfold.json`. The data pipeline is managed separately via GitHub Actions.
- **Client-side Fetching Rule:** Do NOT fetch any news/RSS/GitHub/HuggingFace/Ganjoor endpoints from the browser. Read everything from `./data/dayfold.json`. The **ONLY** external API called from the frontend is **Open-Meteo** for live weather (cached in `localStorage` for 30 minutes).

---

## 3. Editorial Design System (STRICT OVERRIDES)

Even when using UI/UX skills, **DO NOT** build a SaaS dashboard. Strictly avoid `rounded-2xl` cards, drop shadows (`shadow-lg`, `shadow-xl`), glassmorphism, neon gradients, or heavy hover animations.

### Color Palette (Warm Newsprint)

- **Paper (Main Background):** `#F9F7F2`
- **Surface (Featured / Quote / Hafez / Weather):** `#F1EDE4`
- **Ink (Primary Text):** `#1A1918`
- **Muted (Metadata / Dates / Sources):** `#66625C`
- **Rules (1px Hairline Dividers):** `#D8D3C8`
- **Editorial Accent (Tags / Links / Active States):** `#B83B2A`

### Dark Palette (Night Edition)

Same warm-newsprint hues after dark, applied by overriding the `--color-*` tokens under `.dark` in `src/index.css` (the `.dark` class lives on `<html>`, controlled by `src/hooks/useTheme.js`). Contrast is WCAG AA: ink 14.7:1, muted 6.7:1, accent 5.3:1 on paper. The light values above stay untouched.

- **Paper:** `#171614`
- **Surface:** `#211F1C`
- **Ink:** `#ECE7DD`
- **Muted:** `#A39D92`
- **Rules:** `#3A3733` (same subtle hairline weight as light mode)
- **Editorial Accent:** `#D96957` (the print red, lightened for dark paper)

### Typography Stack

- **English Headlines / Display:** `Newsreader` (serif, weights 500–700, italic for quotes)
- **English Body / UI:** `Inter` (sans-serif, weights 400–500)
- **Data / Numbers / Stars / Temps:** `JetBrains Mono` (monospace)
- **Persian Headlines & Body:** `Vazirmatn` (weight 700 for headlines, 400 for body)

### Layout & Aesthetics

- **Corners:** Sharp (`rounded-none` or max `rounded-sm`).
- **Dividers:** Rely on crisp `1px solid #D8D3C8` horizontal and vertical rules to separate columns and articles, like _Financial Times_ or _Monocle_.
- **Asymmetric Newspaper Grid:** Multi-column editorial layout on desktop (`lg:grid-cols-12`), clean single-column stack on mobile.

---

## 4. Bilingual Direction Isolation (CRITICAL)

The platform mixes English (LTR) and Persian (RTL) content.

- **UI Shell (Header, Navigation, Footer):** English (`dir="ltr"`). Display both Gregorian and Jalali dates in the masthead.
- **Content Cards & Sections:** Every category in `dayfold.json` has a `lang` field (`"fa"` or `"en"`).
  - If `lang === "fa"`: Apply `dir="rtl"`, `font-persian` (`Vazirmatn`), and right-aligned text.
  - If `lang === "en"`: Apply `dir="ltr"`, `font-serif` / `font-sans`, and left-aligned text.
- Never let Persian text inherit LTR punctuation alignment or English serif fonts.

---

## 5. Data Contract (`public/data/dayfold.json`)

The frontend consumes `./data/dayfold.json` (use `import.meta.env.BASE_URL + 'data/dayfold.json'`).

```json
{
  "meta": {
    "generated_at": "ISO-8601 UTC string",
    "date_key": "YYYY-MM-DD"
  },
  "featured": [
    {
      "title": "string",
      "url": "string",
      "summary": "string",
      "image": "string | null",
      "source": "string",
      "category": "string",
      "lang": "fa | en",
      "published_at": "string | null"
    }
  ],
  "categories": {
    "ai_tech": {
      "lang": "fa",
      "source": "string",
      "stale": false,
      "items": []
    },
    "open_source": {
      "lang": "en",
      "source": "GitHub",
      "stale": false,
      "items": []
    },
    "new_models": {
      "lang": "en",
      "source": "Hugging Face",
      "stale": false,
      "items": []
    },
    "discoveries": {
      "lang": "en",
      "source": "string",
      "stale": false,
      "items": []
    },
    "telegram": {
      "lang": "fa",
      "source": "Telegram",
      "stale": false,
      "channels": [
        {
          "username": "Linuxor",
          "title": "string",
          "url": "https://t.me/Linuxor",
          "stale": false,
          "items": [
            {
              "title": "string",
              "image": "string | null",
              "url": "string",
              "summary": "string",
              "full_text": "string (complete untruncated post text; line breaks preserved; may be absent in stale/cached data — fall back to summary)",
              "published_at": "string | null"
            }
          ]
        }
      ]
    },
    "iran_news": {
      "lang": "fa",
      "source": "ISNA",
      "stale": false,
      "items": []
    },
    "long_read": {
      "lang": "en",
      "source": "The Pragmatic Engineer",
      "stale": false,
      "items": [
        {
          "title": "string",
          "url": "string",
          "summary": "string (capped teaser)",
          "image": "string | null",
          "full_text": "string (plain-text paragraphs from the feed's content:encoded; blank-line separated; may be absent — paywalled/teaser-only posts stay summary-only)",
          "published_at": "string | null"
        }
      ]
    },
    "research_radar": {
      "lang": "en",
      "source": "Hugging Face Daily Papers",
      "stale": false,
      "items": [
        {
          "title": "string",
          "url": "string (canonical paper page)",
          "summary": "string (capped teaser)",
          "image": "string | null",
          "full_text": "string (the uncapped abstract — an abstract, never the full paper)",
          "published_at": "string | null",
          "authors": ["string"],
          "upvotes": 0
        }
      ]
    },
    "hafez": {
      "lang": "fa",
      "source": "Ganjoor",
      "stale": false,
      "item": { "title": "string", "verses": ["string"], "url": "string" }
    },
    "quote": {
      "lang": "fa | en",
      "source": "string",
      "stale": false,
      "item": { "text": "string", "author": "string", "url": "string | null" }
    },
    "books": {
      "lang": "fa",
      "source": "Open Library",
      "stale": false,
      "items": []
    },
    "on_this_day": {
      "lang": "fa",
      "source": "Wikipedia",
      "stale": false,
      "items": []
    }
  }
}
```

Always handle missing image, empty items, or stale: true gracefully without crashing.

The `telegram` category carries multiple public channels: `channels` follows the display order of `TELEGRAM_CHANNELS` in `scripts/config.py`, `source` is always `"Telegram"`, and each channel entry carries its own `stale` flag (the category-level `stale` is true if any channel is stale or missing).

6. Vite Configuration Requirement
   vite.config.js MUST include base: '/dayfold/' for GitHub Pages compatibility.
