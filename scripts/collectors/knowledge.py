import config
import http_client
from text_utils import clean_html


def fetch_research_radar() -> dict:
    response = http_client.get(
        config.HUGGING_FACE_DAILY_PAPERS_URL,
        params={
            "p": 0,
            "limit": config.LIMITS["research_radar"],
            "sort": "trending",
        },
    )
    response.raise_for_status()

    records = response.json()

    if not isinstance(records, list):
        raise TypeError("Invalid Hugging Face Daily Papers response")

    items = []
    seen = set()

    for record in records:
        if not isinstance(record, dict):
            continue

        paper = record.get("paper", record)

        if not isinstance(paper, dict):
            continue

        paper_id = paper.get("id")
        title = paper.get("title", "").strip()

        if not paper_id or not title or paper_id in seen:
            continue

        seen.add(paper_id)

        summary = paper.get("summary") or paper.get("aiSummary") or ""

        if not isinstance(summary, str):
            summary = ""

        authors = paper.get("authors") or []
        author_names = [
            author.get("name", "")
            for author in authors
            if isinstance(author, dict) and author.get("name")
        ]

        item = {
            "title": title,
            "url": f"https://huggingface.co/papers/{paper_id}",
            "summary": clean_html(
                summary,
                max_len=config.SUMMARY_MAX_LEN,
            ),
            "image": paper.get("thumbnailUrl"),
            "published_at": (paper.get("publishedAt") or record.get("publishedAt")),
            "authors": author_names,
            "upvotes": paper.get("upvotes", 0),
        }
        # The API's summary IS the paper abstract: kept uncapped for the reader
        # (which labels it as an abstract, never as the full paper).
        full = clean_html(summary, max_len=config.READER_MAX_LEN)
        if full:
            item["full_text"] = full
        items.append(item)

    if not items:
        raise ValueError("No research papers received")

    return {
        "lang": "en",
        "source": "Hugging Face Daily Papers",
        "stale": False,
        "items": items,
    }
