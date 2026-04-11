# Google News Fetcher
# Uses the 'gnews' package to fetch real news articles
# No API key needed — it wraps Google News RSS internally
# Great for company-specific queries like "Oracle layoffs"

from gnews import GNews
from datetime import datetime


def get_google_news(query=None, max_results=20):
    """
    Fetch news articles from Google News.

    If a query is given (e.g. "Oracle layoffs"), it searches for that.
    If no query, it fetches top tech headlines.

    Returns a list of dicts with: title, summary, link, published, source
    """

    # set up the Google News client
    # language = English, country = US
    google_news = GNews(
        language='en',
        country='US',
        max_results=max_results
    )

    # fetch articles — either by keyword or top tech news
    if query:
        articles = google_news.get_news(query)
    else:
        # no query = get general tech headlines
        articles = google_news.get_news_by_topic('TECHNOLOGY')

    # convert to our standard format (same as arxiv/hn fetchers)
    results = []
    for article in articles:
        # parse the published date into a clean format
        try:
            pub_date = article.get('published date', '')
            # gnews returns dates like "Mon, 31 Mar 2025 10:00:00 GMT"
            parsed = datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %Z")
            pub_str = parsed.isoformat()
        except Exception:
            # if date parsing fails, just use today's date
            pub_str = datetime.now().isoformat()

        results.append({
            "title": article.get('title', 'No title'),
            "summary": article.get('description', article.get('title', '')),
            "link": article.get('url', ''),
            "published": pub_str,
            "source": "googlenews"
        })

    return results


# --- test it ---
if __name__ == "__main__":
    print("Testing Google News fetcher...\n")

    # test with a company-specific query
    articles = get_google_news(query="Oracle layoffs", max_results=5)
    print(f"Found {len(articles)} articles for 'Oracle layoffs':\n")

    for a in articles:
        print(f"  📰 {a['title']}")
        print(f"     Link: {a['link']}")
        print(f"     Date: {a['published'][:10]}")
        print()
