"""
ChronoGraph AI — Graph Analysis Agent
Computes structural metrics to detect density and centrality shifts.
"""
from backend.workers.celery_app import celery_app
from backend.entity_graph.neo4j_store import Neo4jStore
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name="agents.analyze_graph")
def analyze_graph_task():
    """Computes graph density, node count, and centrality."""
    store = Neo4jStore()
    
    # Simple metrics via Cypher
    with store.driver.session() as session:
        node_count = session.run("MATCH (n:Entity) RETURN count(n) AS count").single()["count"]
        rel_count = session.run("MATCH ()-[r:RELATED]->() RETURN count(r) AS count").single()["count"]
        
    logger.info(f"Graph Analysis: {node_count} nodes, {rel_count} relationships.")
    
    # Store these in a 'stats' key in Redis for the UI
    import redis
    from backend.config import settings
    import orjson
    
    r = redis.from_url(settings.redis_url)
    stats = {
        "nodes": node_count,
        "relationships": rel_count,
        "density": rel_count / (node_count * (node_count - 1)) if node_count > 1 else 0
    }
    r.set("chronograph_graph_stats", orjson.dumps(stats))
    
    return stats
