import os
import sys
sys.path.append(os.path.abspath("."))

import streamlit as st
from retriever.retriever import retrieve
from llm.groq_llm import ask_llm
from pipeline.chunker import create_chunks_of_docs
from pipeline.embedder import store_chunks
from fetchers.arxiv_fetcher import get_arxiv_papers

# page config
st.set_page_config(
    page_title="TechPulse",
    page_icon="⚡",
    layout="wide"
)

# header
st.title("⚡ TechPulse")
st.caption("Stay ahead of everything in tech — AI, startups, software, gadgets")
st.divider()

# sidebar
with st.sidebar:
    st.markdown("### 🌐 Default Topics")
    st.caption("Indexed automatically every day")
    default_topics = [
        "LLMs", "Computer Vision", "Diffusion Models",
        "Reinforcement Learning", "Cybersecurity",
        "Cloud Computing", "Software Engineering",
        "Tech Startups", "Consumer Electronics"
    ]
    for topic in default_topics:
        st.markdown(f"✅ {topic}")

    st.divider()

    st.markdown("### 🔍 Add Your Own Topic")
    custom_topic = st.text_input(
        "Type any topic:",
        placeholder="e.g. quantum computing"
    )

    if st.button("Fetch & Index", type="primary"):
        if custom_topic:
            with st.status(f"Fetching '{custom_topic}'...") as status:
                st.write("Fetching from ArXiv...")
                papers = get_arxiv_papers(
                    query=custom_topic,
                    max_results=5
                )
                st.write(f"Found {len(papers)} papers")

                st.write("Chunking and embedding...")
                chunks = create_chunks_of_docs(papers)
                store_chunks(chunks)

                status.update(
                    label=f"✅ '{custom_topic}' indexed!",
                    state="complete"
                )
            st.success(f"Added content about '{custom_topic}'")
        else:
            st.warning("Please enter a topic first")

    st.divider()

    st.markdown("### ⏱️ Schedule")
    st.caption("🔄 HackerNews — every 2 hours")
    st.caption("📄 ArXiv — every 24 hours")

    st.divider()

    st.markdown("### 📅 Search Range")
    n_results = st.slider(
        "Results to retrieve",
        min_value=3,
        max_value=10,
        value=8
    )

# main area
col1, col2 = st.columns([2, 1])
with col1:
    st.markdown("### 💬 Ask anything about tech")
with col2:
    st.markdown("### 💡 Try these")

# example buttons
examples = [
    "What's new in LLMs this week?",
    "Latest computer vision papers",
    "What are developers building with AI?",
    "Any news about tech startups today?",
    "What's trending in cybersecurity?",
    "New open source AI tools"
]

cols = st.columns(3)
for i, example in enumerate(examples):
    if cols[i % 3].button(example, use_container_width=True):
        st.session_state.query = example

# query input
query = st.text_input(
    "Your question:",
    value=st.session_state.get("query", ""),
    placeholder="e.g. What's new in AI today?",
    label_visibility="collapsed"
)

# answer + sources — all inside if query block
if query:
    with st.spinner("🔍 Searching through latest tech news..."):
        chunks, metas = retrieve(query, n_results=n_results)
        answer = ask_llm(query, chunks, metas)

    # strip SOURCES section from LLM answer
    if "SOURCES:" in answer:
        answer_text = answer.split("SOURCES:")[0]
    else:
        answer_text = answer

    # display answer
    st.markdown("### 📝 Answer")
    st.markdown(answer_text.strip())

    # display sources from metadata — always accurate
    st.markdown("### 📚 Sources")
    seen = set()
    for meta in metas:
        if meta['title'] in seen:
            continue
        seen.add(meta['title'])

        with st.container():
            col1, col2, col3 = st.columns([4, 1, 1])
            with col1:
                st.markdown(f"**{meta['title']}**")
                st.caption(f"📅 {meta['published'][:10]}")
            with col2:
                if meta['source'].upper() == "ARXIV":
                    st.markdown("🔬 ArXiv")
                else:
                    st.markdown("📰 HackerNews")
            with col3:
                link = meta.get('link', '')
                if link and link != 'N/A':
                    st.link_button("Open →", link)
                else:
                    st.caption("No link")
            st.divider()

# footer
st.markdown("---")
st.caption("TechPulse — Powered by ArXiv, HackerNews, Groq LLaMA, ChromaDB")