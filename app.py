"""
Week 5/6 polish: Streamlit web interface for the AI/ML tutor RAG chatbot,
with streaming responses, custom theming, a sidebar, and example questions.

Reuses the retrieval/generation logic from rag_pipeline.py rather than
duplicating it -- this file is purely the UI layer on top of that pipeline.
"""

import streamlit as st
from sentence_transformers import SentenceTransformer

from collect_data import TOPICS
from rag_pipeline import (
    EMBEDDING_MODEL_NAME,
    generate_answer_stream,
    get_citations,
    load_data,
    retrieve,
)

USER_AVATAR = "🧑‍💻"
ASSISTANT_AVATAR = "🎓"
EXAMPLE_QUESTIONS = [
    "What is RAG?",
    "Explain backpropagation",
    "What is overfitting?",
    "What is LangChain?",
]

st.set_page_config(page_title="AI/ML Tutor", page_icon="🎓")

# Custom font + heading color, layered on top of the base theme set in
# .streamlit/config.toml (Streamlit's theme system only supports 3 built-in
# font choices, so a custom font like this needs a CSS override).
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }
    h1, h2, h3 {
        color: #C4B5FD;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_pipeline():
    """Loads the chunks, FAISS index, and embedding model exactly once per
    server session, instead of on every rerun (which Streamlit would
    otherwise trigger on every single chat message)."""
    chunks, index = load_data()
    embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return chunks, index, embedder


chunks, index, embedder = load_pipeline()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("🎓 AI/ML Tutor")
    st.caption("A RAG-powered chatbot built on Wikipedia AI/ML sources.")

    with st.expander(f"📚 Topics covered ({len(TOPICS)})"):
        for topic in sorted(TOPICS):
            st.caption(topic)

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Built by Sameeksha Gopawar")
    st.markdown("[GitHub repo](https://github.com/SameekshaGopawar/ai-ml-tutor-chatbot)")

st.title("🎓 AI/ML Engineering Tutor")
st.caption("Ask me about machine learning, deep learning, NLP, RAG, and related AI/ML topics.")

# Re-display every past message so the conversation stays visible after each rerun.
for message in st.session_state.messages:
    avatar = USER_AVATAR if message["role"] == "user" else ASSISTANT_AVATAR
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# Figure out the current question (if any) *before* deciding whether to show
# the example buttons -- otherwise they'd flash alongside the very first
# question's answer, since a rerun triggered by a button click still starts
# this script with an empty message list.
question = st.chat_input("Ask a question about AI/ML...")
if not question and "pending_question" in st.session_state:
    question = st.session_state.pop("pending_question")

# Example questions as an onboarding aid, shown only before the first message
# and only when a question isn't already being submitted this run.
if not st.session_state.messages and not question:
    st.markdown("**Try asking:**")
    cols = st.columns(len(EXAMPLE_QUESTIONS))
    for col, example in zip(cols, EXAMPLE_QUESTIONS):
        if col.button(example, use_container_width=True):
            st.session_state.pending_question = example
            st.rerun()

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(question)

    with st.chat_message("assistant", avatar=ASSISTANT_AVATAR):
        retrieved = retrieve(question, chunks, index, embedder)
        # st.write_stream consumes the generator, renders text as it arrives,
        # and returns the full concatenated string once streaming finishes.
        answer = st.write_stream(generate_answer_stream(question, retrieved))

        citations = get_citations(retrieved)
        if citations:
            with st.expander("📖 Sources"):
                for i, (title, url, snippet) in enumerate(citations, start=1):
                    st.markdown(f"**[{i}] [{title}]({url})**")
                    st.caption(f'"{snippet}"')

    st.session_state.messages.append({"role": "assistant", "content": answer})
