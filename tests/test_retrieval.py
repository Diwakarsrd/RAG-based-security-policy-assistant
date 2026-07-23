"""
test_retrieval.py

Integration tests for the retrieval pipeline. These require the index
to already be built (run `python src/build_index.py` first) — they're
skipped automatically if the index artifacts aren't present, so `pytest`
still passes cleanly in a fresh checkout before the index is built.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

OUTPUT_DIR = Path(__file__).parent.parent / "outputs"

INDEX_BUILT = (OUTPUT_DIR / "faiss.index").exists() and (OUTPUT_DIR / "bm25.pkl").exists()

pytestmark = pytest.mark.skipif(
    not INDEX_BUILT,
    reason="Index not built yet — run `python src/build_index.py` first",
)


@pytest.fixture(scope="module")
def rag_index():
    from rag import RagIndex
    return RagIndex()


def test_retrieve_returns_requested_number_of_chunks(rag_index):
    results = rag_index.retrieve("What is the data retention period for financial records?", k=4)
    assert len(results) == 4


def test_retrieve_result_has_expected_fields(rag_index):
    results = rag_index.retrieve("encryption at rest requirements", k=1)
    chunk = results[0]
    for field in ("source_file", "section_title", "text", "score", "dense_score",
                  "bm25_score", "rrf_score"):
        assert field in chunk


def test_retrieve_finds_correct_document_for_clear_query(rag_index):
    """A question that clearly and only maps to one policy document
    should retrieve that document as the top hit."""
    results = rag_index.retrieve(
        "What is the difference between SOC 2 Type I and Type II reports?", k=1
    )
    assert results[0]["source_file"] == "soc2_trust_principles.md"


def test_retrieve_scores_are_sorted_descending(rag_index):
    results = rag_index.retrieve("vendor data processing agreement requirements", k=4)
    fused_scores = [r["rrf_score"] for r in results]
    assert fused_scores == sorted(fused_scores, reverse=True)


def test_abstains_on_clearly_out_of_scope_query(rag_index):
    from rag import generate_answer
    result = generate_answer(rag_index, "What's the weather like today?", verbose=False)
    assert result["abstained"] is True


def test_does_not_abstain_on_clearly_in_scope_query(rag_index):
    from rag import generate_answer
    result = generate_answer(
        rag_index, "How long must we retain financial and billing records?", verbose=False
    )
    assert result["abstained"] is False
