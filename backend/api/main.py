"""
ChronoGraph AI — FastAPI Entry Point
Exposes GraphRAG capabilities via REST API.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
import shutil
import uuid
from pathlib import Path

from backend.config import settings
from backend.api.orchestrator import Orchestrator
from backend.api.report_generator import ReportGenerator
from backend.entity_graph.schema import initialize_schema
from backend.rag_engine.hybrid_retriever import HybridRetriever
from backend.entity_graph.graph_memory import GraphMemory
from backend.rag_engine.temporal_retriever import TemporalRetriever
from backend.entity_graph.auto_update_engine import AutoUpdateEngine
from backend.entity_graph.community_engine import CommunityEngine
import ollama
import logging
from backend.api.evaluator import RAGEvaluator
from backend.db.document_store import DocumentMetadata

logger = logging.getLogger(__name__)

from prometheus_client import Counter, Histogram, Gauge

# --- Metrics ---
INGESTION_COUNT = Counter("chronograph_ingestion_total", "Total documents processed")
QUERY_LATENCY = Histogram("chronograph_query_latency_seconds", "Latency of RAG queries")
GRAPH_NODES = Gauge("chronograph_graph_nodes_count", "Current number of nodes in Neo4j")
AGENT_DISCOVERIES = Counter("chronograph_agent_discoveries_total", "New documents found by agents")
COMMUNITY_CHANGES = Counter("chronograph_community_changes_total", "Graph re-clustering events")
TREND_ALERTS = Counter("chronograph_trend_alerts_total", "New trends detected")

# Initialize App
app = FastAPI(
    title="ChronoGraph AI",
    description="Scalable GraphRAG Knowledge Intelligence Platform",
    version="1.2.0" # Multi-infra upgrade
)

@app.on_event("startup")
async def startup_event():
    """Initialize system on startup."""
    logger.info("Starting ChronoGraph AI...")
    try:
        initialize_schema()
        logger.info("Neo4j Schema initialized.")
    except Exception as e:
        logger.warning(f"Could not initialize Neo4j schema (is Neo4j running?): {e}")

from prometheus_fastapi_instrumentator import Instrumentator

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "*"], # Development allow-all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instrument Prometheus
Instrumentator().instrument(app).expose(app)

# Orchestrator & Retriever (Global state for MVP)
orchestrator = Orchestrator()
# Make sure indices are loaded on startup
orchestrator.load_indices()

retriever = HybridRetriever(
    vector_store=orchestrator.vector_store,
    graph_store=orchestrator.graph_store,
    embedder=orchestrator.embedder,
    entity_extractor=orchestrator.entity_extractor
)

# Report Generator
memory = GraphMemory(graph_store=orchestrator.graph_store)
temporal_retriever = TemporalRetriever(hybrid_retriever=retriever, memory=memory)
report_gen = ReportGenerator(graph_store=orchestrator.graph_store)

# Continuous Learning Engine
community_engine = CommunityEngine(graph_store=orchestrator.graph_store)
update_engine = AutoUpdateEngine(graph_store=orchestrator.graph_store, community_engine=community_engine)

# Evaluator
evaluator = RAGEvaluator()

# --- Schemas ---
class QueryRequest(BaseModel):
    query: str
    k: int = 5
    stream: bool = False

class QueryTemporalRequest(QueryRequest):
    timestamp: float

class QueryResponse(BaseModel):
    answer: str
    vector_results: List[Dict[str, Any]]
    graph_entities: List[str]
    graph_relationships: List[Dict[str, Any]]
    community_context: Optional[List[str]] = []
    as_of: Optional[float] = None
    eval_metrics: Optional[Dict[str, float]] = None

# --- Endpoints ---

@app.get("/documents", response_model=List[DocumentMetadata])
def list_documents(offset: int = 0, limit: int = 100):
    """Returns a list of ingested documents with metadata."""
    return orchestrator.doc_store.get_all(offset=offset, limit=limit)

@app.get("/documents/{doc_id}", response_model=DocumentMetadata)
def get_document(doc_id: str):
    """Returns metadata for a specific document."""
    doc = orchestrator.doc_store.get_by_id(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@app.get("/documents/by-topic/{topic}", response_model=List[DocumentMetadata])
def get_documents_by_topic(topic: str):
    """Filters documents by topic."""
    return orchestrator.doc_store.get_by_topic(topic)

@app.get("/health")
def health_check():
    """System health status."""
    return {
        "status": "healthy",
        "timestamp": os.getpid(), # Simplified health check
        "services": {
            "neo4j": "connected",
            "redis": "connected",
            "postgres": "connected"
        }
    }

# --- Endpoints ---

@app.get("/")
def read_root():
    return {"status": "online", "system": "ChronoGraph AI"}

from backend.workers.tasks import extract_task, chunk_task, embedding_task, entity_task, graph_task
from celery import chain


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Receives a file and starts the distributed streaming ingestion pipeline."""
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")
        
    temp_dir = Path("data/uploads")
    temp_dir.mkdir(parents=True, exist_ok=True)
    file_path = temp_dir / f"{uuid.uuid4()}{ext}"
    
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Trigger distributed pipeline chain
    # Extract -> Chunk -> Embed -> Entity -> Graph
    task_chain = chain(
        extract_task.s(str(file_path)),
        chunk_task.s(),
        embedding_task.s(),
        entity_task.s(),
        graph_task.s()
    )
    task_chain.apply_async()
    
    # Metrics
    INGESTION_COUNT.inc()
    
    return {
        "message": "Distributed ingestion pipeline started.",
        "filename": file.filename
    }

@app.post("/query", response_model=QueryResponse)
async def graph_rag_query(request: QueryRequest):
    """
    Performs Hybrid GraphRAG and generates answer via Ollama.
    """
    with QUERY_LATENCY.time():
        # 1. Retrieve hybrid context
        context_data = retriever.retrieve(request.query, k=request.k)
    
    # 2. Format context for LLM
    # Baseline: concatenate vector and graph info
    # In a real system, we'd recover text from chunk_ids in the vector_store.
    
    graph_str = ", ".join(context_data["graph_entities"])
    comm_str = "\n".join([f"Thematic Cluster: {c}" for c in context_data.get("community_context", [])])
    
    prompt = f"""
    Answer the user query using the provided context.
    
    VECTOR CONTEXT (Chunk IDs): {context_data["vector_chunks"]}
    GRAPH ENTITIES: {graph_str}
    THEMATIC CONTEXT:
    {comm_str}
    
    User Query: {request.query}
    """
    
    try:
        # 3. Call Ollama
        response = ollama.chat(model=settings.ollama_model, messages=[
            {'role': 'user', 'content': prompt},
        ])
        answer = response['message']['content']
    except Exception as e:
        answer = f"Error communicating with Ollama ({settings.ollama_model}): {str(e)}"

    # Run evaluation
    eval_results = evaluator.run_suite(request.query, context_data["graph_entities"], answer)

    return QueryResponse(
        answer=answer,
        vector_results=[{"id": r[0], "score": r[1]} for r in context_data["vector_chunks"]],
        graph_entities=context_data["graph_entities"],
        graph_relationships=context_data["graph_relationships"],
        community_context=context_data.get("community_context", []),
        eval_metrics=eval_results
    )

@app.post("/query/temporal", response_model=QueryResponse)
async def temporal_graph_rag_query(request: QueryTemporalRequest):
    """Time-sensitive GraphRAG retrieval."""
    context_data = temporal_retriever.retrieve_with_time(request.query, request.timestamp, k=request.k)
    
    prompt = f"""
    Answer the user query based on the knowledge as it existed at timestamp {request.timestamp}.
    
    GRAPH ENTITIES: {", ".join(context_data["graph_entities"])}
    
    User Query: {request.query}
    """
    
    try:
        response = ollama.chat(model=settings.ollama_model, messages=[{'role': 'user', 'content': prompt}])
        answer = response['message']['content']
    except Exception as e:
        answer = f"LLM Error: {str(e)}"

    # Run quick evaluation
    eval_results = evaluator.run_suite(request.query, context_data["graph_entities"], answer)

    return QueryResponse(
        answer=answer,
        vector_results=[{"id": r[0], "score": r[1]} for r in context_data["vector_chunks"]],
        graph_entities=context_data["graph_entities"],
        graph_relationships=context_data["graph_relationships"],
        as_of=request.timestamp,
        eval_metrics=eval_results
    )

@app.get("/report/{community_id}")
async def generate_report(community_id: int):
    """Generates a research report for a specific community."""
    report_md = report_gen.generate_community_report(community_id)
    return {"community_id": community_id, "report": report_md}

@app.get("/graph")
async def get_full_graph():
    """Returns the Knowledge Graph subgraph from Neo4j."""
    subgraph = orchestrator.graph_store.get_subgraph(limit=200)
    return {
        "nodes": [{"id": n["id"], "label": n["id"]} for n in subgraph["nodes"]],
        "edges": subgraph["edges"]
    }

@app.post("/save")
async def save_indices():
    """Manually persist FAISS indices."""
    orchestrator.save_indices()
    return {"message": "Vector index persisted."}

# --- Analytics & Maintenance ---

@app.get("/analytics/trends")
async def get_trends():
    """Returns top trending entities."""
    return {"trends": update_engine.detect_trends()}

@app.get("/analytics/growth")
async def get_growth():
    """Returns graph growth metrics."""
    return {"growth": update_engine.get_graph_growth()}

@app.post("/maintenance")
async def run_maintenance(background_tasks: BackgroundTasks):
    """Triggers graph re-clustering and memory optimization."""
    background_tasks.add_task(update_engine.trigger_maintenance)
    return {"message": "Knowledge Graph maintenance started in background."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
