import re

from bs4 import BeautifulSoup, Tag

from config import READER_MAX_LEN, SUMMARY_MAX_LEN


def truncate(text: str, max_len: int) -> str:
    return text[:max_len].rstrip() + ("…" if len(text) > max_len else "")


# Tags whose boundaries count as line breaks in a Telegram message body.
_BLOCK_TAGS = ("p", "div", "blockquote", "pre", "ul", "ol", "li", "h1", "h2", "h3")


def message_text(el: Tag) -> str:
    """Plain text of an element with <br> and block boundaries kept as newlines.

    Mutates the parsed subtree (br tags are replaced), so callers must read any
    flattened preview text from it first.
    """
    for br in el.find_all("br"):
        br.replace_with("\n")
    for block in el.find_all(_BLOCK_TAGS):
        block.insert_before("\n")
        block.insert_after("\n")
    lines = (re.sub(r"\s+", " ", line).strip() for line in el.get_text().split("\n"))
    return "\n".join(line for line in lines if line)


def normalize_persian(text: str) -> str:
    # Arabic Yeh/Kaf render like Persian ones but break shaping and search.
    return text.replace("ي", "ی").replace("ك", "ک")


def dedupe_by_url(items: list[dict]) -> list[dict]:
    seen = set()
    out = []
    for it in items:
        url = it.get("url", "")
        if url and url in seen:
            continue
        if url:
            seen.add(url)
        out.append(it)
    return out


def clean_html(raw: str, max_len: int = SUMMARY_MAX_LEN) -> str:
    if not raw:
        return ""
    text = BeautifulSoup(raw, "html.parser").get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"The post .*? appeared first on .*?$", "", text).strip()
    text = re.sub(r"\s*Discussion\s*\|\s*Link\s*$", "", text).strip()
    return truncate(text, max_len)


# Blocks that become paragraph boundaries in extracted reader text; junk that
# must never survive into stored article content.
_ARTICLE_BLOCK_TAGS = (
    "p",
    "div",
    "section",
    "article",
    "blockquote",
    "pre",
    "ul",
    "ol",
    "li",
    "table",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
)
_ARTICLE_JUNK_TAGS = (
    "script",
    "style",
    "nav",
    "header",
    "footer",
    "aside",
    "form",
    "iframe",
)


def extract_article_text(raw: str, max_len: int = READER_MAX_LEN) -> str:
    """Safe plain-text paragraphs from feed/article HTML for the in-app reader.

    HTML, scripts and styles are stripped at collection time; the stored form is
    plain text with blank-line paragraph breaks (same shape as Telegram
    full_text), so the frontend never renders untrusted markup.
    """
    if not raw:
        return ""
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup.find_all(_ARTICLE_JUNK_TAGS):
        tag.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    for block in soup.find_all(_ARTICLE_BLOCK_TAGS):
        block.insert_before("\n\n")
        block.insert_after("\n\n")
    out = []
    for line in soup.get_text().split("\n"):
        line = re.sub(r"\s+", " ", line).strip()
        line = re.sub(r"The post .*? appeared first on .*?$", "", line).strip()
        if line:
            out.append(line)
        elif out and out[-1] != "":
            out.append("")
    return truncate("\n".join(out).strip(), max_len)
