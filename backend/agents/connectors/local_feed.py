"""
ChronoGraph AI — Local Feed Connector
Monitors a local directory for new documents manually added to the system.
"""
import os
import time
from typing import List
from backend.agents.connectors.base import BaseConnector, DiscoveredDocument

class LocalFeedConnector(BaseConnector):
    """Monitors a specified local folder for new research papers."""

    def __init__(self, watch_dir: str = "data/feeds"):
        self.watch_dir = watch_dir
        if not os.path.exists(watch_dir):
            os.makedirs(watch_dir, exist_ok=True)

    def fetch_recent(self, limit: int = 10) -> List[DiscoveredDocument]:
        try:
            files = [
                os.path.join(self.watch_dir, f) 
                for f in os.listdir(self.watch_dir) 
                if os.path.isfile(os.path.join(self.watch_dir, f))
            ]
            
            # Sort by modification time
            files.sort(key=os.path.getmtime, reverse=True)
            
            documents = []
            for f in files[:limit]:
                documents.append(DiscoveredDocument(
                    title=os.path.basename(f),
                    url=f"file://{os.path.abspath(f)}",
                    source="Internal Document Feed",
                    summary=f"Discovered in local watch directory: {self.watch_dir}",
                    metadata={
                        "size_bytes": os.path.getsize(f),
                        "discovered_at": time.time()
                    }
                ))
            return documents
        except Exception as e:
            print(f"Local Feed Failed: {e}")
            return []
