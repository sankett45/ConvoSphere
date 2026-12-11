"""
Embeddings via the Gemini API (no local model, low RAM)
"""
import logging
import asyncio
import time
from typing import List, Dict, Any, Union
import httpx
import numpy as np
from config import settings

logger = logging.getLogger(__name__)

EMBED_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:batchEmbedContents"
MAX_BATCH = 100


class EmbeddingsGenerator:
    def __init__(self, model_name: str = None):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required for embeddings")
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION
        self.model = self.model_name  # non-None marker so /health reports ready

    def _embed_batch(self, texts: List[str], task_type: str) -> List[List[float]]:
        payload = {
            "requests": [
                {
                    "model": f"models/{self.model_name}",
                    "content": {"parts": [{"text": t}]},
                    "taskType": task_type,
                    "outputDimensionality": self.dimension,
                }
                for t in texts
            ]
        }
        headers = {"x-goog-api-key": settings.GEMINI_API_KEY}
        url = EMBED_URL.format(model=self.model_name)

        for attempt in range(3):
            r = httpx.post(url, json=payload, headers=headers, timeout=settings.EMBEDDING_TIMEOUT)
            if r.status_code == 429 and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            r.raise_for_status()
            return [e["values"] for e in r.json()["embeddings"]]

    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        is_single = isinstance(texts, str)
        if is_single:
            texts = [texts]
        # Single string = a search query; lists = documents being indexed
        task_type = "RETRIEVAL_QUERY" if is_single else "RETRIEVAL_DOCUMENT"

        vectors: List[List[float]] = []
        for i in range(0, len(texts), MAX_BATCH):
            vectors.extend(self._embed_batch(texts[i:i + MAX_BATCH], task_type))

        arr = np.array(vectors, dtype=np.float32)
        # Reduced-dimension Gemini embeddings should be normalized
        arr = arr / (np.linalg.norm(arr, axis=1, keepdims=True) + 1e-12)
        return arr[0] if is_single else arr

    def embed_chunks(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        embeddings = self.encode([c["text"] for c in chunks])
        for i, chunk in enumerate(chunks):
            chunk["embedding"] = embeddings[i].tolist()
        return chunks

    async def embed_chunks_async(self, chunks):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.embed_chunks, chunks)

    def get_dimension(self) -> int:
        return self.dimension

    def similarity(self, embedding1, embedding2) -> float:
        a, b = np.array(embedding1), np.array(embedding2)
        na, nb = np.linalg.norm(a), np.linalg.norm(b)
        if na == 0 or nb == 0:
            return 0.0
        return float(np.dot(a, b) / (na * nb))

    def batch_similarity(self, embedding1, embeddings2) -> List[float]:
        return [self.similarity(embedding1, e) for e in embeddings2]


_embeddings_generator = None


def get_embeddings_generator() -> EmbeddingsGenerator:
    global _embeddings_generator
    if _embeddings_generator is None:
        _embeddings_generator = EmbeddingsGenerator()
    return _embeddings_generator