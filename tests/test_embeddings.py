"""
Phase 3 — Embedding Tests
Verifies vector generation and dimension consistency.
"""
import pytest
import numpy as np
from backend.embeddings.embedder import Embedder
from backend.chunking.chunker import TextChunk

class TestEmbedder:
    """Test suite for Embedder."""

    @pytest.fixture(scope="module")
    def embedder(self):
        # Using a small model for faster testing
        return Embedder(model_name="all-MiniLM-L6-v2")

    def test_embed_single_string(self, embedder):
        vec = embedder.embed_text("Hello world")
        assert isinstance(vec, np.ndarray)
        assert len(vec.shape) == 1
        assert vec.shape[0] == 384  # Dimension for MiniLM-L6-v2

    def test_embed_list_of_strings(self, embedder):
        vecs = embedder.embed_text(["Hello", "World"])
        assert vecs.shape == (2, 384)

    def test_embed_chunks(self, embedder):
        chunks = [
            TextChunk(id="1", text="Chunk one", index=0, source_id="doc1", metadata={}),
            TextChunk(id="2", text="Chunk two", index=1, source_id="doc1", metadata={})
        ]
        vecs = embedder.embed_chunks(chunks)
        assert vecs.shape == (2, 384)

    def test_empty_chunks(self, embedder):
        vecs = embedder.embed_chunks([])
        assert vecs.size == 0
