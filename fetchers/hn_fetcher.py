# import requests
# from datetime import datetime

# def get_hn_ai_posts(max_posts=50):
#     try:
#         top_ids = requests.get(
#             "https://hacker-news.firebaseio.com/v0/topstories.json",
#             timeout=10
#         ).json()[:100]
#     except Exception as e:
#         print(f"Failed to fetch HN top stories: {e}")
#         return []

#     posts = []

#     for story_id in top_ids:
#         try:
#             story = requests.get(
#                 f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json",
#                 timeout=5
#             ).json()

#             title = story.get("title", "")
#             if not title:
#                 continue

#             posts.append({
#                 "title": title,
#                 "summary": title,
#                 "link": story.get("url", ""),
#                 "published": datetime.fromtimestamp(
#                     story.get("time", 0)
#                 ).isoformat(),
#                 "source": "hackernews"
#             })

#         except Exception as e:
#             print(f"  Skipping story {story_id}: {e}")
#             continue

#         if len(posts) >= max_posts:
#             break

#     return posts


# if __name__ == "__main__":
#     posts = get_hn_ai_posts(max_posts=10)
#     print(f"Fetched {len(posts)} posts")
#     for p in posts:
#         print(f"  {p['title']}")

import requests
from datetime import datetime

def get_hn_ai_posts(query=None, max_posts=50):
    try:
        top_ids = requests.get(
            "https://hacker-news.firebaseio.com/v0/topstories.json",
            timeout=10
        ).json()[:100]
    except Exception as e:
        print(f"Failed to fetch HN top stories: {e}")
        return []

    posts = []

    for story_id in top_ids:
        try:
            story = requests.get(
                f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json",
                timeout=5
            ).json()

            title = story.get("title", "")
            if not title:
                continue

            # 🔥 Apply query filtering
            if query:
                query_lower = query.lower()
                if query_lower not in title.lower():
                    continue

            posts.append({
                "title": title,
                "summary": title,
                "link": story.get("url", ""),
                "published": datetime.fromtimestamp(
                    story.get("time", 0)
                ).isoformat(),
                "source": "hackernews"
            })

        except Exception as e:
            print(f"  Skipping story {story_id}: {e}")
            continue

        if len(posts) >= max_posts:
            break

    return posts


if __name__ == "__main__":
    posts = get_hn_ai_posts(query="AI", max_posts=10)
    print(f"Fetched {len(posts)} posts")
    for p in posts:
        print(f"  {p['title']}")