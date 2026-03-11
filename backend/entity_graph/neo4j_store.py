"""
ChronoGraph AI — Neo4j Store
Production-grade graph database persistence.
"""
from neo4j import GraphDatabase
from typing import List, Dict, Any, Optional, Set
from backend.config import settings
from backend.entity_graph.entity_extractor import Entity, Relationship
import logging

logger = logging.getLogger(__name__)

import orjson

class Neo4jStore:
    """Handles all Cypher interactions with Neo4j."""

    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password)
        )

    def close(self):
        self.driver.close()

    def get_subgraph(self, limit: int = 100) -> Dict[str, Any]:
        """Returns nodes and edges for visualization."""
        query = (
            "MATCH (n:Entity)-[r:RELATED]->(m:Entity) "
            "RETURN n.name AS source, m.name AS target, r.type AS type "
            "LIMIT $limit"
        )
        with self.driver.session() as session:
            result = session.run(query, limit=limit)
            nodes = set()
            edges = []
            for record in result:
                nodes.add(record["source"])
                nodes.add(record["target"])
                edges.append(record.data())
            return {
                "nodes": [{"id": name} for name in nodes],
                "edges": edges
            }

    def create_entity(self, entity: Entity):
        """Creates or updates an Entity node."""
        query = (
            "MERGE (e:Entity {name: $name}) "
            "ON CREATE SET e.id = $id, e.type = $type, e.frequency = 1, e.created_at = timestamp() "
            "ON MATCH SET e.frequency = e.frequency + 1, e.last_seen = timestamp() "
            "RETURN e"
        )
        with self.driver.session() as session:
            session.run(query, name=entity.name, id=entity.chunk_id, type=entity.type)

    def create_relationship(self, rel: Relationship):
        """Creates a relationship between two entities."""
        query = (
            "MATCH (a:Entity {name: $source}), (b:Entity {name: $target}) "
            "MERGE (a)-[r:RELATED {type: $relation_type}]->(b) "
            "ON CREATE SET r.weight = 1, r.chunk_ids = [$chunk_id], r.created_at = timestamp() "
            "ON MATCH SET r.weight = r.weight + 1, r.chunk_ids = r.chunk_ids + $chunk_id "
            "RETURN r"
        )
        with self.driver.session() as session:
            session.run(query, 
                source=rel.source, 
                target=rel.target, 
                relation_type=rel.type, 
                chunk_id=rel.chunk_id
            )

    def update_node_community(self, name: str, community_id: int):
        """Updates the community_id for a specific entity node."""
        query = (
            "MATCH (e:Entity {name: $name}) "
            "SET e.community_id = $cid "
            "RETURN e"
        )
        with self.driver.session() as session:
            session.run(query, name=name, cid=community_id)

    def query_neighbors(self, name: str, depth: int = 1) -> List[Dict[str, Any]]:
        """Retrieves nodes connected to the specified entity."""
        query = (
            "MATCH (e:Entity {name: $name})-[r:RELATED]-(neighbor:Entity) "
            "RETURN neighbor.name AS name, neighbor.type AS type, r.type AS relation_type"
        )
        with self.driver.session() as session:
            result = session.run(query, name=name)
            return [record.data() for record in result]

    def create_document(self, doc_id: str, filename: str, metadata: Dict[str, Any]):
        """Creates a Document node with temporal metadata."""
        query = (
            "MERGE (d:Document {id: $id}) "
            "ON CREATE SET d.filename = $filename, d.metadata = $metadata_json, d.created_at = timestamp(), d.timestamp = $ts "
            "RETURN d"
        )
        with self.driver.session() as session:
            session.run(query, 
                id=doc_id, 
                filename=filename, 
                metadata_json=orjson.dumps(metadata).decode(),
                ts=metadata.get("timestamp", 0.0) or 0.0
            )

    def link_entity_to_document(self, entity_name: str, doc_id: str):
        """Links an Entity to the Document it was found in with temporal context."""
        query = (
            "MATCH (e:Entity {name: $entity_name}), (d:Document {id: $doc_id}) "
            "MERGE (e)-[r:APPEARED_IN]->(d) "
            "ON CREATE SET r.count = 1, r.timestamp = d.timestamp "
            "ON MATCH SET r.count = r.count + 1 "
            "RETURN r"
        )
        with self.driver.session() as session:
            session.run(query, entity_name=entity_name, doc_id=doc_id)

    def get_community_subgraph(self, community_id: int) -> Dict[str, Any]:
        """Retrieves nodes and edges belonging to a given community."""
        query = (
            "MATCH (n:Entity {community_id: $cid})-[r:RELATED]->(m:Entity {community_id: $cid}) "
            "RETURN n.name AS source, m.name AS target, r.type AS type"
        )
        with self.driver.session() as session:
            result = session.run(query, cid=community_id)
            nodes = set()
            edges = []
            for record in result:
                nodes.add(record["source"])
                nodes.add(record["target"])
                edges.append(record.data())
            return {"nodes": [{"id": n} for n in nodes], "edges": edges}

    def create_community_node(self, community_id: int, summary: str):
        """Creates or updates a Community node with its summary."""
        query = (
            "MERGE (c:Community {id: $cid}) "
            "SET c.summary = $summary, c.updated_at = timestamp() "
            "RETURN c"
        )
        with self.driver.session() as session:
            session.run(query, cid=community_id, summary=summary)

    def get_relevant_communities(self, entity_names: List[str]) -> List[Dict[str, Any]]:
        """Finds communities associated with the given entities."""
        query = (
            "MATCH (e:Entity)-[:BELONGS_TO|MEMBER_OF*0..1]-(c:Community) "
            "WHERE e.name IN $names OR e.community_id IS NOT NULL "
            "MATCH (c2:Community {id: e.community_id}) "
            "RETURN DISTINCT c2.id AS id, c2.summary AS summary"
        )
        # Simplified query: match entities, get their community_id, then get Community node
        query_simple = (
            "MATCH (e:Entity) WHERE e.name IN $names AND e.community_id IS NOT NULL "
            "MATCH (c:Community {id: e.community_id}) "
            "RETURN DISTINCT c.id AS id, c.summary AS summary"
        )
        with self.driver.session() as session:
            result = session.run(query_simple, names=entity_names)
            return [record.data() for record in result]
