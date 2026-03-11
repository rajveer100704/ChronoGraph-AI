"""
Phase 5 — Topic Model Tests
Verifies topic clustering and label generation.
"""
import pytest
from backend.topic_model.topic_engine import TopicEngine
from backend.chunking.chunker import TextChunk
from backend.embeddings.embedder import Embedder

class TestTopicEngine:
    """Test suite for TopicEngine."""

    @pytest.fixture(scope="module")
    def engine(self):
        return TopicEngine(n_clusters=2)

    @pytest.fixture(scope="module")
    def embedder(self):
        return Embedder()

    def test_fit_topics_with_embeddings(self, engine, embedder):
        test_data = [
            "Cat is a feline animal.", "Dogs are loyal pets.",
            "Physics is the study of matter.", "Quantum mechanics is hard."
        ]
        chunks = [TextChunk(id=str(i), text=t, index=i, source_id="1", metadata={}) for i, t in enumerate(test_data)]
        embeddings = embedder.embed_chunks(chunks)
        
        topics, labels = engine.fit_topics(chunks, embeddings=embeddings)
        
        assert len(topics) == len(chunks)
        assert len(labels) == 2
        assert all(isinstance(t, int) for t in topics)

    def test_fit_no_embeddings(self, engine):
        chunks = [TextChunk(id="1", text="Sample", index=0, source_id="1", metadata={})]
        topics, labels = engine.fit_topics(chunks, embeddings=None)
        assert topics == []
        assert labels == []
