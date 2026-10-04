"""
Document processing service - handles PDF, DOCX, TXT, CSV uploads.
"""

import io
import logging
import os
import re
from typing import Optional

logger = logging.getLogger(__name__)


def extract_text_from_pdf(content: bytes) -> str:
    """Extract text from PDF bytes."""
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(io.BytesIO(content))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text.strip())
        return "\n\n".join(pages)
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        raise ValueError(f"Could not extract text from PDF: {e}")


def extract_text_from_docx(content: bytes) -> str:
    """Extract text from DOCX bytes."""
    try:
        from docx import Document
        doc = Document(io.BytesIO(content))
        parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                parts.append(para.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts)
    except Exception as e:
        logger.error(f"DOCX extraction error: {e}")
        raise ValueError(f"Could not extract text from DOCX: {e}")


def extract_text_from_txt(content: bytes) -> str:
    """Extract text from TXT bytes."""
    try:
        return content.decode("utf-8", errors="replace")
    except Exception as e:
        raise ValueError(f"Could not decode text file: {e}")


def extract_text_from_csv(content: bytes) -> str:
    """Extract text from CSV bytes."""
    try:
        import csv
        text_io = io.StringIO(content.decode("utf-8", errors="replace"))
        reader = csv.reader(text_io)
        rows = []
        headers = None
        for i, row in enumerate(reader):
            if i == 0:
                headers = row
                rows.append(" | ".join(row))
            else:
                if headers:
                    row_parts = [f"{h}: {v}" for h, v in zip(headers, row) if v.strip()]
                    rows.append(", ".join(row_parts))
                else:
                    rows.append(" | ".join(row))
        return "\n".join(rows)
    except Exception as e:
        raise ValueError(f"Could not extract text from CSV: {e}")


def extract_text(content: bytes, filename: str) -> str:
    """Extract text from uploaded file based on extension."""
    ext = os.path.splitext(filename.lower())[1]
    extractors = {
        ".pdf": extract_text_from_pdf,
        ".docx": extract_text_from_docx,
        ".txt": extract_text_from_txt,
        ".csv": extract_text_from_csv,
    }
    extractor = extractors.get(ext)
    if not extractor:
        raise ValueError(f"Unsupported file type: {ext}")
    return extractor(content)


def clean_text(text: str) -> str:
    """Clean and normalize extracted text."""
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    text = text.strip()
    return text
