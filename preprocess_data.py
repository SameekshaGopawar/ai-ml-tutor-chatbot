"""
Week 2, Task 2: clean and chunk the raw Wikipedia extracts collected in
collect_data.py, producing a single JSONL file of retrieval-ready chunks.

Each line of the output is one JSON object:
    {"id": "...", "source": "overfitting", "chunk_index": 0, "text": "..."}
"""

import json
import os
import re

from langchain_text_splitters import RecursiveCharacterTextSplitter

RAW_DIR = "data/raw"
OUTPUT_PATH = "data/processed/chunks.jsonl"

# Chunks shorter than this are almost always lone section headings left
# stranded by the splitter (e.g. "History", "Applications") with no real
# content -- not useful for retrieval, so we drop them.
MIN_CHUNK_LENGTH = 40

# Section headings that mark "not real content" (citations/links), and
# everything from that heading to the end of the article gets dropped.
JUNK_SECTION_HEADINGS = [
    "See also",
    "References",
    "External links",
    "Further reading",
    "Notes",
    "Bibliography",
]


def clean_text(raw_text: str) -> str:
    """Strips Wikipedia wiki-markup artifacts and trailing junk sections."""

    # Cut everything from the first junk section heading (e.g. "== See also ==")
    # onward -- these are link/citation lists, not explanatory prose.
    pattern = r"==\s*(" + "|".join(JUNK_SECTION_HEADINGS) + r")\s*==.*"
    raw_text = re.split(pattern, raw_text, maxsplit=1, flags=re.DOTALL)[0]

    # Turn "== Some Heading ==" into just "Some Heading" (drop the == markers,
    # keep the heading text -- it still gives useful context for a chunk).
    raw_text = re.sub(r"={2,}\s*(.+?)\s*={2,}", r"\1", raw_text)

    # Collapse 3+ consecutive newlines down to a plain paragraph break.
    raw_text = re.sub(r"\n{3,}", "\n\n", raw_text)

    return raw_text.strip()


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    # chunk_size=800, chunk_overlap=100 means: aim for ~800-character chunks,
    # each one sharing its last 100 characters with the next chunk's start.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_chunks = []
    filenames = sorted(f for f in os.listdir(RAW_DIR) if f.endswith(".txt"))

    for filename in filenames:
        source = filename.removesuffix(".txt")
        with open(os.path.join(RAW_DIR, filename), "r", encoding="utf-8") as f:
            raw_text = f.read()

        cleaned = clean_text(raw_text)
        chunks = [c for c in splitter.split_text(cleaned) if len(c) >= MIN_CHUNK_LENGTH]

        for i, chunk_text in enumerate(chunks):
            all_chunks.append({
                "id": f"{source}_{i}",
                "source": source,
                "chunk_index": i,
                "text": chunk_text,
            })

        print(f"  {filename}: {len(raw_text)} chars raw -> {len(cleaned)} chars cleaned -> {len(chunks)} chunks")

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    lengths = [len(c["text"]) for c in all_chunks]
    print(f"\nTotal chunks: {len(all_chunks)}")
    print(f"Avg chunk length: {sum(lengths) / len(lengths):.0f} chars")
    print(f"Min/Max chunk length: {min(lengths)} / {max(lengths)} chars")
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
