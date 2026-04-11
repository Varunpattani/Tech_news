# Document Chunker
# Splits documents into small chunks for embedding
# Each chunk keeps its metadata (title, link, source, date)
# Now cleans documents through preprocessor first

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pipeline.preprocessor import clean_docs


def create_chunks_of_docs(documents):
    """
    Clean documents, then split them into 400-token chunks
    with 80-token overlap for context continuity.
    """

    # step 1: clean all documents (strip HTML, normalize, validate)
    documents = clean_docs(documents)

    # step 2: set up the text splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=80,
        separators=["\n\n", "\n", ". ", " "]
    )

    chunks = []

    # step 3: split each document into chunks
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