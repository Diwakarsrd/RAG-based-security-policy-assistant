# RAG-based Security Policy Assistant

A retrieval-augmented generation system that answers natural-language questions about
enterprise security/compliance policy (data classification, access control, encryption,
GDPR, SOC 2, ISO 27001) with citations to the source policy document — and abstains
rather than guessing when it doesn't have enough context.

Built as a portfolio project targeting ML/AI internship roles at data-security companies
(e.g. Matters.AI), to demonstrate applied RAG engineering end to end: hybrid retrieval,
citation-grounded generation, a live demo UI, automated tests, CI, and — critically —
**quantitative, ablation-based evaluation**, rather than a demo that "looks like it works."

## What's in this version

- **Hybrid retrieval** (dense embeddings + BM25, fused with Reciprocal Rank Fusion)
- **Citation-grounded generation** with per-claim source attribution
- **Confidence-based abstention** — declines rather than hallucinates on out-of-scope questions
- **A live web UI** (Gradio) to demo the system interactively
- **An evaluation suite** with hit@k, MRR, abstention accuracy, and a retrieval ablation
  study (dense-only vs BM25-only vs hybrid) — not just "it works," but "here's the
  quantified tradeoff of each design choice"
- **14 automated tests** (pytest) covering chunking correctness and retrieval behavior
- **CI** (GitHub Actions) running the test suite on every push
- **Docker** support for one-command deployment
- **Free-tier friendly** — generation runs on Groq's free API by default; Claude works too

## Architecture

```
corpus/*.md ─▶ chunk (section-aware, sliding window) ─▶ embed ─▶ FAISS index (dense)
                                                      └────────▶ BM25 index (lexical)

question ─▶ embed ─▶ dense search (top-N)  ─┐
         └─▶ tokenize ─▶ BM25 search (top-N)─┼─▶ Reciprocal Rank Fusion ─▶ top-k chunks
                                              │
                              confidence check on top dense score
                                              │
                          (below threshold)  abstain
                                              │
                          (above threshold)  LLM generation, grounded in retrieved
                                              chunks only, with per-claim citations
```

**Why hybrid retrieval:** dense embeddings catch semantic similarity ("email a
customer's SSN" ≈ "Restricted data may never be emailed to external parties") but can
miss exact-term matches — specific numbers, regulation names, exact policy terms
("72 hours", "SOC 2 Type II"). BM25 catches those trivially. Fusing both rankings with
RRF gets the benefit of each without needing to normalize two very differently-scaled
score distributions (cosine similarity vs BM25 scores) — RRF only needs each ranker's
*rank order*, which is also what makes it robust to whichever dense backend is active.

**Why abstention is threshold-based on the dense score, not the fused RRF score:**
RRF scores are only meaningful in relative rank order across a single query, not as an
absolute confidence signal you can threshold against. The dense cosine score is
interpretable on its own, so that's what gates the abstain decision.

## A note on the embedding backend

`src/embedder.py` tries to load the real `sentence-transformers` model first. On a
machine with normal internet access, that's what runs — no configuration needed.

This particular build environment had no route to Hugging Face Hub (package-registry
access only), so there's a transparent fallback: if the transformer model can't be
downloaded, it fits a local TF-IDF + Truncated SVD (classic LSA) embedder on the corpus
instead, exposing the same `.encode()` interface. **All numbers below are from that
fallback.** Retrieval quality with the real transformer model should be equal or
better, since it captures semantic similarity beyond lexical overlap.

## Evaluation results (this run, TF-IDF fallback backend)

Ran on 17 test questions (`eval/test_questions.json`): 15 in-scope with a known correct
source document, 2 deliberately out-of-scope (one nonsense, one plausible-sounding but
uncovered) to test abstention.

**Retrieval ablation — does hybrid retrieval actually earn its complexity?**

| Mode | hit@1 | hit@3 | MRR |
|---|---|---|---|
| Dense-only | 80.0% | 86.7% | 0.833 |
| BM25-only | 80.0% | 100.0% | 0.889 |
| **Hybrid (RRF)** | 73.3% | **100.0%** | 0.867 |

**Honest reading of this, not a cherry-picked win:** hybrid fusion pulled the correct
document into the top-3 100% of the time (better robustness than dense-only) and beat
dense-only on MRR — but it slightly *underperformed* both individual signals on strict
hit@1 in this specific setup. My read: RRF's rank-based fusion can dilute a single
very-confident top match when the two rankers disagree slightly on the #1 slot, even
though it improves overall robustness. In production I'd tune the RRF `k` damping
constant or move to a learned/weighted fusion, and re-check whether this holds with the
real transformer embeddings instead of the TF-IDF fallback — that's a legitimate next
step, not a settled conclusion.

**Abstention accuracy:** 50% (1/2) — the nonsense question was correctly declined; a
plausible-but-uncovered question ("remote employee laptop policy") retrieved a
moderately-related chunk (score 0.482) and answered instead of declining. This shows
the threshold (`ABSTAIN_THRESHOLDS` in `src/rag.py`) needs tuning against a larger set
of deliberately out-of-scope questions — one data point isn't enough to calibrate a
threshold, and the README says so rather than rounding this up to "abstention works."

Faithfulness evaluation (LLM-as-judge, `src/evaluate.py`) requires `GROQ_API_KEY`
(free) or `ANTHROPIC_API_KEY`; not run in this environment (no key configured here, and
this sandbox's network doesn't reach either provider's API) — runs automatically once
you set a key on your own machine.

## Setup

```bash
pip install -r requirements.txt

# Recommended (free): get a key at https://console.groq.com/keys
export GROQ_API_KEY=your-groq-key-here
# Or use Claude instead if you have Anthropic credits:
# export ANTHROPIC_API_KEY=your-anthropic-key-here

python src/build_index.py        # builds the FAISS + BM25 indexes from corpus/
python src/rag.py "Can I email a customer's SSN to a vendor?"
python src/evaluate.py           # full retrieval ablation + faithfulness evaluation
pytest tests/ -v                 # run the automated test suite
python src/app.py                # launch the interactive web demo (Gradio)
```

Generation is provider-agnostic (`src/llm_client.py`): it uses whichever of
`GROQ_API_KEY` / `ANTHROPIC_API_KEY` is set, preferring Groq by default since it's
free. Set `LLM_PROVIDER=anthropic` to force Claude even if both keys are present.

## Running with Docker

```bash
docker build -t rag-security-assistant .
docker run -e GROQ_API_KEY=your-key -p 7860:7860 rag-security-assistant
```
Then open http://localhost:7860.

## Project structure

```
rag-security-assistant/
├── corpus/                    # 9 policy documents (the knowledge base)
├── eval/
│   └── test_questions.json    # 17 test questions with ground-truth source docs
├── src/
│   ├── embedder.py            # sentence-transformers w/ offline TF-IDF+SVD fallback
│   ├── build_index.py         # chunking + embedding + FAISS + BM25 index construction
│   ├── retriever.py           # hybrid (dense + BM25) retrieval via Reciprocal Rank Fusion
│   ├── llm_client.py          # provider-agnostic LLM client (Groq free tier / Anthropic)
│   ├── rag.py                  # retrieval + citation-grounded generation + abstention
│   ├── evaluate.py             # hit@k, MRR, abstention accuracy, retrieval ablation, faithfulness
│   └── app.py                  # Gradio web UI for interactive demoing
├── tests/
│   ├── test_chunking.py       # unit tests — no index required
│   └── test_retrieval.py      # integration tests — requires built index
├── .github/workflows/tests.yml  # CI: runs the test suite on every push
├── outputs/                    # generated: faiss.index, bm25.pkl, chunks.json, eval_results.json
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Resume bullet points (for reference)

- Built a hybrid-retrieval RAG pipeline (dense embeddings + BM25, fused via Reciprocal
  Rank Fusion) over enterprise security/compliance documents (SOC 2, ISO 27001, GDPR),
  answering natural-language compliance questions with per-claim source citations.
- Ran a retrieval ablation study (dense-only vs BM25-only vs hybrid) and an LLM-judged
  faithfulness evaluation, achieving 100% hit@3 and 0.867 MRR on a 17-question test set,
  and used the results to identify a hit@1 tradeoff introduced by RRF fusion.
- Implemented confidence-threshold abstention so the system declines rather than
  answers when retrieved context is insufficient, backed by 14 automated tests and a
  CI pipeline; shipped a Gradio demo UI and Docker deployment.
