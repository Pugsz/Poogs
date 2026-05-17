import praw
from ..config import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    SUBREDDITS,
    REDDIT_LIMIT,
    MIN_BODY_CHARS,
)


def fetch():
    if not (REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET):
        return []
    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT,
    )
    items = []
    for sub in SUBREDDITS:
        for post in reddit.subreddit(sub).top(time_filter="day", limit=REDDIT_LIMIT):
            if post.stickied or post.over_18:
                continue
            body = (post.selftext or "").strip()
            if len(body) < MIN_BODY_CHARS and not post.is_self:
                body = post.title  # link posts: just use title as seed
            if len(body) < 40:
                continue
            items.append({
                "source": "reddit",
                "source_id": post.id,
                "source_url": f"https://reddit.com{post.permalink}",
                "original_title": post.title,
                "original_body": body,
            })
    return items
