"""
ChronoGraph AI — Knowledge Update Agent
Maintains graph consistency and triggers re-clustering.
"""
from backend.workers.celery_app import celery_app
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.entity_graph.community_engine import CommunityEngine
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name="agents.knowledge_update")
def knowledge_update_task():
    """Triggers graph re-clustering and memory sync."""
    store = Neo4jStore()
    engine = CommunityEngine(store)
    
    logger.info("Knowledge Update Agent: Running re-clustering...")
    engine.run_clustering()
    
    logger.info("Knowledge Update Agent: Generating community summaries...")
    # This will update summaries for any new/changed communities
    from backend.config import settings
    engine.generate_community_summaries(llm_model=settings.ollama_model)
    
    return True
