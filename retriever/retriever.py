import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentence_transformers import SentenceTransformer
import chromadb
from dotenv import load_dotenv

load_dotenv()

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("ai_news")
print("Ready!\n")

def retrieve(query, n_results=8):
    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results * 2
    )

    chunks = results["documents"][0]
    metadatas = results["metadatas"][0]

    # deduplicate by title — keep first occurrence only
    seen_titles = set()
    unique_chunks = []
    unique_metas = []

    for chunk, meta in zip(chunks, metadatas):
        if meta["title"] not in seen_titles:
            seen_titles.add(meta["title"])
            unique_chunks.append(chunk)
            unique_metas.append(meta)

        if len(unique_chunks) >= n_results:
            break

    return unique_chunks, unique_metas


if __name__ == "__main__":
    print(f"Total chunks in DB: {collection.count()}\n")

    test_queries = [
        "What is new in large language models?",
        "Latest computer vision research",
        "AI news today"
    ]

    for query in test_queries:
        print(f"Query: {query}")
        chunks, metas = retrieve(query, n_results=3)
        for i, (chunk, meta) in enumerate(zip(chunks, metas)):
            print(f"  Result {i+1}: [{meta['source'].upper()}] {meta['title']}")
            print(f"  Published: {meta['published'][:10]}")
            print(f"  Link: {meta['link']}")
        print()