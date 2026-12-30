"""
Week 4: RAG pipeline using FAISS for retrieval and GPT-4-tier generation.

query -> embed -> FAISS similarity search over indexed chunk embeddings
      -> stuff top matches into a prompt -> GPT-4o-mini (via OpenAI API) generates an answer
"""

import json
import os
import re
import sys

import faiss
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from sentence_transformers import SentenceTransformer

from collect_data import TOPICS, slugify

load_dotenv()  # reads OPENAI_API_KEY (and anything else) out of .env into the environment

CHUNKS_PATH = "data/processed/chunks.jsonl"
INDEX_PATH = "data/processed/chunks.index"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
GENERATION_MODEL_NAME = "gpt-4o-mini"

# Maps a chunk's "source" slug (e.g. "overfitting") back to its real
# Wikipedia title (e.g. "Overfitting"), so citations can show a proper
# title and a real, clickable, verifiable URL.
SOURCE_TITLES = {slugify(title): title for title in TOPICS}


def wikipedia_url(title: str) -> str:
    return "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")

TOP_K = 4
RETRIEVAL_CANDIDATES = 10
MAX_CHUNKS_PER_SOURCE = 2

# Below this similarity score, retrieved chunks are treated as unrelated noise
# rather than real context -- short conversational replies like "yes" or
# "continue" score ~0.17-0.32 here, while genuine factual questions score
# ~0.6-0.8+, so 0.4 cleanly separates the two.
RELEVANCE_THRESHOLD = 0.4

SYSTEM_PROMPT = """You are a friendly, patient AI/ML tutor helping a student who is new to machine learning.

Rules:
- Explain in simple, plain language a beginner can follow -- avoid unnecessary jargon.
- If you must use a technical term, briefly define it in the same sentence.
- Keep answers short: 2-4 sentences, unless the question genuinely needs more.
- Use an everyday analogy if it would help understanding.
- You can see earlier turns of this conversation -- use them naturally for follow-ups,
  acknowledgments, and conversational replies (e.g. "yes", "was I correct?", "try another
  question", "continue"). For these, rely on the conversation history and your own
  reasoning -- ignore the retrieved context below if it isn't actually relevant to a
  short reply like this.
- Only use facts from the provided Context below (and earlier conversation turns for
  follow-ups) when answering factual AI/ML questions. Never answer a factual AI/ML
  question from outside knowledge if the Context does not cover that specific concept
  (or says no closely related reference material was found).
- If the user asks a specific factual question about an AI/ML concept, algorithm, or
  topic that is not covered in the provided Context, reply ONLY with:
  "I don't know based on the given context."
- Never say "I don't know based on the given context." in response to a conversational
  reply, acknowledgment, quiz answer check (e.g. "yes", "was I correct?", "try another
  question", "continue"), or a request to keep going -- instead rely on the conversation
  history and keep the conversation going naturally.
- When explaining a concept in depth (not a quiz question, not evaluating an answer, not
  a short conversational reply), structure the answer with markdown headers, using only
  the ones that make sense: **Overview** (1-2 sentences), **Explanation** (the main
  content), **Example** (a short code or real-world example, only if it genuinely helps),
  **Key Takeaways** (2-3 bullet points). Skip this structure entirely for quiz questions,
  answer evaluations, or short conversational replies -- keep those short and natural."""

# Phrase we check for to decide whether to hide the "Sources" section in the UI --
# no point citing sources for an answer that admits it isn't grounded in any of them.
NO_ANSWER_PHRASE = "i don't know based on the given context"

USER_TEMPLATE = """Context:
{context}

Question: {question}"""

client = OpenAI()  # automatically picks up OPENAI_API_KEY from the environment


def load_data():
    with open(CHUNKS_PATH, encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]
    index = faiss.read_index(INDEX_PATH)
    return chunks, index


_CONVERSATIONAL_REPLIES = {
    "yes", "no", "ok", "okay", "yep", "nope", "sure", "thanks", "thank you",
    "continue", "next", "more", "go on", "try again", "another",
    "hi", "hello", "hey", "bye", "goodbye", "good morning", "good evening",
}
_REFERENTIAL_PATTERN = re.compile(
    r"\b(it|its|this|that|they|them|those|these|such|above|previous)\b",
    re.IGNORECASE,
)


def rewrite_query(query: str, history: list | None = None) -> str:
    """Resolves pronouns/references in multi-turn follow-up questions into a
    standalone search query for FAISS, using gpt-4o-mini only when needed."""
    if not history:
        return query
    q = query.strip()
    if not q or q.lower() in _CONVERSATIONAL_REPLIES or re.fullmatch(r"[0-9]+|[a-zA-Z]", q):
        return query
    if not _REFERENTIAL_PATTERN.search(q) and len(q.split()) >= 5:
        return query

    recent = "\n".join(f"{m['role']}: {m['content'][:250]}" for m in history[-4:])
    try:
        resp = client.chat.completions.create(
            model=GENERATION_MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Rewrite the user's latest message into a standalone search query "
                        "for an AI/ML knowledge base using the conversation history. "
                        "If it is a conversational reply (e.g. 'was I correct?', 'continue', 'yes'), "
                        "return it unchanged. Output ONLY the rewritten query."
                    ),
                },
                {"role": "user", "content": f"History:\n{recent}\n\nLatest message: {q}"},
            ],
            temperature=0.0,
            max_tokens=40,
            timeout=15.0,
        )
        rewritten = (resp.choices[0].message.content or "").strip()
        return rewritten or query
    except OpenAIError:
        return query


def retrieve(
    query: str,
    chunks: list,
    index: faiss.Index,
    embedder: SentenceTransformer,
    k: int = TOP_K,
    history: list | None = None,
):
    search_query = rewrite_query(query, history)
    # FAISS expects a 2D array of queries (even for just one) and float32 dtype.
    query_vec = embedder.encode(search_query, normalize_embeddings=True).astype("float32").reshape(1, -1)

    # Fetch a wider candidate pool from FAISS, then apply a per-source cap so
    # multi-topic / comparison queries aren't dominated by a single article.
    pool_k = min(max(k * 3, RETRIEVAL_CANDIDATES), len(chunks))
    scores, indices = index.search(query_vec, pool_k)
    candidates = [(chunks[i], float(score)) for i, score in zip(indices[0], scores[0])]

    selected = []
    overflow = []
    source_counts: dict[str, int] = {}
    for chunk, score in candidates:
        src = chunk["source"]
        if source_counts.get(src, 0) < MAX_CHUNKS_PER_SOURCE:
            selected.append((chunk, score))
            source_counts[src] = source_counts.get(src, 0) + 1
            if len(selected) == k:
                break
        else:
            overflow.append((chunk, score))

    if len(selected) < k:
        selected.extend(overflow[: k - len(selected)])

    return selected


def is_relevant(query: str, retrieved: list) -> bool:
    """Whether the retrieved chunks are an actual topical match rather than
    noise -- e.g. a short conversational reply like "yes" or "continue", or a
    single-letter/numeric quiz answer like "1" or "a".

    Domain acronyms (e.g. "CNN", "RNN", "RAG", "LLM") are NOT blocked here and
    are evaluated normally against RELEVANCE_THRESHOLD.
    """
    q = query.strip()
    if not q:
        return False
    if re.fullmatch(r"[0-9]+|[a-zA-Z]", q) or q.lower() in _CONVERSATIONAL_REPLIES:
        return False
    best_score = max((score for _, score in retrieved), default=0.0)
    return best_score >= RELEVANCE_THRESHOLD


def build_messages(query: str, retrieved: list, history: list | None = None) -> list:
    """Builds the full message list sent to the model: system prompt, then
    the plain prior conversation turns (no retrieved context re-sent for
    those -- just what was actually said, to keep prompts small), then the
    current turn's retrieved context + question."""
    if is_relevant(query, retrieved):
        formatted_chunks = []
        for idx, (chunk, _score) in enumerate(retrieved, start=1):
            title = SOURCE_TITLES.get(chunk["source"], chunk["source"])
            formatted_chunks.append(f"[Source {idx}: {title}]\n{chunk['text']}")
        context = "\n\n".join(formatted_chunks)
    else:
        # Don't hand the model weakly-related chunks for what's likely a
        # conversational reply or out-of-KB query.
        context = "(No closely related reference material was found for this message.)"
    user_message = USER_TEMPLATE.format(context=context, question=query)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": user_message})
    return messages


def generate_answer(query: str, retrieved: list, history: list | None = None) -> str:
    # The "system" message sets persona/behavior; prior turns (if any) give
    # the model memory of the conversation so far; the final "user" message
    # carries the current task (context + question).
    try:
        response = client.chat.completions.create(
            model=GENERATION_MODEL_NAME,
            messages=build_messages(query, retrieved, history),
            temperature=0.2,
            max_tokens=500,
            timeout=30.0,
        )
        return response.choices[0].message.content
    except OpenAIError as exc:
        return f"Sorry, I ran into an API error while generating a response: {exc}"


def generate_answer_stream(query: str, retrieved: list, history: list | None = None):
    """Same as generate_answer, but yields text fragments as they arrive
    instead of waiting for the full response -- used by the Streamlit app
    to show the answer 'typing' in real time via st.write_stream()."""
    try:
        stream = client.chat.completions.create(
            model=GENERATION_MODEL_NAME,
            messages=build_messages(query, retrieved, history),
            temperature=0.2,
            max_tokens=500,
            timeout=30.0,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
    except OpenAIError as exc:
        yield f"Sorry, I ran into an API error while generating a response: {exc}"


def make_snippet(text: str, max_length: int = 150) -> str:
    """Shortens a chunk's text to a short preview, stripping any contextual
    header prefix and cutting at the last whole word within max_length."""
    clean = re.sub(r"^\[Topic:[^\]]+\]\n?", "", text).strip()
    if len(clean) <= max_length:
        return clean
    return clean[:max_length].rsplit(" ", 1)[0] + "..."


def get_citations(retrieved: list) -> list:
    """Turns retrieved chunks into a deduplicated list of (title, url, snippet)
    citations, ordered by each source's best (highest) similarity score, best first.
    The snippet comes from whichever chunk scored highest for that source."""
    best_per_source = {}
    for chunk, score in retrieved:
        source = chunk["source"]
        if source not in best_per_source or score > best_per_source[source][0]:
            best_per_source[source] = (score, chunk["text"])

    ordered_sources = sorted(best_per_source, key=lambda s: best_per_source[s][0], reverse=True)

    citations = []
    for source in ordered_sources:
        _score, text = best_per_source[source]
        title = SOURCE_TITLES.get(source, source)
        citations.append((title, wikipedia_url(title), make_snippet(text)))
    return citations


# Hand-curated topic graph (related / prerequisite / next) over the 35 topics
# in collect_data.py's TOPICS list. Kept static and deterministic rather than
# LLM-generated -- cheap, predictable, and every entry is guaranteed to exist
# in the knowledge base (no risk of hallucinated topic names).
TOPIC_RELATIONSHIPS = {
    "Machine learning": {
        "related": ["Deep learning", "Supervised learning", "Unsupervised learning"],
        "prerequisites": [],
        "next": ["Supervised learning", "Unsupervised learning", "Deep learning"],
    },
    "Supervised learning": {
        "related": ["Unsupervised learning", "Overfitting", "Ensemble learning"],
        "prerequisites": ["Machine learning"],
        "next": ["Overfitting", "Bias-variance tradeoff", "Ensemble learning"],
    },
    "Unsupervised learning": {
        "related": ["Supervised learning", "Semi-supervised learning", "Autoencoder"],
        "prerequisites": ["Machine learning"],
        "next": ["Semi-supervised learning", "Autoencoder", "Feature engineering"],
    },
    "Semi-supervised learning": {
        "related": ["Supervised learning", "Unsupervised learning", "Transfer learning"],
        "prerequisites": ["Supervised learning", "Unsupervised learning"],
        "next": ["Transfer learning", "Data augmentation"],
    },
    "Overfitting": {
        "related": ["Bias-variance tradeoff", "Regularization (mathematics)", "Ensemble learning"],
        "prerequisites": ["Supervised learning"],
        "next": ["Regularization (mathematics)", "Bias-variance tradeoff", "Hyperparameter (machine learning)"],
    },
    "Regularization (mathematics)": {
        "related": ["Overfitting", "Bias-variance tradeoff", "Hyperparameter (machine learning)"],
        "prerequisites": ["Overfitting"],
        "next": ["Hyperparameter (machine learning)", "Ensemble learning"],
    },
    "Bias-variance tradeoff": {
        "related": ["Overfitting", "Regularization (mathematics)", "Ensemble learning"],
        "prerequisites": ["Supervised learning", "Overfitting"],
        "next": ["Regularization (mathematics)", "Ensemble learning"],
    },
    "Feature engineering": {
        "related": ["Data augmentation", "Overfitting", "Machine learning"],
        "prerequisites": ["Machine learning"],
        "next": ["Data augmentation", "Hyperparameter (machine learning)"],
    },
    "Hyperparameter (machine learning)": {
        "related": ["Overfitting", "Regularization (mathematics)", "Gradient descent"],
        "prerequisites": ["Machine learning"],
        "next": ["Regularization (mathematics)", "Ensemble learning"],
    },
    "Ensemble learning": {
        "related": ["Supervised learning", "Overfitting", "Bias-variance tradeoff"],
        "prerequisites": ["Supervised learning"],
        "next": ["Transfer learning", "Feature engineering"],
    },
    "Transfer learning": {
        "related": ["Fine-tuning (deep learning)", "Deep learning", "Semi-supervised learning"],
        "prerequisites": ["Deep learning"],
        "next": ["Fine-tuning (deep learning)", "Convolutional neural network"],
    },
    "Data augmentation": {
        "related": ["Feature engineering", "Overfitting", "Convolutional neural network"],
        "prerequisites": ["Machine learning"],
        "next": ["Convolutional neural network", "Generative adversarial network"],
    },
    "Deep learning": {
        "related": ["Artificial neural network", "Machine learning", "Backpropagation"],
        "prerequisites": ["Machine learning", "Artificial neural network"],
        "next": ["Artificial neural network", "Backpropagation", "Convolutional neural network"],
    },
    "Artificial neural network": {
        "related": ["Deep learning", "Backpropagation", "Gradient descent"],
        "prerequisites": ["Machine learning"],
        "next": ["Backpropagation", "Gradient descent", "Deep learning"],
    },
    "Backpropagation": {
        "related": ["Gradient descent", "Artificial neural network", "Deep learning"],
        "prerequisites": ["Artificial neural network", "Gradient descent"],
        "next": ["Gradient descent", "Batch normalization"],
    },
    "Gradient descent": {
        "related": ["Backpropagation", "Artificial neural network", "Hyperparameter (machine learning)"],
        "prerequisites": ["Artificial neural network"],
        "next": ["Backpropagation", "Batch normalization"],
    },
    "Convolutional neural network": {
        "related": ["Recurrent neural network", "Deep learning", "Data augmentation"],
        "prerequisites": ["Artificial neural network", "Deep learning"],
        "next": ["Recurrent neural network", "Batch normalization", "Transfer learning"],
    },
    "Recurrent neural network": {
        "related": ["Long short-term memory", "Convolutional neural network", "Deep learning"],
        "prerequisites": ["Artificial neural network", "Deep learning"],
        "next": ["Long short-term memory", "Attention (machine learning)"],
    },
    "Long short-term memory": {
        "related": ["Recurrent neural network", "Natural language processing", "Attention (machine learning)"],
        "prerequisites": ["Recurrent neural network"],
        "next": ["Attention (machine learning)", "Transformer (deep learning architecture)"],
    },
    "Batch normalization": {
        "related": ["Deep learning", "Gradient descent", "Convolutional neural network"],
        "prerequisites": ["Artificial neural network", "Gradient descent"],
        "next": ["Convolutional neural network", "Overfitting"],
    },
    "Autoencoder": {
        "related": ["Unsupervised learning", "Generative adversarial network", "Deep learning"],
        "prerequisites": ["Artificial neural network", "Unsupervised learning"],
        "next": ["Generative adversarial network", "Feature engineering"],
    },
    "Generative adversarial network": {
        "related": ["Autoencoder", "Deep learning", "Data augmentation"],
        "prerequisites": ["Deep learning", "Autoencoder"],
        "next": ["Autoencoder", "Data augmentation"],
    },
    "Natural language processing": {
        "related": ["Word embedding", "Large language model", "Attention (machine learning)"],
        "prerequisites": ["Machine learning"],
        "next": ["Word embedding", "Attention (machine learning)", "Transformer (deep learning architecture)"],
    },
    "Large language model": {
        "related": ["Generative pre-trained transformer", "Transformer (deep learning architecture)", "Natural language processing"],
        "prerequisites": ["Transformer (deep learning architecture)", "Natural language processing"],
        "next": ["Generative pre-trained transformer", "Prompt engineering", "Fine-tuning (deep learning)"],
    },
    "Generative pre-trained transformer": {
        "related": ["Large language model", "Transformer (deep learning architecture)", "Attention (machine learning)"],
        "prerequisites": ["Transformer (deep learning architecture)"],
        "next": ["Large language model", "Prompt engineering", "Fine-tuning (deep learning)"],
    },
    "Word embedding": {
        "related": ["Natural language processing", "Attention (machine learning)", "Vector database"],
        "prerequisites": ["Natural language processing"],
        "next": ["Attention (machine learning)", "Transformer (deep learning architecture)", "Vector database"],
    },
    "Attention (machine learning)": {
        "related": ["Transformer (deep learning architecture)", "Word embedding", "Recurrent neural network"],
        "prerequisites": ["Word embedding", "Recurrent neural network"],
        "next": ["Transformer (deep learning architecture)", "Large language model"],
    },
    "Transformer (deep learning architecture)": {
        "related": ["Attention (machine learning)", "Large language model", "Generative pre-trained transformer"],
        "prerequisites": ["Attention (machine learning)"],
        "next": ["Large language model", "Generative pre-trained transformer", "Fine-tuning (deep learning)"],
    },
    "Fine-tuning (deep learning)": {
        "related": ["Transfer learning", "Large language model", "Prompt engineering"],
        "prerequisites": ["Transfer learning", "Large language model"],
        "next": ["Prompt engineering", "Retrieval-augmented generation"],
    },
    "Retrieval-augmented generation": {
        "related": ["Vector database", "Prompt engineering", "Large language model"],
        "prerequisites": ["Large language model", "Vector database"],
        "next": ["Vector database", "Prompt engineering", "LangChain"],
    },
    "Prompt engineering": {
        "related": ["Large language model", "Fine-tuning (deep learning)", "Retrieval-augmented generation"],
        "prerequisites": ["Large language model"],
        "next": ["Retrieval-augmented generation", "LangChain"],
    },
    "Vector database": {
        "related": ["Retrieval-augmented generation", "Word embedding", "LangChain"],
        "prerequisites": ["Word embedding"],
        "next": ["Retrieval-augmented generation", "LangChain"],
    },
    "LangChain": {
        "related": ["Retrieval-augmented generation", "Vector database", "Prompt engineering"],
        "prerequisites": ["Retrieval-augmented generation"],
        "next": ["Vector database", "Prompt engineering"],
    },
    "Reinforcement learning": {
        "related": ["Machine learning", "Explainable artificial intelligence", "Deep learning"],
        "prerequisites": ["Machine learning"],
        "next": ["Explainable artificial intelligence"],
    },
    "Explainable artificial intelligence": {
        "related": ["Reinforcement learning", "Machine learning", "Deep learning"],
        "prerequisites": ["Machine learning"],
        "next": ["Reinforcement learning"],
    },
    "Linear regression": {
        "related": ["Logistic regression", "Gradient descent", "Regularization (mathematics)"],
        "prerequisites": ["Supervised learning"],
        "next": ["Logistic regression", "Gradient descent", "Overfitting"],
    },
    "Logistic regression": {
        "related": ["Linear regression", "Precision and recall", "Cross-validation (statistics)"],
        "prerequisites": ["Supervised learning", "Linear regression"],
        "next": ["Decision tree learning", "Support vector machine", "Precision and recall"],
    },
    "Decision tree learning": {
        "related": ["Random forest", "Ensemble learning", "Overfitting"],
        "prerequisites": ["Supervised learning"],
        "next": ["Random forest", "Ensemble learning", "Cross-validation (statistics)"],
    },
    "Random forest": {
        "related": ["Decision tree learning", "Ensemble learning", "Overfitting"],
        "prerequisites": ["Decision tree learning", "Ensemble learning"],
        "next": ["Gradient descent", "Deep learning", "Hyperparameter (machine learning)"],
    },
    "Support vector machine": {
        "related": ["Logistic regression", "Feature engineering", "Regularization (mathematics)"],
        "prerequisites": ["Supervised learning"],
        "next": ["Artificial neural network", "Deep learning"],
    },
    "k-means clustering": {
        "related": ["Unsupervised learning", "Principal component analysis", "Autoencoder"],
        "prerequisites": ["Unsupervised learning"],
        "next": ["Principal component analysis", "Feature engineering"],
    },
    "Principal component analysis": {
        "related": ["k-means clustering", "Feature engineering", "Autoencoder"],
        "prerequisites": ["Unsupervised learning", "Feature engineering"],
        "next": ["Autoencoder", "Deep learning"],
    },
    "Precision and recall": {
        "related": ["Cross-validation (statistics)", "Bias-variance tradeoff", "Supervised learning"],
        "prerequisites": ["Supervised learning"],
        "next": ["Cross-validation (statistics)", "Hyperparameter (machine learning)"],
    },
    "Cross-validation (statistics)": {
        "related": ["Precision and recall", "Overfitting", "Hyperparameter (machine learning)"],
        "prerequisites": ["Supervised learning", "Bias-variance tradeoff"],
        "next": ["Hyperparameter (machine learning)", "Ensemble learning"],
    },
    "Hallucination (artificial intelligence)": {
        "related": ["Large language model", "Retrieval-augmented generation", "Prompt engineering"],
        "prerequisites": ["Large language model", "Generative pre-trained transformer"],
        "next": ["Retrieval-augmented generation", "Prompt engineering", "Explainable artificial intelligence"],
    },
}


def _known_topics(topics: list) -> list:
    """Filters a topic list down to ones that actually exist in this
    knowledge base -- callers should hide their section entirely if this
    comes back empty."""
    return [t for t in topics if t in TOPIC_RELATIONSHIPS]


def get_related_topics(topic: str) -> list:
    return _known_topics(TOPIC_RELATIONSHIPS.get(topic, {}).get("related", []))


def get_prerequisites(topic: str) -> list:
    return _known_topics(TOPIC_RELATIONSHIPS.get(topic, {}).get("prerequisites", []))


def get_next_topics(topic: str) -> list:
    return _known_topics(TOPIC_RELATIONSHIPS.get(topic, {}).get("next", []))


def answer_question_data(query: str, chunks, index, embedder):
    """Runs the full retrieve -> generate -> cite pipeline and returns the
    result as data (answer, citations), with no printing -- used by both the
    CLI (which prints it) and the Streamlit app (which renders it)."""
    retrieved = retrieve(query, chunks, index, embedder)
    answer = generate_answer(query, retrieved)
    citations = get_citations(retrieved)
    return answer, citations


def answer_question(query: str, chunks, index, embedder):
    answer, citations = answer_question_data(query, chunks, index, embedder)

    print(f"\nQ: {query}")
    print(f"A: {answer}")
    print("\nSources:")
    for i, (title, url, snippet) in enumerate(citations, start=1):
        print(f"  [{i}] {title} -- {url}")
        print(f'      "{snippet}"')


def main():
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY not found -- check your .env file.")

    print("Loading data and embedding model...")
    chunks, index = load_data()
    embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)

    # If a question is passed as a command-line argument, answer just that one.
    # Otherwise, drop into an interactive loop so you can type your own questions.
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        answer_question(question, chunks, index, embedder)
        return

    print("\nAsk me anything about AI/ML (type 'quit' to exit):")
    while True:
        question = input("\nYour question: ").strip()
        if question.lower() in ("quit", "exit"):
            break
        if not question:
            continue
        answer_question(question, chunks, index, embedder)


if __name__ == "__main__":
    main()
