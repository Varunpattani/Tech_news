# Reddit RSS Fetcher
# Fetches posts from Reddit using RSS feeds (no OAuth needed!)
# Uses feedparser (already installed)
# Covers: r/MachineLearning, r/technology, r/artificial, r/programming

import feedparser
import re
from datetime import datetime


# subreddits to fetch from
# these cover AI, tech, and programming discussions
SUBREDDITS = [
    "MachineLearning",
    "technology",
    "artificial",
    "programming"
]


def get_reddit_posts(subreddits=None, max_per_sub=10):
    """
    Fetch latest posts from Reddit via RSS feeds.

    Uses public RSS feeds — no API key, no OAuth, no setup.
    Each subreddit has an RSS feed at: reddit.com/r/{name}/.rss

    Returns a list of dicts with: title, summary, link, published, source
    """

    if subreddits is None:
        subreddits = SUBREDDITS

    all_posts = []

    for sub in subreddits:
        try:
            print(f"  Fetching r/{sub}...")

            # Reddit RSS feed URL
            rss_url = f"https://www.reddit.com/r/{sub}/.rss"

            # fetch and parse the RSS feed
            feed = feedparser.parse(rss_url)

            for entry in feed.entries[:max_per_sub]:
                # parse the published date
                try:
                    pub_struct = entry.get('updated_parsed') or entry.get('published_parsed')
                    if pub_struct:
                        pub_date = datetime(*pub_struct[:6]).isoformat()
                    else:
                        pub_date = datetime.now().isoformat()
                except Exception:
                    pub_date = datetime.now().isoformat()

                # get the content/summary
                # Reddit RSS includes HTML in the content
                content = entry.get('summary', entry.get('content', [{}]))
                if isinstance(content, list):
                    content = content[0].get('value', '') if content else ''

                # clean HTML from the content
                clean_content = re.sub(r'<[^>]+>', '', str(content)).strip()

                # cap at 500 chars
                if len(clean_content) > 500:
                    clean_content = clean_content[:500] + '...'

                # if no content, just use the title
                if not clean_content or len(clean_content) < 10:
                    clean_content = entry.get('title', 'No content')

                all_posts.append({
                    "title": entry.get('title', 'No title'),
                    "summary": clean_content,
                    "link": entry.get('link', ''),
                    "published": pub_date,
                    "source": "reddit"
                })

        except Exception as e:
            # if one subreddit fails, skip and continue
            print(f"  ⚠️ Failed to fetch r/{sub}: {e}")
            continue

    print(f"  Total Reddit posts: {len(all_posts)}")
    return all_posts


# --- test it ---
if __name__ == "__main__":
    print("Testing Reddit RSS fetcher...\n")

    posts = get_reddit_posts(max_per_sub=3)
    print(f"\nFound {len(posts)} total posts:\n")

    for p in posts:
        print(f"  💬 {p['title'][:80]}")
        print(f"     Link: {p['link']}")
        print(f"     Date: {p['published'][:10]}")
        print()
