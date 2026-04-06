import os
import sys
sys.path.append(os.path.abspath("."))

from retriever.retriever import retrieve
from llm.groq_llm import ask_llm

def answer_question(query):
    print(f"\nQuestion: {query}")
    print("Searching...")

    # step 1 retrieve relevant chunks
    chunks, metas = retrieve(query, n_results=5)

    # step 2 send to LLM
    answer = ask_llm(query, chunks, metas)

    print("\n" + "="*50)
    print(answer)
    print("="*50)

    return answer


if __name__ == "__main__":
    questions = [
        "What is new in large language models this week?",
        "Latest computer vision research",
        "What are developers talking about in AI today?"
    ]

    for q in questions:
        answer_question(q)
        print()