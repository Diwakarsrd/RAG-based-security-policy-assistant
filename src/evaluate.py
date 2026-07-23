"""
evaluate.py

Evaluates the RAG pipeline on a fixed test set (eval/test_questions.json):

1. Retrieval quality — hit@1 and hit@3: for questions with a known
   correct source document, did that document appear in the top-1 /
   top-3 retrieved chunks?

2. Abstention accuracy — for out-of-scope questions (no relevant
   policy exists), does the system correctly decline to answer instead
   of hallucinating?

3. (Optional, requires ANTHROPIC_API_KEY) Faithfulness — for a sample
   of in-scope questions, does the generated answer only make claims
   supported by the retrieved context? Checked with an LLM-as-judge
   pass, since this is hard to measure with simple string overlap.

Run:
    python src/evaluate.py
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from rag import RagIndex, generate_answer, format_context

EVAL_DIR = Path(__file__).parent.parent / "eval"
OUTPUT_DIR = Path(__file__).parent.parent / "outputs"

TOP_K_FOR_EVAL = 3


def load_test_set():
    with open(EVAL_DIR / "test_questions.json", "r", encoding="utf-8") as f:
        return json.load(f)


def _rank_metrics(ranked_source_files, expected_source_file):
    """Given an ordered list of source_files (best first) and the expected
    answer, return (hit@1, hit@3, reciprocal_rank)."""
    hit_1 = len(ranked_source_files) > 0 and ranked_source_files[0] == expected_source_file
    hit_3 = expected_source_file in ranked_source_files[:3]
    rr = 0.0
    for rank, sf in enumerate(ranked_source_files, start=1):
        if sf == expected_source_file:
            rr = 1.0 / rank
            break
    return hit_1, hit_3, rr


def evaluate_retrieval_ablation(rag_index, test_set):
    """
    Compares three retrieval strategies on the same in-scope questions:
    dense-only, BM25-only, and hybrid (RRF fusion) — to quantify whether
    hybrid retrieval actually earns its complexity over either signal
    alone, rather than just asserting it does.
    """
    in_scope = [q for q in test_set if q["expected_source_file"]]
    retriever = rag_index.retriever

    modes = {"dense_only": [], "bm25_only": [], "hybrid": []}

    for q in in_scope:
        query = q["question"]
        expected = q["expected_source_file"]

        dense_hits = retriever.dense_search(query, k=3)
        dense_files = [retriever.chunks[i]["source_file"] for i, _ in dense_hits]
        modes["dense_only"].append(_rank_metrics(dense_files, expected))

        bm25_hits = retriever.bm25_search(query, k=3)
        bm25_files = [retriever.chunks[i]["source_file"] for i, _ in bm25_hits]
        modes["bm25_only"].append(_rank_metrics(bm25_files, expected))

        hybrid_hits = retriever.hybrid_search(query, k=3)
        hybrid_files = [c["source_file"] for c in hybrid_hits]
        modes["hybrid"].append(_rank_metrics(hybrid_files, expected))

    summary = {}
    for mode, results in modes.items():
        n = len(results) or 1
        summary[mode] = {
            "hit@1": sum(r[0] for r in results) / n,
            "hit@3": sum(r[1] for r in results) / n,
            "mrr": sum(r[2] for r in results) / n,
        }
    return summary


def evaluate_retrieval(rag_index, test_set):
    """Compute hit@1 and hit@3 for in-scope questions, and abstention
    accuracy for out-of-scope questions."""
    in_scope = [q for q in test_set if q["expected_source_file"]]
    out_of_scope = [q for q in test_set if not q["expected_source_file"]]

    hit_at_1, hit_at_3 = 0, 0
    per_question_results = []

    for q in in_scope:
        retrieved = rag_index.retrieve(q["question"], k=TOP_K_FOR_EVAL)
        retrieved_files = [r["source_file"] for r in retrieved]

        got_hit_1 = retrieved_files[:1] == [q["expected_source_file"]] or (
            len(retrieved_files) > 0 and retrieved_files[0] == q["expected_source_file"]
        )
        got_hit_3 = q["expected_source_file"] in retrieved_files[:3]

        hit_at_1 += int(got_hit_1)
        hit_at_3 += int(got_hit_3)

        per_question_results.append({
            "id": q["id"],
            "question": q["question"],
            "expected": q["expected_source_file"],
            "retrieved_top3": retrieved_files[:3],
            "hit@1": got_hit_1,
            "hit@3": got_hit_3,
        })

    correct_abstentions = 0
    abstention_results = []
    for q in out_of_scope:
        result = generate_answer(rag_index, q["question"], k=TOP_K_FOR_EVAL, verbose=False)
        correctly_abstained = result["abstained"]
        correct_abstentions += int(correctly_abstained)
        abstention_results.append({
            "id": q["id"],
            "question": q["question"],
            "correctly_abstained": correctly_abstained,
            "top_retrieval_score": result["retrieved"][0]["score"] if result["retrieved"] else None,
        })

    n_in_scope = len(in_scope) or 1
    n_out_of_scope = len(out_of_scope) or 1

    return {
        "n_in_scope_questions": len(in_scope),
        "hit@1": hit_at_1 / n_in_scope,
        "hit@3": hit_at_3 / n_in_scope,
        "n_out_of_scope_questions": len(out_of_scope),
        "abstention_accuracy": correct_abstentions / n_out_of_scope,
        "per_question_retrieval": per_question_results,
        "per_question_abstention": abstention_results,
    }


def evaluate_faithfulness(rag_index, test_set, sample_size=5):
    """
    LLM-as-judge faithfulness check: for a sample of in-scope questions,
    generate an answer, then ask the model to judge whether every claim
    in the answer is actually supported by the retrieved context.
    Requires GROQ_API_KEY (free) or ANTHROPIC_API_KEY. Skipped gracefully
    if neither is available.
    """
    from llm_client import generate, get_provider
    provider = get_provider()
    if provider is None:
        return {"skipped": True,
                "reason": "No LLM provider configured — set GROQ_API_KEY (free, "
                          "https://console.groq.com/keys) or ANTHROPIC_API_KEY"}

    in_scope = [q for q in test_set if q["expected_source_file"]][:sample_size]
    results = []

    for q in in_scope:
        result = generate_answer(rag_index, q["question"], verbose=False)
        context = format_context(result["retrieved"])

        judge_prompt = f"""Context (source policy excerpts):
{context}

Generated answer:
{result['answer']}

Judge whether EVERY factual claim in the generated answer is directly supported by \
the context above. Respond with exactly one word: FAITHFUL or UNFAITHFUL, followed by \
a one-sentence reason."""

        judge_text = generate("You are a strict factual accuracy judge.", judge_prompt, max_tokens=100)
        results.append({
            "id": q["id"],
            "question": q["question"],
            "answer": result["answer"],
            "judge_verdict": judge_text.strip(),
        })

    n_faithful = sum(1 for r in results if r["judge_verdict"].upper().startswith("FAITHFUL"))
    return {
        "skipped": False,
        "provider": provider,
        "sample_size": len(results),
        "faithfulness_rate": n_faithful / len(results) if results else None,
        "details": results,
    }


def main():
    print("Loading index...")
    rag_index = RagIndex()
    test_set = load_test_set()

    print(f"Evaluating retrieval on {len(test_set)} test questions "
          f"(backend: {rag_index.backend})...\n")
    retrieval_results = evaluate_retrieval(rag_index, test_set)
    ablation_results = evaluate_retrieval_ablation(rag_index, test_set)

    print("=" * 60)
    print("RETRIEVAL ABLATION: dense-only vs BM25-only vs hybrid (RRF)")
    print("=" * 60)
    print(f"{'mode':<12} {'hit@1':>8} {'hit@3':>8} {'mrr':>8}")
    for mode, m in ablation_results.items():
        print(f"{mode:<12} {m['hit@1']:>8.2%} {m['hit@3']:>8.2%} {m['mrr']:>8.3f}")
    print()

    print("=" * 60)
    print("RETRIEVAL EVALUATION")
    print("=" * 60)
    print(f"hit@1: {retrieval_results['hit@1']:.2%}  "
          f"({retrieval_results['n_in_scope_questions']} in-scope questions)")
    print(f"hit@3: {retrieval_results['hit@3']:.2%}")
    print(f"Abstention accuracy (out-of-scope questions correctly declined): "
          f"{retrieval_results['abstention_accuracy']:.2%} "
          f"({retrieval_results['n_out_of_scope_questions']} out-of-scope questions)")

    print("\nPer-question retrieval detail:")
    for r in retrieval_results["per_question_retrieval"]:
        mark = "✓" if r["hit@1"] else ("~" if r["hit@3"] else "✗")
        print(f"  [{mark}] {r['id']}: {r['question'][:60]}...")
        print(f"        expected={r['expected']}  top3={r['retrieved_top3']}")

    print("\nAbstention detail:")
    for r in retrieval_results["per_question_abstention"]:
        mark = "✓" if r["correctly_abstained"] else "✗"
        print(f"  [{mark}] {r['id']}: {r['question'][:60]}... "
              f"(top score: {r['top_retrieval_score']:.3f})")

    print("\n" + "=" * 60)
    print("FAITHFULNESS EVALUATION (LLM-as-judge)")
    print("=" * 60)
    faithfulness_results = evaluate_faithfulness(rag_index, test_set)
    if faithfulness_results.get("skipped"):
        print(f"Skipped: {faithfulness_results['reason']}")
    else:
        print(f"Faithfulness rate: {faithfulness_results['faithfulness_rate']:.2%} "
              f"(sample size: {faithfulness_results['sample_size']})")
        for d in faithfulness_results["details"]:
            print(f"  {d['id']}: {d['judge_verdict']}")

    # Save full results to file
    all_results = {
        "retrieval": retrieval_results,
        "retrieval_ablation": ablation_results,
        "faithfulness": faithfulness_results,
    }
    with open(OUTPUT_DIR / "eval_results.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nFull results saved to {OUTPUT_DIR / 'eval_results.json'}")


if __name__ == "__main__":
    main()
