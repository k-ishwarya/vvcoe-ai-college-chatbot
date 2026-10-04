"""
Text chunker for splitting documents into RAG-ready chunks.
"""

import re
from typing import List
from app.core.config import settings

CHUNK_SIZE = 800       # Target characters per chunk
CHUNK_OVERLAP = 150    # Overlap between chunks


class TextChunker:
    """Splits text into overlapping chunks for embedding and retrieval."""

    def __init__(self, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]

    def _split_by_sections(self, text: str) -> List[str]:
        """Split by markdown headings first."""
        sections = re.split(r"\n#{1,3}\s", text)
        return [s.strip() for s in sections if s.strip()]

    def chunk_text(self, text: str, metadata: dict = None) -> List[dict]:
        """Split text into overlapping chunks with metadata."""
        if not text or not text.strip():
            return []

        metadata = metadata or {}
        chunks = []

        # Split by sections first
        sections = self._split_by_sections(text)

        current_chunk = ""
        chunk_index = 0

        for section in sections:
            sentences = self._split_into_sentences(section)

            for sentence in sentences:
                if len(current_chunk) + len(sentence) + 1 <= self.chunk_size:
                    current_chunk += (" " if current_chunk else "") + sentence
                else:
                    if current_chunk:
                        chunks.append({
                            "chunk_index": chunk_index,
                            "content": current_chunk.strip(),
                            "metadata": {**metadata, "chunk_index": chunk_index},
                        })
                        chunk_index += 1
                        # Overlap: keep last portion of previous chunk
                        words = current_chunk.split()
                        overlap_words = words[-max(1, self.overlap // 6):]
                        current_chunk = " ".join(overlap_words) + " " + sentence
                    else:
                        # Very long sentence - force split
                        for i in range(0, len(sentence), self.chunk_size):
                            part = sentence[i:i + self.chunk_size]
                            chunks.append({
                                "chunk_index": chunk_index,
                                "content": part.strip(),
                                "metadata": {**metadata, "chunk_index": chunk_index},
                            })
                            chunk_index += 1
                        current_chunk = ""

        # Add remaining content
        if current_chunk.strip():
            chunks.append({
                "chunk_index": chunk_index,
                "content": current_chunk.strip(),
                "metadata": {**metadata, "chunk_index": chunk_index},
            })

        return chunks

    def chunk_document(self, document: dict) -> List[dict]:
        """Chunk a crawled/uploaded document."""
        content = document.get("content", "")
        metadata = {
            "title": document.get("title", ""),
            "source_url": document.get("url", document.get("source_url", "")),
            "category": document.get("category", "general"),
            "document_type": document.get("document_type", "website"),
        }
        return self.chunk_text(content, metadata)
