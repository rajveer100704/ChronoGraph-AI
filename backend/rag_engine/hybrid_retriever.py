"""
ChronoGraph AI — Hybrid Retriever
Combines vector similarity and knowledge graph traversal.
"""
from typing import List, Dict, Any, Set
from backend.vector_store.faiss_store import FAISSStore
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.entity_graph.entity_extractor import EntityExtractor
from backend.embeddings.embedder import Embedder
from backend.chunking.chunker import TextChunk
from backend.cache.graph_cache import GraphCache


class HybridRetriever:
    """
    GraphRAG engine that bridges vector search and graph exploration.
    """

    def __init__(
        self, 
        vector_store: FAISSStore, 
        graph_store: Neo4jStore,
        embedder: Embedder,
        entity_extractor: EntityExtractor,
        cache: Optional[GraphCache] = None
    ):
        self.vector_store = vector_store
        self.graph_store = graph_store
        self.embedder = embedder
        self.entity_extractor = entity_extractor
        self.cache = cache or GraphCache()

    def retrieve(self, query: str, k: int = 5, graph_depth: int = 1) -> Dict[str, Any]:
        """
        Executes hybrid retrieval:
        1. Vector search for closest chunks.
        2. Entity extraction from query.
        3. Graph traversal from query entities.
        """
        # 1. Vector Retrieval
        query_vec = self.embedder.embed_text(query)
        vector_results = self.vector_store.search(query_vec, k=k)
        
        # 2. Entity Discovery (from query)
        query_as_chunk = TextChunk(id="query", text=query, index=0, source_id="query", metadata={})
        query_entities = self.entity_extractor.extract_entities(query_as_chunk)
        
        # 3. Graph Retrieval
        graph_context = []
        visited_nodes = set()
        
        for q_ent in query_entities:
            # 1. Check Cache
            cached_neighbors = self.cache.get_neighbors(q_ent.name)
            if cached_neighbors:
                neighbors = cached_neighbors
            else:
                # 2. Direct Neighbors from Neo4j
                neighbors = self.graph_store.query_neighbors(q_ent.name)
                self.cache.set_neighbors(q_ent.name, neighbors)

            for neighbor_data in neighbors:
                neighbor_name = neighbor_data["name"]
                if neighbor_name not in visited_nodes:
                    graph_context.append({
                        "source": q_ent.name,
                        "target": neighbor_name,
                        "relationship": neighbor_data["relation_type"]
                    })
                    visited_nodes.add(neighbor_name)
            
            # 2. Community Context (Phase D: Global GraphRAG)
            # Find the community this entity belongs to
        
        # Batch fetch community summaries for all visited entities
        all_entity_names = [q.name for q in query_entities] + list(visited_nodes)
        communities = self.graph_store.get_relevant_communities(all_entity_names)
        
        community_summaries = [c["summary"] for c in communities if c.get("summary")]

        return {
            "vector_chunks": vector_results,
            "graph_entities": list(visited_nodes),
            "graph_relationships": graph_context,
            "community_context": community_summaries
        }
