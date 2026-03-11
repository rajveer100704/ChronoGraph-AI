"""
ChronoGraph AI — Redis Graph Cache
Structural caching for high-performance graph retrieval.
"""
import redis
import orjson
from typing import Any, Optional, Dict, List
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

class GraphCache:
    """Handles Redis-based caching for frequent graph queries."""

    def __init__(self):
        self.client = redis.from_url(settings.redis_url)
        self.ttl = settings.graph_cache_ttl

    def _get_key(self, prefix: str, identifier: Any) -> str:
        return f"{prefix}:{identifier}"

    def get_neighbors(self, entity_name: str) -> Optional[List[Dict[str, Any]]]:
        key = self._get_key("entity_neighbors", entity_name)
        data = self.client.get(key)
        return orjson.loads(data) if data else None

    def set_neighbors(self, entity_name: str, neighbors: List[Dict[str, Any]]):
        key = self._get_key("entity_neighbors", entity_name)
        self.client.setex(key, self.ttl, orjson.dumps(neighbors))

    def get_community_subgraph(self, community_id: int) -> Optional[Dict[str, Any]]:
        key = self._get_key("community_subgraph", community_id)
        data = self.client.get(key)
        return orjson.loads(data) if data else None

    def set_community_subgraph(self, community_id: int, subgraph: Dict[str, Any]):
        key = self._get_key("community_subgraph", community_id)
        self.client.setex(key, self.ttl, orjson.dumps(subgraph))

    def get_timeline(self, entity_name: str) -> Optional[List[Dict[str, Any]]]:
        key = self._get_key("entity_timeline", entity_name)
        data = self.client.get(key)
        return orjson.loads(data) if data else None

    def set_timeline(self, entity_name: str, timeline: List[Dict[str, Any]]):
        key = self._get_key("entity_timeline", entity_name)
        self.client.setex(key, self.ttl, orjson.dumps(timeline))

    def invalidate_all(self):
        """Clear all graph related cache keys."""
        cursor = 0
        while True:
            cursor, keys = self.client.scan(cursor, match="entity_*", count=100)
            if keys:
                self.client.delete(*keys)
            cursor, keys = self.client.scan(cursor, match="community_*", count=100)
            if keys:
                self.client.delete(*keys)
            if cursor == 0:
                break
        logger.info("Graph cache invalidated.")
