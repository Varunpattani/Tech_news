import hashlib
import chromadb
from sentence_transformers import SentenceTransformer

# load model once (reused across calls)
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")  # fast, free, good quality
print("Model loaded!")

# connect to ChromaDB
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("ai_news")

def generate_id(link: str) -> str:
    # same URL = same ID = no duplicates
    return hashlib.md5(link.encode()).hexdigest()

def store_chunks(chunks):
    new_count = 0
    skip_count = 0
    for chunk in chunks:
        doc_id = generate_id(chunk["link"] + chunk["content"][:50])

        # skip if already exists
        existing = collection.get(ids=[doc_id])

        if existing["ids"]:
            skip_count += 1
            continue
        # embed the content
        embedding = model.encode(chunk["content"]).tolist()

        collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[chunk["content"]],
            metadatas={
                "title": chunk["title"],
                "link": chunk["link"],
                "published": chunk["published"],
                "source": chunk["source"]
            }
        )
        new_count += 1

    print(f"Added: {new_count} | Skipped duplicates: {skip_count}")
    return new_count

if __name__ == "__main__":
    # test with fake chunks
    test_chunks = [
        {
            "content": "New LLM achieves state of the art on benchmarks using novel attention mechanism.",
            "title": "New LLM Breakthrough",
            "link": "https://arxiv.org/test123",
            "published": "2026-04-02",
            "source": "arxiv"
        },
        {
            "content": "Memory usage reduced by 40 percent while maintaining accuracy.",
            "title": "New LLM Breakthrough",
            "link": "https://arxiv.org/test123",
            "published": "2026-04-02",
            "source": "arxiv"
        }
    ]

    store_chunks(test_chunks)

    # verify it stored
    results = collection.get()
    print(f"\nTotal chunks in ChromaDB: {len(results['ids'])}")
    print(f"Sample: {results['documents'][0][:80]}...")

