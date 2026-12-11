"""Offline tests for the DAYFOLD pipeline. All HTTP goes through a stubbed
http_client.session.get; nothing here touches the network or public/."""

import json

import config
import feedparser
import fetch_all
import http_client
import pytest
import requests
from collectors import culture, knowledge, rss, tech, telegram
from text_utils import (
    clean_html,
    dedupe_by_url,
    extract_article_text,
    normalize_persian,
    truncate,
)


def boom(*args, **kwargs):
    raise RuntimeError("down")


class FakeResponse:
    def __init__(self, status_code=200, content=b"", text="", json_data=None):
        self.status_code = status_code
        self.content = content
        self.text = text
        self._json = json_data

    def json(self):
        if self._json is None:
            raise ValueError("No JSON body in this FakeResponse")
        return self._json

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} error")


RSS_FEED = """<rss version="2.0"><channel><title>t</title>
<item><title>First post</title><link>https://site.example/a</link>
  <description>Hello &lt;b&gt;world&lt;/b&gt;</description>
  <pubDate>Mon, 01 Dec 2025 10:00:00 GMT</pubDate>
  <enclosure url="https://img.example/a.jpg" type="image/jpeg"/></item>
<item><title>Second post</title><link>https://site.example/b</link>
  <description>&lt;p&gt;Second   summary&lt;/p&gt;</description></item>
<item><title>Third post</title><link>https://site.example/c</link>
  <description>Third summary</description></item>
<item><title>Fourth post</title><link>https://site.example/d</link>
  <description>Fourth summary</description></item>
<item><title>Fifth post</title><link>https://site.example/e</link>
  <description>Fifth summary</description></item>
</channel></rss>"""

OG_HTML = '<html><meta property="og:image" content="https://img.site/og.jpg"></html>'

# content:encoded carries the publisher's full post for the in-app reader.
RSS_FULL_FEED = """<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><title>t</title>
<item><title>Full post</title><link>https://site.example/full</link>
  <description>Short teaser</description>
  <content:encoded><![CDATA[<p>Paragraph one of a long read walks through the operational details of the migration, the sequencing decisions the team made under deadline pressure, and the small production failures that shaped the final architecture, told with the specific latency numbers and incident timelines that make the story credible rather than aspirational, including the rollback that nobody planned for on the second week.</p><script>evil()</script><p>Paragraph two keeps going well beyond the summary, covering the staffing model that made the strangler-fig rollout survivable, the cost envelope before and after the switch, and the two rituals that kept the page load down while the system grew, so the reader pane has genuine article content to display instead of a bare teaser paragraph, ending with the one retrospective lesson the team would pass on to the next team attempting the same move.</p>]]></content:encoded>
</item></channel></rss>"""

RSS_TEASER_FEED = """<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><title>t</title>
<item><title>Paywalled post</title><link>https://site.example/teaser</link>
  <description>Paywalled teaser</description>
  <content:encoded><![CDATA[<p>Only the opening lines are visible without a subscription.</p>]]></content:encoded>
</item></channel></rss>"""


def install_router(monkeypatch, routes):
    def fake_get(url, params=None, headers=None, timeout=None):
        for needle, resp in routes:
            if needle in url:
                return resp
        raise AssertionError(f"unexpected URL reached fake transport: {url}")

    monkeypatch.setattr(http_client.session, "get", fake_get)


# --- text_utils ---


def test_truncate_boundaries():
    assert truncate("abcde", 5) == "abcde"
    assert truncate("abcdefgh", 5) == "abcde…"
    assert truncate("abcd   ", 5) == "abcd…"


def test_clean_html_strips_and_removes_boilerplate():
    assert clean_html("<p>Hello   <b>world</b></p>") == "Hello world"
    assert (
        clean_html("Nice read. The post Nice read. appeared first on WP")
        == "Nice read."
    )
    assert clean_html("Some text Discussion | Link") == "Some text"
    assert clean_html("") == ""
    out = clean_html("word " * 100, max_len=10)
    assert out == "word word…"


def test_normalize_persian_maps_arabic_chars():
    assert normalize_persian("سليم") == "سلیم"
    assert normalize_persian("كتاب ي") == "کتاب ی"
    assert normalize_persian("plain english") == "plain english"


def test_dedupe_by_url_keeps_first_and_empty_urls():
    items = [
        {"title": "1", "url": "https://x/1"},
        {"title": "2", "url": "https://x/1"},
        {"title": "3", "url": ""},
        {"title": "4", "url": "https://x/2"},
        {"title": "5", "url": ""},
    ]
    out = dedupe_by_url(items)
    assert [i["title"] for i in out] == ["1", "3", "4", "5"]


# --- RSS parsing and image extraction ---


def test_extract_rss_image_priority():
    media = feedparser.FeedParserDict(media_content=[{"url": "https://img/1.jpg"}])
    assert rss._extract_rss_image(media) == "https://img/1.jpg"
    thumb = feedparser.FeedParserDict(media_thumbnail=[{"url": "https://img/2.jpg"}])
    assert rss._extract_rss_image(thumb) == "https://img/2.jpg"
    links = feedparser.FeedParserDict(
        links=[{"type": "image/jpeg", "href": "https://img/3.jpg"}]
    )
    assert rss._extract_rss_image(links) == "https://img/3.jpg"
    inline = feedparser.FeedParserDict(summary='<img src="https://img/4.jpg">')
    assert rss._extract_rss_image(inline) == "https://img/4.jpg"
    assert rss._extract_rss_image(feedparser.FeedParserDict(summary="no image")) is None


def test_fetch_rss_parses_items_and_applies_og_limit(monkeypatch):
    install_router(
        monkeypatch,
        [
            ("site.example/feed", FakeResponse(content=RSS_FEED.encode())),
            ("site.example/", FakeResponse(text=OG_HTML)),
        ],
    )
    items = rss._fetch_rss("https://site.example/feed")
    assert len(items) == 5
    assert items[0] == {
        "title": "First post",
        "url": "https://site.example/a",
        "summary": "Hello world",
        "image": "https://img.example/a.jpg",
        "published_at": "Mon, 01 Dec 2025 10:00:00 GMT",
    }
    # No enclosure: OG lookup covers only the first OG_IMAGE_FETCH_LIMIT entries.
    assert items[1]["image"] == "https://img.site/og.jpg"
    assert items[2]["image"] == "https://img.site/og.jpg"
    assert items[3]["image"] is None


def test_fetch_rss_dedupes_and_respects_limit(monkeypatch):
    dup = """<item><title>Dup post</title><link>https://site.example/a</link>
  <description>dup</description></item>"""
    feed = RSS_FEED.replace(
        "<item><title>Second post", dup + "<item><title>Second post"
    )
    install_router(
        monkeypatch,
        [("site.example/feed", FakeResponse(content=feed.encode()))],
    )
    items = rss._fetch_rss("https://site.example/feed")
    assert [i["url"] for i in items] == [
        "https://site.example/a",
        "https://site.example/b",
        "https://site.example/c",
        "https://site.example/d",
        "https://site.example/e",
    ]
    assert items[0]["title"] == "First post"  # first occurrence wins

    limited = rss._fetch_rss("https://site.example/feed", limit=2)
    # Both windows entries share one url, so dedupe leaves a single item.
    assert [i["url"] for i in limited] == ["https://site.example/a"]


def test_fetch_rss_empty_feed_raises(monkeypatch):
    empty = b"<rss version='2.0'><channel><title>t</title></channel></rss>"
    install_router(monkeypatch, [("f.example", FakeResponse(content=empty))])
    with pytest.raises(ValueError, match="Empty RSS feed"):
        rss._fetch_rss("https://f.example/rss")


def test_rss_collectors_normalize_persian_text(monkeypatch):
    feed = (
        b"<rss version='2.0'><channel><title>t</title>"
        b"<item><title>\xd9\x8a\xd9\x83 test</title><link>https://i.example/1</link>"
        b"<description>\xd9\x8a\xd9\x83 body</description></item>"
        b"</channel></rss>"
    )
    install_router(
        monkeypatch,
        [("digiato.com", FakeResponse(content=feed))],
    )
    cat = rss.fetch_digiato()
    assert cat["source"] == "Digiato" and cat["lang"] == "fa"
    assert cat["items"][0]["title"] == "یک test"
    assert cat["items"][0]["url"] == "https://i.example/1"  # URL untouched


# --- Telegram parsing ---


def telegram_html(first_text, header_title="لينوكس"):
    title_el = (
        f'<div class="tgme_channel_info_header_title">{header_title}</div>'
        if header_title
        else ""
    )
    return f"""
{title_el}
<div class="tgme_widget_message_wrap">
  <div class="tgme_widget_message_text">بدون تاریخ</div>
</div>
<div class="tgme_widget_message_wrap">
  <div class="tgme_widget_message_photo_wrap"
       style="background-image:url('https://cdn.t.me/photo1.jpg')"></div>
  <div class="tgme_widget_message_text">{first_text}</div>
  <a class="tgme_widget_message_date" href="https://t.me/Linuxor/101">
    <time datetime="2025-12-07T10:00:00+00:00"></time></a>
</div>
<div class="tgme_widget_message_wrap">
  <div class="tgme_widget_message_text">{"x" * 100}</div>
  <a class="tgme_widget_message_date" href="https://t.me/Linuxor/100">
    <time datetime="2025-12-06T09:00:00+00:00"></time></a>
</div>
<div class="tgme_widget_message_wrap"><div>media only, no text</div></div>
"""


def test_telegram_parsing(monkeypatch):
    install_router(
        monkeypatch,
        [
            (
                "t.me/s/Linuxor",
                FakeResponse(
                    text=telegram_html("سلام <b>دنیا</b> — پیام اول با ك و ي")
                ),
            )
        ],
    )
    cat = telegram.fetch_channel("Linuxor")
    assert cat == dict(
        username="Linuxor",
        title="لینوکس",
        url="https://t.me/Linuxor",
        stale=False,
        items=cat["items"],
    )
    assert [i["title"] for i in cat["items"]] == [
        "x" * 85 + "…",
        "سلام دنیا — پیام اول با ک و ی",
        "بدون تاریخ",
    ]
    first = cat["items"][1]
    assert first["image"] == "https://cdn.t.me/photo1.jpg"
    assert first["url"] == "https://t.me/Linuxor/101"
    assert first["published_at"] == "2025-12-07T10:00:00+00:00"
    assert first["summary"] == "سلام دنیا — پیام اول با ک و ی"
    assert first["full_text"] == "سلام دنیا — پیام اول با ک و ی"
    no_date = cat["items"][2]
    assert no_date["url"] == "https://t.me/Linuxor"
    assert no_date["published_at"] is None


def test_telegram_full_text_keeps_breaks_and_flattens_previews(monkeypatch):
    body = """
پاراگراف اول با ك<br/>
خط دوم ادامه همان پاراگراف
<p>پاراگراف دوم</p>
<blockquote>نقل قول پایانی</blockquote>
"""
    install_router(
        monkeypatch,
        [("t.me/s/Linuxor", FakeResponse(text=telegram_html(body)))],
    )
    item = telegram.fetch_channel("Linuxor")["items"][1]
    assert item["full_text"] == (
        "پاراگراف اول با ک\nخط دوم ادامه همان پاراگراف\nپاراگراف دوم\nنقل قول پایانی"
    )
    flat = "پاراگراف اول با ک خط دوم ادامه همان پاراگراف پاراگراف دوم نقل قول پایانی"
    assert item["title"] == flat  # previews stay single-line and untruncated
    assert item["summary"] == flat


def test_telegram_full_text_is_not_truncated(monkeypatch):
    long_text = ("کلمه " * 80).strip()  # 400 chars, beyond both preview limits
    install_router(
        monkeypatch,
        [("t.me/s/Linuxor", FakeResponse(text=telegram_html(long_text)))],
    )
    item = telegram.fetch_channel("Linuxor")["items"][1]
    assert item["full_text"] == long_text
    assert item["title"] == truncate(long_text, config.TELEGRAM_TITLE_MAX_LEN)
    assert item["summary"] == truncate(long_text, config.SUMMARY_MAX_LEN)


def test_telegram_title_falls_back_to_username(monkeypatch):
    install_router(
        monkeypatch,
        [("t.me/s/Linuxor", FakeResponse(text=telegram_html("پیام", header_title="")))],
    )
    cat = telegram.fetch_channel("Linuxor")
    assert cat["title"] == "Linuxor"


def test_telegram_no_messages_raises(monkeypatch):
    install_router(
        monkeypatch,
        [
            (
                "t.me/s/Linuxor",
                FakeResponse(text="<div class='tgme_widget_message_wrap'></div>"),
            )
        ],
    )
    with pytest.raises(ValueError, match="No Telegram messages parsed"):
        telegram.fetch_channel("Linuxor")


# --- fetch_telegram orchestration ---


def chan(username, title, stale=False):
    return {
        "username": username,
        "title": title,
        "url": f"https://t.me/{username}",
        "stale": stale,
        "items": [{"title": f"{title} item"}],
    }


def test_fetch_telegram_builds_channels_in_config_order(monkeypatch):
    monkeypatch.setattr(config, "TELEGRAM_CHANNELS", ["aa", "bb"])
    monkeypatch.setattr(telegram, "fetch_channel", lambda u: chan(u, f"title-{u}"))
    cat = fetch_all.fetch_telegram({})
    assert cat == {
        "lang": "fa",
        "source": "Telegram",
        "stale": False,
        "channels": [chan("aa", "title-aa"), chan("bb", "title-bb")],
    }


def test_fetch_telegram_failed_channel_reuses_previous_entry(monkeypatch):
    monkeypatch.setattr(config, "TELEGRAM_CHANNELS", ["aa", "bb"])
    prev = {
        "telegram": {
            "lang": "fa",
            "source": "Telegram",
            "stale": False,
            "channels": [chan("aa", "قدیمی")],
        }
    }

    def fake_fetch(username):
        if username == "aa":
            raise RuntimeError("down")
        return chan(username, f"title-{username}")

    monkeypatch.setattr(telegram, "fetch_channel", fake_fetch)
    cat = fetch_all.fetch_telegram(prev)
    assert [c["username"] for c in cat["channels"]] == ["aa", "bb"]
    assert cat["channels"][0] == {**chan("aa", "قدیمی"), "stale": True}
    assert cat["channels"][1]["stale"] is False
    assert cat["stale"] is True


def test_fetch_telegram_failed_channel_without_previous_is_left_out(monkeypatch):
    monkeypatch.setattr(config, "TELEGRAM_CHANNELS", ["aa", "bb"])

    def fake_fetch(username):
        if username == "aa":
            raise RuntimeError("down")
        return chan(username, f"title-{username}")

    monkeypatch.setattr(telegram, "fetch_channel", fake_fetch)
    cat = fetch_all.fetch_telegram({})
    assert [c["username"] for c in cat["channels"]] == ["bb"]
    assert cat["stale"] is True


def test_fetch_telegram_all_channels_failing_raises(monkeypatch):
    monkeypatch.setattr(config, "TELEGRAM_CHANNELS", ["aa", "bb"])
    monkeypatch.setattr(telegram, "fetch_channel", boom)
    with pytest.raises(ValueError, match="No Telegram channel"):
        fetch_all.fetch_telegram({})


def test_fetch_telegram_old_format_previous_data_counts_as_no_previous(monkeypatch):
    monkeypatch.setattr(config, "TELEGRAM_CHANNELS", ["aa"])
    prev = {
        "telegram": {
            "lang": "fa",
            "source": "Linuxor",
            "stale": False,
            "items": [{"title": "old"}],
        }
    }
    monkeypatch.setattr(telegram, "fetch_channel", boom)
    with pytest.raises(ValueError, match="No Telegram channel"):
        fetch_all.fetch_telegram(prev)

    monkeypatch.setattr(telegram, "fetch_channel", lambda u: chan(u, "t"))
    cat = fetch_all.fetch_telegram(prev)
    assert cat["stale"] is False
    assert [c["username"] for c in cat["channels"]] == ["aa"]


def test_fetch_telegram_drops_channels_removed_from_config(monkeypatch):
    monkeypatch.setattr(config, "TELEGRAM_CHANNELS", ["aa"])
    prev = {
        "telegram": {
            "lang": "fa",
            "source": "Telegram",
            "stale": False,
            "channels": [chan("old", "قدیمی"), chan("aa", "current")],
        }
    }
    monkeypatch.setattr(telegram, "fetch_channel", boom)
    cat = fetch_all.fetch_telegram(prev)
    assert [c["username"] for c in cat["channels"]] == ["aa"]
    assert cat["channels"][0]["stale"] is True
    assert cat["stale"] is True


# --- Fallback chains ---


def test_ai_tech_chain_digiato_to_zoomit_to_hacker_news(monkeypatch):
    hn = {"lang": "en", "source": "Hacker News", "stale": False, "items": []}
    zoomit = {"lang": "fa", "source": "Zoomit", "stale": False, "items": [1]}
    digiato = {"lang": "fa", "source": "Digiato", "stale": False, "items": [1]}

    monkeypatch.setattr(rss, "fetch_digiato", lambda: digiato)
    assert fetch_all.fetch_ai_tech() is digiato

    monkeypatch.setattr(rss, "fetch_digiato", boom)
    monkeypatch.setattr(rss, "fetch_zoomit", lambda: zoomit)
    assert fetch_all.fetch_ai_tech() is zoomit

    monkeypatch.setattr(rss, "fetch_zoomit", boom)
    monkeypatch.setattr(tech, "fetch_hacker_news", lambda limit: hn)
    assert fetch_all.fetch_ai_tech() is hn

    monkeypatch.setattr(tech, "fetch_hacker_news", boom)
    with pytest.raises(RuntimeError):
        fetch_all.fetch_ai_tech()


def test_discoveries_chain_product_hunt_to_hacker_news(monkeypatch):
    hn = {"lang": "en", "source": "Hacker News", "stale": False, "items": []}

    monkeypatch.setattr(rss, "fetch_product_hunt", boom)
    monkeypatch.setattr(tech, "fetch_hacker_news", lambda limit: hn)
    assert fetch_all.fetch_discoveries() is hn

    monkeypatch.setattr(tech, "fetch_hacker_news", boom)
    with pytest.raises(RuntimeError):
        fetch_all.fetch_discoveries()


def test_on_this_day_chain_wikipedia_to_history_api(monkeypatch):
    hist = {"lang": "en", "source": "History API", "stale": False, "items": []}

    monkeypatch.setattr(culture, "fetch_wikipedia_on_this_day", boom)
    monkeypatch.setattr(culture, "fetch_history_api_on_this_day", lambda now: hist)
    assert fetch_all.fetch_on_this_day("now") is hist

    monkeypatch.setattr(culture, "fetch_history_api_on_this_day", boom)
    with pytest.raises(RuntimeError):
        fetch_all.fetch_on_this_day("now")


# --- safe_run ---


def test_safe_run_success():
    cat = {"lang": "en", "source": "X", "stale": False, "items": [1]}
    assert fetch_all.safe_run("k", lambda: cat, {}) is cat


def test_safe_run_stale_fallback_uses_previous_data():
    prev = {"k": {"lang": "fa", "source": "X", "stale": False, "items": [1]}}
    out = fetch_all.safe_run("k", boom, prev)
    assert out == {"lang": "fa", "source": "X", "stale": True, "items": [1]}


def test_safe_run_unavailable_placeholder():
    assert fetch_all.safe_run("k", boom, {}) == {
        "lang": "en",
        "source": "Unavailable",
        "stale": True,
        "items": [],
    }


def test_safe_run_daily_skip_returns_previous_untouched():
    prev_cat = {"lang": "en", "source": "X", "stale": False, "items": [1]}

    out = fetch_all.safe_run("k", boom, {"k": prev_cat}, daily_only=True, same_day=True)
    assert out is prev_cat


# --- build_featured ---


def test_build_featured_picks_first_items_in_fixed_order():
    categories = {
        "ai_tech": {
            "lang": "fa",
            "source": "Digiato",
            "stale": False,
            "items": [
                {
                    "title": "t1",
                    "url": "u1",
                    "summary": "s1",
                    "image": None,
                    "published_at": None,
                }
            ],
        },
        "open_source": {
            "lang": "en",
            "source": "GitHub",
            "stale": False,
            "items": [
                {
                    "title": "t3",
                    "url": "u3",
                    "summary": "s3",
                    "image": None,
                    "published_at": "c",
                }
            ],
        },
        "discoveries": {"lang": "en", "source": "X", "stale": True, "items": []},
    }
    featured = fetch_all.build_featured(categories)
    assert [f["category"] for f in featured] == ["AI & Tech", "Open Source"]
    assert featured[0]["source"] == "Digiato"
    assert featured[0]["lang"] == "fa"
    assert featured[1]["source"] == "GitHub"


# --- main() writes the full payload offline ---


def canned(items):
    return {"lang": "fa", "source": "S", "stale": False, "items": items}


def test_main_writes_expected_structure_to_tmp(monkeypatch, tmp_path):
    monkeypatch.setattr(fetch_all, "OUTPUT_PATH", tmp_path / "dayfold.json")
    monkeypatch.setattr(fetch_all, "load_previous_data", lambda: {})

    monkeypatch.setattr(fetch_all, "fetch_ai_tech", lambda: canned([{"title": "a"}]))
    monkeypatch.setattr(tech, "fetch_github", lambda: canned([{"title": "b"}]))
    monkeypatch.setattr(tech, "fetch_hugging_face", lambda: canned([{"title": "c"}]))
    monkeypatch.setattr(
        fetch_all, "fetch_discoveries", lambda: canned([{"title": "d"}])
    )

    monkeypatch.setattr(
        fetch_all,
        "fetch_telegram",
        lambda prev: {
            "lang": "fa",
            "source": "Telegram",
            "stale": False,
            "channels": [chan("Linuxor", "t-Linuxor")],
        },
    )

    monkeypatch.setattr(rss, "fetch_isna", lambda: canned([{"title": "f"}]))

    monkeypatch.setattr(
        culture,
        "fetch_hafez",
        lambda: {"lang": "fa", "source": "Ganjoor", "stale": False, "item": {}},
    )
    monkeypatch.setattr(
        culture,
        "fetch_quote",
        lambda: {"lang": "en", "source": "ZenQuotes", "stale": False, "item": {}},
    )

    monkeypatch.setattr(rss, "fetch_long_read", lambda: canned([{"title": "g"}]))
    monkeypatch.setattr(
        knowledge, "fetch_research_radar", lambda: canned([{"title": "h"}])
    )
    monkeypatch.setattr(
        fetch_all, "fetch_on_this_day", lambda now: canned([{"title": "i"}])
    )

    fetch_all.main()

    data = json.loads((tmp_path / "dayfold.json").read_text(encoding="utf-8"))

    assert list(data.keys()) == ["meta", "featured", "categories"]
    assert list(data["meta"].keys()) == ["generated_at", "date_key"]

    assert list(data["categories"].keys()) == [
        "ai_tech",
        "open_source",
        "new_models",
        "discoveries",
        "telegram",
        "iran_news",
        "hafez",
        "quote",
        "long_read",
        "research_radar",
        "on_this_day",
    ]

    assert [f["category"] for f in data["featured"]] == [
        "AI & Tech",
        "Discoveries",
        "Open Source",
    ]

    assert data["categories"]["long_read"]["items"] == [{"title": "g"}]
    assert data["categories"]["research_radar"]["items"] == [{"title": "h"}]
    assert data["categories"]["on_this_day"]["items"] == [{"title": "i"}]


# --- in-app article reader: extraction & full_text plumbing ---


def test_extract_article_text_paragraphs_and_junk():
    raw = (
        "<article><script>evil()</script><style>.x{}</style>"
        "<h2>Intro</h2><p>First  paragraph.</p>"
        "<p>Second<br/>line.</p><aside>Share buttons</aside></article>"
    )
    out = extract_article_text(raw)
    assert out == "Intro\n\nFirst paragraph.\n\nSecond\nline."


def test_extract_article_text_empty_and_truncation():
    assert extract_article_text("") == ""
    assert extract_article_text("<p>only script<script>x()</script></p>") == "only script"
    assert extract_article_text("a" * 50, max_len=10) == "aaaaaaaaaa…"


def test_long_read_items_carry_full_text(monkeypatch):
    install_router(
        monkeypatch,
        [
            (
                "newsletter.pragmaticengineer.com",
                FakeResponse(content=RSS_FULL_FEED.encode()),
            ),
            ("site.example/", FakeResponse(text=OG_HTML)),
        ],
    )
    items = rss.fetch_long_read()["items"]
    full = items[0]["full_text"]
    assert full.startswith("Paragraph one of a long read walks")
    assert "\n\n" in full and "<" not in full and "evil()" not in full
    assert items[0]["summary"].startswith("Short teaser")


def test_long_read_drops_teaser_sized_full_text(monkeypatch):
    install_router(
        monkeypatch,
        [
            (
                "newsletter.pragmaticengineer.com",
                FakeResponse(content=RSS_TEASER_FEED.encode()),
            ),
            ("site.example/", FakeResponse(text=OG_HTML)),
        ],
    )
    items = rss.fetch_long_read()["items"]
    assert "full_text" not in items[0]
    assert items[0]["summary"].startswith("Paywalled teaser")


def test_research_radar_full_text_is_the_abstract(monkeypatch):
    install_router(
        monkeypatch,
        [
            (
                "huggingface.co",
                FakeResponse(
                    json_data=[
                        {
                            "paper": {
                                "id": "1",
                                "title": "Paper One",
                                "summary": "Abstract sentence one. " * 30,
                                "upvotes": 3,
                                "authors": [{"name": "A"}],
                                "publishedAt": "2025-12-08T00:00:00+00:00",
                            }
                        },
                        {
                            "paper": {"id": "2", "title": "Paper Two", "summary": None}
                        },
                    ]
                ),
            )
        ],
    )
    items = knowledge.fetch_research_radar()["items"]
    assert len(items[0]["full_text"]) > config.SUMMARY_MAX_LEN
    assert items[0]["full_text"].startswith("Abstract sentence one.")
    # truncate() appends an ellipsis, so the cap is SUMMARY_MAX_LEN + 1.
    assert len(items[0]["summary"]) <= config.SUMMARY_MAX_LEN + 1
    assert "full_text" not in items[1]

