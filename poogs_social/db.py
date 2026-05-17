import sqlite3
import hashlib
from contextlib import contextmanager
from datetime import datetime, timedelta
from .config import DB_PATH, DEDUPE_DAYS

SCHEMA = """
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    source_url TEXT NOT NULL,
    content_hash TEXT NOT NULL UNIQUE,
    original_title TEXT,
    original_body TEXT,
    rewritten_body TEXT,
    status TEXT NOT NULL DEFAULT 'draft', -- draft|approved|rejected|published|failed
    scheduled_at TIMESTAMP,
    published_at TIMESTAMP,
    linkedin_post_id TEXT,
    error TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_posts_status ON posts(status);
CREATE INDEX IF NOT EXISTS idx_posts_hash ON posts(content_hash);
"""


def hash_content(source_url: str, body: str) -> str:
    return hashlib.sha256(f"{source_url}\n{body[:1000]}".encode("utf-8")).hexdigest()


@contextmanager
def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init_db():
    with conn() as c:
        c.executescript(SCHEMA)


def is_duplicate(content_hash: str) -> bool:
    cutoff = (datetime.utcnow() - timedelta(days=DEDUPE_DAYS)).isoformat()
    with conn() as c:
        row = c.execute(
            "SELECT 1 FROM posts WHERE content_hash = ? AND created_at >= ?",
            (content_hash, cutoff),
        ).fetchone()
        return row is not None


def insert_draft(item: dict) -> int | None:
    h = hash_content(item["source_url"], item.get("original_body") or item.get("original_title", ""))
    if is_duplicate(h):
        return None
    with conn() as c:
        try:
            cur = c.execute(
                """INSERT INTO posts
                (source, source_id, source_url, content_hash, original_title, original_body, rewritten_body, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'draft')""",
                (
                    item["source"],
                    item["source_id"],
                    item["source_url"],
                    h,
                    item.get("original_title"),
                    item.get("original_body"),
                    item.get("rewritten_body"),
                ),
            )
            return cur.lastrowid
        except sqlite3.IntegrityError:
            return None


def list_posts(status: str | None = None, limit: int = 100):
    with conn() as c:
        if status:
            rows = c.execute(
                "SELECT * FROM posts WHERE status = ? ORDER BY created_at DESC LIMIT ?",
                (status, limit),
            ).fetchall()
        else:
            rows = c.execute(
                "SELECT * FROM posts ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]


def get_post(post_id: int):
    with conn() as c:
        row = c.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
        return dict(row) if row else None


def update_post(post_id: int, **fields):
    if not fields:
        return
    fields["updated_at"] = datetime.utcnow().isoformat()
    cols = ", ".join(f"{k} = ?" for k in fields)
    with conn() as c:
        c.execute(f"UPDATE posts SET {cols} WHERE id = ?", (*fields.values(), post_id))


def claim_due_approved(now_iso: str):
    """Return approved posts whose scheduled_at <= now (or NULL = post immediately)."""
    with conn() as c:
        rows = c.execute(
            """SELECT * FROM posts
               WHERE status = 'approved'
                 AND (scheduled_at IS NULL OR scheduled_at <= ?)
               ORDER BY scheduled_at ASC""",
            (now_iso,),
        ).fetchall()
        return [dict(r) for r in rows]
