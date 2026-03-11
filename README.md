# ChronoGraph AI: Autonomous GraphRAG Intelligence Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Stack](https://img.shields.io/badge/Stack-Full--Reasoning-orange.svg)]()

**ChronoGraph AI** is an industrial-designed, autonomous research intelligence platform that transforms massive document collections into an interactive Knowledge Graph with temporal reasoning capabilities. It leverages **Hierarchical GraphRAG** (Louvain communities) and a distributed agent architecture to provide deep, cited insights into complex datasets.

---

## 🏗️ System Architecture

```mermaid
graph TD
    subgraph "Ingestion Layer"
        DOCS[Documents: PDF/Docx/Txt] --> EXTRACT[Document Extractor]
        EXTRACT --> CHUNKER[Semantic Chunker]
    end

    subgraph "Reasoning Stack"
        CHUNKER --> EMBED[Sentence Embedder]
        EMBED --> FAISS[(FAISS Vector Store)]
        
        CHUNKER --> NER[Entity Extraction: spaCy]
        NER --> NEO4J[(Neo4j Knowledge Graph)]
        
        NEO4J --> LOUVAIN[Louvain Community Detection]
        LOUVAIN --> SUMM[Graph Summarization]
    end

    subgraph "Autonomous Agents (Celery Beat)"
        AG_DISC[Discovery Agent]
        AG_TREND[Trend Detection]
        AG_REPORT[Auto-Report Agent]
    end

    subgraph "Observability"
        PROM[(Prometheus Metrics)]
        GRAF[Grafana Dashboard]
    end

    subgraph "Delivery"
        FAISS & SUMM & NEO4J --> RAG[GraphRAG Hybrid Retriever]
        RAG --> LLM[Ollama: Llama3]
        LLM --> UI[Interactive 3D Graph UI]
    end
```

---

## 🚀 Key Features

### 1. Hierarchical GraphRAG
Unlike flat vector search, ChronoGraph partitions the knowledge graph into **Louvain clusters**. This enables global semantic reasoning — the system "understands" the big picture by synthesizing community-level summaries.

### 2. Temporal Knowledge Memory
- **Chronological Topology**: Tracks when entities first appeared and how relationships evolve over time.
- **Timeline Discovery**: Navigate through the evolution of research topics using the interactive timeline slider.

### 3. Autonomous Research Agents
Six background agents powered by **Celery Beat** proactively scan feeds, detect emerging trends, and generate intelligence reports without user intervention.

### 4. Enterprise Observability
Full-stack monitoring via **Prometheus** and **Grafana**. Track ingestion throughput, agent discoveries, and LLM reasoning latency in real-time.

---

## 🛠️ Tech Stack

- **Core**: Python 3.11, FastAPI, Celery
- **Intelligence**: spaCy (NER), SentenceTransformers (Embeddings), FAISS (Vector Store)
- **Database**: Neo4j (Graph), PostgreSQL (Metadata), Redis (Task Queue/Cache)
- **Frontend**: React + Vite, Three.js (Graph Visualization)
- **Monitoring**: Prometheus, Grafana
- **Inference**: Ollama (Llama 3)

---

## ⚡ Quick Start (Production Run)

### 1. Clone & Initialize
```bash
git clone https://github.com/rajveer100704/ChronoGraph-AI.git
cd ChronoGraph-AI
cp .env.example .env
```

### 2. Deploy the Stack
The entire platform is containerized. Run one command to launch all 10 services:
```bash
docker compose up --build -d
```

### 3. Initialize the Reasoning Model (First Run)
Pull the default LLM into the Ollama container:
```bash
docker exec -it chronograph_ollama ollama pull llama3
```

### 4. Access the Platform
- **Main UI**: `http://localhost:3002`
- **API Docs (Swagger)**: `http://localhost:8000/docs`
- **Monitoring (Grafana)**: `http://localhost:3001` (Pass: admin)
- **Graph Browser**: `http://localhost:7474`

---

## 📂 Project Structure

```text
ChronoGraph-AI/
├── backend/
│   ├── agents/          # Autonomous logic units
│   ├── api/             # FastAPI core & Business logic
│   ├── entity_graph/    # Neo4j & Community Detection
│   ├── rag_engine/      # Hybrid Retrieval & LLM logic
│   ├── workers/         # Celery task definitions
│   └── cache/           # Redis Graph Caching
├── frontend/            # React + Force-Graph-3D
├── infrastructure/      # Multi-stage Dockerfiles & Nginx
├── tests/               # E2E & Unit verification suite
├── docker-compose.yml   # Production orchestration
└── .env.example         # Template environment
```

---

## 🛡️ License
Distributed under the **MIT License**. See `LICENSE` for more information.

---

## 🤝 Contributing
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request
