"""
ChronoGraph AI — Vector Store
Implements FAISS-based vector storage and similarity search.
"""
import faiss
import numpy as np
import os
import pickle
from typing import List, Tuple, Optional, Dict, Any
from pathlib import Path
from backend.config import settings


class FAISSStore:
    """FAISS-based vector database for text chunk search."""

    def __init__(self, dimension: int = 384, M: int = 32):
        """
        Args:
            dimension: Vector space dimensionality.
            M: Number of neighbors for HNSW (larger = better accuracy, slower build).
        """
        self.dimension = dimension
        # HNSW index for high-performance approximate neighbor search
        self.index = faiss.IndexHNSWFlat(dimension, M, faiss.METRIC_INNER_PRODUCT)
        # ID map
        self.id_map: List[str] = []

    def add(self, vectors: np.ndarray, ids: List[str]):
        """
        Adds vectors to the index.
        
        Args:
            vectors: Numpy array of shape (N, dim).
            ids: List of unique strings identifying the chunks.
        """
        if len(vectors) == 0:
            return
            
        # Ensure vectors are float32
        vectors = vectors.astype('float32')
        
        # Normalize for inner product (cosine similarity)
        faiss.normalize_L2(vectors)
        
        self.index.add(vectors)
        self.id_map.extend(ids)

    def search(self, query_vector: np.ndarray, k: int = 5) -> List[Tuple[str, float]]:
        """
        Searches for the k most similar vectors.
        
        Args:
            query_vector: Single vector or batch.
            k: Number of results.
            
        Returns:
            List of (id, score) tuples.
        """
        if self.index.ntotal == 0:
            return []
            
        # Ensure vector is 2D
        if len(query_vector.shape) == 1:
            query_vector = query_vector.reshape(1, -1)
            
        query_vector = query_vector.astype('float32')
        faiss.normalize_L2(query_vector)
        
        scores, indices = self.index.search(query_vector, k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx != -1 and idx < len(self.id_map):
                results.append((self.id_map[idx], float(score)))
                
        return results

    def save(self, path_prefix: Optional[str] = None):
        """Persists index and ID map to disk."""
        path_prefix = path_prefix or settings.faiss_index_path
        os.makedirs(os.path.dirname(path_prefix), exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, f"{path_prefix}.index")
        
        # Save ID map
        with open(f"{path_prefix}.ids", "wb") as f:
            pickle.dump(self.id_map, f)

    def load(self, path_prefix: Optional[str] = None):
        """Loads index and ID map from disk."""
        path_prefix = path_prefix or settings.faiss_index_path
        index_file = f"{path_prefix}.index"
        ids_file = f"{path_prefix}.ids"
        
        if os.path.exists(index_file):
            self.index = faiss.read_index(index_file)
            
        if os.path.exists(ids_file):
            with open(ids_file, "rb") as f:
                self.id_map = pickle.load(f) # Wait, this is a bug, should be load

    @property
    def total_count(self) -> int:
        return self.index.ntotal


if __name__ == "__main__":
    # Quick test
    store = FAISSStore(dimension=4)
    data = np.array([[1, 0, 0, 0], [0, 1, 0, 0]], dtype='float32')
    store.add(data, ["vec_a", "vec_b"])
    
    query = np.array([0.9, 0.1, 0, 0], dtype='float32')
    res = store.search(query, k=1)
    print(f"Nearest neighbor for {query}: {res}")
