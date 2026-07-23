"""
rag.py

Core retrieval + generation logic for the RAG-based Security Policy
Assistant.

- retrieve(query, k)      -> top-k chunks via hybrid (dense + BM25)
                             search, with fused RRF scores plus the
                             individual dense/BM25 scores.
- generate_answer(query)  -> retrieves context, then asks an LLM to
                             answer using ONLY that context, with
                             citations to the source policy document.
                             If retrieval confidence is below a
                             threshold, the system abstains instead of
                             guessing.

Requires GROQ_API_KEY (free) or ANTHROPIC_API_KEY in the environment
for the generation step. Retrieval works without either.

Run interactively:
    python src/rag.py "Can I email a customer's SSN to a vendor?"
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from retriever import load_retriever

OUTPUT_DIR = Path(__file__).parent.parent / "outputs"

# Retrieval confidence threshold, checked against the DENSE similarity
# score of the top hit (not the fused RRF score -- RRF scores are only
# meaningful in relative rank order, not as an absolute confidence
# signal, so abstention is still gated on the interpretable cosine
# score). NOTE: calibrated per embedding backend -- the TF-IDF fallback
# and the real sentence-transformer model produce different score
# distributions. Re-check with eval/evaluate.py after switching
# backends.
ABSTAIN_THRESHOLDS = {
    "sentence-transformers/all-MiniLM-L6-v2": 0.35,
    "tfidf-svd-fallback": 0.15,
}

TOP_K = 4

SYSTEM_PROMPT = """You are a security & compliance policy assistant. You answer \
questions ONLY using the provided policy excerpts below. Rules:

1. Base your answer strictly on the provided excerpts. Do not use outside knowledge \
about GDPR, SOC 2, ISO 27001, or general security practices beyond what's in the excerpts.
2. Every claim in your answer must be traceable to a specific excerpt. Cite the source \
after each claim like this: [Source: <source_file> - <section_title>].
3. If the excerpts do not contain enough information to answer confidently, say so \
explicitly rather than guessing or filling gaps with general knowledge.
4. Be concise and direct -- this is an internal compliance tool, not a chatbot for \
casual conversation.
"""


class RagIndex:
    """
    Thin wrapper around HybridRetriever. Kept as a separate class (rather
    than folding evaluate.py/app.py over to use HybridRetriever directly)
    so retrieve()'s call signature and .backend attribute stay stable for
    the rest of the codebase.
    """

    def __init__(self):
        self.retriever = load_retriever()
        self.backend = self.retriever.backend_name

    def retrieve(self, query, k=TOP_K):
        return self.retriever.hybrid_search(query, k=k)

    def abstain_threshold(self):
        return ABSTAIN_THRESHOLDS.get(self.backend, 0.3)


def format_context(retrieved_chunks):
    blocks = []
    for c in retrieved_chunks:
        blocks.append(
            f"[Source: {c['source_file']} - {c['section_title']}] "
            f"(dense: {c['dense_score']:.3f}, bm25: {c['bm25_score']:.3f}, "
            f"fused: {c['rrf_score']:.4f})\n{c['text']}"
        )
    return "\n\n---\n\n".join(blocks)


def generate_answer(rag_index: RagIndex, query: str, k: int = TOP_K, verbose: bool = True):
    retrieved = rag_index.retrieve(query, k=k)
    top_score = retrieved[0]["score"] if retrieved else 0.0
    threshold = rag_index.abstain_threshold()

    if verbose:
        print(f"\n[retrieval] backend={rag_index.backend} top_dense_score={top_score:.3f} "
              f"threshold={threshold:.3f}")
        for c in retrieved:
            print(f"   - fused={c['rrf_score']:.4f}  dense={c['dense_score']:.3f}  "
                  f"bm25={c['bm25_score']:.2f}   {c['source_file']} :: {c['section_title']}")

    if top_score < threshold:
        return {
            "answer": ("I don't have enough relevant information in the current policy "
                       "set to answer this confidently. Please check with the Data "
                       "Protection Officer or Security team directly."),
            "abstained": True,
            "retrieved": retrieved,
        }

    context = format_context(retrieved)
    user_prompt = f"Policy excerpts:\n\n{context}\n\nQuestion: {query}"

    try:
        from llm_client import generate, get_provider
        provider = get_provider()
        answer_text = generate(SYSTEM_PROMPT, user_prompt, max_tokens=500)
        if verbose:
            print(f"[generation] provider={provider}")
    except Exception as e:
        answer_text = (f"[Generation step failed: {type(e).__name__}: {e}. "
                        f"Set GROQ_API_KEY (free -- https://console.groq.com/keys) "
                        f"or ANTHROPIC_API_KEY to enable answer generation. "
                        f"Retrieval succeeded -- see chunks below.]")

    return {"answer": answer_text, "abstained": False, "retrieved": retrieved}


def main():
    if len(sys.argv) < 2:
        print('Usage: python src/rag.py "your question here"')
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    rag_index = RagIndex()
    result = generate_answer(rag_index, query)

    print("\n" + "=" * 70)
    print(f"Q: {query}")
    print("=" * 70)
    print(result["answer"])
    print("=" * 70)


if __name__ == "__main__":
    main()
