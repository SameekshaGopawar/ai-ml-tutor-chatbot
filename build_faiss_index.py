"""
Week 4, Task 1: build a FAISS index from the chunk embeddings and save it
to disk, so retrieval no longer has to do a manual numpy comparison against
every vector by hand.

FAISS preserves insertion order, so position i in the index corresponds to
line i of data/processed/chunks.jsonl -- same alignment we already relied on.
"""

import numpy as np
import faiss

EMBEDDINGS_PATH = "data/processed/chunk_embeddings.npy"
INDEX_PATH = "data/processed/chunks.index"


def main():
    embeddings = np.load(EMBEDDINGS_PATH).astype("float32")  # FAISS requires float32
    dimension = embeddings.shape[1]

    print(f"Building FAISS IndexFlatIP with dimension={dimension} for {embeddings.shape[0]} vectors...")

    # IndexFlatIP = exact search using inner product. Since our vectors are
    # normalized (length 1), inner product gives the same ranking as cosine similarity.
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    faiss.write_index(index, INDEX_PATH)
    print(f"Saved index with {index.ntotal} vectors to {INDEX_PATH}")


if __name__ == "__main__":
    main()
