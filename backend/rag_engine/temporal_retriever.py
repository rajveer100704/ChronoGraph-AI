"""
ChronoGraph AI — Temporal Retriever
Retrieves knowledge within specific time windows for trend analysis.
"""
from typing import List, Dict, Any, Optional
from backend.rag_engine.hybrid_retriever import HybridRetriever
from backend.entity_graph.graph_memory import GraphMemory
import logging

logger = logging.getLogger(__name__)

class TemporalRetriever:
    """Extension of HybridRetriever that filters knowledge based on timestamps."""

    def __init__(self, hybrid_retriever: HybridRetriever, memory: GraphMemory):
        self.retriever = hybrid_retriever
        self.memory = memory

    def retrieve_with_time(self, query: str, timestamp: float, k: int = 5) -> Dict[str, Any]:
        """
        Retrieves knowledge as it existed at the specified timestamp.
        """
        # Baseline: Use hybrid retriever for initial context
        base_context = self.retriever.retrieve(query, k=k)
        
        # Snapshot: Get graph state at timestamp
        snapshot = self.memory.get_knowledge_snapshot(timestamp)
        
        # Merge: Filter entities to only those present in the snapshot
        snapshot_node_ids = set([n["id"] for n in snapshot["nodes"]])
        filtered_entities = [e for e in base_context["graph_entities"] if e in snapshot_node_ids]
        
        return {
            "answer": base_context.get("answer", ""),
            "vector_chunks": base_context["vector_chunks"],
            "graph_entities": filtered_entities,
            "graph_relationships": snapshot["edges"],
            "community_context": base_context.get("community_context", []),
            "as_of": timestamp
        }
