"""
Week 4: RAG pipeline using FAISS for retrieval and GPT-4-tier generation.

query -> embed -> FAISS similarity search over indexed chunk embeddings
      -> stuff top matches into a prompt -> GPT-4o-mini (via OpenAI API) generates an answer
"""

import json
import os
import sys

import faiss
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI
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

TOP_K = 3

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
- Only say "I don't know based on the given context." when the user asks a specific
  factual question about an AI/ML concept and the provided context genuinely doesn't
  cover it. Never say this in response to a conversational reply, acknowledgment, or a
  request to continue/try again -- instead keep the conversation going naturally (e.g.
  ask a new quiz question if that's what's being requested)."""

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


def retrieve(query: str, chunks: list, index: faiss.Index, embedder: SentenceTransformer, k: int = TOP_K):
    # FAISS expects a 2D array of queries (even for just one) and float32 dtype.
    query_vec = embedder.encode(query, normalize_embeddings=True).astype("float32").reshape(1, -1)

    # search() returns two arrays: similarity scores and the matching indices,
    # each shaped (num_queries, k). We only sent 1 query, so we take row [0].
    scores, indices = index.search(query_vec, k)

    return [(chunks[i], float(score)) for i, score in zip(indices[0], scores[0])]


def is_relevant(retrieved: list) -> bool:
    """Whether the retrieved chunks are an actual topical match rather than
    noise -- e.g. a short conversational reply like "yes" or "continue"
    still returns 3 chunks from FAISS (it always returns k), but their
    scores sit well below a real question's, so we can tell the two apart."""
    best_score = max((score for _, score in retrieved), default=0.0)
    return best_score >= RELEVANCE_THRESHOLD


def build_messages(query: str, retrieved: list, history: list | None = None) -> list:
    """Builds the full message list sent to the model: system prompt, then
    the plain prior conversation turns (no retrieved context re-sent for
    those -- just what was actually said, to keep prompts small), then the
    current turn's retrieved context + question."""
    if is_relevant(retrieved):
        context = "\n\n".join(chunk["text"] for chunk, _score in retrieved)
    else:
        # Don't hand the model weakly-related chunks for what's likely a
        # conversational reply -- that's what caused it to reference
        # unrelated topics (e.g. "chain-of-thought prompting") after "yes".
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
    response = client.chat.completions.create(
        model=GENERATION_MODEL_NAME,
        messages=build_messages(query, retrieved, history),
        temperature=0.2,
    )
    return response.choices[0].message.content


def generate_answer_stream(query: str, retrieved: list, history: list | None = None):
    """Same as generate_answer, but yields text fragments as they arrive
    instead of waiting for the full response -- used by the Streamlit app
    to show the answer 'typing' in real time via st.write_stream()."""
    stream = client.chat.completions.create(
        model=GENERATION_MODEL_NAME,
        messages=build_messages(query, retrieved, history),
        temperature=0.2,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


def make_snippet(text: str, max_length: int = 150) -> str:
    """Shortens a chunk's text to a short preview, cutting at the last whole
    word within max_length rather than slicing mid-word."""
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(" ", 1)[0] + "..."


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
