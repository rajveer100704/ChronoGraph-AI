"""
ChronoGraph AI — Report Generation Agent
Automates the creation of periodic intelligence reports.
"""
from backend.workers.celery_app import celery_app
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.api.report_generator import ReportGenerator
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

@celery_app.task(name="agents.generate_weekly_reports")
def generate_weekly_reports_task():
    """Generates intelligence reports for top growing communities."""
    store = Neo4jStore()
    report_gen = ReportGenerator(store)
    
    # Find active communities
    with store.driver.session() as session:
        result = session.run("MATCH (e:Entity) WHERE e.community_id IS NOT NULL RETURN DISTINCT e.community_id AS cid LIMIT 3")
        cids = [record["cid"] for record in result]
        
    for cid in cids:
        logger.info(f"Report Agent: Synthesizing report for community {cid}")
        report_md = report_gen.generate_community_report(cid)
        # Store periodically in 'data/reports'
        import os
        os.makedirs("data/reports", exist_ok=True)
        filename = f"weekly_report_community_{cid}_{datetime.now().strftime('%Y%m%d')}.md"
        with open(f"data/reports/{filename}", "w") as f:
            f.write(report_md)
            
    return True
