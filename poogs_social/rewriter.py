from anthropic import Anthropic
from .config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL

SYSTEM_PROMPT = """You rewrite source material into a LinkedIn post in a professional, conversational tone.

Rules:
- 120-220 words.
- Open with a 1-line hook (no clickbait, no emojis-as-bullets).
- Short paragraphs (1-3 sentences each), blank lines between them.
- Plain language. No corporate jargon. No "In today's fast-paced world".
- Include 1 concrete takeaway or insight the reader can use.
- End with a single open question to invite discussion.
- Append the original source URL on its own line, prefixed "Source: ".
- 2-4 relevant hashtags on the final line. No more.
- Never fabricate facts beyond the source. If the source is thin, summarize honestly.
Return ONLY the post text, no preamble."""


def rewrite(title: str, body: str, source_url: str) -> str:
    if not ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    user = f"TITLE: {title}\n\nBODY:\n{body}\n\nSOURCE_URL: {source_url}"
    msg = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()
