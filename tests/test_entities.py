"""
Phase 6 — Entity Extraction Tests
Verifies NER accuracy and relationship mapping logic.
"""
import pytest
from backend.entity_graph.entity_extractor import EntityExtractor
from backend.chunking.chunker import TextChunk

class TestEntityExtractor:
    """Test suite for EntityExtractor."""

    @pytest.fixture(scope="module")
    def extractor(self):
        return EntityExtractor()

    def test_extract_entities(self, extractor):
        chunk = TextChunk(id="1", text="Apple is looking at buying u.K. startup for $1 billion.", index=0, source_id="d1", metadata={})
        entities = extractor.extract_entities(chunk)
        
        # Apple (ORG), U.K. (GPE)
        entity_names = [e.name for e in entities]
        assert "Apple" in entity_names
        assert any("U.K." in name or "u.K." in name for name in entity_names)

    def test_extract_relationships(self, extractor):
        chunk = TextChunk(id="1", text="Bill Gates visited Microsoft in Seattle.", index=0, source_id="d1", metadata={})
        entities = extractor.extract_entities(chunk)
        relationships = extractor.extract_relationships(chunk, entities)
        
        # Should have relationships between Bill Gates, Microsoft, Seattle
        assert len(relationships) >= 3 # C(3,2) = 3
        rel_pairs = [(r.source, r.target) for r in relationships]
        # Sort or check containment safely due to NER variability
        flat_pairs = [item for sub in rel_pairs for item in sub]
        assert "Bill Gates" in flat_pairs
        assert "Microsoft" in flat_pairs
        assert "Seattle" in flat_pairs

    def test_no_entities(self, extractor):
        chunk = TextChunk(id="1", text="The quick brown fox jumps.", index=0, source_id="d1", metadata={})
        entities = extractor.extract_entities(chunk)
        relationships = extractor.extract_relationships(chunk, entities)
        assert len(entities) == 0
        assert len(relationships) == 0
