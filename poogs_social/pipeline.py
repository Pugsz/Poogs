import logging
from . import db
from .sources import reddit_source, rss_source
from . import rewriter

log = logging.getLogger(__name__)


def ingest_and_rewrite():
    """Pull from all sources, dedupe, rewrite via Claude, store as drafts."""
    db.init_db()
    items = []
    try:
        items += reddit_source.fetch()
    except Exception as e:
        log.warning("reddit fetch failed: %s", e)
    try:
        items += rss_source.fetch()
    except Exception as e:
        log.warning("rss fetch failed: %s", e)

    created = 0
    for item in items:
        h = db.hash_content(item["source_url"], item.get("original_body", ""))
        if db.is_duplicate(h):
            continue
        try:
            item["rewritten_body"] = rewriter.rewrite(
                item.get("original_title", ""),
                item.get("original_body", ""),
                item["source_url"],
            )
        except Exception as e:
            log.error("rewrite failed for %s: %s", item["source_url"], e)
            continue
        if db.insert_draft(item):
            created += 1
    log.info("ingested %d new drafts (from %d candidates)", created, len(items))
    return created
