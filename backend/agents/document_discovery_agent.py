from backend.workers.celery_app import celery_app
from backend.api.orchestrator import Orchestrator
from backend.agents.connectors.arxiv import ArxivConnector
from backend.agents.connectors.semantic_scholar import SemanticScholarConnector
from backend.agents.connectors.github import GitHubConnector
from backend.agents.connectors.local_feed import LocalFeedConnector

import logging

logger = logging.getLogger(__name__)

@celery_app.task(name="agents.discover_documents")
def discover_documents_task():
    """Polls multiple research sources for new papers and repositories."""
    connectors = [
        ArxivConnector(category="cs.AI"),
        SemanticScholarConnector(topic="GraphRAG"),
        GitHubConnector(topic="GraphRAG"),
        LocalFeedConnector(watch_dir="data/feeds")
    ]
    
    total_discovered = 0
    from backend.api.main import AGENT_DISCOVERIES
    
    for connector in connectors:
        logger.info(f"Agent Monitoring Source: {type(connector).__name__}")
        results = connector.fetch_recent(limit=3) # Limit for prototype
        
        for doc in results:
            logger.info(f"Discovered: [{doc.source}] {doc.title}")
            # Logic to trigger ingestion would go here for a production system
            total_discovered += 1
            
    logger.info(f"Discovery cycle complete. Total found: {total_discovered}")
    AGENT_DISCOVERIES.inc(total_discovered)
    return total_discovered
