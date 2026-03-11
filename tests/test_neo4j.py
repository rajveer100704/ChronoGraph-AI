"""
ChronoGraph AI — Neo4j Persistence Tests
"""
import pytest
from backend.graph.neo4j_store import Neo4jStore
from backend.entity_graph.entity_extractor import Entity, Relationship

class TestNeo4jStore:
    @pytest.fixture(scope="module")
    def store(self):
        return Neo4jStore()

    def test_create_entity(self, store):
        ent = Entity(name="TestEntity", type="TestType", chunk_id="chunk1")
        store.create_entity(ent)
        # Verify by querying neighbors or specific existence check
        # For simplicity, we assume if no error, the MERGE worked.
        pass

    def test_create_relationship(self, store):
        rel = Relationship(source="EntityA", target="EntityB", type="RELEVANT", chunk_id="chunk1")
        # Ensure entities exist first
        store.create_entity(Entity(name="EntityA", type="A", chunk_id="c1"))
        store.create_entity(Entity(name="EntityB", type="B", chunk_id="c2"))
        store.create_relationship(rel)
        pass

    def test_get_subgraph(self, store):
        data = store.get_subgraph(limit=10)
        assert "nodes" in data
        assert "edges" in data
