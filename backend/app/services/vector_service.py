from pathlib import Path

import chromadb
import numpy as np
from chromadb.config import Settings
from fastembed import TextEmbedding

from app.core.config import settings


CANDIDATE_COLLECTION = "candidate_profiles"
JOB_COLLECTION = "job_profiles"

_client = chromadb.PersistentClient(
    path=str(Path(settings.CHROMA_PATH)),
    settings=Settings(anonymized_telemetry=False),
)
_model: TextEmbedding | None = None


def _get_model() -> TextEmbedding:
    global _model
    if _model is None:
        _model = TextEmbedding(model_name=settings.EMBED_MODEL)
    return _model


def _get_collection(name: str):
    return _client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )


def build_text_vector(text: str) -> list[float]:
    content = (text or "").strip()
    if not content:
        return []
    return list(_get_model().embed([content]))[0].tolist()


def serialize_vector(vector: list[float] | str) -> str:
    if isinstance(vector, str):
        return vector
    raise TypeError("serialize_vector now expects a Chroma document id string.")


def deserialize_vector(value: str | None) -> list[float]:
    return get_embedding(JOB_COLLECTION, value)


def cosine_similarity_score(vector_a: list[float], vector_b: list[float]) -> float:
    a = np.array(vector_a, dtype=float)
    b = np.array(vector_b, dtype=float)
    denominator = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def upsert_candidate_embedding(user_id: int, text: str) -> str:
    vector_id = f"candidate:{user_id}"
    _upsert_embedding(CANDIDATE_COLLECTION, vector_id, text, {"entity": "candidate", "user_id": user_id})
    return vector_id


def upsert_job_embedding(job_id: int, text: str) -> str:
    vector_id = f"job:{job_id}"
    _upsert_embedding(JOB_COLLECTION, vector_id, text, {"entity": "job", "job_id": job_id})
    return vector_id


def get_candidate_embedding(vector_id: str | None) -> list[float]:
    return get_embedding(CANDIDATE_COLLECTION, vector_id)


def get_job_embedding(vector_id: str | None) -> list[float]:
    return get_embedding(JOB_COLLECTION, vector_id)


def get_embedding(collection_name: str, vector_id: str | None) -> list[float]:
    if not vector_id:
        return []
    collection = _get_collection(collection_name)
    result = collection.get(ids=[vector_id], include=["embeddings"])
    embeddings = result.get("embeddings")
    if embeddings is None or len(embeddings) == 0:
        return []
    return [float(item) for item in embeddings[0]]


def _upsert_embedding(collection_name: str, vector_id: str, text: str, metadata: dict) -> None:
    collection = _get_collection(collection_name)
    embedding = build_text_vector(text)
    collection.upsert(
        ids=[vector_id],
        documents=[text],
        embeddings=[embedding],
        metadatas=[metadata],
    )
