import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fetchers.arxiv_fetcher import get_arxiv_papers
from fetchers.hn_fetcher import get_hn_ai_posts
from pipeline.chunker import create_chunks_of_docs
from pipeline.embedder import store_chunks

def run_indexing_pipeline(query=None, sources=None):
    if sources is None:
        sources = ["arxiv", "hn"]

    print("=" * 40)
    print(f"Starting pipeline | query: {query or 'trending'}")
    print("=" * 40)

    all_docs = []

    if "arxiv" in sources:
        print("Fetching ArXiv papers...")
        # no topics — just fetch latest AI/CS papers
        papers = get_arxiv_papers(query=query, max_results=50)
        all_docs.extend(papers)
        print(f"  {len(papers)} papers fetched")

    if "hn" in sources:
        print("Fetching HackerNews posts...")
        hn_posts = get_hn_ai_posts(query=query,max_posts=50)
        all_docs.extend(hn_posts)
        print(f"  {len(hn_posts)} HN posts fetched")

    print(f"\nTotal fetched: {len(all_docs)} documents")

    chunks = create_chunks_of_docs(all_docs)
    store_chunks(chunks)

    print("=" * 40)
    print("Pipeline complete!")
    print("=" * 40)

    return len(all_docs)


if __name__ == "__main__":
    run_indexing_pipeline()