# QA Pipeline — End to End Question Answering
# Takes a question → retrieves relevant chunks → gets LLM answer
# Used for command-line testing (the UI uses app.py instead)

import os
import sys
sys.path.append(os.path.abspath("."))

from retriever.retriever import retrieve
from llm.groq_llm import ask_llm


def answer_question(query):
    """Ask a question and get an answer from the RAG pipeline."""

    print(f"\nQuestion: {query}")
    print("Searching...")

    # step 1: retrieve relevant chunks from the vector DB
    # now returns 3 values: chunks, metadata, and distances
    chunks, metas, distances = retrieve(query, n_results=5)

    # check if we found anything relevant
    if not chunks:
        print("\n❌ No relevant results found in the database.")
        return "No relevant results found."

    # step 2: send chunks + question to the LLM for a summary answer
    answer = ask_llm(query, chunks, metas)

    print("\n" + "="*50)
    print(answer)
    print("="*50)

    return answer


# --- test it ---
if __name__ == "__main__":
    questions = [
        "What is new in large language models this week?",
        "Latest computer vision research",
        "What are developers talking about in AI today?"
    ]

    for q in questions:
        answer_question(q)
        print()