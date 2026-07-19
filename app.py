"""
Week 5/6 polish: Streamlit web interface for the AI/ML tutor RAG chatbot,
with streaming responses, custom theming, a sidebar, and example questions.

Reuses the retrieval/generation logic from rag_pipeline.py rather than
duplicating it -- this file is purely the UI layer on top of that pipeline.
"""

import streamlit as st
from sentence_transformers import SentenceTransformer

from rag_pipeline import (
    EMBEDDING_MODEL_NAME,
    NO_ANSWER_PHRASE,
    generate_answer_stream,
    get_citations,
    is_relevant,
    load_data,
    retrieve,
)

USER_AVATAR = "🧑‍💻"
ASSISTANT_AVATAR = "🎓"
# (prompt text, accent color) -- each card gets a subtle color tied to its
# purpose (quiz, learn, code, test, compare, roadmap) rather than one flat color.
EXAMPLE_QUESTIONS = [
    ("🧠 Quiz me on RAG", "#8B5CF6"),
    ("🎯 Test my Deep Learning knowledge", "#F59E0B"),
    ("📖 Teach me Transformers from scratch", "#3B82F6"),
    ("💻 Explain Backpropagation with code", "#10B981"),
    ("🤔 Compare CNN vs RNN", "#06B6D4"),
    ("📚 Recommend what I should learn next", "#EC4899"),
]
UNSUPPORTED_TOPIC_SUGGESTIONS = ["Transformers", "CNN", "BERT", "RAG", "Autoencoders"]

# Topics grouped by subject area for a more organized sidebar, rather than
# one long alphabetical list. Every title here must match a real entry in
# collect_data.py's TOPICS list.
TOPIC_CATEGORIES = {
    "Core Machine Learning": [
        "Machine learning", "Supervised learning", "Unsupervised learning",
        "Semi-supervised learning", "Overfitting", "Regularization (mathematics)",
        "Bias-variance tradeoff", "Feature engineering", "Hyperparameter (machine learning)",
        "Ensemble learning", "Transfer learning", "Data augmentation",
    ],
    "Deep Learning & Neural Networks": [
        "Deep learning", "Artificial neural network", "Backpropagation",
        "Gradient descent", "Convolutional neural network", "Recurrent neural network",
        "Long short-term memory", "Batch normalization", "Autoencoder",
        "Generative adversarial network",
    ],
    "NLP, LLMs & Generative AI": [
        "Natural language processing", "Large language model",
        "Generative pre-trained transformer", "Word embedding",
        "Attention (machine learning)", "Transformer (deep learning architecture)",
        "Fine-tuning (deep learning)",
    ],
    "RAG & AI Engineering Tools": [
        "Retrieval-augmented generation", "Prompt engineering", "Vector database", "LangChain",
    ],
    "Reinforcement Learning & Ethics": [
        "Reinforcement learning", "Explainable artificial intelligence",
    ],
}

st.set_page_config(page_title="AI/ML Tutor", page_icon="🎓")

# Our custom colors in .streamlit/config.toml replace Streamlit's built-in
# light/dark switcher, so light/dark is handled manually here instead via a
# session_state flag + CSS custom properties (theme tokens).
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

# Dark tokens are measured directly from Streamlit's current native rendering,
# so toggling dark mode causes zero visual change from before. Light tokens
# are a separate, intentionally-designed palette -- not an inverted dark theme.
if st.session_state.dark_mode:
    tokens = {
        "bg": "#0E1117", "sidebar-bg": "#1E2130", "card-bg": "#232738",
        "input-bg": "transparent", "text-primary": "#FAFAFA", "text-secondary": "#FAFAFA",
        "border": "rgba(250, 250, 250, 0.2)",
    }
    border_override = ""  # dark keeps its existing native border styling, untouched
else:
    tokens = {
        "bg": "#FFFFFF", "sidebar-bg": "#F5F5F7", "card-bg": "#FFFFFF",
        "input-bg": "#FFFFFF", "text-primary": "#0E1117", "text-secondary": "#6B7280",
        "border": "#E5E7EB",
    }
    border_override = """
    [data-testid="stButton"] button, [data-testid="stTextInput"] input, [data-testid="stExpander"] {
        border: 1px solid var(--border) !important;
    }
    """

theme_vars = "\n".join(f"--{name}: {value};" for name, value in tokens.items())

# Custom font + heading color, layered on top of the base theme set in
# .streamlit/config.toml (Streamlit's theme system only supports 3 built-in
# font choices, so a custom font like this needs a CSS override).
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

    :root {{
        {theme_vars}
    }}

    html, body, [class*="css"] {{
        font-family: 'Poppins', sans-serif;
    }}
    h1, h2, h3 {{
        color: #60A5FA !important; /* lighter tint of the primary blue accent, works on both themes */
    }}

    [data-testid="stAppViewContainer"], [data-testid="stApp"], [data-testid="stHeader"] {{
        background-color: var(--bg) !important;
        color: var(--text-primary) !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: var(--sidebar-bg) !important;
    }}
    [data-testid="stMarkdownContainer"], [data-testid="stChatMessageContent"] {{
        color: var(--text-primary) !important;
    }}
    [data-testid="stCaptionContainer"] {{
        color: var(--text-secondary) !important;
    }}

    /* Buttons (example prompt cards, Clear conversation) -- card background from
       theme tokens; the purple/orange/blue/green/cyan/pink accent border stays
       fixed across both themes (overridden per-card below), with a gentle
       lift/shadow on hover. */
    [data-testid="stButton"] button {{
        background-color: var(--card-bg) !important;
        color: var(--text-primary) !important;
        border-left: 3px solid #8B5CF6;
        transition: border-color 0.15s ease, color 0.15s ease,
                    transform 0.15s ease, box-shadow 0.15s ease;
    }}
    /* Button label text -- Streamlit wraps it in its own markdown <p>, which
       needs a more specific selector than the generic rule above to win. */
    [data-testid="stButton"] button [data-testid="stMarkdownContainer"] p {{
        color: var(--text-primary) !important;
    }}
    [data-testid="stButton"] button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.25);
        filter: brightness(1.15);
    }}

    /* Per-card accent colors, keyed to each example prompt's purpose (fixed
       across themes, per design -- these are not theme tokens). */
    .st-key-card_0 [data-testid="stButton"] button {{ border-left-color: #8B5CF6; }}
    .st-key-card_1 [data-testid="stButton"] button {{ border-left-color: #F59E0B; }}
    .st-key-card_2 [data-testid="stButton"] button {{ border-left-color: #3B82F6; }}
    .st-key-card_3 [data-testid="stButton"] button {{ border-left-color: #10B981; }}
    .st-key-card_4 [data-testid="stButton"] button {{ border-left-color: #06B6D4; }}
    .st-key-card_5 [data-testid="stButton"] button {{ border-left-color: #EC4899; }}

    /* Search bar / topic panel input field. */
    [data-testid="stTextInput"] input {{
        background-color: var(--input-bg) !important;
        color: var(--text-primary) !important;
    }}
    [data-testid="stTextInput"] input:focus {{
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 1px #3B82F6 !important;
    }}

    /* Topics Covered panel. */
    [data-testid="stExpander"] {{
        background-color: var(--card-bg) !important;
    }}
    [data-testid="stExpander"] summary:hover {{
        color: #3B82F6;
    }}

    {border_override}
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
    st.toggle("🌙 Dark mode", key="dark_mode")
    st.caption("AI/ML tutor powered by Retrieval-Augmented Generation (RAG) using a curated knowledge base.")

    total_topics = sum(len(topics) for topics in TOPIC_CATEGORIES.values())
    st.badge(f"Built on a curated AI/ML knowledge base ({total_topics} topics)", icon="📚", color="blue")

    with st.expander(f"📚 Topics Covered ({total_topics})"):
        search = st.text_input("Search topics", placeholder="🔍 Search topics...", label_visibility="collapsed")
        query = search.strip().lower()

        found_any = False
        for category, topics in TOPIC_CATEGORIES.items():
            matched = [t for t in topics if query in t.lower()] if query else topics
            if matched:
                found_any = True
                st.markdown(f":violet[**{category}**]")
                for topic in matched:
                    st.caption(topic)

        if query and not found_any:
            st.caption("No matching topic found.")

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Built by Sameeksha Gopawar")
    st.markdown("[GitHub repo](https://github.com/SameekshaGopawar/ai-ml-tutor-chatbot)")

st.title("🎓 AI/ML Engineering Tutor")
st.caption("Learn AI concepts, test your knowledge, and get explanations with code examples.")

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
    for row_start in range(0, len(EXAMPLE_QUESTIONS), 3):
        row = list(enumerate(EXAMPLE_QUESTIONS[row_start:row_start + 3], start=row_start))
        cols = st.columns(3)
        for col, (i, (example, _color)) in zip(cols, row):
            with col:
                # Each card's own container gets a stable "st-key-card_N" class,
                # which the CSS above uses to give it its own accent color.
                with st.container(key=f"card_{i}"):
                    # Strip the leading emoji when sending the actual question to the model.
                    clean_question = example.split(" ", 1)[1]
                    if st.button(example, use_container_width=True):
                        st.session_state.pending_question = clean_question
                        st.rerun()

MAX_HISTORY_MESSAGES = 6  # last 3 user/assistant exchanges -- keeps prompts from growing unbounded

if question:
    # Capture prior turns *before* appending the current question, so the
    # model gets real conversation memory (e.g. "was I correct?" can now
    # refer back to what it just asked/you just answered).
    history = st.session_state.messages[-MAX_HISTORY_MESSAGES:]

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(question)

    with st.chat_message("assistant", avatar=ASSISTANT_AVATAR):
        retrieved = retrieve(question, chunks, index, embedder)
        # A placeholder lets us overwrite the streamed text afterward if it
        # turns out to be an unanswered/unsupported-topic response.
        placeholder = st.empty()
        with placeholder:
            answer = st.write_stream(generate_answer_stream(question, retrieved, history=history))

        if NO_ANSWER_PHRASE in answer.lower():
            suggestions = "\n".join(f"- {t}" for t in UNSUPPORTED_TOPIC_SUGGESTIONS)
            answer = (
                "This topic isn't currently available in my knowledge base.\n\n"
                f"Here are some topics I can help with:\n{suggestions}\n\n"
                "Browse the **📚 Topics Covered** panel in the sidebar for the full list."
            )
            placeholder.markdown(answer)
        elif is_relevant(retrieved):
            citations = get_citations(retrieved)
            if citations:
                with st.expander("📖 Sources"):
                    for i, (title, url, snippet) in enumerate(citations, start=1):
                        st.markdown(f"**[{i}] [{title}]({url})**")
                        st.caption(f'"{snippet}"')

    st.session_state.messages.append({"role": "assistant", "content": answer})

    # Auto-scroll to the latest response so users don't have to scroll manually.
    # Streamlit's actual scrolling element is stAppScrollToBottomContainer --
    # not the window/body, which never scrolls in this layout.
    st.components.v1.html(
        """<script>
        var el = window.parent.document.querySelector('[data-testid="stAppScrollToBottomContainer"]');
        if (el) { el.scrollTop = el.scrollHeight; }
        </script>""",
        height=0,
    )
