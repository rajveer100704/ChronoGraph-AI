"""
ChronoGraph AI — GitHub Research Connector
Monitors GitHub for new research implementations and paper repositories.
"""
import requests
from typing import List
from backend.agents.connectors.base import BaseConnector, DiscoveredDocument

class GitHubConnector(BaseConnector):
    """Connects to GitHub Search API to discover new research code repositories."""

    def __init__(self, topic: str = "GraphRAG"):
        self.base_url = "https://api.github.com/search/repositories"
        self.topic = topic

    def fetch_recent(self, limit: int = 5) -> List[DiscoveredDocument]:
        params = {
            "q": f"{self.topic} research",
            "sort": "updated",
            "order": "desc",
            "per_page": limit
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            documents = []
            for item in data.get("items", []):
                documents.append(DiscoveredDocument(
                    title=item["full_name"],
                    url=item["html_url"],
                    source="GitHub",
                    summary=item.get("description", "No description available.")[:200] + "...",
                    metadata={
                        "stars": item.get("stargazers_count"),
                        "last_updated": item.get("updated_at")
                    }
                ))
            return documents
        except Exception as e:
            print(f"GitHub Fetch Failed: {e}")
            return []
