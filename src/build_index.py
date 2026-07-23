"""
build_index.py

Reads all policy documents from /corpus, splits them into overlapping
chunks, embeds each chunk with a sentence-transformer model, and builds
a FAISS index for fast nearest-neighbor retrieval.

Run:
    python src/build_index.py
"""

import json
import os
import re
from pathlib import Path

import faiss
import numpy as np
import pickle
from rank_bm25 import BM25Okapi

from embedder import get_embedder

CORPUS_DIR = Path(__file__).parent.parent / "corpus"
OUTPUT_DIR = Path(__file__).parent.parent / "outputs"

CHUNK_SIZE_WORDS = 180   # target chunk size in words
CHUNK_OVERLAP_WORDS = 40  # overlap between consecutive chunks


def simple_tokenize(text):
    """Lowercase word tokenizer for BM25 — simple and dependency-free."""
    return re.findall(r"[a-z0-9]+", text.lower())


def load_documents():
    """Load every markdown file in the corpus directory."""
    docs = []
    for path in sorted(CORPUS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        docs.append({"doc_id": path.stem, "source_file": path.name, "text": text})
    return docs


def split_into_sections(text):
    """
    Split a markdown doc on '## ' headers so each chunk stays within a
    single logical section where possible (keeps chunks semantically
    coherent rather than cutting mid-topic).
    """
    parts = re.split(r"\n(?=## )", text)
    return [p.strip() for p in parts if p.strip()]


def chunk_section(section_text, chunk_size=CHUNK_SIZE_WORDS, overlap=CHUNK_OVERLAP_WORDS):
    """Word-based sliding-window chunking within a section."""
    words = section_text.split()
    if len(words) <= chunk_size:
        return [section_text]

    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        chunks.append(" ".join(chunk_words))
        if end >= len(words):
            break
        start = end - overlap
    return chunks


def build_chunks(docs):
    """Turn all documents into a flat list of chunk records with metadata."""
    chunks = []
    for doc in docs:
        sections = split_into_sections(doc["text"])
        for section in sections:
            # Grab the section header (first line) to keep as metadata
            header_match = re.match(r"##?\s*(.+)", section.split("\n")[0])
            section_title = header_match.group(1).strip() if header_match else doc["doc_id"]

            for i, chunk_text in enumerate(chunk_section(section)):
                chunks.append({
                    "chunk_id": f"{doc['doc_id']}::{section_title}::{i}",
                    "doc_id": doc["doc_id"],
                    "source_file": doc["source_file"],
                    "section_title": section_title,
                    "text": chunk_text,
                })
    return chunks


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    print(f"Loading documents from {CORPUS_DIR} ...")
    docs = load_documents()
    print(f"  Loaded {len(docs)} documents")

    print("Chunking documents...")
    chunks = build_chunks(docs)
    print(f"  Produced {len(chunks)} chunks "
          f"(avg {sum(len(c['text'].split()) for c in chunks) / len(chunks):.0f} words/chunk)")

    print("Loading embedding model...")
    texts = [c["text"] for c in chunks]
    model, backend = get_embedder(corpus_texts_for_fallback_fit=texts)
    print(f"  Using backend: {backend}")

    print("Embedding chunks...")
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
    embeddings = np.array(embeddings, dtype="float32")

    # Persist the fitted embedder + backend name so rag.py encodes queries
    # the exact same way (critical for the TF-IDF fallback, which must
    # reuse the fitted vectorizer/SVD rather than refitting on a query).
    with open(OUTPUT_DIR / "embedder.pkl", "wb") as f:
        pickle.dump({"backend": backend, "model": model if backend != f"sentence-transformers/all-MiniLM-L6-v2" else None}, f)
    with open(OUTPUT_DIR / "backend.txt", "w") as f:
        f.write(backend)

    print("Building FAISS index (cosine similarity via inner product on normalized vectors)...")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    faiss.write_index(index, str(OUTPUT_DIR / "faiss.index"))
    with open(OUTPUT_DIR / "chunks.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2)

    print("Building BM25 (lexical) index for hybrid retrieval...")
    tokenized_corpus = [simple_tokenize(t) for t in texts]
    bm25 = BM25Okapi(tokenized_corpus)
    with open(OUTPUT_DIR / "bm25.pkl", "wb") as f:
        pickle.dump(bm25, f)

    print(f"\nSaved dense index to {OUTPUT_DIR / 'faiss.index'}")
    print(f"Saved BM25 index to {OUTPUT_DIR / 'bm25.pkl'}")
    print(f"Saved {len(chunks)} chunk records to {OUTPUT_DIR / 'chunks.json'}")


if __name__ == "__main__":
    main()
