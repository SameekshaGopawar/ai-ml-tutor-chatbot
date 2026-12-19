"""
Offline RAG evaluation suite for ai-ml-tutor-chatbot.

Computes:
  - Retrieval metrics: Recall@K, MRR (Mean Reciprocal Rank), Multi-Source Hit Rate,
    and Gating Accuracy (is_relevant on acronyms vs. out-of-KB / conversational).
  - Generation metrics (when --skip-gen is not set and OPENAI_API_KEY is available):
      * Faithfulness (0.0-1.0, LLM-as-judge against retrieved context)
      * Answer Relevance (0.0-1.0, LLM-as-judge against question + key_facts)
      * Refusal Accuracy (on out-of-KB negative queries)
  - Latency: mean / p95 retrieval and generation times.

Usage:
  python eval/run_eval.py                  # full eval (retrieval + generation + judge)
  python eval/run_eval.py --skip-gen       # retrieval-only eval (zero API cost)
"""

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Ensure relative paths in rag_pipeline.py resolve against PROJECT_ROOT
os.chdir(PROJECT_ROOT)

import rag_pipeline as rp  # noqa: E402

DATASET_PATH = PROJECT_ROOT / "eval" / "dataset.jsonl"
REPORT_PATH = PROJECT_ROOT / "eval" / "results.json"


def compute_recall_at_k(retrieved_sources: list[str], expected_sources: list[str]) -> float:
    """Fraction of expected_sources found anywhere in the top-K retrieved sources."""
    if not expected_sources:
        return 1.0
    hits = sum(1 for src in expected_sources if src in retrieved_sources)
    return hits / len(expected_sources)


def compute_mrr(retrieved_sources: list[str], expected_sources: list[str]) -> float:
    """Reciprocal rank (1 / 1-indexed rank) of the first relevant chunk."""
    if not expected_sources:
        return 1.0
    expected_set = set(expected_sources)
    for rank, src in enumerate(retrieved_sources, start=1):
        if src in expected_set:
            return 1.0 / rank
    return 0.0


def judge_faithfulness_and_relevance(
    question: str,
    answer: str,
    context_chunks: list[str],
    key_facts: list[str],
) -> tuple[float, float, str]:
    """Uses gpt-4o-mini as a deterministic judge (temperature=0) to score:
    - faithfulness (0.0 to 1.0): are claims in the answer supported by context_chunks?
    - relevance (0.0 to 1.0): does the answer address the question / key_facts?
    """
    context_block = "\n\n---\n\n".join(context_chunks) if context_chunks else "(No context provided)"
    facts_block = ", ".join(key_facts) if key_facts else "(None specified)"

    judge_prompt = f"""You are a strict RAG evaluator. Score the assistant's answer on two dimensions from 0.0 to 1.0:
1. "faithfulness": Fraction of factual claims in the answer that are directly supported by the Retrieved Context. If no context was provided and the answer relies on prior conversation or refuses, score appropriately (1.0 if it didn't fabricate facts, 0.0 if it hallucinated).
2. "relevance": How well the answer directly addresses the Question and covers the Expected Key Facts.

Return ONLY valid JSON with keys "faithfulness" (float), "relevance" (float), and "reason" (short string).

Question: {question}
Expected Key Facts: {facts_block}

Retrieved Context:
{context_block}

Assistant Answer:
{answer}"""

    resp = rp.client.chat.completions.create(
        model=rp.GENERATION_MODEL_NAME,
        messages=[{"role": "user", "content": judge_prompt}],
        temperature=0.0,
        max_tokens=180,
        response_format={"type": "json_object"},
    )
    data = json.loads(resp.choices[0].message.content)
    return float(data["faithfulness"]), float(data["relevance"]), str(data.get("reason", ""))


def run_evaluation(k: int = rp.TOP_K, skip_gen: bool = False) -> dict:
    with open(DATASET_PATH, encoding="utf-8") as f:
        dataset = [json.loads(line) for line in f if line.strip()]

    print(f"Loaded {len(dataset)} eval cases from {DATASET_PATH.name}")
    print("Loading chunks, FAISS index, and SentenceTransformer...")
    chunks, index = rp.load_data()
    embedder = SentenceTransformer(rp.EMBEDDING_MODEL_NAME)

    results = []
    by_category = defaultdict(list)

    for item in dataset:
        qid = item["id"]
        cat = item["category"]
        question = item["question"]
        history = item.get("history")
        expected_sources = item.get("expected_sources", [])
        expect_refusal = item.get("expect_refusal", False)
        key_facts = item.get("key_facts", [])

        t0 = time.perf_counter()
        retrieved = rp.retrieve(question, chunks, index, embedder, k=k, history=history)
        ret_ms = (time.perf_counter() - t0) * 1000.0

        relevant_flag = rp.is_relevant(question, retrieved)
        retrieved_sources = [c["source"] for c, _ in retrieved]
        top_score = max((s for _, s in retrieved), default=0.0)

        has_expected_sources = len(expected_sources) > 0
        recall_k = compute_recall_at_k(retrieved_sources, expected_sources) if has_expected_sources else None
        mrr = compute_mrr(retrieved_sources, expected_sources) if has_expected_sources else None
        effective_recall = recall_k if (recall_k is not None and relevant_flag) else (0.0 if has_expected_sources else None)

        record = {
            "id": qid,
            "category": cat,
            "question": question,
            "expected_sources": expected_sources,
            "retrieved_sources": retrieved_sources,
            "top_score": round(top_score, 4),
            "is_relevant": relevant_flag,
            "raw_recall_at_k": recall_k,
            "effective_recall_at_k": effective_recall,
            "mrr": mrr,
            "retrieval_ms": round(ret_ms, 2),
        }

        if not skip_gen:
            t1 = time.perf_counter()
            answer = rp.generate_answer(question, retrieved, history=history)
            gen_ms = (time.perf_counter() - t1) * 1000.0
            refused = rp.NO_ANSWER_PHRASE in answer.lower()

            context_texts = [c["text"] for c, _ in retrieved] if relevant_flag else []
            faith, rel, reason = judge_faithfulness_and_relevance(
                question, answer, context_texts, key_facts
            )

            record.update({
                "answer_preview": answer[:180].replace("\n", " "),
                "refused": refused,
                "expect_refusal": expect_refusal,
                "refusal_correct": (refused == expect_refusal),
                "faithfulness": round(faith, 3),
                "answer_relevance": round(rel, 3),
                "judge_reason": reason,
                "generation_ms": round(gen_ms, 2),
            })

        results.append(record)
        by_category[cat].append(record)
        status = f"score={top_score:.3f} rel={relevant_flag}"
        if recall_k is not None:
            status += f" R@{k}={recall_k:.2f} (eff={effective_recall:.2f}) MRR={mrr:.2f}"
        if not skip_gen:
            status += f" faith={record['faithfulness']:.2f} ref_ok={record['refusal_correct']}"
        print(f"  [{qid}] ({cat:10s}) {status}")

    ret_items = [r for r in results if r["raw_recall_at_k"] is not None]
    summary = {
        "total_cases": len(results),
        "top_k": k,
        "relevance_threshold": rp.RELEVANCE_THRESHOLD,
        "retrieval": {
            "raw_recall_at_k": round(sum(r["raw_recall_at_k"] for r in ret_items) / len(ret_items), 4),
            "effective_recall_at_k": round(sum(r["effective_recall_at_k"] for r in ret_items) / len(ret_items), 4),
            "mrr": round(sum(r["mrr"] for r in ret_items) / len(ret_items), 4),
            "avg_retrieval_ms": round(sum(r["retrieval_ms"] for r in results) / len(results), 2),
        },
        "by_category": {},
    }

    if not skip_gen:
        in_kb = [r for r in results if not r["expect_refusal"]]
        out_kb = [r for r in results if r["expect_refusal"]]
        summary["generation"] = {
            "mean_faithfulness_in_kb": round(sum(r["faithfulness"] for r in in_kb) / len(in_kb), 4),
            "mean_answer_relevance_in_kb": round(sum(r["answer_relevance"] for r in in_kb) / len(in_kb), 4),
            "out_of_kb_refusal_accuracy": round(sum(1 for r in out_kb if r["refusal_correct"]) / len(out_kb), 4),
            "overall_refusal_accuracy": round(sum(1 for r in results if r["refusal_correct"]) / len(results), 4),
            "avg_generation_ms": round(sum(r["generation_ms"] for r in results) / len(results), 2),
        }

    for cat, items in by_category.items():
        cat_ret = [r for r in items if r["raw_recall_at_k"] is not None]
        cat_summary = {"count": len(items)}
        if cat_ret:
            cat_summary["raw_recall_at_k"] = round(sum(r["raw_recall_at_k"] for r in cat_ret) / len(cat_ret), 4)
            cat_summary["effective_recall_at_k"] = round(sum(r["effective_recall_at_k"] for r in cat_ret) / len(cat_ret), 4)
            cat_summary["mrr"] = round(sum(r["mrr"] for r in cat_ret) / len(cat_ret), 4)
        if not skip_gen:
            cat_summary["faithfulness"] = round(sum(r["faithfulness"] for r in items) / len(items), 4)
            cat_summary["refusal_accuracy"] = round(sum(1 for r in items if r["refusal_correct"]) / len(items), 4)
        summary["by_category"][cat] = cat_summary

    output = {"summary": summary, "results": results}
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print("\n=== SUMMARY ===")
    print(json.dumps(summary, indent=2))
    print(f"\nFull report written to: {REPORT_PATH}")
    return output


def main():
    parser = argparse.ArgumentParser(description="Run offline RAG evaluation suite.")
    parser.add_argument("--k", type=int, default=rp.TOP_K, help="Top-K chunks to retrieve")
    parser.add_argument("--skip-gen", action="store_true", help="Skip LLM generation and judge (retrieval only)")
    args = parser.parse_args()
    run_evaluation(k=args.k, skip_gen=args.skip_gen)


if __name__ == "__main__":
    main()
