# GitHub Trending Fetcher
# Scrapes github.com/trending to get trending repositories
# No API key needed — just HTML scraping
# Great for "what are developers building" queries

import requests
import re
from datetime import datetime


def get_github_trending(language=None, since="daily", max_results=25):
    """
    Fetch trending repositories from GitHub.

    Args:
        language: filter by programming language (e.g. "python"). None = all languages
        since: "daily", "weekly", or "monthly"
        max_results: how many repos to return

    Returns a list of dicts with: title, summary, link, published, source
    """

    # build the URL
    url = "https://github.com/trending"
    if language:
        url += f"/{language}"
    url += f"?since={since}"

    # fetch the page
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print(f"Failed to fetch GitHub Trending: {e}")
        return []

    html = response.text
    repos = []

    # parse repo entries using regex (simple, no BeautifulSoup needed)
    # each repo is inside an <article> tag
    articles = re.findall(r'<article class="Box-row">(.*?)</article>', html, re.DOTALL)

    for article in articles[:max_results]:
        # extract repo name (format: "owner / repo")
        name_match = re.search(r'<h2[^>]*>.*?<a[^>]*href="(/[^"]+)"[^>]*>(.*?)</a>', article, re.DOTALL)
        if not name_match:
            continue

        repo_path = name_match.group(1).strip()
        repo_name = repo_path.lstrip('/')

        # clean up the name (remove extra whitespace)
        repo_name = re.sub(r'\s+', ' ', repo_name).strip().replace(' / ', '/')

        # extract description
        desc_match = re.search(r'<p class="[^"]*col-9[^"]*">(.*?)</p>', article, re.DOTALL)
        description = ""
        if desc_match:
            description = re.sub(r'<[^>]+>', '', desc_match.group(1)).strip()

        # extract stars today
        stars_match = re.search(r'(\d[\d,]*)\s+stars\s+today', article)
        stars_today = ""
        if stars_match:
            stars_today = f" (+{stars_match.group(1)} stars today)"

        # extract programming language
        lang_match = re.search(r'<span itemprop="programmingLanguage">(.*?)</span>', article)
        lang = ""
        if lang_match:
            lang = f" [{lang_match.group(1)}]"

        # build the summary
        summary = f"{repo_name}{lang}: {description}{stars_today}" if description else f"{repo_name}{lang}{stars_today}"

        repos.append({
            "title": repo_name,
            "summary": summary,
            "link": f"https://github.com{repo_path}",
            "published": datetime.now().isoformat(),
            "source": "github"
        })

    return repos


# --- test it ---
if __name__ == "__main__":
    print("Testing GitHub Trending fetcher...\n")

    repos = get_github_trending(max_results=5)
    print(f"Found {len(repos)} trending repos:\n")

    for r in repos:
        print(f"  🔥 {r['title']}")
        print(f"     {r['summary']}")
        print(f"     Link: {r['link']}")
        print()
