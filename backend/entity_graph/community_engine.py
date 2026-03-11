"""
ChronoGraph AI — Community Engine
Partitioning the Knowledge Graph into thematic communities using the Louvain algorithm.
"""
import networkx as nx
import community as community_louvain
from typing import List, Dict, Any
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

class CommunityEngine:
    """Manages graph partitioning and thematic summarization."""

    def __init__(self, graph_store: Neo4jStore):
        self.graph_store = graph_store

    def run_clustering(self):
        """
        1. Fetch full graph from Neo4j
        2. Convert to NetworkX
        3. Run Louvain detection
        4. Write community IDs back to Neo4j
        """
        logger.info("Starting Louvain community detection...")
        subgraph = self.graph_store.get_subgraph(limit=10000)
        
        G = nx.Graph()
        for edge in subgraph["edges"]:
            G.add_edge(edge["source"], edge["target"], type=edge["type"])
            
        if G.number_of_nodes() == 0:
            logger.warning("No nodes found for clustering.")
            return {}

        # Partition
        partition = community_louvain.best_partition(G)
        
        # Sync back to Neo4j
        for node_name, community_id in partition.items():
            self.graph_store.update_node_community(node_name, community_id)
            
        logger.info(f"Detected {len(set(partition.values()))} communities.")
        return partition

    def generate_community_summaries(self, llm_model: str):
        """
        For each detected community, generate a thematic summary using the LLM.
        """
        query_ids = "MATCH (e:Entity) WHERE e.community_id IS NOT EXISTS RETURN DISTINCT e.community_id AS cid"
        # Since we just ran run_clustering, we can get all community IDs
        with self.graph_store.driver.session() as session:
            result = session.run("MATCH (e:Entity) WHERE e.community_id IS NOT NULL RETURN DISTINCT e.community_id AS cid")
            community_ids = [record["cid"] for record in result]

        import ollama
        for cid in community_ids:
            subgraph = self.graph_store.get_community_subgraph(cid)
            nodes_str = ", ".join([n["id"] for n in subgraph["nodes"]])
            edges_str = "\n".join([f"{e['source']} --({e['type']})--> {e['target']}" for e in subgraph["edges"]])

            prompt = f"""
            Summarize the following knowledge graph community (Thematic Cluster).
            Focus on the common themes and key relationships between these entities.
            
            Entities: {nodes_str}
            Relationships:
            {edges_str}
            
            Provide a concise summary (max 3 sentences) and a thematic title.
            """
            
            try:
                response = ollama.chat(model=llm_model, messages=[{'role': 'user', 'content': prompt}])
                summary_text = response['message']['content']
                # Store in Neo4j (Create Community Node)
                self.graph_store.create_community_node(cid, summary_text)
                logger.info(f"Generated summary for community {cid}")
            except Exception as e:
                logger.error(f"Failed to summarize community {cid}: {e}")
