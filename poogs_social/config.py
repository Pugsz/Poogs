import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "poogs_social.db"

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")

REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "poogs-social/0.1")
SUBREDDITS = [s.strip() for s in os.getenv("SUBREDDITS", "marketing,SaaS,Entrepreneur").split(",") if s.strip()]
REDDIT_LIMIT = int(os.getenv("REDDIT_LIMIT", "10"))

RSS_FEEDS = [u.strip() for u in os.getenv("RSS_FEEDS", "").split(",") if u.strip()]

LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
LINKEDIN_AUTHOR_URN = os.getenv("LINKEDIN_AUTHOR_URN", "")  # urn:li:person:xxx or urn:li:organization:xxx

DEDUPE_DAYS = int(os.getenv("DEDUPE_DAYS", "30"))
MIN_BODY_CHARS = int(os.getenv("MIN_BODY_CHARS", "200"))
