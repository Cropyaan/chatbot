import re

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
)
from app.config import (
    QDRANT_HOST,
    QDRANT_PORT,
    EMBEDDING_MODEL,
    COLLECTION_NAME,
    EMBEDDING_DIM,
)
from app.utils.logger import get_logger

log = get_logger("rag")

# ── Singleton instances ──────────────────────────────────────────────
_model: SentenceTransformer | None = None
_client: QdrantClient | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        log.info("Loading embedding model: %s", EMBEDDING_MODEL)
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def _get_client() -> QdrantClient:
    global _client
    if _client is None:
        log.info("Connecting to Qdrant at %s:%s", QDRANT_HOST, QDRANT_PORT)
        _client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
    return _client


# ── Collection management ────────────────────────────────────────────
def ensure_collection() -> None:
    client = _get_client()
    collections = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME not in collections:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
        )
        log.info("Created collection: %s", COLLECTION_NAME)
    else:
        log.info("Collection already exists: %s", COLLECTION_NAME)


# ── Chunking ─────────────────────────────────────────────────────────
_SENTENCE_RE = re.compile(r'(?<=[.!?])\s+')


def chunk_text(text: str, max_chars: int = 500, overlap_sentences: int = 1) -> list[str]:
    """Sentence-aware chunking that never breaks mid-sentence."""
    sentences = _SENTENCE_RE.split(text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return [text.strip()] if text.strip() else []

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for sentence in sentences:
        added_len = len(sentence) + (1 if current else 0)
        if current and current_len + added_len > max_chars:
            chunks.append(" ".join(current))
            # Carry last N sentences as overlap
            current = current[-overlap_sentences:]
            current_len = sum(len(s) for s in current) + max(len(current) - 1, 0)
        current.append(sentence)
        current_len += added_len

    if current:
        chunks.append(" ".join(current))

    return chunks


# ── Embedding ────────────────────────────────────────────────────────
def embed_texts(texts: list[str]) -> list[list[float]]:
    model = _get_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()


BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def embed_query(query: str) -> list[float]:
    """Encode query with BGE instruction prefix for asymmetric retrieval."""
    return embed_texts([BGE_QUERY_PREFIX + query])[0]


# ── Upsert ───────────────────────────────────────────────────────────
def upsert_documents(documents: list[dict], batch_size: int = 64) -> int:
    """
    documents: list of {"id": int, "text": str, "metadata": dict}
    """
    ensure_collection()
    client = _get_client()

    all_chunks = []
    for doc in documents:
        chunks = chunk_text(doc["text"])
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "id": doc["id"] * 1000 + i,
                "text": chunk,
                "metadata": {**doc.get("metadata", {}), "source_id": doc["id"], "chunk_index": i},
            })

    total = 0
    for i in range(0, len(all_chunks), batch_size):
        batch = all_chunks[i : i + batch_size]
        texts = [c["text"] for c in batch]
        vectors = embed_texts(texts)

        points = [
            PointStruct(
                id=c["id"],
                vector=vec,
                payload={"text": c["text"], **c["metadata"]},
            )
            for c, vec in zip(batch, vectors)
        ]

        client.upsert(collection_name=COLLECTION_NAME, points=points)
        total += len(points)
        log.info("Upserted batch %d-%d (%d points)", i, i + len(batch), len(points))

    log.info("Total points upserted: %d", total)
    return total


# ── Keyword overlap ──────────────────────────────────────────────────
def _keyword_score(query: str, text: str) -> float:
    """Normalised keyword overlap between query and chunk."""
    query_tokens = set(query.lower().split())
    text_tokens = set(text.lower().split())
    if not query_tokens:
        return 0.0
    return len(query_tokens & text_tokens) / len(query_tokens)


# ── Search ───────────────────────────────────────────────────────────
VECTOR_WEIGHT = 0.7
KEYWORD_WEIGHT = 0.3


def search(query: str, top_k: int = 3, crop: str | None = None) -> list[dict]:
    client = _get_client()
    query_vector = embed_query(query)

    query_filter = None
    if crop:
        query_filter = Filter(
            must=[FieldCondition(key="crop", match=MatchValue(value=crop))]
        )
        log.info("Applying crop filter: %s", crop)

    # Fetch more candidates for re-ranking
    fetch_k = max(top_k * 3, 10)
    results = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=fetch_k,
        query_filter=query_filter,
    )

    # Hybrid scoring: blend vector similarity + keyword overlap
    hits = []
    for r in results:
        text = r.payload.get("text", "")
        kw_score = _keyword_score(query, text)
        hybrid_score = VECTOR_WEIGHT * r.score + KEYWORD_WEIGHT * kw_score
        hits.append({
            "text": text,
            "score": hybrid_score,
            "vector_score": r.score,
            "keyword_score": kw_score,
            "metadata": {k: v for k, v in r.payload.items() if k != "text"},
        })

    # Sort by hybrid score descending, return top_k
    hits.sort(key=lambda h: h["score"], reverse=True)
    hits = hits[:top_k]

    for h in hits:
        log.info(
            "Hit (hybrid=%.4f vec=%.4f kw=%.4f): %s...",
            h["score"], h["vector_score"], h["keyword_score"], h["text"][:80],
        )

    return hits
