"""
FAISS-based vector index for semantic similarity search.
"""

import os
import pickle
import logging
import numpy as np
from typing import List, Tuple, Optional

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    logging.warning("faiss-cpu not installed. Vector search unavailable.")

from app.core.config import settings

logger = logging.getLogger(__name__)

FAISS_INDEX_PATH = os.path.join(settings.VECTOR_STORE_PATH, "faiss.index")
METADATA_PATH = os.path.join(settings.VECTOR_STORE_PATH, "metadata.pkl")


class FAISSIndexer:
    """Manages the FAISS vector index for knowledge retrieval."""

    def __init__(self):
        self.index = None
        self.metadata: List[dict] = []  # Parallel list to FAISS vectors
        self.dimension = 768  # Gemini embedding dimension
        self._ensure_dirs()

    def _ensure_dirs(self):
        os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)

    def _create_index(self):
        if not FAISS_AVAILABLE:
            raise RuntimeError("faiss-cpu is not installed")
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product (cosine after normalization)

    def is_ready(self) -> bool:
        return self.index is not None and self.index.ntotal > 0

    def load(self) -> bool:
        """Load index and metadata from disk."""
        try:
            if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(METADATA_PATH):
                self.index = faiss.read_index(FAISS_INDEX_PATH)
                with open(METADATA_PATH, "rb") as f:
                    self.metadata = pickle.load(f)
                logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
                return True
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
        return False

    def save(self):
        """Persist index and metadata to disk."""
        try:
            if self.index:
                faiss.write_index(self.index, FAISS_INDEX_PATH)
                with open(METADATA_PATH, "wb") as f:
                    pickle.dump(self.metadata, f)
                logger.info(f"Saved FAISS index with {self.index.ntotal} vectors")
        except Exception as e:
            logger.error(f"Failed to save FAISS index: {e}")

    def add_embeddings(self, embeddings: List[List[float]], metadata_list: List[dict]):
        """Add new embeddings with metadata to the index."""
        if not FAISS_AVAILABLE:
            raise RuntimeError("faiss-cpu is not installed")

        if not embeddings:
            return

        vectors = np.array(embeddings, dtype=np.float32)

        # L2-normalize for cosine similarity via inner product
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1e-10, norms)
        vectors = vectors / norms

        if self.index is None:
            self.dimension = vectors.shape[1]
            self._create_index()

        start_id = len(self.metadata)
        self.index.add(vectors)
        self.metadata.extend(metadata_list)
        self.save()
        logger.info(f"Added {len(embeddings)} vectors to FAISS index")

    def search(self, query_embedding: List[float], top_k: int = 4, threshold: float = 0.3) -> List[Tuple[dict, float]]:
        """Search for similar chunks."""
        if not self.is_ready():
            logger.warning("FAISS index not ready")
            return []

        try:
            vector = np.array([query_embedding], dtype=np.float32)
            norm = np.linalg.norm(vector)
            if norm > 0:
                vector = vector / norm

            scores, indices = self.index.search(vector, min(top_k, self.index.ntotal))

            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < 0 or idx >= len(self.metadata):
                    continue
                if float(score) >= threshold:
                    results.append((self.metadata[idx], float(score)))

            return results
        except Exception as e:
            logger.error(f"FAISS search error: {e}")
            return []

    def rebuild(self, embeddings: List[List[float]], metadata_list: List[dict]):
        """Rebuild the entire index from scratch."""
        if not FAISS_AVAILABLE:
            raise RuntimeError("faiss-cpu is not installed")

        self.index = None
        self.metadata = []

        if embeddings:
            self.add_embeddings(embeddings, metadata_list)
            logger.info(f"Rebuilt FAISS index with {len(embeddings)} vectors")

    def get_stats(self) -> dict:
        return {
            "ready": self.is_ready(),
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "index_path": FAISS_INDEX_PATH,
        }


# Singleton instance
_indexer: Optional[FAISSIndexer] = None


def get_indexer() -> FAISSIndexer:
    global _indexer
    if _indexer is None:
        _indexer = FAISSIndexer()
        _indexer.load()
    return _indexer
