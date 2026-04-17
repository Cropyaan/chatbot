"""
Sample Data Loader for Cropyaan RAG System
Loads agricultural documents into Qdrant vector database.

Usage:
    python -m scripts.load_data
"""

import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.rag import upsert_documents, ensure_collection
from app.utils.logger import get_logger

log = get_logger("data_loader")

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "agriculture_docs.json")


def load_data():
    log.info("Loading data from: %s", DATA_FILE)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        documents = json.load(f)

    log.info("Loaded %d documents", len(documents))

    ensure_collection()
    total = upsert_documents(documents)

    log.info("✅ Data loading complete. Total vectors: %d", total)
    return total


if __name__ == "__main__":
    try:
        total = load_data()
        print(f"\n✅ Successfully loaded {total} vectors into Qdrant.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure Qdrant is running: docker run -p 6333:6333 qdrant/qdrant")
        sys.exit(1)
