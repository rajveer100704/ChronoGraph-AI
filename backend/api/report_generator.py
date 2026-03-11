"""
ChronoGraph AI — Research Report Generator
Synthesizes knowledge from graph communities into structured reports.
"""
from typing import List, Dict, Any, Optional
from backend.entity_graph.neo4j_store import Neo4jStore
from backend.config import settings
import ollama
import logging

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generates comprehensive research reports from Knowledge Graph context."""

    def __init__(self, graph_store: Neo4jStore):
        self.graph_store = graph_store

    def generate_community_report(self, community_id: int) -> str:
        """
        Builds a full research report for a specific community cluster.
        """
        subgraph = self.graph_store.get_community_subgraph(community_id)
        
        with self.graph_store.driver.session() as session:
            res = session.run("MATCH (c:Community {id: $cid}) RETURN c.summary AS summary", cid=community_id)
            record = res.single()
            community_summary = record["summary"] if record else "No summary available."

        entities = [n["id"] for n in subgraph["nodes"]]
        prompt = f"""
        Generate a professional Research Report based on the following Knowledge Graph community:
        
        Themes: {community_summary}
        
        Key Entities: {", ".join(entities)}
        
        Report Sections:
        1. Executive Summary
        2. Relationship Analysis (How entities interact)
        3. Topic Evolution (Current state of knowledge)
        4. Strategic Recommendations
        
        Format: Markdown.
        """

        try:
            response = ollama.chat(model=settings.ollama_model, messages=[{'role': 'user', 'content': prompt}])
            report_md = response['message']['content']
            return report_md
        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            return f"Error generating report: {str(e)}"
