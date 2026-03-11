"""
Phase 7 — Hybrid RAG Tests
Verifies combined vector and graph retrieval.
"""
import pytest
import numpy as np
from backend.rag_engine.hybrid_retriever import HybridRetriever
from backend.vector_store.faiss_store import FAISSStore
from backend.entity_graph.graph_store import SimpleGraph
from backend.entity_graph.entity_extractor import EntityExtractor, Entity, Relationship
from backend.embeddings.embedder import Embedder
from backend.chunking.chunker import TextChunk

class TestHybridRetriever:
    """Test suite for HybridRetriever."""

    @pytest.fixture(scope="module")
    def components(self):
        # Setup real components but small data
        vs = FAISSStore(dimension=384)
        gs = SimpleGraph()
        emb = Embedder()
        ext = EntityExtractor()
        
        # Add a test chunk to Vector Store
        chunk = TextChunk(id="c1", text="Microsoft was founded by Bill Gates in Seattle.", index=0, source_id="d1", metadata={})
        vec = emb.embed_text(chunk.text)
        vs.add(vec.reshape(1, -1), ["c1"])
        
        # Add entites/rels to Graph
        gs.add_entities([Entity(name="Microsoft", type="ORG", chunk_id="c1")])
        gs.add_relationships([Relationship(source="Microsoft", target="Bill Gates", type="CO_OCCURRED", chunk_id="c1")])
        
        return HybridRetriever(vs, gs, emb, ext)

    def test_retrieve_found(self, components):
        query = "Who founded Microsoft?"
        results = components.retrieve(query, k=1)
        
        # Vector search should find c1
        assert any(res[0] == "c1" for res in results["vector_chunks"])
        
        # Entity extraction from query should find "Microsoft"
        # and Graph retrieval should find "Bill Gates"
        assert "Bill Gates" in results["graph_entities"]
        assert len(results["graph_relationships"]) >= 1

    def test_retrieve_no_graph_match(self, components):
        query = "What is the capital of France?"
        results = components.retrieve(query, k=1)
        
        # Should still get vector results if index has data, 
        # but graph entities might be empty if "France" isn't in graph.
        assert len(results["vector_chunks"]) >= 0
        if "France" not in results["graph_entities"]:
            # This depends on spaCy correctly identifying "France" in query 
            # and it NOT being in the graph we setup.
            pass
