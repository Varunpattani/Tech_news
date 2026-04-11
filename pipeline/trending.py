# Data Helper — Stats + Document Retrieval
# Provides helper functions for the UI:
#   - get_stats() — document counts by source
#   - get_last_updated() — most recent document timestamp
#   - get_docs_by_source() — get documents filtered by source, sorted by date

from collections import Counter
from datetime import datetime

from pipeline.chroma_store import get_collection


# connect to ChromaDB (same DB used by embedder and retriever)
collection = get_collection()


def get_docs_by_source(sources, limit=10):
    """
    Get documents from ChromaDB filtered by source.
    Returns unique documents sorted by date (newest first).

    Args:
        sources: list of source names (e.g. ["arxiv"], ["hackernews", "googlenews"])
        limit: max documents to return

    Returns: list of dicts with title, summary, link, published, source
    """

    # get all documents from ChromaDB
    all_data = collection.get(include=["documents", "metadatas"])

    results = []
    seen_titles = set()

    for doc, meta in zip(all_data["documents"], all_data["metadatas"]):
        # filter by source
        if meta.get("source", "").lower() not in sources:
            continue

        # deduplicate by title
        title = meta.get("title", "")
        if title in seen_titles:
            continue
        seen_titles.add(title)

        results.append({
            "title": title,
            "summary": doc[:200],
            "link": meta.get("link", ""),
            "published": meta.get("published", ""),
            "source": meta.get("source", "unknown")
        })

    # sort by date (newest first)
    results.sort(key=lambda x: x.get("published", ""), reverse=True)

    return results[:limit]


def get_stats():
    """
    Get document counts by source.
    Returns a dict like: {"arxiv": 120, "hackernews": 50, ...}
    """

    all_data = collection.get(include=["metadatas"])
    counts = Counter()

    for meta in all_data["metadatas"]:
        source = meta.get("source", "unknown").lower()
        counts[source] += 1

    return dict(counts)


def get_last_updated():
    """
    Return the most recent document timestamp.
    Returns a string like "2026-04-06T10:30" or "Never".
    """

    all_data = collection.get(include=["metadatas"])

    if not all_data["metadatas"]:
        return "Never"

    dates = [m.get("published", "") for m in all_data["metadatas"]]
    dates = [d for d in dates if d]

    if not dates:
        return "Unknown"

    return max(dates)[:16]


# --- test it ---
if __name__ == "__main__":
    print(f"Total chunks: {collection.count()}\n")

    stats = get_stats()
    print(f"Stats: {stats}\n")
    print(f"Last updated: {get_last_updated()}\n")

    # test each source
    for source in ["arxiv", "hackernews", "reddit", "github"]:
        docs = get_docs_by_source([source], limit=3)
        print(f"{source.upper()}: {len(docs)} docs")
        for d in docs:
            print(f"  {d['title'][:60]}")
        print()
