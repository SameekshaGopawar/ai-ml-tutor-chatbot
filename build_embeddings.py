"""
Encodes every chunk in data/processed/chunks.jsonl into a vector, once,
and saves the result to data/processed/chunk_embeddings.npy.

Row i of the saved array corresponds to line i of chunks.jsonl -- keeping
them aligned by position is how we'll match a retrieved vector back to its
original text later.
"""

import json

import numpy as np
from sentence_transformers import SentenceTransformer

CHUNKS_PATH = "data/processed/chunks.jsonl"
EMBEDDINGS_PATH = "data/processed/chunk_embeddings.npy"
MODEL_NAME = "all-MiniLM-L6-v2"


def main():
    with open(CHUNKS_PATH, encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]

    texts = [c["text"] for c in chunks]
    print(f"Embedding {len(texts)} chunks with {MODEL_NAME}...")

    model = SentenceTransformer(MODEL_NAME)
    # show_progress_bar gives visible feedback since this takes a little while
    # over 1,616 chunks; normalize_embeddings=True scales each vector to length 1,
    # which makes cosine similarity a plain dot product (cheaper to compute at query time).
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)

    np.save(EMBEDDINGS_PATH, embeddings)
    print(f"Saved {embeddings.shape} embeddings to {EMBEDDINGS_PATH}")


if __name__ == "__main__":
    main()
