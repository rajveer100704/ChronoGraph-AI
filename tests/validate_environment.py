#!/usr/bin/env python3
"""
Phase 0 — Environment Validation Script
Verifies all prerequisites and project structure are correct.
Run: python tests/validate_environment.py
"""
import sys
import os
import importlib
from pathlib import Path

ROOT = Path(__file__).parent.parent

PASS = "✅"
FAIL = "❌"
WARN = "⚠️ "

errors = []
warnings = []


def check(label: str, condition: bool, critical: bool = True, hint: str = ""):
    status = PASS if condition else (FAIL if critical else WARN)
    print(f"  {status} {label}")
    if not condition:
        msg = f"{label}" + (f" — {hint}" if hint else "")
        if critical:
            errors.append(msg)
        else:
            warnings.append(msg)
    return condition


def section(title: str):
    print(f"\n{'─'*50}")
    print(f"  {title}")
    print(f"{'─'*50}")


# ── Check Python version ───────────────────────────────────────
section("Python Version")
major, minor = sys.version_info[:2]
check(
    f"Python {major}.{minor} (need ≥ 3.10)",
    major == 3 and minor >= 10,
    hint="Install Python 3.10 or higher"
)

# ── Check project structure ────────────────────────────────────
section("Project Structure")
required_dirs = [
    "backend/ingestion",
    "backend/chunking",
    "backend/embeddings",
    "backend/vector_store",
    "backend/entity_graph",
    "backend/topic_model",
    "backend/rag_engine",
    "backend/api",
    "frontend",
    "infrastructure/docker",
    "infrastructure/deployment",
    "tests",
    "docs",
]
for d in required_dirs:
    check(f"Directory: {d}", (ROOT / d).is_dir(), hint=f"mkdir {d}")

# ── Check required files ───────────────────────────────────────
section("Required Files")
required_files = [
    "requirements.txt",
    ".env.example",
    "docker-compose.yml",
    "backend/config.py",
    "infrastructure/docker/Dockerfile.backend",
    "infrastructure/docker/Dockerfile.frontend",
    "infrastructure/deployment/nginx.conf",
]
for f in required_files:
    check(f"File: {f}", (ROOT / f).is_file(), hint=f"Missing: {f}")

# ── Check Python packages (importable) ────────────────────────
section("Python Dependencies")
packages = {
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "pydantic": "pydantic",
    "pydantic_settings": "pydantic-settings",
    "numpy": "numpy",
    "pandas": "pandas",
    "torch": "torch",
    "sentence_transformers": "sentence-transformers",
    "faiss": "faiss-cpu",
    "spacy": "spacy",
    "networkx": "networkx",
    "community": "python-louvain",
    "bertopic": "bertopic",
    "umap": "umap-learn",
    "hdbscan": "hdbscan",
    "pdfplumber": "pdfplumber",
    "docx": "python-docx",
    "dotenv": "python-dotenv",
    "orjson": "orjson",
    "tqdm": "tqdm",
    "httpx": "httpx",
    "ollama": "ollama",
    "slowapi": "slowapi",
    "sklearn": "scikit-learn",
}
for import_name, pip_name in packages.items():
    try:
        importlib.import_module(import_name)
        check(f"{pip_name}", True)
    except ImportError:
        check(
            f"{pip_name}",
            False,
            hint=f"pip install {pip_name}"
        )

# ── Check spaCy model ─────────────────────────────────────────
section("spaCy Model")
try:
    import spacy
    spacy.load("en_core_web_sm")
    check("en_core_web_sm model loaded", True)
except Exception:
    check(
        "en_core_web_sm model",
        False,
        hint="python -m spacy download en_core_web_sm"
    )

# ── Check .env file ────────────────────────────────────────────
section("Environment Config")
env_file = ROOT / ".env"
env_example = ROOT / ".env.example"
check(
    ".env.example exists",
    env_example.is_file()
)
check(
    ".env file exists (copy from .env.example)",
    env_file.is_file(),
    critical=False,
    hint="cp .env.example .env"
)

# ── Check data directory ───────────────────────────────────────
section("Data Directory")
data_dir = ROOT / "data"
data_dir.mkdir(parents=True, exist_ok=True)
check("data/ directory created", data_dir.is_dir())

# ── Summary ───────────────────────────────────────────────────
section("Summary")
if errors:
    print(f"\n  {FAIL} {len(errors)} critical issue(s) found:\n")
    for e in errors:
        print(f"    • {e}")
    print("\n  Fix all issues before proceeding to Phase 1.\n")
    sys.exit(1)
elif warnings:
    print(f"\n  {WARN} {len(warnings)} warning(s) (non-critical):\n")
    for w in warnings:
        print(f"    • {w}")
    print(f"\n  {PASS} Environment is ready (with warnings). Proceed to Phase 1.\n")
else:
    print(f"\n  {PASS} All checks passed. Environment is fully ready.")
    print(f"  {PASS} Proceed to Phase 1: Document Ingestion Pipeline.\n")
