"""
Week 2, Task 1: collect domain-specific data for the AI/ML engineering tutor.

Fetches plain-text article extracts from Wikipedia's public API for a curated
list of AI/ML topics, and saves each as its own .txt file under data/raw/.

Wikipedia's text is licensed CC BY-SA, and this uses their official API
(not scraping), so this is a legitimate, reproducible way to build a small
domain-specific corpus.
"""

import os
import time
import requests

# The knowledge base topics for our "AI/ML engineering tutor" domain.
# This list defines the scope of what the chatbot will be able to answer well.
TOPICS = [
    "Machine learning",
    "Deep learning",
    "Artificial neural network",
    "Backpropagation",
    "Gradient descent",
    "Overfitting",
    "Convolutional neural network",
    "Recurrent neural network",
    "Long short-term memory",
    "Transformer (deep learning architecture)",
    "Attention (machine learning)",
    "Natural language processing",
    "Large language model",
    "Reinforcement learning",
    "Supervised learning",
    "Unsupervised learning",
    "Feature engineering",
    "Hyperparameter (machine learning)",
    "Regularization (mathematics)",
    "Retrieval-augmented generation",
    "Prompt engineering",
    "Vector database",
    "Word embedding",
    "Generative pre-trained transformer",
    "Fine-tuning (deep learning)",
    "Generative adversarial network",
    "Autoencoder",
    "Bias-variance tradeoff",
    "Transfer learning",
    "Ensemble learning",
    "Data augmentation",
    "Batch normalization",
    "Semi-supervised learning",
    "Explainable artificial intelligence",
    "LangChain",
    # Classical ML & Foundational Models
    "Linear regression",
    "Logistic regression",
    "Decision tree learning",
    "Random forest",
    "Support vector machine",
    # Unsupervised & Dimensionality Reduction
    "k-means clustering",
    "Principal component analysis",
    # Model Evaluation & Validation
    "Precision and recall",
    "Cross-validation (statistics)",
    # GenAI Safety & Evaluation
    "Hallucination (artificial intelligence)",
]

WIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
OUTPUT_DIR = "data/raw"


def fetch_wikipedia_extract(title: str) -> str | None:
    """
    Calls Wikipedia's action API asking for the plain-text extract
    (explaintext=1 strips wiki markup/HTML, leaving readable text) of
    a single page. Returns None if the page doesn't exist.
    """
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": 1,
        "format": "json",
        "titles": title,
        # "redirects": 1 lets e.g. a slightly-off title still resolve correctly
        "redirects": 1,
    }
    # Wikipedia asks API consumers to identify themselves via User-Agent.
    headers = {"User-Agent": "domain-specific-rag-chatbot-tutorial/1.0"}

    # Retry on rate-limiting (HTTP 429) instead of crashing: wait longer each
    # attempt (1s, 2s, 4s...) before trying again -- this is called "exponential backoff".
    max_retries = 5
    for attempt in range(max_retries):
        response = requests.get(WIKIPEDIA_API_URL, params=params, headers=headers, timeout=10)
        if response.status_code == 429:
            wait_seconds = 2 ** attempt
            print(f"    (rate-limited, waiting {wait_seconds}s before retrying...)")
            time.sleep(wait_seconds)
            continue
        response.raise_for_status()
        data = response.json()
        break
    else:
        raise RuntimeError(f"Still rate-limited after {max_retries} retries for: {title}")

    pages = data["query"]["pages"]
    # `pages` is a dict keyed by page ID; "-1" means "page not found".
    for page_id, page in pages.items():
        if page_id == "-1":
            return None
        return page.get("extract")
    return None


def slugify(title: str) -> str:
    """Turns a Wikipedia title into a safe filename, e.g.
    'Transformer (deep learning architecture)' -> 'transformer_deep_learning_architecture'."""
    safe = "".join(c if c.isalnum() else "_" for c in title.lower())
    while "__" in safe:
        safe = safe.replace("__", "_")
    return safe.strip("_")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    saved, skipped = 0, 0

    for title in TOPICS:
        filename = f"{slugify(title)}.txt"
        filepath = os.path.join(OUTPUT_DIR, filename)

        # Resumability: don't re-fetch a topic we already saved from a
        # previous (possibly interrupted) run.
        if os.path.exists(filepath):
            print(f"  [SKIP] Already have: {title}")
            continue

        extract = fetch_wikipedia_extract(title)
        if not extract:
            print(f"  [MISS] No article found for: {title}")
            skipped += 1
            continue

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(extract)

        print(f"  [OK]   {title}  ->  {filepath}  ({len(extract)} chars)")
        saved += 1

        # Be a polite API citizen: delay between requests.
        time.sleep(1.0)

    print(f"\nDone. Saved {saved} articles, skipped {skipped}.")


if __name__ == "__main__":
    main()
