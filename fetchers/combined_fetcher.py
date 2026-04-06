# python -m fetchers.combined_fetcher


from fetchers.arxiv_fetcher import get_arxiv_papers
from fetchers.hn_fetcher import get_hn_ai_posts

def get_all(topics=None,max_per_topic=3,max_hn=5):
    if topics is None:
        topics = [
            # AI/ML
            "large language models",
            "artificial intelligence",
            "machine learning",
            # Software
            "software engineering",
            "open source software",
            # Startups & Business
            "tech startups",
            "venture capital technology",
            # Gadgets & Hardware
            "consumer electronics",
            "semiconductor chips",
            # Platforms
            "cloud computing",
            "cybersecurity"
        ]
    all_docs = []

    # fetch arxiv papers per topic
    print("Fetching ArXiv papers...")
    for topic in topics:
        papers = get_arxiv_papers(query=topic, max_results=max_per_topic)
        all_docs.extend(papers)
        print(f"{len(papers)} papers for '{topic}'")

    # fetch HN posts
    print("\nFetching HackerNews posts...")
    hn_posts = get_hn_ai_posts(max_posts=max_hn)
    all_docs.extend(hn_posts)
    print(f"{len(hn_posts)} HN posts")

    print(f"\nTotal documents fetched: {len(all_docs)}")
    return all_docs

if __name__ == "__main__":
    docs = get_all()

    print("\n--- SAMPLE OUTPUT ---")
    for doc in docs[:3]:
        print(f"[{doc['source'].upper()}] {doc['title']}")
        print(f"Published: {doc['published'][:10]}")
        print("---")