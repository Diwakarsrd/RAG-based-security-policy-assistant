"""
retriever.py

Hybrid retrieval: combines dense (embedding/FAISS) search with lexical
(BM25) search using Reciprocal Rank Fusion (RRF).

Why hybrid: dense embeddings are good at semantic similarity ("email a
customer's SSN" ~ "restricted data may never be emailed"), but can miss
exact-term matches that BM25 catches trivially — specific numbers,
regulation names, exact policy terms ("72 hours", "GDPR", "SOC 2 Type
II"). Fusing both rankings is a standard, well-studied way to get the
benefits of each without having to pick one. RRF is used (rather than
a weighted score blend) because it doesn't require normalizing two
very differently-scaled score distributions (cosine similarity vs
BM25 scores) — it only needs each ranker's *rank order*, which makes
it robust to whichever dense backend is active (real transformer
embeddings or the TF-IDF/SVD fallback).
"""

import pickle
import re
from pathlib import Path

import faiss
import numpy as np

OUTPUT_DIR = Path(__file__).parent.parent / "outputs"

RRF_K = 60  # standard RRF damping constant


def simple_tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class HybridRetriever:
    def __init__(self, chunks, faiss_index, bm25_index, embed_model, backend_name):
        self.chunks = chunks
        self.faiss_index = faiss_index
        self.bm25_index = bm25_index
        self.embed_model = embed_model
        self.backend_name = backend_name

    def dense_search(self, query, k):
        query_vec = self.embed_model.encode([query], normalize_embeddings=True)
        query_vec = np.asarray(query_vec, dtype="float32")
        scores, idxs = self.faiss_index.search(query_vec, k)
        return [(int(i), float(s)) for i, s in zip(idxs[0], scores[0]) if i != -1]

    def bm25_search(self, query, k):
        tokenized_query = simple_tokenize(query)
        scores = self.bm25_index.get_scores(tokenized_query)
        top_idx = np.argsort(scores)[::-1][:k]
        return [(int(i), float(scores[i])) for i in top_idx]

    def hybrid_search(self, query, k=4, candidate_pool=15):
        """
        Retrieves a larger candidate pool from each ranker, fuses their
        rank orders with RRF, and returns the top-k fused results. Each
        result includes both raw dense and BM25 scores for transparency
        (useful for debugging/explaining retrieval decisions).
        """
        dense_results = self.dense_search(query, candidate_pool)
        bm25_results = self.bm25_search(query, candidate_pool)

        dense_rank = {idx: rank for rank, (idx, _) in enumerate(dense_results)}
        bm25_rank = {idx: rank for rank, (idx, _) in enumerate(bm25_results)}
        dense_score_map = {idx: score for idx, score in dense_results}
        bm25_score_map = {idx: score for idx, score in bm25_results}

        all_idxs = set(dense_rank) | set(bm25_rank)
        fused = []
        for idx in all_idxs:
            rrf_score = 0.0
            if idx in dense_rank:
                rrf_score += 1.0 / (RRF_K + dense_rank[idx] + 1)
            if idx in bm25_rank:
                rrf_score += 1.0 / (RRF_K + bm25_rank[idx] + 1)
            fused.append((idx, rrf_score))

        fused.sort(key=lambda x: x[1], reverse=True)
        top = fused[:k]

        results = []
        for idx, rrf_score in top:
            chunk = self.chunks[idx]
            results.append({
                **chunk,
                "rrf_score": rrf_score,
                "dense_score": dense_score_map.get(idx, 0.0),
                "bm25_score": bm25_score_map.get(idx, 0.0),
                # 'score' kept for backward compatibility with abstention
                # thresholding, which is calibrated on the dense score.
                "score": dense_score_map.get(idx, 0.0),
            })
        return results


def load_retriever():
    """Loads all index artifacts and returns a ready HybridRetriever."""
    import json
    from embedder import get_embedder, EMBED_MODEL_NAME

    with open(OUTPUT_DIR / "chunks.json", "r", encoding="utf-8") as f:
        chunks = json.load(f)
    faiss_index = faiss.read_index(str(OUTPUT_DIR / "faiss.index"))
    with open(OUTPUT_DIR / "bm25.pkl", "rb") as f:
        bm25_index = pickle.load(f)
    with open(OUTPUT_DIR / "backend.txt", "r") as f:
        backend = f.read().strip()

    if backend == f"sentence-transformers/{EMBED_MODEL_NAME}":
        from sentence_transformers import SentenceTransformer
        embed_model = SentenceTransformer(EMBED_MODEL_NAME)
    else:
        with open(OUTPUT_DIR / "embedder.pkl", "rb") as f:
            saved = pickle.load(f)
        embed_model = saved["model"]

    return HybridRetriever(chunks, faiss_index, bm25_index, embed_model, backend)
