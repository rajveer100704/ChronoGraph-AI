"""
ChronoGraph AI — Trend Detection Agent
Detects emerging knowledge patterns and structural breakthroughs.
"""
from backend.workers.celery_app import celery_app
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.entity_graph.auto_update_engine import AutoUpdateEngine
from backend.entity_graph.community_engine import CommunityEngine
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name="agents.detect_trends")
def detect_trends_task():
    """Analyzes graph evolution to detect rising entities and topics."""
    store = Neo4jStore()
    comm_engine = CommunityEngine(store)
    update_engine = AutoUpdateEngine(store, comm_engine)
    
    trends = update_engine.detect_trends()
    from backend.api.main import TREND_ALERTS
    TREND_ALERTS.inc(len(trends))
    logger.info(f"Trend detection complete. {len(trends)} emerging patterns identified.")
    
    # In a real system, send alert to UI or Slack
    return trends
