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

1. **Retrieve** — the question is embedded locally with `all-MiniLM-L6-v2` and matched against a FAISS index of 2,461 chunks pulled from 35 curated Wikipedia articles.
2. **Filter noise** — a relevance threshold (tuned empirically) distinguishes real questions from short conversational replies like "yes" or "continue," so quiz follow-ups don't get confused by irrelevant retrieved context.
3. **Generate** — the retrieved context, conversation history, and question are sent to `gpt-4o-mini`, which streams back a structured, grounded answer.
4. **Enrich** — the answer is paired with deduplicated citations, and a static topic-relationship graph surfaces related topics, prerequisites, and a suggested next-learning path — all without extra LLM calls.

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
├── rag_pipeline.py         # core logic: retrieve, generate, citations, topic graph, CLI
├── app.py                  # Streamlit UI (imports from rag_pipeline.py, no logic of its own)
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

## Author

Built by **Sameeksha Gopawar** as a resume/portfolio project demonstrating an end-to-end RAG pipeline — from data collection through retrieval, generation, and a polished production UI.
