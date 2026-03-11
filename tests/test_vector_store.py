"""
Phase 4 — Vector Store Tests
Verifies FAISS search accuracy and persistence.
"""
import pytest
import numpy as np
import os
from backend.vector_store.faiss_store import FAISSStore

class TestFAISSStore:
    """Test suite for FAISSStore."""

    def test_add_and_search(self):
        store = FAISSStore(dimension=4)
        # Vector A: [1, 0, 0, 0], Vector B: [0, 1, 0, 0]
        vectors = np.array([[1, 0, 0, 0], [0, 1, 0, 0]], dtype='float32')
        ids = ["v1", "v2"]
        store.add(vectors, ids)
        
        assert store.total_count == 2
        
        # Search for something close to v1
        query = np.array([[0.8, 0.2, 0, 0]], dtype='float32')
        results = store.search(query, k=1)
        assert len(results) == 1
        assert results[0][0] == "v1"
        assert results[0][1] > 0.7

    def test_persistence(self, tmp_path):
        prefix = str(tmp_path / "test_index")
        store = FAISSStore(dimension=4)
        vectors = np.array([[1, 0, 0, 0]], dtype='float32')
        store.add(vectors, ["v1"])
        store.save(prefix)
        
        # Load in new store
        new_store = FAISSStore(dimension=4)
        # Wait, I need to fix the load bug first
        try:
            new_store.load(prefix)
            assert new_store.total_count == 1
            res = new_store.search(vectors[0], k=1)
            assert res[0][0] == "v1"
        except Exception as e:
            pytest.fail(f"Load failed: {e}")

    def test_empty_search(self):
        store = FAISSStore(dimension=4)
        results = store.search(np.array([1, 0, 0, 0]), k=5)
        assert results == []
