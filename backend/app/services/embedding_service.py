"""
Embedding service using Gemini text-embedding model.
"""

import logging
from typing import List, Optional
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

logger = logging.getLogger(__name__)

EMBEDDING_MODEL = "models/gemini-embedding-001"


class EmbeddingService:
    """Generates text embeddings using Gemini API."""

    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self._available = True
        else:
            self._available = False
            logger.warning("GEMINI_API_KEY not set. Embedding service unavailable.")

    def is_available(self) -> bool:
        return self._available

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def embed_text(self, text: str, task_type: str = "RETRIEVAL_DOCUMENT") -> Optional[List[float]]:
        """Generate embedding for a single text."""
        if not self._available:
            return None
        try:
            result = genai.embed_content(
                model=EMBEDDING_MODEL,
                content=text[:8000],  # Respect token limits
                task_type=task_type,
            )
            return result["embedding"]
        except Exception as e:
            logger.error(f"Embedding error: {e}")
            raise

    def embed_query(self, query: str) -> Optional[List[float]]:
        """Generate embedding for a search query."""
        return self.embed_text(query, task_type="RETRIEVAL_QUERY")

    def embed_batch(self, texts: List[str], batch_size: int = 20) -> List[Optional[List[float]]]:
        """Embed a batch of texts."""
        embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            for text in batch:
                try:
                    emb = self.embed_text(text)
                    embeddings.append(emb)
                except Exception as e:
                    logger.error(f"Failed to embed text: {e}")
                    embeddings.append(None)
        return embeddings


# Singleton
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
