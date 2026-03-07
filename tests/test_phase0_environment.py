"""
Phase 0 — Smoke Tests
Verifies project structure and config module load correctly.
"""
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))


class TestProjectStructure:
    """Verify all required directories and files are present."""

    REQUIRED_DIRS = [
        "backend/ingestion",
        "backend/chunking",
        "backend/embeddings",
        "backend/vector_store",
        "backend/entity_graph",
        "backend/topic_model",
        "backend/rag_engine",
        "backend/api",
        "infrastructure/docker",
        "infrastructure/deployment",
        "tests",
        "docs",
    ]

    REQUIRED_FILES = [
        "requirements.txt",
        ".env.example",
        "docker-compose.yml",
        "backend/__init__.py",
        "backend/config.py",
        "backend/ingestion/__init__.py",
        "backend/chunking/__init__.py",
        "backend/embeddings/__init__.py",
        "backend/vector_store/__init__.py",
        "backend/entity_graph/__init__.py",
        "backend/topic_model/__init__.py",
        "backend/rag_engine/__init__.py",
        "backend/api/__init__.py",
        "infrastructure/docker/Dockerfile.backend",
        "infrastructure/docker/Dockerfile.frontend",
        "infrastructure/deployment/nginx.conf",
    ]

    @pytest.mark.parametrize("directory", REQUIRED_DIRS)
    def test_required_directories_exist(self, directory):
        assert (ROOT / directory).is_dir(), (
            f"Missing required directory: {directory}"
        )

    @pytest.mark.parametrize("file_path", REQUIRED_FILES)
    def test_required_files_exist(self, file_path):
        assert (ROOT / file_path).is_file(), (
            f"Missing required file: {file_path}"
        )


class TestConfigModule:
    """Verify config module loads and has correct defaults."""

    def test_config_imports(self):
        from backend.config import settings
        assert settings is not None

    def test_config_allowed_extensions(self):
        from backend.config import settings
        assert ".pdf" in settings.allowed_extensions
        assert ".docx" in settings.allowed_extensions
        assert ".txt" in settings.allowed_extensions

    def test_config_max_file_size(self):
        from backend.config import settings
        assert settings.max_file_size_mb == 50

    def test_config_ollama_model(self):
        from backend.config import settings
        assert settings.ollama_model == "llama3.2"

    def test_config_embedding_model(self):
        from backend.config import settings
        assert settings.embedding_model == "all-MiniLM-L6-v2"

    def test_config_ensure_data_dirs(self, tmp_path, monkeypatch):
        """ensure_data_dirs() must create data directories without error."""
        # Redirect paths to tmp_path to avoid polluting project
        monkeypatch.chdir(tmp_path)
        from backend.config import Settings
        s = Settings(
            faiss_index_path=str(tmp_path / "data/faiss_index"),
            graph_json_path=str(tmp_path / "data/graph.json"),
            summaries_path=str(tmp_path / "data/summaries.json"),
            topics_path=str(tmp_path / "data/topics.json"),
        )
        s.ensure_data_dirs()
        assert (tmp_path / "data").exists()


class TestEnvFile:
    """Verify .env.example is well-formed."""

    def test_env_example_has_required_keys(self):
        env_path = ROOT / ".env.example"
        content = env_path.read_text(encoding="utf-8")
        required_keys = [
            "OLLAMA_BASE_URL",
            "OLLAMA_MODEL",
            "EMBEDDING_MODEL",
            "ALLOWED_EXTENSIONS",
            "MAX_FILE_SIZE_MB",
            "FAISS_INDEX_PATH",
        ]
        for key in required_keys:
            assert key in content, f"Missing key in .env.example: {key}"

    def test_requirements_txt_has_approved_packages(self):
        req_path = ROOT / "requirements.txt"
        content = req_path.read_text(encoding="utf-8")
        required = [
            "fastapi",
            "uvicorn",
            "sentence-transformers",
            "faiss-cpu",
            "spacy",
            "networkx",
            "bertopic",
            "umap-learn",
            "hdbscan",
            "scikit-learn",
            "numpy",
            "pandas",
            "torch",
            "python-dotenv",
            "orjson",
            "tqdm",
            "ollama",
        ]
        for pkg in required:
            assert pkg in content, f"Missing package in requirements.txt: {pkg}"
