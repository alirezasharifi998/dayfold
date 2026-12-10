import re

from bs4 import BeautifulSoup, Tag

from config import SUMMARY_MAX_LEN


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
