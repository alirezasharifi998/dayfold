import re

from bs4 import BeautifulSoup

from config import SUMMARY_MAX_LEN


def truncate(text: str, max_len: int) -> str:
    return text[:max_len].rstrip() + ("…" if len(text) > max_len else "")


def clean_html(raw: str, max_len: int = SUMMARY_MAX_LEN) -> str:
    if not raw:
        return ""
    text = BeautifulSoup(raw, "html.parser").get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"The post .*? appeared first on .*?$", "", text).strip()
    text = re.sub(r"\s*Discussion\s*\|\s*Link\s*$", "", text).strip()
    return truncate(text, max_len)
