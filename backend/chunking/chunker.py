"""
ChronoGraph AI — Semantic Chunking
Splits long text into semantic chunks with sliding window and overlap.
"""
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional
import uuid


@dataclass
class TextChunk:
    """Represents a segment of document text."""
    id: str
    text: str
    index: int
    source_id: str
    metadata: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SemanticChunker:
    """Handles splitting text into manageable, context-rich chunks."""

    def __init__(
        self, 
        chunk_size: int = 512, 
        chunk_overlap: int = 64
    ):
        """
        Args:
            chunk_size: Target character length per chunk.
            chunk_overlap: Number of overlapping characters between adjacent chunks.
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_document(
        self, 
        text: str, 
        source_id: Optional[str] = None,
        extra_metadata: Optional[Dict[str, Any]] = None
    ) -> List[TextChunk]:
        """
        Splits a single document into overlapping chunks.
        
        Args:
            text: Raw extracted text.
            source_id: Unique identifier for the document.
            extra_metadata: Additional context tags.
            
        Returns:
            List of TextChunk objects.
        """
        if not text:
            return []

        chunks = []
        source_id = source_id or str(uuid.uuid4())
        extra_metadata = extra_metadata or {}

        # Simple sliding window by character count
        # Future improvement: use sentence boundaries via spaCy
        start = 0
        idx = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunks.append(TextChunk(
                    id=str(uuid.uuid4()),
                    text=chunk_text,
                    index=idx,
                    source_id=source_id,
                    metadata=extra_metadata
                ))
                idx += 1
            
            # Slide window
            if end >= len(text):
                break
            start = end - self.chunk_overlap

        return chunks


if __name__ == "__main__":
    # Quick test
    chunker = SemanticChunker(chunk_size=50, chunk_overlap=10)
    sample = "This is a long sentence that should be split into multiple chunks for the GraphRAG pipeline."
    results = chunker.chunk_document(sample, source_id="doc_123")
    for c in results:
        print(f"Chunk {c.index}: '{c.text}'")
