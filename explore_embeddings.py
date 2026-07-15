"""
Week 2, Task 3: experiment with embeddings.

Loads a small local embedding model, embeds a sample question plus two real
chunks from our processed dataset (one relevant, one not), and shows that
cosine similarity correctly ranks the relevant one higher. This is a preview
of how retrieval will work once we build the full FAISS-based search in
Week 4 -- for now we're just proving the core mechanism works.
"""

import json

import numpy as np
from sentence_transformers import SentenceTransformer

CHUNKS_PATH = "data/processed/chunks.jsonl"
MODEL_NAME = "all-MiniLM-L6-v2"


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def main():
    print(f"Loading embedding model: {MODEL_NAME} (first run downloads it)...")
    model = SentenceTransformer(MODEL_NAME)

    with open(CHUNKS_PATH, encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]

    rag_chunk = next(c for c in chunks if c["source"] == "retrieval_augmented_generation")
    backprop_chunk = next(c for c in chunks if c["source"] == "backpropagation")

    query = "How does an LLM use external documents to answer questions?"

    # .encode() turns text into a numpy vector of fixed length (384 numbers
    # for this model), regardless of how long the input text is.
    query_vec = model.encode(query)
    rag_vec = model.encode(rag_chunk["text"])
    backprop_vec = model.encode(backprop_chunk["text"])

    print(f"\nEmbedding size (dimensions per vector): {query_vec.shape[0]}")
    print(f"\nQuery: {query!r}")
    print(f"\n[Chunk A - about RAG]: {rag_chunk['text'][:100]}...")
    print(f"[Chunk B - about backpropagation]: {backprop_chunk['text'][:100]}...")

    sim_rag = cosine_similarity(query_vec, rag_vec)
    sim_backprop = cosine_similarity(query_vec, backprop_vec)

    print(f"\nCosine similarity(query, Chunk A - RAG):           {sim_rag:.4f}")
    print(f"Cosine similarity(query, Chunk B - backpropagation): {sim_backprop:.4f}")

    winner = "Chunk A (RAG)" if sim_rag > sim_backprop else "Chunk B (backpropagation)"
    print(f"\n=> Most similar to the query: {winner}")


if __name__ == "__main__":
    main()
