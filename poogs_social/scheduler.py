import logging
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from . import db
from .publisher import linkedin
from .pipeline import ingest_and_rewrite

log = logging.getLogger(__name__)


def publish_due():
    db.init_db()
    now = datetime.utcnow().isoformat()
    due = db.claim_due_approved(now)
    for post in due:
        try:
            urn = linkedin.publish(post["rewritten_body"])
            db.update_post(
                post["id"],
                status="published",
                published_at=datetime.utcnow().isoformat(),
                linkedin_post_id=urn,
                error=None,
            )
            log.info("published post %s -> %s", post["id"], urn)
        except Exception as e:
            db.update_post(post["id"], status="failed", error=str(e))
            log.error("publish failed for %s: %s", post["id"], e)


def run():
    logging.basicConfig(level=logging.INFO)
    sched = BlockingScheduler(timezone="UTC")
    # Pull + rewrite every 6 hours
    sched.add_job(ingest_and_rewrite, "interval", hours=6, next_run_time=datetime.utcnow())
    # Check publish queue every 5 minutes
    sched.add_job(publish_due, "interval", minutes=5)
    log.info("scheduler started")
    sched.start()


if __name__ == "__main__":
    run()
