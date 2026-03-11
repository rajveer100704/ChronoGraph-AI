"""
ChronoGraph AI — Celery Tasks
Enterprise-scale distributed ingestion pipeline.
"""
from backend.workers.celery_app import celery_app
from backend.api.orchestrator import Orchestrator
from backend.chunking.chunker import TextChunk
from pathlib import Path
import logging
import uuid
import orjson

logger = logging.getLogger(__name__)

# Lazy singleton
_orchestrator = None

def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator

@celery_app.task(
    name="graph.detect_communities",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3
)
def detect_communities_task():
    """
    Background task to run Louvain and summarize graph communities.
    """
    logger.info("Starting community detection pipeline...")
    orch = get_orchestrator()
    engine = CommunityEngine(orch.graph_store)
    
    # 1. Clustering
    engine.run_clustering()
    
    # 2. Summarization
    engine.generate_community_summaries(llm_model=settings.ollama_model)
    
    logger.info("Community detection and summarization complete.")
    return True

@celery_app.task(
    name="ingestion.extract",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=5
)
def extract_task(file_path: str):
    """Phase 1: Extraction & Document Registration"""
    logger.info(f"Extracting: {file_path}")
    orch = get_orchestrator()
    text = orch.extract_text(Path(file_path))
    doc_id = str(uuid.uuid4())
    filename = Path(file_path).name
    
    # Register in Neo4j
    orch.graph_store.create_document(doc_id, filename, {})
    
    return {"text": text, "file_path": file_path, "doc_id": doc_id}

@celery_app.task(name="ingestion.chunk")
def chunk_task(data: dict):
    """Phase 2: Chunking"""
    if not data.get("text"): return data
    orch = get_orchestrator()
    chunks = orch.chunk_text(data["text"], data["doc_id"], Path(data["file_path"]).name)
    data["chunks"] = [c.to_dict() for c in chunks]
    data.pop("text", None)
    return data

@celery_app.task(name="ingestion.embed")
def embedding_task(data: dict):
    """Phase 3: Embedding & Vector Indexing"""
    if not data.get("chunks"): return data
    orch = get_orchestrator()
    chunk_objs = [TextChunk(**c) for c in data["chunks"]]
    orch.embed_and_index_vector(chunk_objs)
    return data

@celery_app.task(name="ingestion.extract_entities")
def entity_task(data: dict):
    """Phase 4: Entity Discovery"""
    # This step could be merged or kept separate. 
    # For extraction purposes, we just pass the data through for now.
    return data

@celery_app.task(
    name="ingestion.graph_index",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3
)
def graph_task(data: dict):
    """Phase 5: Knowledge Graph Indexing (Neo4j)"""
    if not data.get("chunks"): return data
    orch = get_orchestrator()
    chunk_objs = [TextChunk(**c) for c in data["chunks"]]
    orch.index_entities_and_graph(chunk_objs, data["doc_id"])
    logger.info(f"Ingestion complete for Doc: {data['doc_id']}")
    return data["doc_id"]
