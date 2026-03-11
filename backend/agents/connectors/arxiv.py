"""
ChronoGraph AI — arXiv API Connector
Fetches latest papers from arXiv.org using their API.
"""
import requests
import xml.etree.ElementTree as ET
from typing import List
from backend.agents.connectors.base import BaseConnector, DiscoveredDocument

class ArxivConnector(BaseConnector):
    """Connects to the arXiv API to discover new research papers."""

    def __init__(self, category: str = "cs.AI"):
        self.base_url = "http://export.arxiv.org/api/query"
        self.category = category

    def fetch_recent(self, limit: int = 10) -> List[DiscoveredDocument]:
        params = {
            "search_query": f"cat:{self.category}",
            "start": 0,
            "max_results": limit,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            # arXiv returns Atom (XML)
            root = ET.fromstring(response.content)
            namespace = {"atom": "http://www.w3.org/2005/Atom"}
            
            documents = []
            for entry in root.findall("atom:entry", namespace):
                title = entry.find("atom:title", namespace).text.strip().replace("\n", " ")
                url = entry.find("atom:id", namespace).text
                summary = entry.find("atom:summary", namespace).text.strip()
                
                documents.append(DiscoveredDocument(
                    title=title,
                    url=url,
                    source="arXiv",
                    summary=summary[:200] + "...",
                    metadata={
                        "category": self.category,
                        "published": entry.find("atom:published", namespace).text
                    }
                ))
            return documents
        except Exception as e:
            print(f"arXiv Fetch Failed: {e}")
            return []
