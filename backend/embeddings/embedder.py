"""
ChronoGraph AI — Embedding Generation
Converts text chunks into dense vector embeddings using SentenceTransformers.
"""
import numpy as np
from typing import List, Union, Optional
from sentence_transformers import SentenceTransformer
from backend.config import settings
from backend.chunking.chunker import TextChunk


class Embedder:
    """Handles vector embedding generation for text chunks."""

    def __init__(self, model_name: Optional[str] = None):
        """
        Args:
            model_name: Name of the SentenceTransformer model to use.
                        Defaults to settings.embedding_model.
        """
        self.model_name = model_name or settings.embedding_model
        # This will download/load the model on first use
        self.model = SentenceTransformer(self.model_name)

    def embed_text(self, texts: Union[str, List[str]]) -> np.ndarray:
        """
        Generates embeddings for one or more strings.
        
        Returns:
            Numpy array of shape (N, dim) or (dim,).
        """
        embeddings = self.model.encode(
            texts, 
            show_progress_bar=False, 
            convert_to_numpy=True
        )
        return embeddings

    def embed_chunks(self, chunks: List[TextChunk]) -> np.ndarray:
        """
        Generates embeddings for a list of TextChunk objects.
        
        Returns:
            Numpy array of shape (num_chunks, dim).
        """
        if not chunks:
            return np.array([])
            
        texts = [c.text for c in chunks]
        return self.embed_text(texts)


if __name__ == "__main__":
    # Quick test
    from backend.chunking.chunker import TextChunk
    import uuid
    
    embedder = Embedder()
    test_chunks = [
        TextChunk(id=str(uuid.uuid4()), text="ChronoGraph AI is a GraphRAG platform.", index=0, source_id="1", metadata={}),
        TextChunk(id=str(uuid.uuid4()), text="It uses knowledge graphs for reasoning.", index=1, source_id="1", metadata={})
    ]
    
    vecs = embedder.embed_chunks(test_chunks)
    print(f"Embedding shape: {vecs.shape}")
    print(f"First 5 dims of first chunk: {vecs[0][:5]}")
