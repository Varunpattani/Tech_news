def deduplicate_chunks(chunks, metadatas):
    """Remove duplicate content from same source/title."""
    seen = set()
    clean_chunks, clean_metas = [], []
    for chunk, meta in zip(chunks, metadatas):
        key = meta.get('title', '') + meta.get('source', '')
        if key not in seen:
            seen.add(key)
            clean_chunks.append(chunk)
            clean_metas.append(meta)
    return clean_chunks, clean_metas


def build_context(chunks, metadatas, max_chunk_len=300):
    """Build a clean, ranked context string with trimmed chunks."""
    context = ""
    for i, (chunk, meta) in enumerate(zip(chunks, metadatas)):
        # Trim chunk to avoid token waste
        trimmed = chunk.strip()[:max_chunk_len]
        if len(chunk.strip()) > max_chunk_len:
            trimmed += "..."

        context += (
            f"[{i+1}] {meta.get('source', '').upper()} | "
            f"{meta.get('published', '')[:10]}\n"
            f"Title: {meta.get('title', '')}\n"
            f"{trimmed}\n\n"
        )
    return context.strip()

def detect_time_intent(query):
    query_lower = query.lower()
    if any(word in query_lower for word in ['today', 'right now', 'just now', '24 hours', '24h']):
        return "today"
    if any(phrase in query_lower for phrase in ['this week', 'past week', 'last week',
                                                  'last 7 days', 'latest', 'recent',
                                                  'new', 'newest']):
        return "7d"
    if any(phrase in query_lower for phrase in ['this month', 'past month', 'last month',
                                                  'last 30 days']):
        return "30d"
    return None


def detect_source_intent(query):
    query_lower = query.lower()
    if any(w in query_lower for w in ['hn', 'hackernews', 'hacker news']):
        return "hackernews"
    if 'arxiv' in query_lower or 'research papers' in query_lower or 'paper' in query_lower:
        return "arxiv"
    if 'reddit' in query_lower:
        return "reddit"
    if any(w in query_lower for w in ['github', 'repo', 'trending']):
        return "github"
    if 'google news' in query_lower or 'gnews' in query_lower:
        return "googlenews"
    return None


def detect_query_intent(query):
    query_lower = query.lower()
    if any(w in query_lower for w in ['summarize', 'summary', 'explain', 'breakthrough', 'what is', 'how does']):
        return "SUMMARY_QUERY"
    if detect_source_intent(query):
        return "SOURCE_QUERY"
    return "TREND_QUERY"

def ask_llm(query, chunks, metadatas, intent="TREND_QUERY"):
    # Deduplicate first
    chunks, metadatas = deduplicate_chunks(chunks, metadatas)
    context = build_context(chunks, metadatas)

    structures = {
        "SUMMARY_QUERY": """\
🔍 Key Developments
- <finding 1>
- <finding 2>
- <finding 3>

💡 Why It Matters
- <practical impact: cost, speed, or real-world use>
- <who benefits and how>""",

        "SOURCE_QUERY": """\
📌 Top Results
- <Title> — <SOURCE>
  <1–2 sentence summary of what it covers>

- <Title> — <SOURCE>
  <1–2 sentence summary of what it covers>""",

        "TREND_QUERY": """\
🔍 Key Trends
- <trend 1 with brief context>
- <trend 2 with brief context>

📌 What's Happening
- <concrete event or release>
- <concrete event or release>

💡 Why It Matters
- <real-world impact — cost, adoption, disruption>

🧾 Bottom Line
<2–3 sentences synthesizing the overall picture>"""
    }

    structure = structures.get(intent, structures["TREND_QUERY"])

    prompt = f"""You are a concise, insightful Tech News Analyst.

QUERY: {query}

CONTEXT (ranked by relevance):
{context}

RULES:
- Use ONLY information from the context above. Never invent facts.
- Follow the output structure exactly. Do not add extra sections or labels.
- Replace all <placeholder> text with real content from the context.
- Be specific: name technologies, companies, numbers where available.
- Do not say "According to [source]" — just state the insight directly.
- If the context lacks enough info for a section, skip that bullet rather than guessing.

OUTPUT FORMAT:
{structure}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1200,  # bumped up for richer answers
        temperature=0.4   # lower = more factual, less rambling
    )

    return response.choices[0].message.content