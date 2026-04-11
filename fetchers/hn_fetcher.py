# HackerNews Fetcher
# Fetches top trending posts from HackerNews using their free API
# No API key needed
# Includes SSL error handling and timeouts

import requests
from datetime import datetime


def get_hn_ai_posts(max_posts=50):
    """
    Fetch the top trending posts from HackerNews.

    We fetch ALL trending posts (no keyword filter).
    The semantic search in the retriever will handle relevance.

    Returns a list of dicts with: title, summary, link, published, source
    """

    # step 1: get the IDs of the top 100 stories
    try:
        top_ids = requests.get(
            "https://hacker-news.firebaseio.com/v0/topstories.json",
            timeout=10
        ).json()[:100]  # grab top 100 story IDs
    except Exception as e:
        print(f"Failed to fetch HN top stories: {e}")
        return []

    posts = []

    # step 2: fetch each story's details
    for story_id in top_ids:
        try:
            story = requests.get(
                f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json",
                timeout=5
            ).json()

            title = story.get("title", "")
            if not title:
                continue

            # build the link:
            # - if story has a URL (external link), use that
            # - if not (Ask HN, Show HN), use the HN comment page
            url = story.get("url", "")
            if not url or not url.strip():
                # fallback: link to the HN discussion page
                url = f"https://news.ycombinator.com/item?id={story_id}"

            # build a richer summary:
            # - for text posts (Ask HN), include the text body
            # - for link posts, just use the title
            text_body = story.get("text", "")
            if text_body:
                # text posts have content — include it for better embeddings
                summary = f"{title}. {text_body[:300]}"
            else:
                summary = title

            posts.append({
                "title": title,
                "summary": summary,
                "link": url,
                "published": datetime.fromtimestamp(
                    story.get("time", 0)
                ).isoformat(),
                "source": "hackernews"
            })

        except Exception as e:
            # SSL errors, timeouts etc — skip and continue
            print(f"  Skipping story {story_id}: {e}")
            continue

        # stop when we have enough posts
        if len(posts) >= max_posts:
            break

    return posts


# --- test it ---
if __name__ == "__main__":
    posts = get_hn_ai_posts(max_posts=10)
    print(f"Fetched {len(posts)} posts\n")
    for p in posts:
        print(f"  📰 {p['title']}")
        print(f"     Link: {p['link']}")
        print()