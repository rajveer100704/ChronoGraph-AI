"""
ChronoGraph AI — Base Knowledge Connector
Interface for all external research and document sources.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pydantic import BaseModel

class DiscoveredDocument(BaseModel):
    title: str
    url: str
    source: str
    metadata: Dict[str, Any] = {}
    summary: str = ""

class BaseConnector(ABC):
    """Abstract base class for all knowledge source connectors."""
    
    @abstractmethod
    def fetch_recent(self, limit: int = 10) -> List[DiscoveredDocument]:
        """Fetches the most recent documents from the source."""
        pass
