import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
from pipeline.indexer import run_indexing_pipeline

scheduler = BlockingScheduler()

def run_arxiv_job():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] ArXiv job...")
    run_indexing_pipeline(sources=["arxiv"])

def run_hn_job():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] HackerNews job...")
    run_indexing_pipeline(sources=["hn"])

if __name__ == "__main__":
    print("=" * 50)
    print("Scheduler starting...")
    print("ArXiv     → every 24 hours (latest CS/AI papers)")
    print("HackerNews → every 2 hours (trending tech posts)")
    print("=" * 50)

    scheduler.add_job(
        run_arxiv_job,
        trigger=IntervalTrigger(hours=24),
        id="arxiv_job"
    )

    scheduler.add_job(
        run_hn_job,
        trigger=IntervalTrigger(hours=2),
        id="hn_job"
    )

    # run on startup
    run_indexing_pipeline()

    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\nScheduler stopped.")
        scheduler.shutdown()