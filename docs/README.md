# ChronoGraph AI — Documentation

## Architecture Decisions

See [implementation_plan.md](../implementation_plan.md) for the full system design.

## API Reference

Full API reference available at `http://localhost:8000/docs` (Swagger UI) when the backend is running.

## Phase Documentation

- **Phase 0** — Environment Setup: Python venv, Docker Compose, folder structure
- **Phase 1** — Ingestion: PDF/DOCX/TXT extraction
- **Phase 2** — Chunking: Sliding window with sentence boundaries
- **Phase 3** — Embeddings: SentenceTransformers MiniLM
- **Phase 4** — Vector Store: FAISS IndexFlatIP
- **Phase 5** — Topics: BERTopic + UMAP + HDBSCAN
- **Phase 6** — Entity Extraction: spaCy NER
- **Phase 7** — Relationships: Dependency parse + co-occurrence
- **Phase 8** — Knowledge Graph: NetworkX DiGraph
- **Phase 9** — Community Detection: Louvain algorithm
- **Phase 10** — Summarization: Ollama llama3.2
- **Phase 11** — GraphRAG Retrieval: Hybrid vector + graph search
- **Phase 12** — FastAPI API Layer
- **Phase 13** — Graph Visualization: React + react-force-graph-3d
- **Phase 14** — AI Chat Interface
- **Phase 15** — Performance Optimization
- **Phase 16** — Production Docker Deployment
