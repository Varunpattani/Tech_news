import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from retriever.retriever import retrieve

# 15 test questions with expected source type
# these are realistic questions a user would ask
test_questions = [
    {
        "question": "What is new in large language models?",
        "expected_source": "arxiv",
        "expected_keyword": "language"
    },
    {
        "question": "Latest computer vision research",
        "expected_source": "arxiv",
        "expected_keyword": "vision"
    },
    {
        "question": "What are diffusion models used for?",
        "expected_source": "arxiv",
        "expected_keyword": "diffusion"
    },
    {
        "question": "Recent reinforcement learning papers",
        "expected_source": "arxiv",
        "expected_keyword": "reinforcement"
    },
    {
        "question": "AI news today",
        "expected_source": "hackernews",
        "expected_keyword": "AI"
    },
    {
        "question": "What are developers building with AI?",
        "expected_source": "hackernews",
        "expected_keyword": "AI"
    },
    {
        "question": "New open source AI tools",
        "expected_source": "hackernews",
        "expected_keyword": "open"
    },
    {
        "question": "Cybersecurity threats and vulnerabilities",
        "expected_source": "arxiv",
        "expected_keyword": "security"
    },
    {
        "question": "Cloud computing trends",
        "expected_source": "arxiv",
        "expected_keyword": "cloud"
    },
    {
        "question": "Latest consumer electronics news",
        "expected_source": "arxiv",
        "expected_keyword": "electronics"
    },
    {
        "question": "Software engineering best practices",
        "expected_source": "arxiv",
        "expected_keyword": "software"
    },
    {
        "question": "Tech startup funding news",
        "expected_source": "hackernews",
        "expected_keyword": "funding"
    },
    {
        "question": "Neural network architectures",
        "expected_source": "arxiv",
        "expected_keyword": "neural"
    },
    {
        "question": "OpenAI latest news",
        "expected_source": "hackernews",
        "expected_keyword": "OpenAI"
    },
    {
        "question": "Machine learning model training",
        "expected_source": "arxiv",
        "expected_keyword": "learning"
    },
]


def evaluate():
    print("=" * 50)
    print("Running Evaluation Pipeline")
    print(f"Total test questions: {len(test_questions)}")
    print("=" * 50)

    source_correct = 0
    keyword_correct = 0
    results = []

    for i, test in enumerate(test_questions):
        query = test["question"]
        expected_source = test["expected_source"]
        expected_keyword = test["expected_keyword"].lower()

        # retrieve top 5 chunks
        chunks, metas, distances = retrieve(query, n_results=5)

        # check 1 — did we retrieve from expected source?
        sources = [m["source"].lower() for m in metas]
        source_hit = expected_source.lower() in sources

        # check 2 — does any retrieved chunk contain expected keyword?
        all_text = " ".join(chunks).lower()
        keyword_hit = expected_keyword in all_text

        if source_hit:
            source_correct += 1
        if keyword_hit:
            keyword_correct += 1

        results.append({
            "question": query,
            "source_hit": source_hit,
            "keyword_hit": keyword_hit
        })

        # print result per question
        source_icon = "✅" if source_hit else "❌"
        keyword_icon = "✅" if keyword_hit else "❌"
        print(f"\nQ{i+1}: {query}")
        print(f"  Source match:  {source_icon}")
        print(f"  Keyword match: {keyword_icon}")

    # final scores
    total = len(test_questions)
    source_precision = source_correct / total
    keyword_precision = keyword_correct / total
    overall = (source_precision + keyword_precision) / 2

    print("\n" + "=" * 50)
    print("EVALUATION RESULTS")
    print("=" * 50)
    print(f"Source Precision:  {source_correct}/{total} = {source_precision:.0%}")
    print(f"Keyword Precision: {keyword_correct}/{total} = {keyword_precision:.0%}")
    print(f"Overall Score:     {overall:.0%}")
    print("=" * 50)

    return overall


if __name__ == "__main__":
    evaluate()