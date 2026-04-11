# Combined Fetcher
# Combines ALL 6 data sources into one function
# Sources: ArXiv, HackerNews, Google News, RSS, GitHub Trending, Reddit
# Each source is independent — if one fails, others still work

from fetchers.arxiv_fetcher import get_arxiv_papers
from fetchers.hn_fetcher import get_hn_ai_posts
from fetchers.gnews_fetcher import get_google_news
from fetchers.rss_fetcher import get_rss_articles
from fetchers.github_fetcher import get_github_trending
from fetchers.reddit_fetcher import get_reddit_posts


def get_all(max_arxiv=50, max_hn=50, max_gnews=20, max_rss_per_feed=15,
            max_github=25, max_reddit_per_sub=10):
    """
    Fetch from ALL 6 sources and combine into one list.

    This is the main function called by the scheduler.
    Each source is independent — if one fails, others still work.

    Returns a list of dicts (same format across all sources)
    """

    all_docs = []

    # --- Source 1: ArXiv (academic papers) ---
    print("📄 Fetching ArXiv papers...")
    try:
        papers = get_arxiv_papers(max_results=max_arxiv)
        all_docs.extend(papers)
        print(f"  ✅ {len(papers)} ArXiv papers")
    except Exception as e:
        print(f"  ⚠️ ArXiv failed: {e}")

    # --- Source 2: HackerNews (developer/tech posts) ---
    print("🔥 Fetching HackerNews posts...")
    try:
        hn_posts = get_hn_ai_posts(max_posts=max_hn)
        all_docs.extend(hn_posts)
        print(f"  ✅ {len(hn_posts)} HN posts")
    except Exception as e:
        print(f"  ⚠️ HackerNews failed: {e}")

    # --- Source 3: Google News (real-world news) ---
    print("📰 Fetching Google News...")
    try:
        gnews = get_google_news(max_results=max_gnews)
        all_docs.extend(gnews)
        print(f"  ✅ {len(gnews)} Google News articles")
    except Exception as e:
        print(f"  ⚠️ Google News failed: {e}")

    # --- Source 4: RSS Feeds (TechCrunch, Verge, Ars Technica) ---
    print("🌐 Fetching RSS feeds...")
    try:
        rss = get_rss_articles(max_per_feed=max_rss_per_feed)
        all_docs.extend(rss)
        print(f"  ✅ {len(rss)} RSS articles")
    except Exception as e:
        print(f"  ⚠️ RSS failed: {e}")

    # --- Source 5: GitHub Trending (what devs are building) ---
    print("🐙 Fetching GitHub Trending...")
    try:
        repos = get_github_trending(max_results=max_github)
        all_docs.extend(repos)
        print(f"  ✅ {len(repos)} GitHub repos")
    except Exception as e:
        print(f"  ⚠️ GitHub failed: {e}")

    # --- Source 6: Reddit (community discussions) ---
    print("💬 Fetching Reddit posts...")
    try:
        reddit = get_reddit_posts(max_per_sub=max_reddit_per_sub)
        all_docs.extend(reddit)
        print(f"  ✅ {len(reddit)} Reddit posts")
    except Exception as e:
        print(f"  ⚠️ Reddit failed: {e}")

    print(f"\n📊 Total documents fetched: {len(all_docs)}")
    return all_docs


# --- test it ---
if __name__ == "__main__":
    docs = get_all(max_arxiv=3, max_hn=3, max_gnews=3,
                   max_rss_per_feed=2, max_github=3, max_reddit_per_sub=2)

    print("\n--- SAMPLE OUTPUT ---")
    for doc in docs[:5]:
        print(f"[{doc['source'].upper()}] {doc['title']}")
        print(f"  Link: {doc['link']}")
        print(f"  Published: {doc['published'][:10]}")
        print("---")