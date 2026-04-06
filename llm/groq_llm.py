import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask_llm(query, chunks, metadatas):
    # build context from retrieved chunks
    context = ""
    for chunk, meta in zip(chunks, metadatas):
        context += f"""
Source: {meta['source'].upper()}
Title: {meta['title']}
Published: {meta['published'][:10]}
Link: {meta.get('link', 'N/A')}
Content: {chunk}
---
"""

    prompt = f"""
You are a tech news assistant.

Here is recent content:
{context}

User question: {query}

Instructions:
- Answer clearly and specifically
- Mention paper/article titles by name
- Mention publication dates
- DO NOT include any URLs or links in your answer
- DO NOT make up any links
- Keep answer under 200 words
- Do NOT add a SOURCES section — sources are shown separately
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    # test with fake data
    test_chunks = [
        "Researchers proposed a new LLM routing system that selects the best model based on task type using reinforcement learning.",
        "The routing system achieves 15% better performance than using a single model while reducing costs by 30%."
    ]

    test_metas = [
        {
            "title": "Reward-Based Online LLM Routing via NeuralUCB",
            "source": "arxiv",
            "published": "2026-03-31",
            "link": "https://arxiv.org/abs/2603.30035"
        },
        {
            "title": "Reward-Based Online LLM Routing via NeuralUCB",
            "source": "arxiv",
            "published": "2026-03-31",
            "link": "https://arxiv.org/abs/2603.30035"
        }
    ]

    answer = ask_llm("How does LLM routing work?", test_chunks, test_metas)
    print(answer)