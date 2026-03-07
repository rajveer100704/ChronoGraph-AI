"""
ChronoGraph AI — Shared Configuration
Loads settings from environment variables / .env file.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from pathlib import Path
from typing import List, Union


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # ── LLM (Ollama) ──────────────────────────────────────
    ollama_base_url: str = Field("http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field("llama3.2", alias="OLLAMA_MODEL")

    # ── Embeddings ────────────────────────────────────────
    embedding_model: str = Field("all-MiniLM-L6-v2", alias="EMBEDDING_MODEL")

    # ── spaCy ─────────────────────────────────────────────
    spacy_model: str = Field("en_core_web_sm", alias="SPACY_MODEL")

    # ── Storage paths ─────────────────────────────────────
    faiss_index_path: str = Field("./data/faiss_index", alias="FAISS_INDEX_PATH")
    graph_json_path: str = Field("./data/graph.json", alias="GRAPH_JSON_PATH")
    summaries_path: str = Field("./data/summaries.json", alias="SUMMARIES_PATH")
    topics_path: str = Field("./data/topics.json", alias="TOPICS_PATH")

    # ── API Security ──────────────────────────────────────
    api_key: str = Field("changeme", alias="API_KEY")
    api_key_enabled: bool = Field(False, alias="API_KEY_ENABLED")

    # ── File Upload ───────────────────────────────────────
    max_file_size_mb: int = Field(50, alias="MAX_FILE_SIZE_MB")
    allowed_extensions: List[str] = Field(
        default=[".pdf", ".docx", ".txt"],
        alias="ALLOWED_EXTENSIONS"
    )

    # ── CORS ──────────────────────────────────────────────
    frontend_origin: str = Field("http://localhost:3000", alias="FRONTEND_ORIGIN")

    # ── Neo4j (optional) ──────────────────────────────────
    neo4j_uri: str = Field("bolt://localhost:7687", alias="NEO4J_URI")
    neo4j_user: str = Field("neo4j", alias="NEO4J_USER")
    neo4j_password: str = Field("password", alias="NEO4J_PASSWORD")

    # ── Logging ───────────────────────────────────────────
    log_level: str = Field("INFO", alias="LOG_LEVEL")

    def ensure_data_dirs(self) -> None:
        """Create data directories if they don't exist."""
        paths = [
            Path(self.faiss_index_path).parent,
            Path(self.graph_json_path).parent,
            Path(self.summaries_path).parent,
            Path(self.topics_path).parent,
        ]
        for p in paths:
            p.mkdir(parents=True, exist_ok=True)


# Singleton instance
settings = Settings()
