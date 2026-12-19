# 🎓 AI/ML Engineering Tutor

A domain-specific **RAG (Retrieval-Augmented Generation)** chatbot that acts as an AI/ML tutor — it answers conceptual questions, quizzes you and evaluates your answers, and explains topics with examples, all grounded in a curated knowledge base with real citations back to source material.

**[Live demo →](https://ai-ml-tutor-chatbot-vyfnwkssd8xhfqzew2kya5.streamlit.app/)**

---

## What it does

- **Explains AI/ML concepts** in plain language, with structured answers (overview, explanation, example, key takeaways) for substantive questions
- **Quizzes you** on a topic and evaluates whether your answer is right or wrong, with explanations
- **Cites its sources** — every grounded answer links back to the real Wikipedia articles it drew from
- **Suggests what to learn next** — related topics, prerequisites, and a "continue learning" path, all clickable
- **Knows what it doesn't know** — if you ask about something outside the knowledge base, it says so and points you to topics it *can* help with, instead of guessing
- Remembers conversation context, so follow-ups like *"was I correct?"* or *"continue"* work naturally

## How it works

```mermaid
flowchart LR
    Q[User question] --> E[Embed query\nall-MiniLM-L6-v2]
    E --> F[FAISS similarity search\nover 2,461 chunks]
    F --> R{Best match\nscore ≥ 0.4?}
    R -- yes --> C[Build prompt:\nretrieved context + history]
    R -- no --> H[Build prompt:\nhistory only, no noisy context]
    C --> G[gpt-4o-mini\nstreamed generation]
    H --> G
    G --> A[Answer + citations\n+ related topics]
```

1. **Retrieve** — the question (with conversational query rewriting for pronoun-heavy follow-ups) is embedded locally with `all-MiniLM-L6-v2` and matched against a FAISS index of 2,461 chunks pulled from 35 curated Wikipedia articles.
2. **Filter noise** — `is_relevant()` combines a `0.4` cosine similarity threshold with explicit filtering for single-character quiz answers (`"1"`, `"a"`) and short conversational replies (`"yes"`, `"continue"`), while preserving domain acronyms (`"CNN"`, `"RNN"`, `"RAG"`, `"LLM"`).
3. **Generate** — source-labeled context chunks (`[Source i: Title]`), conversation history, and the question are sent to `gpt-4o-mini` (with `max_tokens=500`, `timeout=30s`, and error handling), which streams back a structured, grounded answer or refuses out-of-KB topics.
4. **Enrich** — once groundedness is confirmed, the answer is paired with deduplicated citations, and a static topic-relationship graph surfaces related topics, prerequisites, and a suggested next-learning path — all without extra LLM calls.

## Tech stack

| Layer | Choice |
|---|---|
| Embeddings | [sentence-transformers](https://www.sbert.net/) (`all-MiniLM-L6-v2`), local, free |
| Vector search | [FAISS](https://github.com/facebookresearch/faiss) (`IndexFlatIP`, cosine similarity) |
| Generation | OpenAI `gpt-4o-mini`, streamed |
| UI | [Streamlit](https://streamlit.io/), deployed on Streamlit Community Cloud |
| Chunking | LangChain's `RecursiveCharacterTextSplitter` (preprocessing only — the retrieve/generate pipeline itself is hand-written) |
| Data source | Wikipedia's public MediaWiki API |

## Knowledge base

35 topics across 5 areas, ~2,461 chunks:

- **Core Machine Learning** — supervised/unsupervised/semi-supervised learning, overfitting, regularization, bias-variance tradeoff, feature engineering, hyperparameters, ensembles, transfer learning, data augmentation
- **Deep Learning & Neural Networks** — ANNs, backpropagation, gradient descent, CNNs, RNNs, LSTMs, batch normalization, autoencoders, GANs
- **NLP, LLMs & Generative AI** — NLP, LLMs, GPT, word embeddings, attention, transformers, fine-tuning
- **RAG & AI Engineering Tools** — retrieval-augmented generation, prompt engineering, vector databases, LangChain
- **Reinforcement Learning & Ethics** — reinforcement learning, explainable AI

Adding a topic is a one-line change in `collect_data.py`'s `TOPICS` list, followed by re-running the data pipeline (see below).

## Project structure

```
domain-specific-rag-chatbot/
├── collect_data.py        # fetches Wikipedia articles -> data/raw/
├── preprocess_data.py      # cleans + chunks -> data/processed/chunks.jsonl
├── build_embeddings.py     # embeds chunks -> chunk_embeddings.npy
├── build_faiss_index.py    # builds FAISS index -> chunks.index
├── rag_pipeline.py         # core logic: retrieve, query rewrite, generate, citations, topic graph, CLI
├── app.py                  # Streamlit UI (imports from rag_pipeline.py, no logic of its own)
├── eval/
│   ├── dataset.jsonl        # 26-case golden Q&A benchmark (conceptual, acronym, comparison, multi-turn, out-of-KB)
│   ├── run_eval.py          # offline evaluation runner (Recall@K, MRR, faithfulness, refusal accuracy)
│   └── results.json         # latest evaluation report
├── data/
│   ├── raw/                 # raw Wikipedia article text
│   └── processed/           # chunks, embeddings, FAISS index (the live corpus)
└── requirements.txt
```

## Running it locally

```bash
# 1. Clone and set up a virtual environment
git clone https://github.com/SameekshaGopawar/ai-ml-tutor-chatbot.git
cd ai-ml-tutor-chatbot
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt

# 2. Add your OpenAI API key
echo OPENAI_API_KEY=sk-... > .env

# 3. (Only if you're rebuilding the corpus from scratch — otherwise data/processed/
#    already ships with the repo)
python collect_data.py
python preprocess_data.py
python build_embeddings.py
python build_faiss_index.py

# 4. Run it
streamlit run app.py          # web UI
python rag_pipeline.py        # CLI, interactive
python rag_pipeline.py "What is overfitting?"   # CLI, one-shot
```

## A few notable design decisions

- **Relevance threshold (0.4 cosine similarity)** — without it, short conversational replies during a quiz (e.g. "yes", "continue") would retrieve noisy, unrelated chunks and confuse the model. This was a real bug found through manual testing, not a hypothetical.
- **Conversation memory without re-sending context** — only the last 3 exchanges (plain text, no retrieved chunks) are replayed to the model, keeping prompt size and cost down while still supporting natural follow-ups.
- **Topic relationships are a static, hand-curated graph, not an LLM call** — related topics, prerequisites, and "continue learning" suggestions are computed for free from a lookup table instead of an extra API round-trip, which keeps the app fast and the OpenAI bill predictable.
- **Friendly fallback over silent failure** — if the knowledge base genuinely doesn't cover a topic, the model is instructed to say so explicitly, and the UI turns that into a helpful "here's what I *can* help with" response instead of a bare "I don't know."

## Evaluation results

Evaluated offline across 26 golden test cases (`eval/dataset.jsonl`) covering conceptual questions (12), short acronyms (4), multi-topic comparisons (3), multi-turn follow-ups (3), and out-of-KB negatives (4):

| Metric | Baseline | Current (`rag-eval-p0-fixes`) |
|---|---:|---:|
| **Effective `Recall@3`** | 61.90% | **90.48%** |
| **Raw `Recall@3`** | 80.95% | **90.48%** |
| **MRR** | 0.8095 | **0.9048** |
| **Acronym Effective `Recall@3`** | 0.00% | **100.00%** |
| **Multi-Turn `Recall@3` & `MRR`** | 0.00% | **100.00%** |
| **Out-of-KB Refusal Accuracy** | 50.00% | **100.00%** |
| **Mean Faithfulness (In-KB)** | 100.00% | **100.00%** |
| **Mean Answer Relevance (In-KB)** | 97.73% | **100.00%** |

Run locally:
```bash
python eval/run_eval.py --skip-gen   # retrieval-only (zero API cost)
python eval/run_eval.py              # full retrieval + faithfulness + refusal eval
```

## Version control & branching

*Last updated: 2026-12-19*

| Branch | Status | Purpose |
|---|---|---|
| `master` | Production (live) | Stable release deployed on Streamlit Community Cloud (auto-redeploys on merge/push to `master`). |
| `rag-eval-p0-fixes` | Active development | Contains P0 retrieval/grounding fixes (`bb7b52e`, 2026-12-19) and the offline evaluation suite (`eval/`). Kept separate from `master` until all planned improvements are complete. |
| `rag_improvement` | Archived / prior WIP | Earlier exploration branch (`f1dfcc2`, 2026-12-16). |

## Author

Built by **Sameeksha Gopawar** as a resume/portfolio project demonstrating an end-to-end RAG pipeline — from data collection through retrieval, generation, and a polished production UI.
