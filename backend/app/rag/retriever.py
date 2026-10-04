"""
RAG Retriever - combines embedding search with Gemini response generation.
"""

import logging
from typing import List, Optional, Tuple

from app.core.config import settings
from app.rag.indexer import get_indexer
from app.services.embedding_service import get_embedding_service
from app.services.gemini_service import get_gemini_service

logger = logging.getLogger(__name__)

NOT_FOUND_RESPONSE = "I couldn't find this information in the VVCOE knowledge base."


class RAGRetriever:
    """Retrieves relevant knowledge and generates answers using Gemini."""

    def __init__(self):
        self.indexer = get_indexer()
        self.embedding_service = get_embedding_service()
        self.gemini_service = get_gemini_service()

    def retrieve(
        self,
        query: str,
        top_k: int = None,
        threshold: float = None,
    ) -> List[Tuple[dict, float]]:
        """Retrieve relevant chunks for a query."""
        top_k = top_k or settings.RAG_TOP_K
        threshold = threshold or settings.RAG_SIMILARITY_THRESHOLD

        if not self.embedding_service.is_available():
            logger.warning("Embedding service unavailable")
            return []

        if not self.indexer.is_ready():
            logger.warning("FAISS index not ready")
            return []

        query_embedding = self.embedding_service.embed_query(query)
        if not query_embedding:
            return []

        results = self.indexer.search(query_embedding, top_k=top_k, threshold=threshold)
        return results

    def build_context(self, chunks: List[Tuple[dict, float]]) -> str:
        """Build context string from retrieved chunks."""
        if not chunks:
            return ""

        parts = []
        for chunk, score in chunks:
            title = chunk.get("title", "")
            url = chunk.get("source_url", "")
            content = chunk.get("content", "")
            category = chunk.get("category", "")

            part = ""
            if title:
                part += f"[{title}]\n"
            if category:
                part += f"Category: {category}\n"
            part += content
            if url:
                part += f"\nSource: {url}"
            parts.append(part)

        return "\n\n---\n\n".join(parts)

    def extract_sources(self, chunks: List[Tuple[dict, float]]) -> List[dict]:
        """Extract unique source information from chunks."""
        seen_urls = set()
        sources = []
        for chunk, score in chunks:
            url = chunk.get("source_url", "")
            title = chunk.get("title", "VVCOE Official Website")
            if url and url not in seen_urls:
                seen_urls.add(url)
                sources.append({
                    "title": title or "VVCOE Official Website",
                    "url": url,
                    "category": chunk.get("category", ""),
                    "score": round(score, 3),
                })
        return sources

    def answer(
        self,
        question: str,
        conversation_history: List[dict] = None,
        top_k: int = None,
        threshold: float = None,
    ) -> dict:
        """Full RAG pipeline: retrieve -> build context -> generate answer."""
        if not question or not question.strip():
            return {
                "answer": "Please enter a question.",
                "sources": [],
                "is_answered": False,
            }

        # Retrieve relevant chunks
        chunks = self.retrieve(question, top_k=top_k, threshold=threshold)

        if not chunks:
            logger.info(f"No relevant chunks found for: {question[:100]}")
            return {
                "answer": NOT_FOUND_RESPONSE,
                "sources": [],
                "is_answered": False,
            }

        # Build context from chunks
        context = self.build_context(chunks)
        sources = self.extract_sources(chunks)

        # Generate response
        try:
            answer = self.gemini_service.generate_response(
                question=question,
                context=context,
                conversation_history=conversation_history,
            )
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return {
                "answer": "I'm experiencing technical difficulties. Please try again later.",
                "sources": [],
                "is_answered": False,
            }

        # Check if Gemini itself said it couldn't find the info
        is_answered = NOT_FOUND_RESPONSE.lower() not in answer.lower()

        return {
            "answer": answer,
            "sources": sources,
            "is_answered": is_answered,
        }


# Singleton
_retriever: Optional[RAGRetriever] = None


def get_retriever() -> RAGRetriever:
    global _retriever
    if _retriever is None:
        _retriever = RAGRetriever()
    return _retriever
