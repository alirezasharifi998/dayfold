from bs4 import BeautifulSoup
from collectors.telegram import _forwarded_source
from collectors.telegram_ads import filter_cached_items, is_advertisement


def test_extracts_forwarded_source_from_telegram_html():
    markup = (
        '<div class="tgme_widget_message_forwarded_from">'
        '<span class="tgme_widget_message_forwarded_from_name">DevTwitter Ads</span>'
        "</div>"
    )
    message = BeautifulSoup(markup, "html.parser")
    assert _forwarded_source(message) == "DevTwitter Ads"


def test_blocks_forwarded_from_ads_source():
    assert is_advertisement(
        "A normal-looking technical post with a project link",
        forwarded_source="DevTwitter Ads",
    )


def test_blocks_price_discount_and_purchase_copy():
    text = (
        "اکانت آماده ChatGPT Plus با قیمت ویژه ۲٬۳۰۰٬۰۰۰ تومان؛ "
        "برای خرید و دریافت فوری پیام دهید"
    )
    assert is_advertisement(text)


def test_blocks_account_offer_with_a_listed_price():
    text = "اشتراک ChatGPT Plus؛ اکانت آماده و اختصاصی، فقط ۲٬۳۹۹٬۰۰۰ تومان"
    assert is_advertisement(text)


def test_blocks_account_purchase_with_link_even_without_price():
    text = "آموزش خرید Claude Pro با ویزاکارت شخصی؛ راهنما در dunijet.ir"
    assert is_advertisement(text)


def test_blocks_forwarded_channel_promotion():
    text = (
        "بزرگترین کانال آموزش برنامه‌نویسی جاوا؛ "
        "جهت عضویت روی لینک زیر کلیک کنید t.me/example"
    )
    assert is_advertisement(text, forwarded_source="JavaPro")


def test_blocks_discounted_course_ad():
    text = "۷۰٪ تخفیف دوره‌های تخصصی؛ خرید اقساطی و ثبت‌نام از طریق cafeamuzesh.com"
    assert is_advertisement(text)


def test_blocks_linked_webinar_registration():
    text = "وبینار تخصصی و رایگان؛ برای ثبت‌نام از اینجا اقدام کنید: https://example.ir"
    assert is_advertisement(text)


def test_keeps_open_source_project_with_link():
    text = "این پروژه متن‌باز است؛ سورس‌کد: https://github.com/example/project"
    assert not is_advertisement(text)


def test_keeps_free_course_announcement_without_registration_pitch():
    text = (
        "دوره رایگان جدید Grok University شامل مقاله و ویدئوهای آموزشی است: "
        "learn.example.com"
    )
    assert not is_advertisement(text)


def test_keeps_ordinary_use_of_purchase_word():
    text = "این مقاله روش خرید امن سخت‌افزار و بررسی مشخصات آن را توضیح می‌دهد."
    assert not is_advertisement(text)


def test_filters_cached_forwarded_ad_using_saved_source():
    items = [
        {
            "title": "A product recommendation",
            "summary": "Try this tool",
            "forwarded_from": "DevTwitter Ads",
        },
        {
            "title": "Open-source project",
            "summary": "Source code on GitHub",
            "forwarded_from": "Linuxor",
        },
    ]
    assert filter_cached_items(items) == [items[1]]


def test_filters_cached_ad_but_keeps_technical_post():
    items = [
        {"title": "اکانت آماده با تخفیف ویژه", "summary": "برای خرید پیام دهید"},
        {"title": "پروژه متن‌باز جدید", "summary": "سورس‌کد در GitHub منتشر شد"},
    ]
    assert filter_cached_items(items) == [items[1]]


def _telegram_message(post_id, text, source=None, text_link=None):
    forwarded = ""
    if source:
        forwarded = (
            '<div class="tgme_widget_message_forwarded_from">'
            f'<span class="tgme_widget_message_forwarded_from_name">{source}</span>'
            "</div>"
        )
    link = f'<a href="{text_link}">لینک</a>' if text_link else ""
    return f"""
    <div class="tgme_widget_message_wrap">
      <div class="tgme_widget_message">
        {forwarded}
        <div class="tgme_widget_message_text">{text} {link}</div>
        <a class="tgme_widget_message_date" href="https://t.me/demo/{post_id}">
          <time datetime="2026-12-08T12:00:00+00:00"></time>
        </a>
      </div>
    </div>
    """


class _FakeResponse:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        return None


def test_fetch_channel_filters_before_applying_item_limit(monkeypatch):
    from collectors import telegram

    html = (
        '<div class="tgme_channel_info_header_title">Demo</div>'
        + _telegram_message(1, "پروژه متن‌باز جدید با سورس‌کد GitHub")
        + _telegram_message(2, "یک پیام تبلیغاتی", source="DevTwitter Ads")
        + _telegram_message(
            3,
            "بزرگترین کانال آموزش جاوا؛ جهت عضویت روی لینک زیر کلیک کنید",
            source="JavaPro",
            text_link="https://t.me/example",
        )
        + _telegram_message(
            4,
            "اکانت آماده؛ قیمت ویژه ۲٬۳۰۰٬۰۰۰ تومان برای خرید",
            text_link="https://example.com",
        )
        + _telegram_message(5, "خبر فنی جدید درباره Linux")
    )
    monkeypatch.setattr(
        telegram.http_client, "get", lambda *_args, **_kwargs: _FakeResponse(html)
    )
    monkeypatch.setitem(telegram.config.LIMITS, "telegram", 2)

    result = telegram.fetch_channel("demo")

    assert [item["url"] for item in result["items"]] == [
        "https://t.me/demo/5",
        "https://t.me/demo/1",
    ]


def test_fetch_channel_allows_empty_result_when_all_posts_are_ads(monkeypatch):
    from collectors import telegram

    html = '<div class="tgme_channel_info_header_title">Demo</div>' + _telegram_message(
        1, "یک پیام تبلیغاتی", source="DevTwitter Ads"
    )
    monkeypatch.setattr(
        telegram.http_client, "get", lambda *_args, **_kwargs: _FakeResponse(html)
    )

    result = telegram.fetch_channel("demo")

    assert result["items"] == []
    assert result["stale"] is False
