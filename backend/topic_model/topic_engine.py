"""
ChronoGraph AI — Topic Discovery
Uses BERTopic to discover thematic clusters in text chunks.
"""
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
from backend.chunking.chunker import TextChunk


class TopicEngine:
    """Handles topic modeling and cluster identification using KMeans."""

    def __init__(self, n_clusters: int = 5):
        self.n_clusters = n_clusters
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init='auto')
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=10)
        self.topic_labels: List[str] = []

    def fit_topics(self, chunks: List[TextChunk], embeddings: Optional[np.ndarray] = None) -> Tuple[List[int], List[str]]:
        """
        Groups chunks into topics using KMeans on embeddings.
        If embeddings are not provided, it's a no-op (requires Phase 3 Embeddings).
        
        Returns:
            Tuple of (list of topic IDs, list of topic labels).
        """
        if not chunks or embeddings is None or len(embeddings) == 0:
            return [], []
            
        # Adjust n_clusters if we have fewer chunks than clusters
        n_clusters = min(self.n_clusters, len(chunks))
        if n_clusters < 2:
            return [0] * len(chunks), ["General Topic"]

        # Run KMeans
        self.kmeans.n_clusters = n_clusters
        topics = self.kmeans.fit_predict(embeddings).tolist()
        
        # Generate labels for each topic using TF-IDF on the chunks in that topic
        self.topic_labels = []
        texts = [c.text for c in chunks]
        df = pd.DataFrame({"text": texts, "topic": topics})
        
        for i in range(n_clusters):
            topic_texts = df[df.topic == i].text.tolist()
            if not topic_texts:
                self.topic_labels.append(f"Topic {i}")
                continue
                
            # Fit TF-IDF on this topic's text to find top words
            try:
                tfidf_matrix = self.vectorizer.fit_transform(topic_texts)
                feature_names = self.vectorizer.get_feature_names_out()
                # Sum tf-idf scores for each word
                sums = tfidf_matrix.sum(axis=0)
                # Sort and get top 3
                top_indices = np.argsort(sums).tolist()[0][::-1][:3]
                top_words = [feature_names[idx] for idx in top_indices]
                self.topic_labels.append(" | ".join(top_words))
            except:
                self.topic_labels.append(f"Topic {i}")
        
        # Map labels to the topics list (for the return value, it's usually better to return the labels for all topics)
        # But BERTopic returns a label for every topic ID.
        return topics, self.topic_labels

    def get_topic_info(self) -> pd.DataFrame:
        """Returns overview of discovered topics."""
        return pd.DataFrame({
            "Topic": list(range(len(self.topic_labels))),
            "Name": self.topic_labels
        })


if __name__ == "__main__":
    # Quick test
    from backend.chunking.chunker import TextChunk
    
    engine = TopicEngine()
    test_data = [
        "Artificial Intelligence is transforming search.",
        "Generative AI models like GPT-4 are powerful.",
        "Large language models improve natural language processing.",
        "Knowledge graphs provide structured context for AI.",
        "GraphRAG combines vector search and knowledge graphs.",
        "Neo4j is a popular graph database."
    ]
    chunks = [TextChunk(id=str(i), text=t, index=i, source_id="1", metadata={}) for i, t in enumerate(test_data)]
    
    topics, labels = engine.fit_topics(chunks)
    print(f"Topics found: {set(topics)}")
    print(f"Sample labels: {labels[:5]}")
