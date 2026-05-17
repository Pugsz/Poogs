# poogs_social

Curated content pipeline: scrape legal sources → rewrite with Claude into a
professional LinkedIn voice → human review → scheduled publish via LinkedIn's
official UGC API.

## Why no LinkedIn / X scraping?
LinkedIn's ToS prohibits scraping; X actively blocks unauthenticated access.
This pipeline sources from **Reddit (official API)** and **RSS feeds** — the
two legal-and-reliable options — then publishes via the **LinkedIn UGC API**.

## Components
- `sources/reddit_source.py` — PRAW client, top posts per subreddit
- `sources/rss_source.py` — any RSS/Atom feed (Substack, Medium tags, HN, blogs)
- `rewriter.py` — Claude rewrites into LinkedIn tone (hook, takeaway, source, question, hashtags)
- `db.py` — SQLite history; dedupe by `sha256(source_url + body[:1000])` within `DEDUPE_DAYS`
- `review_app.py` — FastAPI UI: edit draft, schedule, Approve / Reject
- `publisher/linkedin.py` — POSTs to `https://api.linkedin.com/v2/ugcPosts`
- `scheduler.py` — APScheduler: ingest every 6h, publish queue every 5min
- `cli.py` — `init | ingest | review | publish | scheduler`

## Setup
```bash
pip install -r poogs_social/requirements.txt
cp poogs_social/.env.example .env   # fill in credentials
python -m poogs_social.cli init
```

## Usage
```bash
# 1. Pull + rewrite (one-shot)
python -m poogs_social.cli ingest

# 2. Review drafts in browser, approve the good ones
python -m poogs_social.cli review        # http://127.0.0.1:8000

# 3. Either publish on demand...
python -m poogs_social.cli publish

# ...or run the long-running scheduler that does both
python -m poogs_social.cli scheduler
```

Nothing publishes without a human clicking **Approve** in the review UI.
The publisher only picks up rows where `status='approved'` and
`scheduled_at <= now` (or `scheduled_at IS NULL` = post on next tick).

## LinkedIn auth (one-time)
1. Create an app at https://www.linkedin.com/developers/apps
2. Add product **"Share on LinkedIn"** (personal) or **"Marketing Developer Platform"** (company pages)
3. OAuth 2.0 → request `w_member_social` (and `w_organization_social` for pages)
4. Exchange the auth code for an access token, paste into `.env`
5. Set `LINKEDIN_AUTHOR_URN`:
   - personal: `urn:li:person:<id>` from `GET /v2/userinfo` `sub`
   - company: `urn:li:organization:<id>` from your admin pages

Tokens expire (~60 days for member, ~60 days for org). Refresh via OAuth.
