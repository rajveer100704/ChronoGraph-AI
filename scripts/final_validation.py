import requests
import os
import time

API_BASE = "http://localhost:8000"
TEST_DOC_DIR = "test_documents"

def verify_health():
    print(">>> Step 2: Backend Health Test")
    try:
        res = requests.get(f"{API_BASE}/health")
        print(f"Health: {res.json()}")
        assert res.status_code == 200
        assert res.json()["status"] == "healthy"
    except Exception as e:
        print(f"Health Fail: {e}")

def verify_ingestion():
    print("\n>>> Step 4: Ingestion Pipeline Test")
    for doc in ["test_paper_1.txt", "test_paper_2.txt", "test_paper_3.txt"]:
        path = os.path.join(TEST_DOC_DIR, doc)
        with open(path, "rb") as f:
            files = {"file": (doc, f, "text/plain")}
            res = requests.post(f"{API_BASE}/upload", files=files)
            print(f"Uploaded {doc}: {res.json()}")
            assert res.status_code == 200

def verify_query():
    print("\n>>> Step 6-7: Hybrid Retrieval & Reasoning Test")
    queries = [
        "What is transformer architecture?",
        "Explain how BERT and GPT relate to transformers."
    ]
    for q in queries:
        res = requests.post(f"{API_BASE}/query", json={"query": q})
        print(f"Query: {q}")
        print(f"Answer: {res.json()['answer'][:200]}...")
        assert res.status_code == 200

if __name__ == "__main__":
    verify_health()
    verify_ingestion()
    # Ingestion is async via Celery, wait for processing
    print("\nWaiting 10s for Celery processing...")
    time.sleep(10)
    verify_query()
