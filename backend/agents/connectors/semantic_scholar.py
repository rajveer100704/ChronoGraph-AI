"""
ChronoGraph AI — Semantic Scholar Connector
Fetches relevant papers from the Semantic Scholar academic graph.
"""
import requests
from typing import List
from backend.agents.connectors.base import BaseConnector, DiscoveredDocument

class SemanticScholarConnector(BaseConnector):
    """Connects to Semantic Scholar API for paper discovery."""

    def __init__(self, topic: str = "GraphRAG"):
        self.base_url = "https://api.semanticscholar.org/graph/v1/paper/search"
        self.topic = topic

    def fetch_recent(self, limit: int = 10) -> List[DiscoveredDocument]:
        params = {
            "query": self.topic,
            "limit": limit,
            "fields": "title,url,abstract,year,authors"
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            documents = []
            for item in data.get("data", []):
                documents.append(DiscoveredDocument(
                    title=item["title"],
                    url=item.get("url", ""),
                    source="Semantic Scholar",
                    summary=(item.get("abstract") or "")[:200] + "...",
                    metadata={
                        "year": item.get("year"),
                        "authors": [a["name"] for a in item.get("authors", [])]
                    }
                ))
            return documents
        except Exception as e:
            print(f"Semantic Scholar Fetch Failed: {e}")
            return []
