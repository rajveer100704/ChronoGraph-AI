"""
ChronoGraph AI — Entity Extraction
Uses spaCy to identify entities and relationships from text chunks.
"""
import spacy
from typing import List, Dict, Any, Tuple, Set
from dataclasses import dataclass, asdict
from backend.chunking.chunker import TextChunk
from backend.config import settings


@dataclass
class Entity:
    name: str
    type: str
    chunk_id: str

    def to_dict(self):
        return asdict(self)


@dataclass
class Relationship:
    source: str
    target: str
    type: str
    chunk_id: str

    def to_dict(self):
        return asdict(self)


class EntityExtractor:
    """Handles NER (Named Entity Recognition) and triple extraction."""

    def __init__(self, model_name: str = "en_core_web_sm"):
        # Load spaCy model
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            # Fallback if model not found (though validated in Phase 0)
            import os
            os.system(f"python -m spacy download {model_name}")
            self.nlp = spacy.load(model_name)

    def extract_entities(self, chunk: TextChunk) -> List[Entity]:
        """Extracts named entities from a chunk."""
        doc = self.nlp(chunk.text)
        entities = []
        
        # Filter for relevant types to keep graph meaningful
        relevant_types = {"PERSON", "ORG", "GPE", "LOC", "PRODUCT", "EVENT"}
        
        for ent in doc.ents:
            if ent.label_ in relevant_types:
                entities.append(Entity(
                    name=ent.text.strip(),
                    type=ent.label_,
                    chunk_id=chunk.id
                ))
        
        return entities

    def extract_relationships(self, chunk: TextChunk, entities: List[Entity]) -> List[Relationship]:
        """
        Extracts relationships between entities in the same chunk.
        Uses a co-occurrence strategy for the baseline.
        """
        relationships = []
        unique_entities = sorted(list(set([e.name for e in entities])))
        
        if len(unique_entities) < 2:
            return []

        # Simple co-occurrence mapping: every pair in a chunk is related
        # Type is 'CO_OCCURRED' for the baseline
        for i in range(len(unique_entities)):
            for j in range(i + 1, len(unique_entities)):
                relationships.append(Relationship(
                    source=unique_entities[i],
                    target=unique_entities[j],
                    type="CO_OCCURRED",
                    chunk_id=chunk.id
                ))
        
        return relationships


if __name__ == "__main__":
    # Quick test
    from backend.chunking.chunker import TextChunk
    
    extractor = EntityExtractor()
    chunk = TextChunk(
        id="c1", 
        text="Steve Jobs co-founded Apple in California with Steve Wozniak.", 
        index=0, 
        source_id="d1", 
        metadata={}
    )
    
    ents = extractor.extract_entities(chunk)
    rels = extractor.extract_relationships(chunk, ents)
    
    print(f"Entities: {[(e.name, e.type) for e in ents]}")
    print(f"Relationships: {[(r.source, r.target) for r in rels]}")
