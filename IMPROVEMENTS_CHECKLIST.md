# RAG Chatbot Improvement Checklist

> **Status:** Completed through P1.4 & Deployed to `master`  
> **Last Updated:** 2026-12-30

---

## P0 — Critical Fixes & Evaluation Baseline
- [x] Build offline RAG evaluation suite (`eval/dataset.jsonl` with 26 cases, `eval/run_eval.py`, `eval/results.json`)
- [x] Fix `is_relevant()` so 2–3 letter domain acronyms (`CNN`, `RNN`, `RAG`, `LLM`) are not rejected (`0%` -> `100%` effective recall)
- [x] Add conversational query rewriting (`rewrite_query`) for multi-turn follow-ups (`0%` -> `100%` recall & MRR)
- [x] Strengthen out-of-KB grounding (`SYSTEM_PROMPT` + `[Source i: Title]` labels; `50%` -> `100%` refusal accuracy)
- [x] Fix UI refusal header leak (`header_placeholder` in `app.py`) & wrap 8-column chip rows into 4-column rows
- [x] Update `README.md` with evaluation results and version control / branching section

## P1 — Retrieval, Testing & Knowledge Base Upgrades
- [x] **Contextual chunk headers** (`[Topic: <title> | Section: <section>]`) in `preprocess_data.py` + rebuilt embeddings & FAISS index
- [x] **Diversity-aware FAISS candidate selection** (`TOP_K = 4`, `RETRIEVAL_CANDIDATES = 10`, `MAX_CHUNKS_PER_SOURCE = 2`) for multi-topic comparisons (MRR: `0.9048` -> `1.000`)
- [x] **Automated `pytest` suite (`tests/`)** with 38 unit tests for `is_relevant()`, `clean_text()`, `extract_sections()`, `get_citations()`, and KB topic-graph integrity (100% passing)
- [x] **Expand Knowledge Base** (+10 Classical ML, Evaluation & GenAI topics: Linear/Logistic Reg, SVM, Decision Trees, Random Forest, K-Means, PCA, Precision/Recall, Cross-Validation, Hallucination) -> **45 total topics, 3,189 indexed chunks**

---

## Summary of Milestones Live on `master`
1. **Acronym & Query Resolution**: Domain acronyms (CNN, RNN, RAG, LLM) and pronouns in follow-up queries now resolve with 100% recall.
2. **Contextual Headers & Diversity Search**: Chunks tagged with topic/section metadata; FAISS pool caps top matches per source, preventing single-source dominance in comparison queries.
3. **Automated Pytest Suite**: 38 unit tests in `tests/` validate text cleaning, knowledge graph referential integrity, and retrieval relevance filtering.
4. **Expanded Knowledge Base**: 45 comprehensive AI/ML topics with 3,189 chunks indexed in `chunks.index` and embedded in `chunk_embeddings.npy`.
