# TechPulse — Main Streamlit App
# Clean 4-tab UI: Research | News | Community | GitHub Trending
# Plus Ask AI search bar at the top for RAG queries
#
# Tab 1 (Research): Top ArXiv papers, sorted by recency
# Tab 2 (News): HN + RSS headlines, sorted by recency
# Tab 3 (Community): Reddit discussions
# Tab 4 (GitHub): Trending repos with stars

import os
import sys
from datetime import datetime, timedelta
sys.path.append(os.path.abspath("."))

import streamlit as st
from retriever.retriever import retrieve
from llm.groq_llm import ask_llm, detect_time_intent, detect_source_intent, detect_query_intent
from pipeline.chunker import create_chunks_of_docs
from pipeline.embedder import store_chunks, collection
from pipeline.trending import get_docs_by_source, get_stats, get_last_updated
from fetchers.gnews_fetcher import get_google_news


def _doc_matches_filters(doc, time_filter=None, source_filter=None):
    """Return True when a freshly fetched doc satisfies active filters."""
    if source_filter and doc.get("source", "").lower() != source_filter.lower():
        return False

    if not time_filter:
        return True

    try:
        published_dt = datetime.fromisoformat(doc.get("published", ""))
    except Exception:
        return False

    now = datetime.now()
    if time_filter == "today":
        cutoff = now - timedelta(days=1)
    elif time_filter == "7d":
        cutoff = now - timedelta(days=7)
    elif time_filter == "30d":
        cutoff = now - timedelta(days=30)
    else:
        return True

    return published_dt >= cutoff


def _docs_to_search_payload(documents, limit=8):
    """Adapt fetched docs into retriever-like chunks/metas/distances."""
    docs = documents[:limit]
    chunks = [f"{doc.get('title', '')}\n\n{doc.get('summary', '')}".strip() for doc in docs]
    metas = docs
    distances = [0.95] * len(docs)
    return chunks, metas, distances


# ============================
# PAGE CONFIG
# ============================
st.set_page_config(
    page_title="TechPulse",
    page_icon="⚡",
    layout="wide"
)


# ============================
# HEADER
# ============================
col_title, col_stats = st.columns([2, 3])

with col_title:
    st.title("⚡ TechPulse")
    st.caption("Your AI-powered tech intelligence feed")

with col_stats:
    # live stats from the database
    stats = get_stats()
    total = collection.count()
    last_updated = get_last_updated()

    st.markdown(f"**{total} chunks** across {len(stats)} sources")

    # show source counts
    source_icons = {
        "arxiv": "📄", "hackernews": "🔥", "googlenews": "📰",
        "techcrunch": "🌐", "theverge": "🌐", "arstechnica": "🌐",
        "github": "🐙", "reddit": "💬"
    }
    stat_parts = [f"{source_icons.get(s, '📄')} {c} {s}" for s, c in
                  sorted(stats.items(), key=lambda x: x[1], reverse=True)]
    st.caption(" • ".join(stat_parts[:6]))
    st.caption(f"⏰ Last updated: {last_updated}")

st.divider()


# ============================
# ASK AI — Search Bar
# ============================
st.markdown("### 🤖 Ask AI anything about tech")

# example buttons
examples = [
    "What's new in LLMs?",
    "Oracle layoffs",
    "Latest cybersecurity news",
    "New open source AI tools"
]

ex_cols = st.columns(len(examples))
for i, ex in enumerate(examples):
    if ex_cols[i].button(ex, key=f"ex_{i}", use_container_width=True):
        st.session_state.query = ex

# search input
query = st.text_input(
    "Search:",
    value=st.session_state.get("query", ""),
    placeholder="e.g. What's new in AI today? / Oracle layoffs / axios hack",
    label_visibility="collapsed"
)

# show answer if query exists
if query:
    with st.spinner("🔍 Searching..."):
        time_filter = detect_time_intent(query)
        source_filter = detect_source_intent(query)
        query_intent = detect_query_intent(query)

        chunks, metas, distances = retrieve(query, n_results=8, time_filter=time_filter, source_filter=source_filter)

        # auto-fetch if not enough results
        # ONLY if we aren't explicitly asking for a non-Google source
        if len(chunks) < 3 and source_filter in [None, "googlenews"]:
            with st.status("📰 Fetching fresh news...") as fetch_status:
                gnews_results = get_google_news(query=query, max_results=10)
                if gnews_results:
                    new_chunks = create_chunks_of_docs(gnews_results)
                    store_chunks(new_chunks)
                    chunks, metas, distances = retrieve(query, n_results=8, time_filter=time_filter, source_filter=source_filter)
                    if not chunks:
                        fallback_docs = [
                            doc for doc in gnews_results
                            if _doc_matches_filters(
                                doc,
                                time_filter=time_filter,
                                source_filter=source_filter
                            )
                        ]
                        if fallback_docs:
                            chunks, metas, distances = _docs_to_search_payload(fallback_docs, limit=8)
                    fetch_status.update(label=f"✅ Fetched {len(gnews_results)} articles", state="complete")
                else:
                    fetch_status.update(label="⚠️ No articles found", state="complete")

    if chunks:
        # --- confidence badge ---
        avg_dist = sum(distances) / len(distances) if distances else 1.3
        if avg_dist < 1.0:
            confidence_badge = "🟢 **Strong match**"
        elif avg_dist < 1.3:
            confidence_badge = "🟡 **Limited results**"
        else:
            confidence_badge = "🔴 **No match**"

        if avg_dist >= 1.3:
            # Fallback Display: Skip LLM, show raw sources
            st.warning("🟡 Limited relevance for your query. \n\n🔎 **Showing latest available tech news:**")
            
            seen = set()
            for meta in metas:
                if meta['title'] in seen:
                    continue
                seen.add(meta['title'])

                c1, c2, c3 = st.columns([5, 1, 1])
                with c1:
                    st.markdown(f"**{meta['title']}**")
                    st.caption(meta.get('summary', '')[:120] + "...")
                with c2:
                    src = meta.get('source', '').lower()
                    icons = {"arxiv": "🔬 ArXiv", "hackernews": "🔥 HN", "googlenews": "📰 GNews",
                             "github": "🐙 GitHub", "reddit": "💬 Reddit"}
                    st.caption(icons.get(src, f"📄 {src}"))
                    st.caption(f"📅 {meta.get('published', '')[:10]}")
                with c3:
                    link = meta.get('link', '')
                    if link and link.strip():
                        st.link_button("Open →", link)
                st.divider()
        else:
            # Strong/Limited Match: Call LLM
            answer = ask_llm(query, chunks, metas, intent=query_intent)

            # strip SOURCES section if LLM accidentally adds one
            if "SOURCES:" in answer:
                answer = answer.split("SOURCES:")[0]

            ans_col, badge_col = st.columns([5, 2])
            with ans_col:
                st.markdown("#### 📝 Answer")
            with badge_col:
                st.markdown(f"<div style='padding-top:0.6rem'>{confidence_badge}</div>",
                            unsafe_allow_html=True)

            st.markdown(answer.strip())

            # source cards
            st.markdown("#### 📚 Sources")
            seen = set()
            for meta in metas:
                if meta['title'] in seen:
                    continue
                seen.add(meta['title'])

                c1, c2, c3 = st.columns([5, 1, 1])
                with c1:
                    st.markdown(f"**{meta['title']}**")
                with c2:
                    src = meta.get('source', '').lower()
                    icons = {"arxiv": "🔬 ArXiv", "hackernews": "🔥 HN", "googlenews": "📰 GNews",
                             "github": "🐙 GitHub", "reddit": "💬 Reddit"}
                    st.caption(icons.get(src, f"📄 {src}"))
                    st.caption(f"📅 {meta.get('published', '')[:10]}")
                with c3:
                    link = meta.get('link', '')
                    if link and link.strip():
                        st.link_button("Open →", link)
                st.divider()
    else:
        st.warning("⚠️ No tech news found matching your time or source filters.")

st.divider()


# ============================
# 4 CONTENT TABS
# ============================
tab1, tab2, tab3, tab4 = st.tabs(["🧠 Research", "📰 News", "🔥 Community", "⭐ GitHub Trending"])


# --- TAB 1: RESEARCH (ArXiv) ---
with tab1:
    st.markdown("### 🧠 Research Papers")
    st.caption("Top AI/ML papers from ArXiv — sorted by recency")

    papers = get_docs_by_source(sources=["arxiv"], limit=10)

    if papers:
        for doc in papers:
            with st.container():
                c1, c2 = st.columns([5, 1])
                with c1:
                    st.markdown(f"**{doc['title']}**")
                    st.caption(doc.get('summary', '')[:200])
                with c2:
                    st.caption(f"📅 {doc.get('published', '')[:10]}")
                    link = doc.get('link', '')
                    if link and link.strip():
                        st.link_button("Open →", link, key=f"arxiv_{hash(doc['title'])}")
                st.divider()
    else:
        st.info("No research papers yet. Run the scheduler to fetch ArXiv papers.")


# --- TAB 2: NEWS (HN + RSS + Google News) ---
with tab2:
    st.markdown("### 📰 Tech News")
    st.caption("Top headlines from HackerNews, Google News, TechCrunch, The Verge, Ars Technica")

    news_sources = ["hackernews", "googlenews", "techcrunch", "theverge", "arstechnica"]
    news = get_docs_by_source(sources=news_sources, limit=15)

    if news:
        for doc in news:
            with st.container():
                c1, c2, c3 = st.columns([5, 1, 1])
                with c1:
                    st.markdown(f"**{doc['title']}**")
                    st.caption(doc.get('summary', '')[:150])
                with c2:
                    src = doc.get('source', '').lower()
                    icons = {"hackernews": "🔥 HN", "googlenews": "📰 GNews",
                             "techcrunch": "🌐 TC", "theverge": "🌐 Verge",
                             "arstechnica": "🌐 Ars"}
                    st.caption(icons.get(src, f"📄 {src}"))
                    st.caption(f"📅 {doc.get('published', '')[:10]}")
                with c3:
                    link = doc.get('link', '')
                    if link and link.strip():
                        st.link_button("Open →", link, key=f"news_{hash(doc['title'])}")
                st.divider()
    else:
        st.info("No news articles yet. Run the scheduler or search in Ask AI to fetch data.")


# --- TAB 3: COMMUNITY (Reddit) ---
with tab3:
    st.markdown("### 🔥 Community Discussions")
    st.caption("Top discussions from r/MachineLearning, r/technology, r/programming")

    reddit_posts = get_docs_by_source(sources=["reddit"], limit=15)

    if reddit_posts:
        for doc in reddit_posts:
            with st.container():
                c1, c2 = st.columns([5, 1])
                with c1:
                    st.markdown(f"**{doc['title']}**")
                    st.caption(doc.get('summary', '')[:150])
                with c2:
                    st.caption(f"💬 Reddit")
                    st.caption(f"📅 {doc.get('published', '')[:10]}")
                    link = doc.get('link', '')
                    if link and link.strip():
                        st.link_button("Open →", link, key=f"reddit_{hash(doc['title'])}")
                st.divider()
    else:
        st.info("No Reddit posts yet. Run the scheduler to fetch Reddit data.")


# --- TAB 4: GITHUB TRENDING ---
with tab4:
    st.markdown("### ⭐ GitHub Trending")
    st.caption("Trending repositories today — what developers are building")

    repos = get_docs_by_source(sources=["github"], limit=15)

    if repos:
        for doc in repos:
            with st.container():
                c1, c2 = st.columns([5, 1])
                with c1:
                    # repo name as title
                    st.markdown(f"**{doc['title']}**")
                    # description (from summary)
                    st.caption(doc.get('summary', '')[:200])
                with c2:
                    st.caption("🐙 GitHub")
                    link = doc.get('link', '')
                    if link and link.strip():
                        st.link_button("Open →", link, key=f"gh_{hash(doc['title'])}")
                st.divider()
    else:
        st.info("No GitHub repos yet. Run the scheduler to fetch trending repos.")


# ============================
# FOOTER
# ============================
st.markdown("---")
st.caption("TechPulse — Powered by ArXiv, HackerNews, Google News, RSS, GitHub, Reddit, Groq LLaMA, ChromaDB")
