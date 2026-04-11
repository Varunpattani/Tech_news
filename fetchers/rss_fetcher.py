# RSS Feed Fetcher
# Uses 'feedparser' to read RSS feeds from tech news sites
# No API key needed — RSS feeds are free and public
# Covers: TechCrunch, The Verge, Ars Technica

import feedparser
from datetime import datetime


# list of RSS feeds to fetch from
# these are the most reliable tech news RSS feeds
RSS_FEEDS = [
    {
        "name": "TechCrunch",
        "url": "https://techcrunch.com/feed/",
        "source_label": "techcrunch"
    },
    {
        "name": "The Verge",
        "url": "https://www.theverge.com/rss/index.xml",
        "source_label": "theverge"
    },
    {
        "name": "Ars Technica",
        "url": "https://feeds.arstechnica.com/arstechnica/index",
        "source_label": "arstechnica"
    }
]


def get_rss_articles(max_per_feed=15):
    """
    Fetch latest articles from all RSS feeds.

    Goes through each feed, grabs the latest articles,
    and returns them in our standard format.

    Returns a list of dicts with: title, summary, link, published, source
    """

    all_articles = []

    for feed_info in RSS_FEEDS:
        try:
            print(f"  Fetching {feed_info['name']}...")

            # parse the RSS feed
            feed = feedparser.parse(feed_info['url'])

            # grab articles (up to max_per_feed)
            for entry in feed.entries[:max_per_feed]:

                # parse the published date
                try:
                    # feedparser gives us a time struct
                    pub_struct = entry.get('published_parsed')
                    if pub_struct:
                        pub_date = datetime(*pub_struct[:6]).isoformat()
                    else:
                        pub_date = datetime.now().isoformat()
                except Exception:
                    pub_date = datetime.now().isoformat()

                # get the summary/description
                # some feeds call it 'summary', others 'description'
                summary = entry.get('summary', entry.get('description', entry.get('title', '')))

                # clean up HTML tags from summary (basic cleanup)
                # RSS feeds often include HTML in descriptions
                import re
                summary = re.sub(r'<[^>]+>', '', summary).strip()

                all_articles.append({
                    "title": entry.get('title', 'No title'),
                    "summary": summary[:500],  # cap at 500 chars to keep chunks reasonable
                    "link": entry.get('link', ''),
                    "published": pub_date,
                    "source": feed_info['source_label']
                })

        except Exception as e:
            # if one feed fails, skip it and continue with others
            print(f"  ⚠️ Failed to fetch {feed_info['name']}: {e}")
            continue

    print(f"  Total RSS articles: {len(all_articles)}")
    return all_articles


# --- test it ---
if __name__ == "__main__":
    print("Testing RSS fetcher...\n")

    articles = get_rss_articles(max_per_feed=3)
    print(f"\nFound {len(articles)} total articles:\n")

    for a in articles:
        print(f"  📰 [{a['source'].upper()}] {a['title']}")
        print(f"     Link: {a['link']}")
        print(f"     Date: {a['published'][:10]}")
        print()
