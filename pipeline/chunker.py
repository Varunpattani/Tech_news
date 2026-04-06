# python -m pipeline.chunker

from langchain_text_splitters import RecursiveCharacterTextSplitter

def create_chunks_of_docs(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 400,
        chunk_overlap = 80,
        separators=["\n\n", "\n", ". ", " "]
    )

    chunks = []

    for doc in documents:
        text = f"{doc['title']}\n\n{doc['summary']}"
        splits = splitter.split_text(text)
        
        for split in splits:
            chunks.append({
                "content": split,
                "title": doc["title"],
                "link": doc["link"],
                "published": doc["published"],
                "source": doc["source"]
            })

    print(f"Created {len(chunks)} chunks from {len(documents)} documents")
    return chunks

if __name__ == "__main__":
    # test with fake data
    test_docs = [
        {
            "title": "New LLM Breakthrough",
            "summary": "Researchers have developed a new large language model that achieves state of the art results on multiple benchmarks. The model uses a novel attention mechanism that reduces memory usage by 40 percent while maintaining accuracy.",
            "link": "https://arxiv.org/test",
            "published": "2026-04-02",
            "source": "arxiv"
        }
    ]

    chunks = create_chunks_of_docs(test_docs)
    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i+1}:")
        print(f"Content: {chunk['content']}")
        print(f"Source: {chunk['source']}")