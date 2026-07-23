"""
embedder.py

Provides get_embedder(), which returns a sentence-transformer model by
default. If the Hugging Face Hub is unreachable (e.g. in a sandboxed /
offline environment with no internet access), it transparently falls
back to a local TF-IDF + SVD (LSA) embedder with the same .encode()
interface, fit on the corpus itself, so the pipeline still runs
end-to-end without external downloads.

On a normal machine with internet access, this will always use the real
sentence-transformer model (all-MiniLM-L6-v2) — the fallback exists
purely for network-restricted environments.
"""

import numpy as np

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


class TfidfSvdEmbedder:
    """
    Offline fallback embedder: TF-IDF vectors reduced via truncated SVD
    (i.e. classic Latent Semantic Analysis). Not a transformer model —
    used only when sentence-transformers can't reach Hugging Face Hub.
    Exposes the same .encode(texts, normalize_embeddings=True) interface
    so it's a drop-in replacement in the rest of the pipeline.
    """

    def __init__(self, n_components=128):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD

        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
        self.svd = TruncatedSVD(n_components=n_components, random_state=42)
        self._fitted = False

    def fit(self, texts):
        tfidf = self.vectorizer.fit_transform(texts)
        n_comp = min(self.svd.n_components, tfidf.shape[1] - 1, tfidf.shape[0] - 1)
        if n_comp < self.svd.n_components:
            from sklearn.decomposition import TruncatedSVD
            self.svd = TruncatedSVD(n_components=max(n_comp, 2), random_state=42)
        self.svd.fit(tfidf)
        self._fitted = True

    def encode(self, texts, show_progress_bar=False, normalize_embeddings=True):
        if isinstance(texts, str):
            texts = [texts]
        if not self._fitted:
            # Encoding a query after the corpus has already been fit:
            # transform only, don't refit.
            tfidf = self.vectorizer.transform(texts)
        else:
            tfidf = self.vectorizer.transform(texts)
        vecs = self.svd.transform(tfidf)
        vecs = np.asarray(vecs, dtype="float32")
        if normalize_embeddings:
            norms = np.linalg.norm(vecs, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            vecs = vecs / norms
        return vecs


def get_embedder(corpus_texts_for_fallback_fit=None):
    """
    Returns (embedder, backend_name).
    Tries sentence-transformers first; falls back to TF-IDF+SVD if the
    model can't be downloaded (no internet / Hugging Face unreachable).
    """
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(EMBED_MODEL_NAME)
        return model, f"sentence-transformers/{EMBED_MODEL_NAME}"
    except Exception as e:
        print(f"[embedder] Could not load sentence-transformers model "
              f"({type(e).__name__}: falling back to local TF-IDF+SVD embedder). "
              f"On a machine with internet access this will use the real transformer model.")
        embedder = TfidfSvdEmbedder()
        if corpus_texts_for_fallback_fit is not None:
            embedder.fit(corpus_texts_for_fallback_fit)
        return embedder, "tfidf-svd-fallback"
