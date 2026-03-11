"""
Phase 2 — Chunking Tests
Verifies sliding window logic and metadata preservation.
"""
import pytest
from backend.chunking.chunker import SemanticChunker, TextChunk

class TestSemanticChunker:
    """Test suite for SemanticChunker."""

    def test_basic_chunking(self):
        chunker = SemanticChunker(chunk_size=20, chunk_overlap=0)
        text = "12345678901234567890EXTRA"
        chunks = chunker.chunk_document(text)
        assert len(chunks) == 2
        assert chunks[0].text == "12345678901234567890"
        assert chunks[1].text == "EXTRA"

    def test_sliding_window_overlap(self):
        chunker = SemanticChunker(chunk_size=20, chunk_overlap=5)
        text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        # 1: A..T (0-20)
        # 2: P..Z (15-end)
        chunks = chunker.chunk_document(text)
        assert len(chunks) == 2
        assert chunks[1].text.startswith("PQRST")

    def test_metadata_preservation(self):
        chunker = SemanticChunker()
        meta = {"author": "John Doe", "date": "2024-03-07"}
        chunks = chunker.chunk_document("Sample text", source_id="src_1", extra_metadata=meta)
        assert len(chunks) == 1
        assert chunks[0].source_id == "src_1"
        assert chunks[0].metadata["author"] == "John Doe"

    def test_empty_text(self):
        chunker = SemanticChunker()
        chunks = chunker.chunk_document("")
        assert chunks == []

    def test_chunk_ids_unique(self):
        chunker = SemanticChunker(chunk_size=5, chunk_overlap=0)
        text = "ABCDEFGHIJ"
        chunks = chunker.chunk_document(text)
        assert len(chunks) == 2
        assert chunks[0].id != chunks[1].id
