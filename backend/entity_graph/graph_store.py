"""
ChronoGraph AI — Simple Graph Store
Aggregates entities and relationships into a unified Knowledge Graph.
"""
import json
import os
from typing import Dict, List, Any, Set
from backend.entity_graph.entity_extractor import Entity, Relationship
from backend.config import settings


class SimpleGraph:
    """Memory-resident graph with JSON persistence."""

    def __init__(self):
        # Entity name -> Entity Type
        self.nodes: Dict[str, str] = {}
        # Relationship triples: (source, target, type, chunk_id)
        self.edges: List[Dict[str, str]] = []

    def add_entities(self, entities: List[Entity]):
        for e in entities:
            # Overwrite or store multiple? For now, baseline stores name -> last seen type
            self.nodes[e.name] = e.type

    def add_relationships(self, relationships: List[Relationship]):
        for r in relationships:
            self.edges.append({
                "source": r.source,
                "target": r.target,
                "type": r.type,
                "chunk_id": r.chunk_id
            })

    def get_related_nodes(self, node_name: str) -> Set[str]:
        """Finds immediate neighbors in the graph."""
        neighbors = set()
        for edge in self.edges:
            if edge["source"] == node_name:
                neighbors.add(edge["target"])
            elif edge["target"] == node_name:
                neighbors.add(edge["source"])
        return neighbors

    def save(self, path: str = None):
        path = path or settings.graph_json_path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = {
            "nodes": self.nodes,
            "edges": self.edges
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load(self, path: str = None):
        path = path or settings.graph_json_path
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.nodes = data.get("nodes", {})
                self.edges = data.get("edges", [])


if __name__ == "__main__":
    # Quick test
    g = SimpleGraph()
    g.add_entities([Entity(name="Apple", type="ORG", chunk_id="1")])
    g.add_relationships([Relationship(source="Apple", target="Steve Jobs", type="FOUNDED_BY", chunk_id="1")])
    print(f"Neighbors of Apple: {g.get_related_nodes('Apple')}")
    g.save("test_graph.json")
