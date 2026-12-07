import re

from bs4 import BeautifulSoup

from config import SUMMARY_MAX_LEN


def truncate(text: str, max_len: int) -> str:
    return text[:max_len].rstrip() + ("…" if len(text) > max_len else "")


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
