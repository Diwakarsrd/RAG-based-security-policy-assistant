"""
test_chunking.py

Unit tests for document chunking logic (build_index.py). These don't
require the index to be built or any API keys — pure logic tests.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from build_index import split_into_sections, chunk_section, build_chunks, simple_tokenize


def test_split_into_sections_basic():
    text = "# Title\nintro text\n\n## Section A\ncontent A\n\n## Section B\ncontent B"
    sections = split_into_sections(text)
    assert len(sections) == 3
    assert sections[1].startswith("## Section A")
    assert sections[2].startswith("## Section B")


def test_split_into_sections_no_headers():
    text = "just a plain paragraph with no markdown headers at all"
    sections = split_into_sections(text)
    assert len(sections) == 1
    assert sections[0] == text


def test_chunk_section_short_text_not_split():
    short_text = " ".join(["word"] * 50)  # well under CHUNK_SIZE_WORDS
    chunks = chunk_section(short_text)
    assert len(chunks) == 1
    assert chunks[0] == short_text


def test_chunk_section_long_text_is_split_with_overlap():
    long_text = " ".join(f"word{i}" for i in range(500))
    chunks = chunk_section(long_text, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    # verify overlap: last N words of chunk[0] should reappear at the
    # start of chunk[1]
    chunk0_words = chunks[0].split()
    chunk1_words = chunks[1].split()
    assert chunk0_words[-20:] == chunk1_words[:20]


def test_chunk_section_no_word_loss():
    """Every word in the original section must appear in the union of chunks
    (sliding window shouldn't silently drop content)."""
    long_text = " ".join(f"word{i}" for i in range(437))
    chunks = chunk_section(long_text, chunk_size=100, overlap=25)
    all_chunk_words = set()
    for c in chunks:
        all_chunk_words.update(c.split())
    original_words = set(long_text.split())
    assert original_words.issubset(all_chunk_words)


def test_build_chunks_produces_required_metadata_fields():
    docs = [{
        "doc_id": "test_doc",
        "source_file": "test_doc.md",
        "text": "# Test Doc\n\n## First Section\nSome content here.\n\n## Second Section\nMore content here.",
    }]
    chunks = build_chunks(docs)
    assert len(chunks) >= 2
    for c in chunks:
        for field in ("chunk_id", "doc_id", "source_file", "section_title", "text"):
            assert field in c
        assert c["doc_id"] == "test_doc"
        assert c["source_file"] == "test_doc.md"


def test_simple_tokenize_lowercases_and_strips_punctuation():
    tokens = simple_tokenize("GDPR Article 17: the Right to Erasure!")
    assert tokens == ["gdpr", "article", "17", "the", "right", "to", "erasure"]


def test_simple_tokenize_empty_string():
    assert simple_tokenize("") == []
