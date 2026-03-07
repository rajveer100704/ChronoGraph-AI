# ChronoGraph AI

> **Scalable GraphRAG Knowledge Intelligence Platform**

ChronoGraph AI transforms large document collections into an interactive knowledge graph with AI reasoning capabilities. Upload PDFs, explore entity relationships, discover topic clusters, and ask natural-language questions — all with full citation support.

---

## Architecture

```
Document Upload → Text Extraction → Semantic Chunking → Embeddings
       ↓                                                     ↓
Entity Extraction → Knowledge Graph → Community Detection  FAISS Vector Store
       ↓                   ↓                                     ↓
Relationship Extraction  Graph Summaries          GraphRAG Hybrid Retrieval
                                                         ↓
                                              Ollama LLM (llama3.2)
                                                         ↓
                                          Interactive Graph Visualization
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | FastAPI + Python 3.11 |
| Embeddings | SentenceTransformers (`all-MiniLM-L6-v2`) |
| Vector Store | FAISS (CPU) |
| Topic Modeling | BERTopic + UMAP + HDBSCAN |
| NLP / NER | spaCy (`en_core_web_sm`) |
| Knowledge Graph | NetworkX |
| Graph Clustering | python-louvain (Louvain algorithm) |
| LLM | Ollama (`llama3.2`) — runs locally |
| Frontend | React + Vite + react-force-graph-3d |
| Infrastructure | Docker Compose + Nginx |

---

## Quick Start

### Prerequisites
- Docker 20+ with Docker Compose
- 8GB RAM minimum (16GB recommended for large documents)
- Ollama running locally OR use the bundled Docker container

### 1. Clone and configure

```bash
git clone <repo-url>
cd "ChronoGraph AI"
cp .env.example .env
# Edit .env if needed (defaults work for local Docker run)
```

### 2. Start with Docker Compose

```bash
docker compose up --build
```

This starts:
- `backend` — FastAPI on port 8000
- `frontend` — React UI on port 3000
- `nginx` — Reverse proxy on port 80
- `ollama` — Local LLM server on port 11434

### 3. Pull the LLM model (first run only)

```bash
docker exec chronograph_ollama ollama pull llama3.2
```

### 4. Open the UI

Navigate to **http://localhost** (or http://localhost:3000)

---

## Local Development (without Docker)

### Backend

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Copy and edit env
cp .env.example .env

# Start the API server
uvicorn backend.api.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Visit http://localhost:5173
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Liveness probe |
| `POST` | `/upload` | Upload a document (PDF/DOCX/TXT) |
| `POST` | `/query` | Ask a question (GraphRAG + Ollama) |
| `GET` | `/graph` | Get full knowledge graph JSON |
| `GET` | `/topics` | Get topic clusters |

### Upload a document

```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@yourfile.pdf"
```

### Query the knowledge base

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the main entities in the documents?"}'
```

---

## Running Tests

```bash
# Activate venv first
.venv\Scripts\activate

# Run all tests
pytest tests/ -v

# Run Phase 0 validation only
pytest tests/test_phase0_environment.py -v

# Run environment validation script
python tests/validate_environment.py
```

---

## Supported File Types

| Extension | Format |
|-----------|--------|
| `.pdf` | PDF documents |
| `.docx` | Word documents |
| `.txt` | Plain text files |

**Maximum file size:** 50 MB per upload

---

## Project Structure

```
ChronoGraph AI/
├── backend/
│   ├── config.py               # Settings & env vars
│   ├── ingestion/              # Document extraction
│   ├── chunking/               # Semantic chunking
│   ├── embeddings/             # SentenceTransformers
│   ├── vector_store/           # FAISS index
│   ├── entity_graph/           # NER + relationship extraction + graph
│   ├── topic_model/            # BERTopic
│   ├── rag_engine/             # GraphRAG retrieval + Ollama
│   └── api/                    # FastAPI routes
├── frontend/                   # React + Vite app
├── infrastructure/
│   ├── docker/                 # Dockerfiles
│   └── deployment/             # Nginx config
├── tests/                      # All test files
├── docs/                       # Documentation
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## Development Phases

| Phase | Description | Status |
|-------|-------------|--------|
| 0 | Environment Setup | ✅ Complete |
| 1 | Document Ingestion | 🔄 Next |
| 2 | Semantic Chunking | ⏳ Pending |
| 3 | Embedding Generation | ⏳ Pending |
| 4 | Vector Search | ⏳ Pending |
| 5 | Topic Modeling | ⏳ Pending |
| 6 | Entity Extraction | ⏳ Pending |
| 7 | Relationship Extraction | ⏳ Pending |
| 8 | Knowledge Graph | ⏳ Pending |
| 9 | Community Detection | ⏳ Pending |
| 10 | Graph Summarization | ⏳ Pending |
| 11 | GraphRAG Retrieval | ⏳ Pending |
| 12 | FastAPI Backend | ⏳ Pending |
| 13 | Graph Visualization | ⏳ Pending |
| 14 | AI Chat Interface | ⏳ Pending |
| 15 | Performance Optimization | ⏳ Pending |
| 16 | Production Deployment | ⏳ Pending |

---

## License

MIT License — see `LICENSE` for details.
