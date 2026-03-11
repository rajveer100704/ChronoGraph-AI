"""
ChronoGraph AI — Auto Update Engine
Handles automated graph maintenance, re-clustering, and trend detection.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.entity_graph.community_engine import CommunityEngine
import logging

logger = logging.getLogger(__name__)

class AutoUpdateEngine:
    """Automates graph intelligence updates and trend analysis."""

    def __init__(self, graph_store: Neo4jStore, community_engine: CommunityEngine):
        self.graph_store = graph_store
        self.community_engine = community_engine

    def detect_trends(self, window_days: int = 7) -> List[Dict[str, Any]]:
        """
        Calculates entity velocity: (Recent appearances / Total appearances).
        Identifies 'rising stars' in the knowledge graph.
        """
        now = datetime.now().timestamp()
        recent_cutoff = (datetime.now() - timedelta(days=window_days)).timestamp()

        # Query for recent vs history counts
        query = (
            "MATCH (e:Entity)-[r:APPEARED_IN]->(d:Document) "
            "WITH e, "
            "count(r) AS total_count, "
            "sum(CASE WHEN d.timestamp >= $recent THEN 1 ELSE 0 END) AS recent_count "
            "WHERE recent_count > 0 "
            "RETURN e.name AS name, total_count, recent_count, "
            "(toFloat(recent_count) / toFloat(total_count)) AS velocity "
            "ORDER BY velocity DESC, recent_count DESC "
            "LIMIT 10"
        )
        
        with self.graph_store.driver.session() as session:
            result = session.run(query, recent=recent_cutoff)
            return [record.data() for record in result]

    def trigger_maintenance(self):
        """
        Triggers a full re-clustering and summary update if significant data has changed.
        Ideally called after batch ingestions.
        """
        logger.info("Starting automated graph maintenance...")
        # 1. Re-run Louvain communities
        self.community_engine.run_clustering()
        
        # 2. Update summaries for key communities
        # (In Phase D, we already have this in community_engine)
        logger.info("Maintenance complete.")

    def get_graph_growth(self) -> Dict[str, Any]:
        """Returns growth metrics over time."""
        query = (
            "MATCH (d:Document) "
            "WITH date(datetime({epochSeconds: toInteger(d.timestamp)})) as d_date "
            "RETURN toString(d_date) as date, count(*) as count "
            "ORDER BY date ASC"
        )
        with self.graph_store.driver.session() as session:
            result = session.run(query)
            return [record.data() for record in result]
