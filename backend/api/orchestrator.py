"""
ChronoGraph AI — Orchestrator
Coordinates the full ingestion-to-index pipeline.
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
import os
import uuid

from backend.config import settings
from backend.ingestion.extractor import DocumentExtractor
from backend.chunking.chunker import SemanticChunker, TextChunk
from backend.embeddings.embedder import Embedder
from backend.vector_store.faiss_store import FAISSStore
from backend.entity_graph.entity_extractor import EntityExtractor
from backend.topic_model.topic_engine import TopicEngine
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.db.document_store import DocumentStore, DocumentMetadata, init_db
from backend.cache.graph_cache import GraphCache


class Orchestrator:
    """Central manager for processing documents into the system."""

    def __init__(self):
        # Initialize sub-modules
        self.extractor = DocumentExtractor()
        self.chunker = SemanticChunker(chunk_size=512, chunk_overlap=64)
        self.embedder = Embedder()
        self.vector_store = FAISSStore(dimension=384)
        self.topic_engine = TopicEngine(n_clusters=5)
        self.entity_extractor = EntityExtractor()
        self.graph_store = Neo4jStore()
        self.doc_store = DocumentStore()
        self.cache = GraphCache()
        
        # Init DBs
        try:
            init_db()
        except Exception as e:
            logger.warning(f"Metadata DB init failed: {e}")

    def extract_text(self, file_path: Path) -> str:
        return self.extractor.extract_text(file_path)

    def chunk_text(self, text: str, doc_id: str, filename: str) -> List[TextChunk]:
        return self.chunker.chunk_document(text, source_id=doc_id, extra_metadata={"filename": filename})

    def embed_and_index_vector(self, chunks: List[TextChunk]):
        embeddings = self.embedder.embed_chunks(chunks)
        chunk_ids = [c.id for c in chunks]
        self.vector_store.add(embeddings, chunk_ids)
        self.vector_store.save()
        return embeddings

    def index_entities_and_graph(self, chunks: List[TextChunk], doc_id: str):
        total_entities = []
        for chunk in chunks:
            ents = self.entity_extractor.extract_entities(chunk)
            rels = self.entity_extractor.extract_relationships(chunk, ents)
            
            for ent in ents:
                self.graph_store.create_entity(ent)
                self.graph_store.link_entity_to_document(ent.name, doc_id)
            for rel in rels:
                self.graph_store.create_relationship(rel)
            total_entities.extend(ents)
        return total_entities

    def process_document(self, file_path: Path) -> str:
        """
        Runs the full pipeline for a single file (Synchronous baseline).
        Returns the generated document ID.
        """
        doc_id = str(uuid.uuid4())
        text = self.extract_text(file_path)
        if not text: return doc_id
        
        # Phase O: Metadata Extraction & Storage
        # Heuristic extraction for MVP
        doc_meta = DocumentMetadata(
            id=doc_id,
            title=file_path.name,
            source=str(file_path),
            topic="General" # Topic engine will refine this
        )
        self.doc_store.add_document(doc_meta)
        
        # Phase C: Register document in Neo4j
        self.graph_store.create_document(doc_id, file_path.name, {})
        
        chunks = self.chunk_text(text, doc_id, file_path.name)
        embeddings = self.embed_and_index_vector(chunks)
        self.index_entities_and_graph(chunks, doc_id)
        
        # Global topic discovery update
        self.topic_engine.fit_topics(chunks, embeddings=embeddings)
        
        # Phase N: Invalidate Cache
        self.cache.invalidate_all()
        
        return doc_id

    def save_indices(self):
        """Persists state (FAISS store). Neo4j is already persistent."""
        self.vector_store.save()

    def load_indices(self):
        """Restores state from disk."""
        self.vector_store.load()


if __name__ == "__main__":
    # Integration smoke test
    orchestrator = Orchestrator()
    # Create a dummy file
    test_path = Path("test_orchestrator.txt")
    test_path.write_text("ChronoGraph AI is developed in Python. It use FAISS for vector search and spaCy for entities.", encoding="utf-8")
    
    did = orchestrator.process_document(test_path)
    print(f"Processed document, ID: {did}")
    print(f"Total vector items: {orchestrator.vector_store.total_count}")
    print(f"Total graph nodes: {len(orchestrator.graph_store.nodes)}")
    
    # Cleanup
    if test_path.exists():
        os.remove(test_path)
