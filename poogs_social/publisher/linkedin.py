import requests
from ..config import LINKEDIN_ACCESS_TOKEN, LINKEDIN_AUTHOR_URN

UGC_ENDPOINT = "https://api.linkedin.com/v2/ugcPosts"


def publish(text: str) -> str:
    """Publish a text post via LinkedIn UGC API. Returns the post URN."""
    if not (LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN):
        raise RuntimeError("LINKEDIN_ACCESS_TOKEN or LINKEDIN_AUTHOR_URN not set")

    headers = {
        "Authorization": f"Bearer {LINKEDIN_ACCESS_TOKEN}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
    }
    payload = {
        "author": LINKEDIN_AUTHOR_URN,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
    }
    r = requests.post(UGC_ENDPOINT, headers=headers, json=payload, timeout=30)
    r.raise_for_status()
    return r.headers.get("x-restli-id") or r.json().get("id", "")
