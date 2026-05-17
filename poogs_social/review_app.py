from datetime import datetime
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from . import db

app = FastAPI(title="Poogs Social Review")


PAGE = """
<!doctype html><meta charset=utf-8>
<title>Poogs Social - Review</title>
<style>
 body{{font-family:system-ui,sans-serif;max-width:980px;margin:2rem auto;padding:0 1rem;color:#222}}
 .post{{border:1px solid #ddd;border-radius:8px;padding:1rem;margin-bottom:1rem;background:#fafafa}}
 .meta{{color:#666;font-size:.85rem;margin-bottom:.5rem}}
 textarea{{width:100%;min-height:180px;font:14px/1.4 ui-monospace,monospace;padding:.5rem}}
 .row{{display:flex;gap:.5rem;align-items:center;flex-wrap:wrap}}
 button{{padding:.4rem .8rem;cursor:pointer}}
 .approve{{background:#16a34a;color:#fff;border:0;border-radius:4px}}
 .reject{{background:#dc2626;color:#fff;border:0;border-radius:4px}}
 .tabs a{{margin-right:1rem;text-decoration:none;color:#0366d6}}
 .tabs a.active{{font-weight:bold;color:#000}}
 details>summary{{cursor:pointer;color:#666}}
 input[type=datetime-local]{{padding:.3rem}}
</style>
<h1>Poogs Social — Review Queue</h1>
<div class=tabs>
 {tabs}
</div>
<p>{count} post(s)</p>
{posts}
"""

CARD = """
<div class=post>
  <div class=meta>#{id} · {source} · <a href="{url}" target=_blank>source</a> · status: <b>{status}</b> · created {created}</div>
  <details><summary>Original: {title}</summary><pre style="white-space:pre-wrap">{original}</pre></details>
  <form method=post action="/posts/{id}/update">
    <textarea name=rewritten_body>{rewritten}</textarea>
    <div class=row style="margin-top:.5rem">
      <label>Schedule (UTC, optional): <input type=datetime-local name=scheduled_at value="{scheduled}"></label>
      <button type=submit>Save</button>
      <button type=submit name=action value=approve class=approve>Approve</button>
      <button type=submit name=action value=reject class=reject>Reject</button>
    </div>
  </form>
</div>
"""


def _tabs(active: str) -> str:
    out = []
    for s in ["draft", "approved", "published", "rejected", "failed", "all"]:
        cls = "active" if s == active else ""
        out.append(f'<a class="{cls}" href="/?status={s}">{s}</a>')
    return " ".join(out)


@app.get("/", response_class=HTMLResponse)
def index(status: str = "draft"):
    db.init_db()
    rows = db.list_posts(None if status == "all" else status, limit=200)
    cards = "".join(
        CARD.format(
            id=r["id"],
            source=r["source"],
            url=r["source_url"],
            status=r["status"],
            created=r["created_at"],
            title=(r["original_title"] or "")[:200],
            original=(r["original_body"] or "")[:4000],
            rewritten=r["rewritten_body"] or "",
            scheduled=(r["scheduled_at"] or "")[:16],
        )
        for r in rows
    )
    return PAGE.format(tabs=_tabs(status), count=len(rows), posts=cards or "<p>Nothing here.</p>")


@app.post("/posts/{post_id}/update")
def update(post_id: int, rewritten_body: str = Form(""), scheduled_at: str = Form(""), action: str = Form("save")):
    post = db.get_post(post_id)
    if not post:
        raise HTTPException(404)
    fields = {"rewritten_body": rewritten_body}
    if scheduled_at:
        try:
            fields["scheduled_at"] = datetime.fromisoformat(scheduled_at).isoformat()
        except ValueError:
            pass
    else:
        fields["scheduled_at"] = None
    if action == "approve":
        fields["status"] = "approved"
    elif action == "reject":
        fields["status"] = "rejected"
    db.update_post(post_id, **fields)
    return RedirectResponse(f"/?status={post['status']}", status_code=303)
