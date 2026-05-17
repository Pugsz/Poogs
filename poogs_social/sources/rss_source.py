import feedparser
from ..config import RSS_FEEDS, MIN_BODY_CHARS


def _strip_html(s: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", s or "").strip()


def fetch():
    items = []
    for url in RSS_FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries[:20]:
            body = _strip_html(
                getattr(entry, "summary", "") or getattr(entry, "description", "")
            )
            if len(body) < MIN_BODY_CHARS:
                continue
            items.append({
                "source": "rss",
                "source_id": getattr(entry, "id", entry.link),
                "source_url": entry.link,
                "original_title": getattr(entry, "title", ""),
                "original_body": body,
            })
    return items
