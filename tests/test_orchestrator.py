"""
Phase 8 — Orchestrator Tests
Full-pipeline integration tests.
"""
import pytest
import os
from pathlib import Path
from backend.api.orchestrator import Orchestrator

class TestOrchestrator:
    """Integration test suite for Orchestrator."""

    @pytest.fixture(scope="module")
    def orchestrator(self):
        return Orchestrator()

    def test_full_pipeline(self, orchestrator, tmp_path):
        # Create a real-ish file
        test_file = tmp_path / "graph_rag.txt"
        test_file.write_text(
            "GraphRAG is a technique that combines Knowledge Graphs and Vector RAG. "
            "Microsoft Research and Neo4j are key players in this space. "
            "Retrieval Augmented Generation with structural context improves factuality."
        )
        
        doc_id = orchestrator.process_document(test_file)
        assert doc_id is not None
        
        # Verify side effects
        assert orchestrator.vector_store.total_count > 0
        assert "GraphRAG" in orchestrator.graph_store.nodes or "Microsoft Research" in orchestrator.graph_store.nodes
        assert len(orchestrator.graph_store.edges) > 0

    def test_persistence_loop(self, orchestrator, tmp_path):
        # Already processed one file in previous test
        prefix = str(tmp_path / "orch_test")
        
        # Override settings for test persistence
        orchestrator.vector_store.save(prefix)
        orchestrator.graph_store.save(f"{prefix}.json")
        
        assert os.path.exists(f"{prefix}.index")
        assert os.path.exists(f"{prefix}.json")
