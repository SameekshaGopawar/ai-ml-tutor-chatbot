"""
Week 5: Streamlit web interface for the AI/ML tutor RAG chatbot.

Reuses the retrieval/generation logic from rag_pipeline.py rather than
duplicating it -- this file is purely the UI layer on top of that pipeline.
"""

import streamlit as st
from sentence_transformers import SentenceTransformer

from rag_pipeline import EMBEDDING_MODEL_NAME, answer_question_data, load_data

st.set_page_config(page_title="AI/ML Tutor", page_icon="🎓")


@st.cache_resource
def load_pipeline():
    """Loads the chunks, FAISS index, and embedding model exactly once per
    server session, instead of on every rerun (which Streamlit would
    otherwise trigger on every single chat message)."""
    chunks, index = load_data()
    embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return chunks, index, embedder


st.title("🎓 AI/ML Engineering Tutor")
st.caption("Ask me about machine learning, deep learning, NLP, RAG, and related AI/ML topics.")

chunks, index, embedder = load_pipeline()

# session_state persists the chat history across Streamlit's reruns.
if "messages" not in st.session_state:
    st.session_state.messages = []

# Re-display every past message so the conversation stays visible after each rerun.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# st.chat_input renders a chat-style text box pinned to the bottom of the page.
question = st.chat_input("Ask a question about AI/ML...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, citations = answer_question_data(question, chunks, index, embedder)

        st.markdown(answer)

        if citations:
            with st.expander("Sources"):
                for i, (title, url, snippet) in enumerate(citations, start=1):
                    st.markdown(f"**[{i}] [{title}]({url})**")
                    st.caption(f'"{snippet}"')

    st.session_state.messages.append({"role": "assistant", "content": answer})
