"""
ChronoGraph AI — Graph Memory
Handles temporal tracking, versioning, and evolution of entities in Neo4j.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from backend.entity_graph.neo4j_store import Neo4jStore
import logging

logger = logging.getLogger(__name__)

class GraphMemory:
    """Manages the temporal dimension of the Knowledge Graph."""

    def __init__(self, graph_store: Neo4jStore):
        self.graph_store = graph_store

    def get_entity_evolution(self, entity_name: str) -> List[Dict[str, Any]]:
        """
        Retrieves the chronological history of an entity based on document appearances.
        """
        query = (
            "MATCH (e:Entity {name: $name})-[r:APPEARED_IN]->(d:Document) "
            "RETURN d.id AS doc_id, d.filename AS doc_name, d.timestamp AS timestamp "
            "ORDER BY d.timestamp ASC"
        )
        with self.graph_store.driver.session() as session:
            result = session.run(query, name=entity_name)
            return [record.data() for record in result]

    def get_knowledge_snapshot(self, timestamp: float) -> Dict[str, Any]:
        """
        Returns the Knowledge Graph state as it existed at a specific point in time.
        Only includes nodes and edges linked to documents ingested before the timestamp.
        """
        query = (
            "MATCH (n:Entity)-[r:APPEARED_IN]->(d:Document) "
            "WHERE d.timestamp <= $ts "
            "WITH n, d "
            "MATCH (n)-[rel:RELATED]->(m:Entity) "
            "WHERE EXISTS { (m)-[:APPEARED_IN]->(d2:Document) WHERE d2.timestamp <= $ts } "
            "RETURN n.name AS source, m.name AS target, rel.type AS type"
        )
        with self.graph_store.driver.session() as session:
            result = session.run(query, ts=timestamp)
            nodes = set()
            edges = []
            for record in result:
                nodes.add(record["source"])
                nodes.add(record["target"])
                edges.append({"source": record["source"], "target": record["target"], "type": record["type"]})
            
            return {
                "nodes": [{"id": node} for node in nodes],
                "edges": edges
            }

    def get_temporal_trends(self, start_ts: float, end_ts: float) -> Dict[str, Any]:
        """
        Detects trending entities (sudden increase in APPEARED_IN count) within a time window.
        """
        query = (
            "MATCH (e:Entity)-[r:APPEARED_IN]->(d:Document) "
            "WHERE d.timestamp >= $start AND d.timestamp <= $end "
            "RETURN e.name AS name, count(r) AS frequency "
            "ORDER BY frequency DESC LIMIT 10"
        )
        with self.graph_store.driver.session() as session:
            result = session.run(query, start=start_ts, end=end_ts)
            return [record.data() for record in result]
