# Scheduler — Automatic Data Fetching
# Runs fetch jobs on a schedule to keep the database fresh
# Uses APScheduler for reliable scheduling
#
# Schedule:
#   ArXiv       → every 24 hours (academic papers)
#   HackerNews  → every 2 hours  (developer trending)
#   Google News → every 6 hours  (real-world news)
#   RSS feeds   → every 6 hours  (TechCrunch, Verge, etc.)
#   GitHub      → every 12 hours (trending repos)
#   Reddit      → every 4 hours  (community discussions)

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
from pipeline.indexer import run_indexing_pipeline

scheduler = BlockingScheduler()


# --- individual jobs ---

def run_arxiv_job():
    """Fetch latest AI/ML papers from ArXiv."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 📄 ArXiv job running...")
    run_indexing_pipeline(sources=["arxiv"])

def run_hn_job():
    """Fetch trending posts from HackerNews."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🔥 HackerNews job running...")
    run_indexing_pipeline(sources=["hn"])

def run_gnews_job():
    """Fetch top tech news from Google News."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 📰 Google News job running...")
    run_indexing_pipeline(sources=["gnews"])

def run_rss_job():
    """Fetch articles from RSS feeds."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🌐 RSS job running...")
    run_indexing_pipeline(sources=["rss"])

def run_github_job():
    """Fetch trending repos from GitHub."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🐙 GitHub job running...")
    run_indexing_pipeline(sources=["github"])

def run_reddit_job():
    """Fetch posts from Reddit."""
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 💬 Reddit job running...")
    run_indexing_pipeline(sources=["reddit"])


# --- start the scheduler ---

if __name__ == "__main__":
    print("=" * 50)
    print("Scheduler starting...")
    print("📄 ArXiv      → every 24 hours")
    print("🔥 HackerNews → every 2 hours")
    print("📰 Google News → every 6 hours")
    print("🌐 RSS Feeds  → every 6 hours")
    print("🐙 GitHub     → every 12 hours")
    print("💬 Reddit     → every 4 hours")
    print("=" * 50)

    # schedule each job
    scheduler.add_job(run_arxiv_job, trigger=IntervalTrigger(hours=24), id="arxiv_job")
    scheduler.add_job(run_hn_job, trigger=IntervalTrigger(hours=2), id="hn_job")
    scheduler.add_job(run_gnews_job, trigger=IntervalTrigger(hours=6), id="gnews_job")
    scheduler.add_job(run_rss_job, trigger=IntervalTrigger(hours=6), id="rss_job")
    scheduler.add_job(run_github_job, trigger=IntervalTrigger(hours=12), id="github_job")
    scheduler.add_job(run_reddit_job, trigger=IntervalTrigger(hours=4), id="reddit_job")

    # run a full fetch right when we start
    print("\nRunning initial full fetch...")
    run_indexing_pipeline()

    # start the scheduler (runs forever until stopped)
    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\nScheduler stopped.")
        scheduler.shutdown()