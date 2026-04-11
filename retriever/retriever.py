# Retriever — Semantic Search with Time & Distance Filtering
# Searches ChromaDB for the most relevant chunks to a user's query
# Supports time filtering (today, 7d, 30d), distance cutoff,
# and query-aware domain boosting for better domain filtering.

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from dateutil import parser as date_parser
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
from pipeline.chroma_store import get_collection

load_dotenv()

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
collection = get_collection()
print("Ready!\n")

# maximum cosine distance — anything above this is irrelevant
MAX_DISTANCE = 1.3

# domain keyword map for query-aware boosting
_DOMAIN_KEYWORDS = {
    "ai": [
        "agent",
        "llm",
        "model",
        "gpt",
        "language model",
        "generative",
        "neural",
        "transformer",
        "chatgpt",
        "openai",
        "gemini",
    ],
    "startup": [
        "funding",
        "vc",
        "venture",
        "founder",
        "seed",
        "series a",
        "series b",
        "startup",
        "raise",
        "valuation",
        "investment",
    ],
    "research": [
        "paper",
        "arxiv",
        "study",
        "experiment",
        "benchmark",
        "dataset",
        "accuracy",
        "evaluation",
        "ablation",
    ],
    "github": [
        "repo",
        "repository",
        "stars",
        "open source",
        "library",
        "framework",
        "package",
        "trending",
    ],
    "security": [
        "vulnerability",
        "exploit",
        "breach",
        "cve",
        "hack",
        "malware",
        "ransomware",
        "zero-day",
    ],
}


def _detect_domain(query: str):
    """Return the best-matching domain for a query, or None."""
    q = query.lower()
    scores = {
        domain: sum(1 for kw in keywords if kw in q)
        for domain, keywords in _DOMAIN_KEYWORDS.items()
    }
    best_domain = max(scores, key=scores.get)
    return best_domain if scores[best_domain] > 0 else None


def _boosted_score(distance, domain, chunk, meta):
    """
    Return an adjusted distance score (lower = better).
    Subtracts a small bonus when the chunk/title matches the detected domain.
    Max boost is capped at 0.25 to avoid over-riding semantic relevance.
    """
    if domain is None:
        return distance
    keywords = _DOMAIN_KEYWORDS.get(domain, [])
    text = (chunk + " " + meta.get("title", "")).lower()
    matches = sum(1 for kw in keywords if kw in text)
    boost = min(matches * 0.05, 0.25)
    return max(distance - boost, 0.0)  # ensure non‑negative score


def retrieve(query, n_results=8, time_filter=None, source_filter=None):
    """
    Retrieve the most relevant chunks for a query.

    Args:
        query: the user's search query
        n_results: how many unique results to return
        time_filter: "today", "7d", "30d", or None (no filter)
        source_filter: strictly filter by a specific source

    Returns:
        tuple: (chunks, metadatas, distances)
    """
    # --- time filter cutoff ---
    cutoff = None
    if time_filter == "today":
        cutoff = (datetime.now() - timedelta(days=1)).strftime(
            "%Y-%m-%d"
        )  # Rolling 24h window
    elif time_filter == "7d":
        cutoff = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    elif time_filter == "30d":
        cutoff = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    # --- native ChromaDB metadata filtering (source only) ---
    # ChromaDB only supports numeric comparisons for $gte/$lte, so time
    # filtering is done in Python after retrieval.
    where_clause = {}
    if source_filter:
        where_clause = {"source": source_filter.lower()}

    query_embedding = model.encode(query).tolist()

    # fetch 4x to have room after dedup (with native filters!)
    if where_clause:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results * 4,
            where=where_clause,
        )
    else:
        results = collection.query(
            query_embeddings=[query_embedding], n_results=n_results * 4
        )

    # safe unwrap
    if not results["documents"] or not results["documents"][0]:
        return [], [], []

    chunks = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    # --- post-filter by time (ChromaDB can't do string date comparisons) ---
    if cutoff:
        filtered = [
            (c, m, d)
            for c, m, d in zip(chunks, metadatas, distances)
            if m.get("published", "")[:10] >= cutoff
        ]
    else:
        filtered = list(zip(chunks, metadatas, distances))

    # detect query domain for boosting
    domain = _detect_domain(query)

    # --- re-rank by query-aware boosted score ---
    filtered.sort(key=lambda x: _boosted_score(x[2], domain, x[0], x[1]))

    # --- dedup by title, keep best match ---
    seen_titles = set()
    unique_chunks = []
    unique_metas = []
    unique_distances = []

    for chunk, meta, dist in filtered:
        if meta["title"] in seen_titles:
            continue
        seen_titles.add(meta["title"])
        unique_chunks.append(chunk)
        unique_metas.append(meta)
        unique_distances.append(dist)

        if len(unique_chunks) >= n_results:
            break

    return unique_chunks, unique_metas, unique_distances


if __name__ == "__main__":
    print(f"Total chunks in DB: {collection.count()}\n")

    test_queries = [
        "What is new in large language models?",
        "Latest startup funding news",
        "AI news today",
    ]

    for query in test_queries:
        print(f"Query: {query}")
        chunks, metas, dists = retrieve(query, n_results=3)
        for i, (chunk, meta, d) in enumerate(zip(chunks, metas, dists)):
            print(f"  Result {i + 1}: [{meta['source'].upper()}] {meta['title']}")
            print(f"  Published: {meta['published'][:10]}")
            print(f"  Distance:  {d:.4f}")
            print(f"  Link: {meta['link']}")
        print()
