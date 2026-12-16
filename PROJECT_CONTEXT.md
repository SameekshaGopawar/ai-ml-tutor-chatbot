# AI/ML Engineering Tutor — Project Context

Handoff doc for continuing this project in a new chat. Last updated: 2026-07-19.

## Purpose

A resume project for a 4th-year B.Tech AI/ML student. A domain-specific RAG
(Retrieval-Augmented Generation) chatbot that acts as an AI/ML tutor: answers
conceptual questions, quizzes the user (and evaluates right/wrong answers),
and explains topics with code examples — grounded in a curated Wikipedia
corpus, with citations back to real sources.

## Tech Stack

- **Python 3.11**, venv at `venv/` (gitignored)
- **sentence-transformers** (`all-MiniLM-L6-v2`) — embeddings, runs locally, free
- **FAISS** (`IndexFlatIP`) — vector similarity search
- **OpenAI API** (`gpt-4o-mini`) — answer generation, streamed
- **Streamlit** — web UI, deployed on Streamlit Community Cloud
- **LangChain** — used *only* for `RecursiveCharacterTextSplitter` in preprocessing; the actual retrieve/generate pipeline is hand-written (not LangChain chains/agents)
- **python-dotenv** — loads `OPENAI_API_KEY` from local `.env` (gitignored)
- Data source: **Wikipedia's public API** (not scraping) — legal, free, well-documented

## Folder Structure

```
domain-specific-rag-chatbot/
├── .streamlit/config.toml      # base theme (dark), primaryColor, etc.
├── .devcontainer/devcontainer.json  # added via GitHub web UI, not by Claude
├── .env                        # OPENAI_API_KEY (gitignored, never commit)
├── .gitignore
├── requirements.txt
├── runtime.txt                 # pins python-3.11 for Streamlit Cloud
├── collect_data.py             # fetches Wikipedia articles -> data/raw/
├── preprocess_data.py          # cleans + chunks -> data/processed/chunks.jsonl
├── build_embeddings.py         # embeds chunks -> chunk_embeddings.npy
├── build_faiss_index.py        # builds FAISS index -> chunks.index
├── rag_pipeline.py             # CORE LOGIC: retrieve, generate, citations, CLI
├── app.py                      # Streamlit UI (imports from rag_pipeline.py)
├── check_env.py, explore_llm.py, explore_embeddings.py  # Week 1-2 demo scripts, not part of live app
├── data/
│   ├── raw/                    # 35 raw Wikipedia article .txt files
│   └── processed/
│       ├── chunks.jsonl        # 2461 chunks (the live corpus)
│       ├── chunk_embeddings.npy
│       ├── chunks.index        # FAISS index (live)
│       └── curriculum_chunks.jsonl  # ORPHANED, see "Dead code" below
├── content/                     # ORPHANED, see "Dead code" below
│   ├── python/*.md              # 9 files
│   └── mathematics_for_ai/*.md  # 2 files
└── preprocess_curriculum.py     # ORPHANED, chunker for content/ (unused)
```

## Current Architecture (live pipeline)

1. `collect_data.py` — fetches 35 Wikipedia articles (see topic list below) via the MediaWiki API, with retry/backoff on 429 rate limits and resumability (skips already-downloaded files).
2. `preprocess_data.py` — strips wiki artifacts (See also/References/etc.), chunks with `RecursiveCharacterTextSplitter` (chunk_size=800, overlap=100), drops chunks under 40 chars. Output: `chunks.jsonl`, each line `{id, source, chunk_index, text}`.
3. `build_embeddings.py` — encodes all chunk texts with `all-MiniLM-L6-v2`, `normalize_embeddings=True` → `chunk_embeddings.npy`.
4. `build_faiss_index.py` — loads embeddings into a FAISS `IndexFlatIP` (inner product = cosine similarity since vectors are normalized) → `chunks.index`.
5. `rag_pipeline.py` (all core logic, reused by both CLI and Streamlit UI):
   - `retrieve(query, chunks, index, embedder, k=3)` — embeds query, FAISS search, returns `[(chunk, score), ...]`.
   - `is_relevant(retrieved)` — `True` if best score ≥ `RELEVANCE_THRESHOLD = 0.4`. Below this, retrieval is noise (short replies like "yes"/"continue" score ~0.17-0.32; real questions score ~0.6-0.8+).
   - `build_messages(query, retrieved, history)` — system prompt + prior conversation turns (plain text, no re-sent context) + current turn's context+question. If `is_relevant()` is False, context is replaced with a "no closely related material" note instead of noise, so the model doesn't get confused (this fixed a real bug — see below).
   - `generate_answer()` / `generate_answer_stream()` — calls `gpt-4o-mini`, temperature=0.2, streaming variant used by the UI.
   - `get_citations(retrieved)` — dedupes by source article, returns `[(title, wikipedia_url, snippet), ...]`, ordered by best score.
   - `NO_ANSWER_PHRASE = "i don't know based on the given context"` — checked to suppress citations / show a friendlier fallback when the model can't answer.
6. `app.py` — Streamlit UI, imports everything from `rag_pipeline.py`, adds no retrieval/generation logic of its own.

CLI usage: `python rag_pipeline.py "question"` (one-shot) or `python rag_pipeline.py` (interactive loop).

## Features Implemented

- Full RAG pipeline (embed → FAISS retrieve → GPT-4o-mini generate) with streaming
- **Conversation memory**: last 6 messages (3 exchanges) passed to the model, so follow-ups like "was I correct?" or continuing a quiz work
- **Relevance threshold (0.4)**: prevents irrelevant retrieved chunks from confusing short conversational replies — this was a real bug found via testing (quiz flow would say "I don't know" or reference unrelated topics on "yes"/"continue")
- Citations: deduplicated, real Wikipedia links + text snippet preview; hidden when the answer isn't actually grounded
- Friendly "topic not in knowledge base" fallback (replaces raw "I don't know") with suggested topics
- Streamlit UI: sidebar (branding badge, searchable/categorized topics panel, clear-conversation button, dark/light toggle), 6 color-coded example prompt cards, auto-scroll to latest message, custom Poppins font
- Quiz behavior verified working: bot asks quiz questions, evaluates right AND wrong answers correctly with explanations
- Deployed to **Streamlit Community Cloud**, auto-redeploys on every push to `master`
- GitHub repo: `https://github.com/SameekshaGopawar/ai-ml-tutor-chatbot` — **currently public** (was briefly private, user explicitly chose to make it public)

## UI/UX Decisions

- Dark mode is the default and was explicitly signed off as "already in a good state" — never modify it without explicit instruction
- 6 example prompt cards, each with a purpose-coded accent color: 🧠 Quiz=purple, 🎯 Test=orange, 📖 Learn=blue, 💻 Code=green, 🤔 Compare=cyan, 📚 Roadmap=pink
- Buttons have a hover lift effect: `translateY(-2px)`, brightness filter, soft box-shadow
- Avatars: 🧑‍💻 user, 🎓 assistant
- Subtitle: "Learn AI concepts, test your knowledge, and get explanations with code examples."

## Theme Implementation (important gotchas)

`.streamlit/config.toml` sets a **fixed custom dark theme** (`primaryColor=#3B82F6` blue, `backgroundColor=#0E1117`, `secondaryBackgroundColor=#1E2130`, `textColor=#FAFAFA`, `linkColor=#3B82F6`). Because this is a custom (not just `base="dark"`) theme, **Streamlit's native Settings→theme picker is unavailable** — hence a manual toggle was built.

**Manual light/dark toggle**: `st.session_state.dark_mode` (default `True`) + `st.toggle("🌙 Dark mode", key="dark_mode")` in the sidebar. CSS custom properties (tokens) are defined in `:root` based on this flag:

| Token | Dark (measured from native rendering — do not change) | Light (intentional palette) |
|---|---|---|
| `--bg` | `#0E1117` | `#FFFFFF` |
| `--sidebar-bg` | `#1E2130` | `#F5F5F7` |
| `--card-bg` | `#232738` | `#FFFFFF` |
| `--input-bg` | `transparent` | `#FFFFFF` |
| `--text-primary` | `#FAFAFA` | `#0E1117` |
| `--text-secondary` | `#FAFAFA` (native uses opacity, not a distinct color) | `#6B7280` |
| `--border` | `rgba(250,250,250,0.2)` (only applied in light mode; dark's native border is left untouched) | `#E5E7EB` |

Accent colors (blue/purple/green/orange/cyan/pink) are **fixed across both themes**, not tokenized.

**Gotcha found during implementation**: Streamlit wraps button/markdown text in a nested `<p>` inside `[data-testid="stMarkdownContainer"]`. A generic `[data-testid="stMarkdownContainer"] { color: ... !important }` rule is NOT specific enough to override button label text — it needs `[data-testid="stButton"] button [data-testid="stMarkdownContainer"] p { color: var(--text-primary) !important }`. This caused an invisible-text bug (white-on-white) that was caught and fixed — worth remembering if more text-color issues show up elsewhere (chat messages, captions, etc. each may need similarly specific selectors).

**Per-card accent colors** are applied via `st.container(key=f"card_{i}")`, which produces a stable, targetable class `st-key-card_{i}` — this is the correct, documented way to scope custom CSS to a specific Streamlit widget instance (confirmed working in Streamlit 1.59.1).

## Current Knowledge Base

35 Wikipedia topics (`TOPICS` list in `collect_data.py`), displayed in the sidebar grouped into 5 categories:

- **Core Machine Learning**: Machine learning, Supervised learning, Unsupervised learning, Semi-supervised learning, Overfitting, Regularization (mathematics), Bias-variance tradeoff, Feature engineering, Hyperparameter (machine learning), Ensemble learning, Transfer learning, Data augmentation
- **Deep Learning & Neural Networks**: Deep learning, Artificial neural network, Backpropagation, Gradient descent, Convolutional neural network, Recurrent neural network, Long short-term memory, Batch normalization, Autoencoder, Generative adversarial network
- **NLP, LLMs & Generative AI**: Natural language processing, Large language model, Generative pre-trained transformer, Word embedding, Attention (machine learning), Transformer (deep learning architecture), Fine-tuning (deep learning)
- **RAG & AI Engineering Tools**: Retrieval-augmented generation, Prompt engineering, Vector database, LangChain
- **Reinforcement Learning & Ethics**: Reinforcement learning, Explainable artificial intelligence

2461 chunks total in `data/processed/chunks.jsonl`. Adding a topic = one line in `collect_data.py`'s `TOPICS` list + re-run `collect_data.py` → `preprocess_data.py` → `build_embeddings.py` → `build_faiss_index.py` (in that order).

## Dead Code / Orphaned Files (do not confuse with the live app)

Earlier in the project, a much larger idea was explored — a full 19-subject, ~436-topic hand-authored curriculum (Python, Math, DSA, SQL, ML, DL, NLP, CV, RL, GenAI, Transformers, Prompt Engineering, RAG, LangChain, Vector DBs, MLOps, Deployment, AI Ethics), each topic as a markdown file with a 22-section template, meant to be chunked/embedded separately from the Wikipedia corpus. **This was explicitly abandoned** due to token/time cost — the user decided the existing Wikipedia-based corpus already answers general questions well enough, cheaply.

Leftover, **currently unused** artifacts from that pilot:
- `content/python/*.md` (9 files), `content/mathematics_for_ai/*.md` (2 files)
- `data/processed/curriculum_chunks.jsonl`
- `preprocess_curriculum.py`

None of these are wired into `app.py` or `rag_pipeline.py`. Safe to delete if a future session wants to clean up, or leave as-is — just don't assume they're part of the live corpus.

## Important Coding Conventions

- All retrieval/generation logic lives in `rag_pipeline.py` — never duplicate it in `app.py`; import and reuse.
- Never commit `.env` or hardcode the API key. `.streamlit/config.toml` (theme, not secrets) IS committed; a future `.streamlit/secrets.toml` would NOT be (already gitignored).
- OpenAI API key for the **deployed** app is set as a Streamlit Cloud "Secret" (`OPENAI_API_KEY = "sk-..."`), separate from the local `.env`.
- `gh` CLI is authenticated on this machine as `SameekshaGopawar` — can be used directly for repo operations (create/push/visibility changes) without needing manual GitHub web steps.
- Repo is **public** — be careful not to introduce secrets in any future commit.
- User set a **$10/month OpenAI spend cap** intentionally; be mindful of API cost when testing.
- To run/restart the Streamlit app locally: kill whatever's on port 8501, then `./venv/Scripts/python.exe -m streamlit run app.py --server.headless true`.
- Automated browser testing gotcha: simulated click+type often fails to register in this environment. Reliable pattern: use JS to set the textarea value via the native property setter + dispatch an `input` event, then click the send button via `querySelector` — not `computer{type/key}` actions. Screenshots also reliably time out here; use `get_page_text` / `read_page` / `javascript_tool` for verification instead.
- This project is completely separate from an unrelated `MA_tracker` project on the same machine — never reference, read, or modify that repo/folder.

## Remaining TODOs

- [ ] Test with more real users; continue tuning quality/latency (original roadmap Week 6 item, partially done via this session's testing)
- [ ] Write up formal documentation of architecture and results (README polish, resume bullet points)
- [ ] Decide whether to delete or keep the orphaned curriculum files (`content/`, `preprocess_curriculum.py`, `curriculum_chunks.jsonl`)
- [ ] Confirm the live Streamlit Cloud deployment reflects the latest pushed commit (`7b6f8dd` at last check — light/dark theme token refactor)

## Assumptions for Future Claude Instances

- The user is cost/token-conscious — keep changes minimal, targeted, and verify before declaring done rather than over-explaining or over-engineering.
- Prefer small, reviewable diffs over large refactors unless explicitly asked.
- When testing UI changes, actually run the app locally and verify in the browser (per this project's established pattern) — don't just assume CSS/logic works.
- The user has iterated on this app very rapidly across many small feature requests (colors, hover states, search, theming, etc.) — check the git log for the most recent commits to see the latest state before assuming anything is still "TODO."
