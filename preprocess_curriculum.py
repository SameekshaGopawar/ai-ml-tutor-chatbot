"""
Chunks the curriculum markdown files (content/<subject>/<topic>.md) using the
hierarchical, section-aware strategy we designed: each ## section becomes its
own chunk, split further only if it's too long. Every chunk carries the
topic's frontmatter metadata (subject, module, difficulty, review_status, etc.)
plus which section it came from -- enabling filtered retrieval later.

This is separate from preprocess_data.py, which handles the flat Wikipedia
corpus using plain character-based chunking -- the two content types need
different chunking strategies, as discussed when designing the RAG curriculum.
"""

import glob
import json
import os
import re

import yaml
from langchain_text_splitters import RecursiveCharacterTextSplitter

CONTENT_DIR = "content"
OUTPUT_PATH = "data/processed/curriculum_chunks.jsonl"

# Sections that are mostly links/metadata rather than retrievable prose --
# skipped from embedding, as decided in the chunking strategy design.
SKIP_SECTIONS = {"Related Topics", "Further Reading"}

MAX_SECTION_LENGTH = 800   # if a section exceeds this, split it further
SECTION_CHUNK_OVERLAP = 100


def parse_frontmatter(raw_text: str):
    """Splits a markdown file into (frontmatter_dict, body_text)."""
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw_text, re.DOTALL)
    if not match:
        raise ValueError("File is missing YAML frontmatter")
    frontmatter = yaml.safe_load(match.group(1))
    body = match.group(2)
    return frontmatter, body


def split_into_sections(body: str):
    """Splits the body on '## Heading' lines, returning a list of
    (section_name, section_text) pairs."""
    pattern = r"^## (.+)$"
    parts = re.split(pattern, body, flags=re.MULTILINE)
    # parts[0] is content before the first ## heading (the title/H1); skip it.
    sections = []
    for i in range(1, len(parts), 2):
        section_name = parts[i].strip()
        section_text = parts[i + 1].strip()
        sections.append((section_name, section_text))
    return sections


def main():
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=MAX_SECTION_LENGTH,
        chunk_overlap=SECTION_CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    md_files = sorted(glob.glob(os.path.join(CONTENT_DIR, "**", "*.md"), recursive=True))
    all_chunks = []

    for filepath in md_files:
        with open(filepath, encoding="utf-8") as f:
            raw_text = f.read()

        frontmatter, body = parse_frontmatter(raw_text)
        sections = split_into_sections(body)

        file_chunk_count = 0
        for section_name, section_text in sections:
            if section_name in SKIP_SECTIONS or not section_text:
                continue

            if len(section_text) <= MAX_SECTION_LENGTH:
                pieces = [section_text]
            else:
                pieces = splitter.split_text(section_text)

            for i, piece in enumerate(pieces):
                all_chunks.append({
                    "id": f"{frontmatter['slug']}__{section_name.lower().replace(' ', '_')}__{i}",
                    "subject": frontmatter.get("subject"),
                    "module": frontmatter.get("module"),
                    "topic": frontmatter.get("topic"),
                    "slug": frontmatter.get("slug"),
                    "difficulty": frontmatter.get("difficulty"),
                    "review_status": frontmatter.get("review_status"),
                    "section": section_name,
                    "text": piece,
                })
                file_chunk_count += 1

        print(f"  {filepath}: {file_chunk_count} chunks")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"\nTotal chunks: {len(all_chunks)}")
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
