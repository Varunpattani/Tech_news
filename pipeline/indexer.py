# Indexer — Full Indexing Pipeline
# Connects: Fetch → Clean → Chunk → Embed → Store
# Supports all 6 sources: arxiv, hn, gnews, rss, github, reddit
# Can fetch from all sources or specific ones

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fetchers.arxiv_fetcher import get_arxiv_papers
from fetchers.hn_fetcher import get_hn_ai_posts
from fetchers.gnews_fetcher import get_google_news
from fetchers.rss_fetcher import get_rss_articles
from fetchers.github_fetcher import get_github_trending
from fetchers.reddit_fetcher import get_reddit_posts
from pipeline.chunker import create_chunks_of_docs
from pipeline.embedder import store_chunks


def run_indexing_pipeline(query=None, sources=None):
    """
    Run the full indexing pipeline.

    If query is given, it fetches content related to that query.
    If no query, it fetches the latest trending content.

    sources: list of which sources to use
             options: "arxiv", "hn", "gnews", "rss", "github", "reddit"
             default: all sources
    """

    # default = use all sources
    if sources is None:
        sources = ["arxiv", "hn", "gnews", "rss", "github", "reddit"]

    print("=" * 40)
    print(f"Starting pipeline | query: {query or 'trending'}")
    print(f"Sources: {', '.join(sources)}")
    print("=" * 40)

    all_docs = []

    # --- ArXiv papers ---
    if "arxiv" in sources:
        print("\n📄 Fetching ArXiv papers...")
        try:
            papers = get_arxiv_papers(query=query, max_results=50)
            all_docs.extend(papers)
            print(f"  ✅ {len(papers)} papers fetched")
        except Exception as e:
            print(f"  ⚠️ ArXiv failed: {e}")

    # --- HackerNews ---
    if "hn" in sources:
        print("\n🔥 Fetching HackerNews posts...")
        try:
            hn_posts = get_hn_ai_posts(max_posts=50)
            all_docs.extend(hn_posts)
            print(f"  ✅ {len(hn_posts)} HN posts fetched")
        except Exception as e:
            print(f"  ⚠️ HackerNews failed: {e}")

    # --- Google News ---
    if "gnews" in sources:
        print("\n📰 Fetching Google News...")
        try:
            gnews = get_google_news(query=query, max_results=20)
            all_docs.extend(gnews)
            print(f"  ✅ {len(gnews)} Google News articles fetched")
        except Exception as e:
            print(f"  ⚠️ Google News failed: {e}")

    # --- RSS feeds ---
    if "rss" in sources:
        print("\n🌐 Fetching RSS feeds...")
        try:
            rss = get_rss_articles(max_per_feed=15)
            all_docs.extend(rss)
            print(f"  ✅ {len(rss)} RSS articles fetched")
        except Exception as e:
            print(f"  ⚠️ RSS failed: {e}")

    # --- GitHub Trending ---
    if "github" in sources:
        print("\n🐙 Fetching GitHub Trending...")
        try:
            repos = get_github_trending(max_results=25)
            all_docs.extend(repos)
            print(f"  ✅ {len(repos)} GitHub repos fetched")
        except Exception as e:
            print(f"  ⚠️ GitHub failed: {e}")

    # --- Reddit ---
    if "reddit" in sources:
        print("\n💬 Fetching Reddit posts...")
        try:
            reddit = get_reddit_posts(max_per_sub=10)
            all_docs.extend(reddit)
            print(f"  ✅ {len(reddit)} Reddit posts fetched")
        except Exception as e:
            print(f"  ⚠️ Reddit failed: {e}")

    print(f"\n📊 Total fetched: {len(all_docs)} documents")

    # chunk the documents and store in vector DB
    if all_docs:
        chunks = create_chunks_of_docs(all_docs)
        store_chunks(chunks)
    else:
        print("⚠️ No documents fetched — nothing to index")

    print("=" * 40)
    print("Pipeline complete!")
    print("=" * 40)

    return len(all_docs)


# --- run it ---
if __name__ == "__main__":
    run_indexing_pipeline()