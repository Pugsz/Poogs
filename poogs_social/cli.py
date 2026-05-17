import argparse
import logging
import uvicorn
from . import db, pipeline, scheduler


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    p = argparse.ArgumentParser(prog="poogs-social")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create the database")
    sub.add_parser("ingest", help="scrape sources, dedupe, rewrite via Claude")
    sub.add_parser("publish", help="publish all due approved posts once")
    sub.add_parser("scheduler", help="run the long-running scheduler (ingest + publish)")
    rev = sub.add_parser("review", help="run the review web UI")
    rev.add_argument("--host", default="127.0.0.1")
    rev.add_argument("--port", type=int, default=8000)
    args = p.parse_args()

    if args.cmd == "init":
        db.init_db()
        print("db ready")
    elif args.cmd == "ingest":
        n = pipeline.ingest_and_rewrite()
        print(f"created {n} drafts")
    elif args.cmd == "publish":
        scheduler.publish_due()
    elif args.cmd == "scheduler":
        scheduler.run()
    elif args.cmd == "review":
        uvicorn.run("poogs_social.review_app:app", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
